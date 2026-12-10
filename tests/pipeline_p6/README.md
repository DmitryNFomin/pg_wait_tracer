# P6 retained lifetimes — round 1 worker-capture repair

## Round 2e: in-tree pre-fix baselines, replay answers checked against the reference

**No gate reads an unpublished commit.** `--b-access` and `--b-catalog-access`
used `git show 82510a65:src/core/pure_life.c` and the concurrency controls
`git show 6e84a30a:…` / `git show c1bc9210:…`; none of those commits survives
a squash merge. The two historical files are now stored in
`tests/pipeline_p6/baselines/` (`pure_life.82510a65.c`, git blob 36772011;
`pure_life.c1bc9210.c`, blob ed06a432 = 8b46ebb8's). `history.py` records
their sha256 and refuses (`BASELINE_REFUSED`, INFRASTRUCTURE exit 2) any file
whose bytes differ, before anything is built from it. The skip-release control
edits the working-tree `src/core/pure_life.c` (6e84a30a's blob aec08050 is the
current one); its anchor check still refuses a missing or ambiguous anchor.
The remaining `git show a9514d30:…` reads name a commit on master.

**Replay answers checked against the reference.** `engine.c --dump FILE`
writes each lifetime's projected answer object (exactly the bytes the output
digest covers) plus a newline. The replay self-test now also wraps
`contracts/pure-accounting-v1/scenarios/62-pid-reuse-state.json` (bytes from
the stream reference's `fixture_bytes`, writer inputs from the scenario) with
one legacy kind-90 block after its third record, replays it through
`run_cell` at a 1 GiB allowance, joins the dumped lifetimes and compares the
answer field by field with the reference `evaluate()` for the engine's query
window `[0, stop)` (scenario `replay-finished`, window 0). The reference first
reproduces that scenario's `expected.json` answers. Ordinals are mapped
explicitly (contract record i is engine record i, or i + 1 from the kind-90
block on); a pure-accounting-v1 answer carries no record ordinal, so the
mapping touches no field (`ordinal_fields_mapped=0`) and the shift is checked
through `ENGINE_INPUT records`. The RED control builds a disposable copy of
`engine.c` whose query window ends at `stop + 1`; it completes and the
comparison reports the differing fields.

**Compiler.** Nothing in P6 needs clang: every build is `-std=c11 -pedantic`
and the gates also pass under GCC 16. The default stays clang (P3/P5 default
to `cc`) so that an unset `CC` builds with the compiler that produced the
recorded `--all` qualification and the resource/scale numbers in this README,
which differ by compiler (for example the concurrency peak bytes below); `cc`
is GCC on the Linux boxes, where clang is installed for the BPF build. Set
`CC` to choose another compiler.

Evidence for this round. All runs used `PYENV_VERSION=3.11.7` and one
`scripts/check-lock.sh` acquisition, serially; `--b-access` took the five in-tree
contract `RIG_ARGS` (`contracts/pure-checkpoint-v1/{reference,scenarios}`,
`contracts/pure-asof-v1/{reference,oracle-v1,scenarios}`). Every PASS/KILLED/RED
outcome, byte count and hash equals the earlier record in this README; the
row-walk control's physical_calls is 5,933,447 here (5,933,429 recorded under
ASan/UBSan), far above its 120,512 bound either way. `--b-*` ran under clang without
extra CFLAGS; the concurrency matrix prints clang's three controls, then GCC 16's.
Step 31 ran exactly as registered (CC unset, `core_cflags`); GCC 16 ran the
default unit mode and the replay self-test with the same `core_cflags`.

```console
B_CATALOG_BYTES N=100000 initial_and_after_append=equal bytes=208401958 differences=0 hash=14fb80361341d7b51263f0b9f7fcd1c7a530bf305087d0aa6e5c9988419fd72b
B_CATALOG_BYTES N=1000000 initial_and_after_append=equal bytes=2084001958 differences=0 hash=a389af811abe0dff80baa4d8e7077de79d5d69bb5f0bec6b445889ff782920fc
CONTROL-B-catalog-row-walk KILLED assertion=B_DESCRIPTORS physical_calls=5933447 bound=120512
B_CATALOG_ACCESS PASS complete_W_A_and_sources=byte_identical continuation_after_B=equal
inflated-charge CONCURRENCY RED N=256 limit=1073741824 serial=256 built=90 checked=0 ... assertion=CHARGED_BYTES reached=false
pre-fix-8b46ebb8 CONCURRENCY RED N=256 limit=1073741824 serial=256 built=3 checked=0 ... assertion=CACHE_BYTES reached=false
skip-release CONCURRENCY RED N=256 limit=1073741824 serial=256 built=3 checked=0 ... assertion=OPEN_DESCRIPTORS reached=true
inflated-charge CONCURRENCY RED N=256 limit=1073741824 serial=256 built=90 checked=0 ... assertion=CHARGED_BYTES reached=false
pre-fix-8b46ebb8 CONCURRENCY RED N=256 limit=1073741824 serial=256 built=3 checked=0 ... assertion=CACHE_BYTES reached=false
skip-release CONCURRENCY RED N=256 limit=1073741824 serial=256 built=3 checked=0 ... assertion=OPEN_DESCRIPTORS reached=true
CONCURRENCY_MATRIX PASS compilers=clang,gcc16
B_ACCESS_OBJECTS fixtures=23909 differences=0 bytes=canonical_complete_W_A query_window=full hash=6b3b7e10e893b6d50e56c8a9f11a3793ba802bacdccdd2c9c36ab0dd5c300138
B_ACCESS_APPEND transitions=7454 differences=0 independent_F_W_A=equal
B_ACCESS_BYTES N=100000 replacements=3 bytes=120979212 differences=0 complete_typed_representation_and_sources=equal
B_ACCESS_BYTES N=1000000 replacements=3 bytes=1209754212 differences=0 complete_typed_representation_and_sources=equal
CONTROL-B-per-item-ordinal-lookups KILLED assertion=B_DESCRIPTORS
CONTROL-B-cost-per-item-ordinal-lookups KILLED assertion=B_DESCRIPTORS
CONTROL-B-repeated-key-sort KILLED assertion=B_WORK
CONTROL-B-cost-repeated-key-sort KILLED assertion=B_WORK
B_ACCESS PASS bound=unchanged prior_B_bytes=identical logical_and_physical_calls=bounded
SELF_TEST PASS scope=production_counter_decisions_typed_comparator_and_migration_inventory
LIFE anchors_W=95 anchors_A=212 differences=0
LIFE_REBUILD histories=4096 differences=0 hash=84f22e4b318b51e9c7d17f03c853a0c78ac625ae98a7e2e3485fdc42d72b8286
OLD_NEW union=STEP1 fixtures=4281 differences=0 hash=c426990b3fb7bb18f5af406a37fb3e6b12b1102bff1ec878258eefb38bcdba8f
RANGE_EQUIVALENCE anchors_and_generated=PASS
REPLAY_ANSWER PASS scenario=62-pid-reuse-state records=7 kind90_at=3 stop=40 window=0,40 lifetimes=2 ordinal_fields_mapped=0 differences=0 reference=pure-accounting-v1/evaluate expected_json=equal
REPLAY_ANSWER_CONTROL RED edit=query_window_right_stop+1 engine=COMPLETED differences=3 first=$.lifetimes[0].coverage.outside_envelope_ns
REPLAY_SELF_TEST PASS green=identity_PASS,LIMIT,COMPLETED,NOT_IMPLEMENTED red=identity_FAIL_refused answer=reference_equal answer_control=RED
STEP31_ELAPSED seconds=188.165 rc=0 load={ 7.64 6.41 5.67 }
gcc-16 default: MODE=default selections=self_test,step1_without_OLD_NEW
gcc-16 default: LIFE_REBUILD histories=4096 differences=0 hash=84f22e4b318b51e9c7d17f03c853a0c78ac625ae98a7e2e3485fdc42d72b8286
gcc-16 default: OLD_NEW union=STEP1 NOT_RUN mode=default (run --step1 for the git-history baseline)
gcc-16 replay: REPLAY_ANSWER PASS scenario=62-pid-reuse-state records=7 kind90_at=3 stop=40 window=0,40 lifetimes=2 ordinal_fields_mapped=0 differences=0 reference=pure-accounting-v1/evaluate expected_json=equal
gcc-16 replay: REPLAY_ANSWER_CONTROL RED edit=query_window_right_stop+1 engine=COMPLETED differences=3 first=$.lifetimes[0].coverage.outside_envelope_ns
gcc-16 replay: REPLAY_SELF_TEST PASS green=identity_PASS,LIMIT,COMPLETED,NOT_IMPLEMENTED red=identity_FAIL_refused answer=reference_equal answer_control=RED
```

## Round 2d: onto master, kept-recording replay runner, check step 31

**Rebase.** `git rebase --onto origin/master 7b2b4983` replayed P6's eleven
commits onto master c5399457 without conflicts; the three local-base commits
did not reappear. The rebased P6 diff has the same `git patch-id --stable` as
7b2b4983..df7fc7ec (338540d78d08e80a0cfaf64beac278647c1c55b2). Over the owned
paths, df7fc7ec..rebased differs only by master's P5 round-2
`src/core/pure_checkpoint.{c,h}`, which P6 does not own or build.

**Commit references.** Old/new baselines were read with `git show` from
commits that are on no published ref. They now name published or rebased
commits whose blobs are identical (checked with `git rev-parse <sha>:<path>`):
7b2b4983 -> a9514d30 (master, #1022 squash; all six
`pure_{stream,waits,accounting}.{c,h}` blobs equal), 0295b226 -> 82510a65,
53ee3a02 -> 6e84a30a and 8b46ebb8 -> c1bc9210 (`pure_life.c` blobs equal).
The last three are branch commits: after a squash merge the `--b-access`,
`--b-catalog-access` and concurrency pre-fix baselines need another source.

**Default unit mode.** No selection used to dispatch full qualification
(about four hours). It now runs the self-test, then step 1 without the
git-history OLD_NEW baseline, because `tests/unit_tests.list` runs it with no
arguments in shallow CI checkouts and `.git`-less box trees. `--all`/`--long`
are unchanged; `--step1` keeps OLD_NEW.

**Check step 31** runs `--self-test`, `--step1 --seed 202612026 --generated
4096 --jobs 4` (anchors, 4,096 rebuilt histories, OLD_NEW against master's
P3 code, range equivalence) and the replay runner's synthetic self-test, all
under `$core_cflags`. `--step2 --controls` (138.261 s measured this round)
would take the step over 300 s; it and the other scale, resource and mutant
gates stay in `--all`.

**Replay runner.** `tests/pure_pipeline_load/replay.py` implements the
specified command line in finished mode; checkpoint cells print
NOT_IMPLEMENTED until P7. `engine.c` is the engine driver: normaliser WHOLE
mode over the capture with legacy kind-90 checkpoints consumed whole and
not forwarded, original 0-based record ordinals (kind 90 counted) and
physical offsets, writer evidence from `capture.json`, accounting wake, and
per lifetime `pgwt_life_open`, `pgwt_life_rebuild` with an actual-finish cut
and one finished `[0, stop)` projection. All allocation is charged to one
cap per allowance. Inputs are the captures that `result.json` reports
findings for (baseline, injected). Its numbers are not compared with an
independent reference in this round.

Evidence for this round. All runs used `PYENV_VERSION=3.11.7` and went
through `scripts/check-lock.sh`. Step 31 was run exactly as registered, with
`core_cflags=" -fsanitize=address,undefined -fno-omit-frame-pointer"` and CC
unset (clang):

```console
SELF_TEST PASS scope=production_counter_decisions_typed_comparator_and_migration_inventory
LIFE anchors_W=95 anchors_A=212 differences=0
LIFE_REBUILD histories=4096 differences=0 hash=84f22e4b318b51e9c7d17f03c853a0c78ac625ae98a7e2e3485fdc42d72b8286
OLD_NEW union=STEP1 fixtures=4281 differences=0 hash=c426990b3fb7bb18f5af406a37fb3e6b12b1102bff1ec878258eefb38bcdba8f
RANGE_EQUIVALENCE anchors_and_generated=PASS
TIMING elapsed_seconds=173.943 load_start=(4.3447265625, 5.7802734375, 5.82958984375) load_end=(7.9853515625, 6.916015625, 6.294921875)
REPLAY_SELF_TEST PASS green=identity_PASS,LIMIT,COMPLETED,NOT_IMPLEMENTED red=identity_FAIL_refused
STEP31_ELAPSED seconds=180.213 rc=0 load={ 7.75 6.88 6.29 }
```

The LIFE_REBUILD and OLD_NEW STEP1 hashes match the round-2b values in this
file. Default mode (no arguments), CFLAGS
`-std=c11 -Wall -Wextra -Werror -pedantic -fsanitize=address,undefined -fno-omit-frame-pointer`:

```console
CC=clang python3 -B tests/test_pipeline_p6.py
MODE=default selections=self_test,step1_without_OLD_NEW
SELF_TEST PASS scope=production_counter_decisions_typed_comparator_and_migration_inventory
LIFE anchors_W=95 anchors_A=212 differences=0
LIFE_REBUILD histories=4096 differences=0 hash=84f22e4b318b51e9c7d17f03c853a0c78ac625ae98a7e2e3485fdc42d72b8286
OLD_NEW union=STEP1 NOT_RUN mode=default (run --step1 for the git-history baseline)
RANGE_EQUIVALENCE anchors_and_generated=PASS
TIMING elapsed_seconds=143.300 load_start=(7.861328125, 6.5380859375, 5.42333984375) load_end=(8.015625, 7.05029296875, 5.78857421875)
CC=/opt/homebrew/bin/gcc-16 python3 -B tests/test_pipeline_p6.py
MODE=default selections=self_test,step1_without_OLD_NEW
SELF_TEST PASS scope=production_counter_decisions_typed_comparator_and_migration_inventory
LIFE anchors_W=95 anchors_A=212 differences=0
LIFE_REBUILD histories=4096 differences=0 hash=84f22e4b318b51e9c7d17f03c853a0c78ac625ae98a7e2e3485fdc42d72b8286
OLD_NEW union=STEP1 NOT_RUN mode=default (run --step1 for the git-history baseline)
RANGE_EQUIVALENCE anchors_and_generated=PASS
TIMING elapsed_seconds=156.190 load_start=(8.015625, 7.05029296875, 5.78857421875) load_end=(8.23681640625, 7.49462890625, 6.17236328125)
DEFAULT_EXIT cc=clang rc=0
DEFAULT_EXIT cc=/opt/homebrew/bin/gcc-16 rc=0
```

Replay proof on a 64-MiB, framing-complete prefix of each kept recording.
`--make-prefix-evidence` copied the prefix to `/private/tmp`; the kept
evidence was only read, and its archive listing was unchanged afterwards. Each
prefix has 1,048,549 ordinary records and one legacy kind-90 record and no
terminal, so finished mode refuses it with UNFINISHED at every allowance. The
RED copy changes one raw byte (offset 1000) of the baseline prefix and
recompresses it:

```console
=== PREFIX REPLAY 2026-12-10T15:15:26Z
INPUT recording=07-baseline identity=PASS raw_bytes=67108864 raw_sha256=43c3d6ce1ed21335140da5f9270d08a63c5eec72cf9eb082b8f9d5be10d9ba23 declared_bytes=67108864 declared_sha256=43c3d6ce1ed21335140da5f9270d08a63c5eec72cf9eb082b8f9d5be10d9ba23 records=1048550 checkpoints=1 checkpoint_bytes=1728 ordinary_records=1048549 framing=none writer_close=OK writer_errors=0 container=legacy-k22sync-kind90 elapsed_s=0.193
INPUT recording=09-injected identity=PASS raw_bytes=67108864 raw_sha256=aad01ae339cbd152b3e63a63bb3018987e303d867163b44e71d98817e070c6bf declared_bytes=67108864 declared_sha256=aad01ae339cbd152b3e63a63bb3018987e303d867163b44e71d98817e070c6bf records=1048550 checkpoints=1 checkpoint_bytes=1728 ordinary_records=1048549 framing=none writer_close=OK writer_errors=0 container=legacy-k22sync-kind90 elapsed_s=0.193
CELL recording=07-baseline allowance=268435456 mode=finished outcome=REFUSED verdict=UNFINISHED peak_charged=8792582 peak_rss=18612224 disk_peak=102170624 disk_amplification=1.5225 build_s=1.595 query_s=0.000 finish_s=0.000 b_count=0 b_reasons=finished_rebuild:0 records_reread=0 wall_s=1.720
CELL recording=07-baseline allowance=268435456 mode=checkpoint outcome=NOT_IMPLEMENTED reason=checkpoint_mode_waits_for_P7
CELL recording=07-baseline allowance=1073741824 mode=finished outcome=REFUSED verdict=UNFINISHED peak_charged=8792592 peak_rss=18628608 disk_peak=102170624 disk_amplification=1.5225 build_s=1.468 query_s=0.000 finish_s=0.000 b_count=0 b_reasons=finished_rebuild:0 records_reread=0 wall_s=1.472
CELL recording=07-baseline allowance=1073741824 mode=checkpoint outcome=NOT_IMPLEMENTED reason=checkpoint_mode_waits_for_P7
CELL recording=07-baseline allowance=4294967296 mode=finished outcome=REFUSED verdict=UNFINISHED peak_charged=8792592 peak_rss=10059776 disk_peak=102170624 disk_amplification=1.5225 build_s=1.582 query_s=0.000 finish_s=0.000 b_count=0 b_reasons=finished_rebuild:0 records_reread=0 wall_s=1.585
CELL recording=07-baseline allowance=4294967296 mode=checkpoint outcome=NOT_IMPLEMENTED reason=checkpoint_mode_waits_for_P7
CELL recording=09-injected allowance=268435456 mode=finished outcome=REFUSED verdict=UNFINISHED peak_charged=8792582 peak_rss=18563072 disk_peak=102170624 disk_amplification=1.5225 build_s=1.482 query_s=0.000 finish_s=0.000 b_count=0 b_reasons=finished_rebuild:0 records_reread=0 wall_s=1.486
CELL recording=09-injected allowance=268435456 mode=checkpoint outcome=NOT_IMPLEMENTED reason=checkpoint_mode_waits_for_P7
CELL recording=09-injected allowance=1073741824 mode=finished outcome=REFUSED verdict=UNFINISHED peak_charged=8792592 peak_rss=18563072 disk_peak=102170624 disk_amplification=1.5225 build_s=1.391 query_s=0.000 finish_s=0.000 b_count=0 b_reasons=finished_rebuild:0 records_reread=0 wall_s=1.395
CELL recording=09-injected allowance=1073741824 mode=checkpoint outcome=NOT_IMPLEMENTED reason=checkpoint_mode_waits_for_P7
CELL recording=09-injected allowance=4294967296 mode=finished outcome=REFUSED verdict=UNFINISHED peak_charged=8792592 peak_rss=18579456 disk_peak=102170624 disk_amplification=1.5225 build_s=1.408 query_s=0.000 finish_s=0.000 b_count=0 b_reasons=finished_rebuild:0 records_reread=0 wall_s=1.412
CELL recording=09-injected allowance=4294967296 mode=checkpoint outcome=NOT_IMPLEMENTED reason=checkpoint_mode_waits_for_P7
REPLAY inputs=2 identity=PASS cells=12/12 outcomes=NOT_IMPLEMENTED:6,REFUSED:6 cross_allowance=not_compared elapsed_s=9.461
PREFIX_EXIT rc=0
=== RED REPLAY 2026-12-10T15:15:36Z
INPUT recording=07-baseline identity=FAIL raw_bytes=67108864 raw_sha256=d4e2e1a4b7c34bd34db2c9542f58e7e8bacef43bb8e5449c622fb926dc26393c declared_bytes=67108864 declared_sha256=43c3d6ce1ed21335140da5f9270d08a63c5eec72cf9eb082b8f9d5be10d9ba23 records=1048550 checkpoints=1 checkpoint_bytes=1728 ordinary_records=1048549 framing=none writer_close=OK writer_errors=0 container=legacy-k22sync-kind90 elapsed_s=0.194 reasons=["raw_sha256 differs from capture.stream.archive.json"]
INPUT recording=09-injected identity=PASS raw_bytes=67108864 raw_sha256=aad01ae339cbd152b3e63a63bb3018987e303d867163b44e71d98817e070c6bf declared_bytes=67108864 declared_sha256=aad01ae339cbd152b3e63a63bb3018987e303d867163b44e71d98817e070c6bf records=1048550 checkpoints=1 checkpoint_bytes=1728 ordinary_records=1048549 framing=none writer_close=OK writer_errors=0 container=legacy-k22sync-kind90 elapsed_s=0.191
CELL recording=07-baseline allowance=268435456 mode=finished outcome=IDENTITY_REFUSED reason=input_identity_failed
CELL recording=07-baseline allowance=268435456 mode=checkpoint outcome=NOT_IMPLEMENTED reason=checkpoint_mode_waits_for_P7
CELL recording=07-baseline allowance=1073741824 mode=finished outcome=IDENTITY_REFUSED reason=input_identity_failed
CELL recording=07-baseline allowance=1073741824 mode=checkpoint outcome=NOT_IMPLEMENTED reason=checkpoint_mode_waits_for_P7
CELL recording=07-baseline allowance=4294967296 mode=finished outcome=IDENTITY_REFUSED reason=input_identity_failed
CELL recording=07-baseline allowance=4294967296 mode=checkpoint outcome=NOT_IMPLEMENTED reason=checkpoint_mode_waits_for_P7
CELL recording=09-injected allowance=268435456 mode=finished outcome=IDENTITY_REFUSED reason=input_identity_failed
CELL recording=09-injected allowance=268435456 mode=checkpoint outcome=NOT_IMPLEMENTED reason=checkpoint_mode_waits_for_P7
CELL recording=09-injected allowance=1073741824 mode=finished outcome=IDENTITY_REFUSED reason=input_identity_failed
CELL recording=09-injected allowance=1073741824 mode=checkpoint outcome=NOT_IMPLEMENTED reason=checkpoint_mode_waits_for_P7
CELL recording=09-injected allowance=4294967296 mode=finished outcome=IDENTITY_REFUSED reason=input_identity_failed
CELL recording=09-injected allowance=4294967296 mode=checkpoint outcome=NOT_IMPLEMENTED reason=checkpoint_mode_waits_for_P7
REPLAY inputs=2 identity=FAIL cells=12/12 outcomes=IDENTITY_REFUSED:6,NOT_IMPLEMENTED:6 cross_allowance=not_compared elapsed_s=0.400
RED_EXIT rc=1
CACHE_LISTING unchanged
```

All six finished cells refused with UNFINISHED, and the engine never ran on
the RED copy. The synthetic self-test covers COMPLETED (two lifetimes,
cross-allowance output equal) and RESOURCE_LIMIT. The full replay is run by
the lead.

## Round 2c: persistent I/O failure and observable charge bound

The new phase 42 of `p6_io_case` uses 4,096 ordinary records and default
65,536-byte pages, following the review's multi-page lifetime probe. For every
READ, WRITE, FLUSH and CLOSE event of a resume, that event and every later
event of the same kind fail with -3 until the public call returns. After
failure, injection is disabled: the trusted lifetime's complete typed replay,
range replay, project, cumulative and trailing JSON must equal the clean
reference byte for byte. Retrying the identical append from that trusted
lifetime must succeed and produce the clean candidate bytes. Each case must
return to its charged baseline, and final cleanup must use zero bytes.
`no-truncate-after-failed-release` deletes the failed-release length/cursor
reset and must fail specifically at retry success, after preserving trusted
bytes, reaching the edit and balancing charges; crashes cannot kill it.

The concurrency allocator still refuses above 1 GiB. Its separate
`CHARGED_BYTES` assertion now uses `N * per_machine + serial_peak + 16 MiB`.
`per_machine` is the maximum retained state in both stages of the serial jobs,
subtracting the five staging buffers' capacities and allocation headers
and the separately observed live cache arenas.
`serial_peak` is the complete serial peak, covering one active job's temporary
allocations and all output staging. The final term is the independent cache
cap. The derivation must be positive and below the allocator limit. Thus
retained machine state scales with N while only one active working set is
reserved. An added control charges an extra 1 MiB per concurrent machine;
it must complete all serial jobs and reach `CHARGED_BYTES` with execution
rc=0 and cleanup used=0. The historical cache and descriptor controls remain.

`RLIMIT_NOFILE=256` is a completion cell: all 1,024 machines must complete
under that limit. The skip-release edit supplies the descriptor RED control.

The following commands use `PYENV_VERSION=3.11.7` and
`CFLAGS='-std=c11 -Wall -Wextra -Werror -pedantic -fsanitize=address,undefined -fno-omit-frame-pointer'`.
Every heavy command is serialized by `scripts/check-lock.sh`; native cells
run one process and full corpus pools use at most their selected jobs.
The five `RIG_ARGS` are the checkpoint reference and scenarios, then the asof
reference, answers and scenarios from the supplied qualification script.
No wrapper script from `tests/results/` is executed.

The 8b46ebb8 README records the captured-corpus values below and explicitly
leaves complete compiler/jobs qualification pending. Its cited prior serial
full log supplies the native and combined hashes; these are the comparison
values, rather than the older 68,215-fixture population also retained in the
historical sections of this file.

```console
OLD_NEW union=STEP1 fixtures=4281 differences=0 hash=c426990b3fb7bb18f5af406a37fb3e6b12b1102bff1ec878258eefb38bcdba8f
OLD_NEW union=CAPTURED fixtures=92045 differences=0 input_hash=6241fa763c002dcde607bc99e039cfabb873aaa4585e53d5ed4a3935917280a4 hash=2564d48394d6c0eecf0e11e3c93c67e6e9fae9996ded8d8e85ddad504bda4351
OLD_NEW union=NATIVE_SCALE builds=52 differences=0 hash=0b8dd47e22bafcbe61193b7b85f69a4b006221f0607c86e8c0f08282e8c103b7
OLD_NEW union=ALL differences=0 captured=92045 native_states=52 hash=572c9f7751f8de9cdba5005d4615763c02733864f13ed5e4b93263d120255217
FULL_QUALIFICATION PASS round=1 mode=all generated=4096 jobs=1 hash=572c9f7751f8de9cdba5005d4615763c02733864f13ed5e4b93263d120255217
```

<!-- round-2c-current-evidence -->
`scoped-clang`:

```console
BUILD PASS clang
PERSISTENT_RETRY PASS cases=1910 failures=1909 kinds=READ,WRITE,FLUSH,CLOSE records=4096 page=65536 hot_min=11504272 trusted_replay_range_project_live=equal retry_output=equal scratch=empty used=0
PRODUCT-no-truncate-after-failed-release KILLED assertion=no-truncate-after-failed-release PERSISTENT_RETRY RED kind=4 at=1 first=-3 retry=-3 assertion=RETRY_SUCCESS trusted_equal=true balanced=true reached=true
released CONCURRENCY PASS N=256 limit=1073741824 serial=256 built=256 checked=512 hot_min=11504272 peak_bytes=115608952 idle_bytes=67683368 peak_cache_bytes=3670016 peak_fds=22 baseline_fds=4 bounds_bytes=137697076 bounds_cache=16777216 bounds_extra_fds=64 per_machine=360444 serial_peak=28646196 inflated_charge=0 used=0 rc=0 assertion=none reached=false
inflated-charge CONCURRENCY RED N=256 limit=1073741824 serial=256 built=90 checked=0 hot_min=11504272 peak_bytes=138209824 idle_bytes=131766240 peak_cache_bytes=3670016 peak_fds=22 baseline_fds=4 bounds_bytes=137697076 bounds_cache=16777216 bounds_extra_fds=64 per_machine=360444 serial_peak=28646196 inflated_charge=1048576 used=0 rc=0 assertion=CHARGED_BYTES reached=false
```

`scoped-gcc16`:

```console
COMMAND ['scripts/check-lock.sh', 'python3', '-B', '/private/tmp/p6-r2c/scoped.py']
CC=/opt/homebrew/bin/gcc-16 CFLAGS=-std=c11 -Wall -Wextra -Werror -pedantic -fsanitize=address,undefined -fno-omit-frame-pointer
START 2026-12-08T06:59:59Z
BUILD PASS /opt/homebrew/bin/gcc-16
PERSISTENT_RETRY PASS cases=1910 failures=1909 kinds=READ,WRITE,FLUSH,CLOSE records=4096 page=65536 hot_min=11504272 trusted_replay_range_project_live=equal retry_output=equal scratch=empty used=0
PRODUCT-no-truncate-after-failed-release KILLED assertion=no-truncate-after-failed-release PERSISTENT_RETRY RED kind=4 at=1 first=-3 retry=-3 assertion=RETRY_SUCCESS trusted_equal=true balanced=true reached=true
released CONCURRENCY PASS N=256 limit=1073741824 serial=256 built=256 checked=512 hot_min=11504272 peak_bytes=115836640 idle_bytes=67849376 peak_cache_bytes=3670016 peak_fds=22 baseline_fds=4 bounds_bytes=137925940 bounds_cache=16777216 bounds_extra_fds=64 per_machine=361332 serial_peak=28647732 inflated_charge=0 used=0 rc=0 assertion=none reached=false
inflated-charge CONCURRENCY RED N=256 limit=1073741824 serial=256 built=90 checked=0 hot_min=11504272 peak_bytes=138271168 idle_bytes=131826840 peak_cache_bytes=3670016 peak_fds=22 baseline_fds=4 bounds_bytes=137925940 bounds_cache=16777216 bounds_extra_fds=64 per_machine=361332 serial_peak=28647732 inflated_charge=1048576 used=0 rc=0 assertion=CHARGED_BYTES reached=false
EXIT 0 2026-12-08T07:12:47Z
```

`accounting-clang`:

```console
M66.extend-boundary KILLED witness=66 assertion=coverage
AM_RETAINED ids=91 alternatives=170 semantic_kills=169 not_expressed=1 survived=0 invalid=0 stored_rebuild_resume_replay_query=PASS elapsed_seconds=361.029 load_start=(6.859375, 5.8740234375, 5.88232421875) load_end=(7.06982421875, 6.73046875, 6.33740234375)
TIMING elapsed_seconds=368.727 load_start=(6.9345703125, 5.8720703125, 5.8818359375) load_end=(7.06982421875, 6.73046875, 6.33740234375)
```

`accounting-gcc16`:

```console
COMMAND ['scripts/check-lock.sh', 'python3', '-B', 'tests/test_pipeline_p6.py', '--contract-accounting', '--contract-filter', 'M66.extend-boundary']
CC=/opt/homebrew/bin/gcc-16 CFLAGS=-std=c11 -Wall -Wextra -Werror -pedantic -fsanitize=address,undefined -fno-omit-frame-pointer
START 2026-12-08T08:37:24Z
M66.extend-boundary KILLED witness=66 assertion=coverage
M66.extend-boundary KILLED witness=66 assertion=coverage
AM_RETAINED_PARTIAL selected=M66.extend-boundary full_inventory=NOT_RUN
TIMING elapsed_seconds=55.473 load_start=(6.98388671875, 6.71826171875, 6.3349609375) load_end=(4.57470703125, 6.10107421875, 6.12890625)
EXIT 0 2026-12-08T08:38:20Z
```

### S2 sanitizer full qualification of df7fc7ec (three lead runs)

The lead ran the complete `--all` qualification three times, serially through
`scripts/check-lock.sh`, at df7fc7ec with
`CFLAGS='-std=c11 -Wall -Wextra -Werror -pedantic -fsanitize=address,undefined -fno-omit-frame-pointer'`,
`PYENV_VERSION=3.11.7` and the five `RIG_ARGS`: clang at jobs 1, clang at
jobs 4, and GCC 16 at jobs 4. Each log's start, mutant, OLD_NEW,
qualification and exit lines:

```console
START clang --all --round 1 --seed 202612026 --generated 4096 --jobs 1 2026-12-08T08:44:08Z load={ 7.13 5.35 5.63 }
FRONTIER_MUTANTS killed=35 survived=0 invalid=0
PRODUCT_MUTANTS killed=19 survived=0 invalid=0
OLD_NEW union=STEP1 fixtures=4281 differences=0 hash=c426990b3fb7bb18f5af406a37fb3e6b12b1102bff1ec878258eefb38bcdba8f
OLD_NEW union=CAPTURED fixtures=92045 differences=0 input_hash=6241fa763c002dcde607bc99e039cfabb873aaa4585e53d5ed4a3935917280a4 hash=2564d48394d6c0eecf0e11e3c93c67e6e9fae9996ded8d8e85ddad504bda4351
OLD_NEW union=NATIVE_SCALE builds=52 differences=0 hash=0b8dd47e22bafcbe61193b7b85f69a4b006221f0607c86e8c0f08282e8c103b7
OLD_NEW union=ALL differences=0 captured=92045 native_states=52 hash=572c9f7751f8de9cdba5005d4615763c02733864f13ed5e4b93263d120255217
FULL_QUALIFICATION PASS round=1 mode=all generated=4096 jobs=1 hash=572c9f7751f8de9cdba5005d4615763c02733864f13ed5e4b93263d120255217
TIMING elapsed_seconds=18581.786 load_start=(139.21240234375, 99.8505859375, 78.056640625) load_end=(7.56787109375, 7.60009765625, 7.5107421875)
EXIT 0 2026-12-08T15:28:18Z load={ 7.57 7.60 7.51 }

START clang --all --round 1 --seed 202612026 --generated 4096 --jobs 4 2026-12-08T15:28:18Z load={ 7.57 7.60 7.51 }
FRONTIER_MUTANTS killed=35 survived=0 invalid=0
PRODUCT_MUTANTS killed=19 survived=0 invalid=0
OLD_NEW union=STEP1 fixtures=4281 differences=0 hash=c426990b3fb7bb18f5af406a37fb3e6b12b1102bff1ec878258eefb38bcdba8f
OLD_NEW union=CAPTURED fixtures=92045 differences=0 input_hash=6241fa763c002dcde607bc99e039cfabb873aaa4585e53d5ed4a3935917280a4 hash=2564d48394d6c0eecf0e11e3c93c67e6e9fae9996ded8d8e85ddad504bda4351
OLD_NEW union=NATIVE_SCALE builds=52 differences=0 hash=0b8dd47e22bafcbe61193b7b85f69a4b006221f0607c86e8c0f08282e8c103b7
OLD_NEW union=ALL differences=0 captured=92045 native_states=52 hash=572c9f7751f8de9cdba5005d4615763c02733864f13ed5e4b93263d120255217
FULL_QUALIFICATION PASS round=1 mode=all generated=4096 jobs=4 hash=572c9f7751f8de9cdba5005d4615763c02733864f13ed5e4b93263d120255217
TIMING elapsed_seconds=14462.819 load_start=(7.56787109375, 7.60009765625, 7.5107421875) load_end=(6.826171875, 7.26708984375, 10.40966796875)
EXIT 0 2026-12-08T19:29:22Z load={ 6.83 7.27 10.41 }

START /opt/homebrew/bin/gcc-16 --all --round 1 --seed 202612026 --generated 4096 --jobs 4 2026-12-08T19:29:22Z load={ 6.83 7.27 10.41 }
FRONTIER_MUTANTS killed=35 survived=0 invalid=0
PRODUCT_MUTANTS killed=19 survived=0 invalid=0
OLD_NEW union=STEP1 fixtures=4281 differences=0 hash=c426990b3fb7bb18f5af406a37fb3e6b12b1102bff1ec878258eefb38bcdba8f
OLD_NEW union=CAPTURED fixtures=92045 differences=0 input_hash=6241fa763c002dcde607bc99e039cfabb873aaa4585e53d5ed4a3935917280a4 hash=2564d48394d6c0eecf0e11e3c93c67e6e9fae9996ded8d8e85ddad504bda4351
OLD_NEW union=NATIVE_SCALE builds=52 differences=0 hash=0b8dd47e22bafcbe61193b7b85f69a4b006221f0607c86e8c0f08282e8c103b7
OLD_NEW union=ALL differences=0 captured=92045 native_states=52 hash=572c9f7751f8de9cdba5005d4615763c02733864f13ed5e4b93263d120255217
FULL_QUALIFICATION PASS round=1 mode=all generated=4096 jobs=4 hash=572c9f7751f8de9cdba5005d4615763c02733864f13ed5e4b93263d120255217
TIMING elapsed_seconds=14344.490 load_start=(6.826171875, 7.26708984375, 10.40966796875) load_end=(5.34912109375, 4.5126953125, 4.55859375)
EXIT 0 2026-12-08T23:28:27Z load={ 5.35 4.51 4.56 }
```

Comparison with 8b46ebb8: the STEP1, CAPTURED (input and result), NATIVE_SCALE
and ALL hashes of all three runs are identical to the 8b46ebb8 values at the top
of this file, and the three FULL_QUALIFICATION hashes are identical to each
other (jobs 1/4 and clang/GCC 16). These runs qualify df7fc7ec, not the commit
rebased onto master in round 2d; the lead requalifies the rebased commit.

### Full qualification attempt 1: generated accounting build failure

```console
CC=clang CFLAGS="$F" scripts/check-lock.sh python3 -B tests/test_pipeline_p6.py --all --round 1 --seed 202612026 --generated 4096 --jobs 1 RIG_ARGS
INFRASTRUCTURE: AM retained BUILD_ERROR (not a kill): driver.c:3:10: fatal error: 'concurrency.c' file not found
pure_life.c:10280:14: error: expected ';' after top level declarator
TIMING elapsed_seconds=4112.555
EXIT 2 2026-12-08T08:24:56Z
```

The accounting mutation builder had not copied the driver's new helper includes,
and its physical-line formatter split continued public-wrapper macros. The
repair copies the two helper C files and joins backslash-newline pairs before
lexical statement formatting, matching C translation phase 2. Compiler warning
flags, mutation assertions and independent numerical answers remain intact.

The added resource probes have no protocol payload, so migration capture
continues to compare the same frozen numerical input population. The product
fault inventory grows from eighteen to nineteen; this does not add migration
packets. Concurrency cells reject captured stderr as an execution diagnostic,
including recoverable sanitizer reports.

### Brief and registration checks

```console
git branch --show-current
agent/1007-pipeline-p6
git log -1 --format=%H
git rev-parse b833d70a
b833d70a85fdc7ad4f162ba0b6a9a939648363e0  (both commands)
/opt/homebrew/bin/gcc-16 --version
gcc-16 (Homebrew GCC 16.2.0) 16.2.0
scripts/lead/check-brief.sh "$BRIEF_P6_R2C"
CHECK BRIEF: covered #1007
scripts/check-test-registration.sh
OK: test-registration guard (base a69965d7238599f11dd5cdb89d044d9b9bb83a15) — append-only invariant holds
scripts/check-runner-registration.sh
FAIL: runner-registration guard: these test files exist on disk under tests/ but are invoked by NONE of tests/run_all.sh, tests/ci_smoke.sh, or scripts/check.sh (and are not covered by a glob either runner uses) -- nothing runs them, ever:
    test_pipeline_p0.py
    test_pipeline_p1.py
    test_pipeline_p2.py
    test_pipeline_p3.py
    test_pipeline_p4.py
    test_pipeline_p6.py
  Wire each one into the runner it belongs to, or document why it is deliberately unregistered in tests/runner_registration_exemptions.list ('filename|reason', one per line).
RUNNER_BASELINE ref=b833d70a exit=1 identical_to_current=True
```

The baseline export reproduced the same runner-registration failure from
b833d70a using that revision's runners, lists, Makefile, guard and all scanned
candidate filenames. These existing orphan registrations remain outside this
brief's permitted edits.

<!-- round-2b-evidence-begin -->
## Round 2b: concurrent released-cache gates (2026-12-08)

The native `--p6-concurrency` gate runs the same N jobs serially, then
keeps N distinct machines alive together. Two alternating ordinary-call
inputs each contain 4,096/4,097 records. Every rebuilt machine must have a
physical hot file larger than 262,144 bytes; the raw tape alone requires
at least 294,912 bytes. After every concurrent rebuild returns, the gate
revisits all machines, then appends to every machine with an advanced W.
It compares complete typed replay (including original IDs and every source
sequence), range replay, project JSON, cumulative JSON and trailing JSON
byte for byte with the serial jobs, both before and after append.
The serial jobs themselves must reproduce their corresponding staged bytes.
This is the requested scheduling regression, not an independent numerical oracle.

All machines share the existing charged test accountant at 1,073,741,824
bytes, with default 65,536-byte pages and fan-in 8. Input and machine-pointer
arrays are borrowed harness storage; product state and the bounded comparison
buffers are charged. In this historical round, the fixed assertions were total
charged peak <= 1 GiB,
cache arenas <= 16 MiB (64 four-page arenas) and at most 64 descriptors above
the measured inherited baseline. Those historical bounds did not use N;
round 2c replaces the charged-byte assertion above. The lifetime-local
file sets and fixed fan-in limit one active call's working set; public-call
release prevents idle machines from adding page arenas or open handles.
Retained machine metadata still grows with N: `idle_bytes` records that cost,
so these results do not assert constant total storage for arbitrarily many
machine objects. Cache accounting conservatively includes any harness buffer
allocation with the same 262,144-byte capacity. Descriptor measurement enumerates
actual descriptors through `/dev/fd` (or `/proc/self/fd`) at opens and immediately
before closes, excluding only the enumeration descriptor. Successful reopens
are sampled by their subsequent close. The ordinary gates leave this observer off.

The two negative controls use exactly the same resource gate. The historical
source is `tests/pipeline_p6/baselines/pure_life.c1bc9210.c` (the 8b46ebb8
blob, sha256-verified by `tests/pipeline_p6/history.py`). The release control
starts from the working-tree `src/core/pure_life.c` (the 53ee3a02 blob when
this was written) and replaces only
`int released = file_release(call->files);` with
`pgwt_a_mutant_reached();file_unlink(call->files);int released = 0;`.
Unlinking preserves the call-list lifecycle while deliberately retaining caches
and descriptors. A control counts as RED only after all serial jobs complete,
at least two concurrent machines build, the edit is reached where applicable,
and the fixed memory/cache/descriptor assertion fails with execution rc=0 and
cleanup used=0. Build errors, crashes and invalid workload setup cannot kill it.

The actual serial umbrella command was:

```console
scripts/check-lock.sh python3 -B /private/tmp/p6-r2b/probe.py > /private/tmp/p6-r2b/matrix.log 2>&1
ROUND2B START compiler_flags=''
```

That external script imports the existing P6 builder, runs an N=2 setup
probe, calls `concurrency.suite(..., controls=True)` for clang and GCC 16
serially, then invokes the original step-1/step-2 gates under clang.
The ordinary builder supplies C11, `-O2 -g -Wall -Wextra -Werror -pedantic`;
this matrix adds no sanitizer flags. The matrix alone is reproducible with:

```console
scripts/check-lock.sh python3 -B tests/pipeline_p6/concurrency.py
```

Alternatively, `--concurrency --controls` on the existing P6 runner uses
`CC` for one compiler. Complete `--all` qualification now includes this gate;
that qualification remains separately authorised work.

| Compiler | Open machines | Peak charged bytes | Peak cache bytes | Peak descriptors |
|---|---:|---:|---:|---:|
| clang | 256 | 115,608,952 | 3,670,016 | 21 |
| clang | 1,024 | 392,429,944 | 3,670,016 | 21 |
| GCC 16 | 256 | 115,836,640 | 3,670,016 | 21 |
| GCC 16 | 1,024 | 393,339,616 | 3,670,016 | 21 |

The full gate lines, including both descriptor-limited completion cells and the two
controls under each compiler, are:

```console
CONCURRENCY_COMPILER clang
released CONCURRENCY PASS N=256 limit=1073741824 serial=256 built=256 checked=512 hot_min=11504272 peak_bytes=115608952 idle_bytes=67683368 peak_cache_bytes=3670016 peak_fds=21 baseline_fds=3 bounds_bytes=1073741824 bounds_cache=16777216 bounds_extra_fds=64 used=0 rc=0 assertion=none reached=false
released CONCURRENCY PASS N=1024 limit=1073741824 serial=1024 built=1024 checked=2048 hot_min=11504272 peak_bytes=392429944 idle_bytes=207818792 peak_cache_bytes=3670016 peak_fds=21 baseline_fds=3 bounds_bytes=1073741824 bounds_cache=16777216 bounds_extra_fds=64 used=0 rc=0 assertion=none reached=false
released RLIMIT_NOFILE=256 CONCURRENCY PASS N=1024 limit=1073741824 serial=1024 built=1024 checked=2048 hot_min=11504272 peak_bytes=392429944 idle_bytes=207818792 peak_cache_bytes=3670016 peak_fds=21 baseline_fds=3 bounds_bytes=1073741824 bounds_cache=16777216 bounds_extra_fds=64 used=0 rc=0 assertion=none reached=false
pre-fix-8b46ebb8 CONCURRENCY RED N=256 limit=1073741824 serial=256 built=3 checked=0 hot_min=11504272 peak_bytes=42116868 idle_bytes=35673732 peak_cache_bytes=18612224 peak_fds=74 baseline_fds=3 bounds_bytes=1073741824 bounds_cache=16777216 bounds_extra_fds=64 used=0 rc=0 assertion=CACHE_BYTES reached=false
skip-release CONCURRENCY RED N=256 limit=1073741824 serial=256 built=3 checked=0 hot_min=11504272 peak_bytes=36089292 idle_bytes=32529348 peak_cache_bytes=12582912 peak_fds=74 baseline_fds=3 bounds_bytes=1073741824 bounds_cache=16777216 bounds_extra_fds=64 used=0 rc=0 assertion=OPEN_DESCRIPTORS reached=true
CONCURRENCY_COMPILER /opt/homebrew/bin/gcc-16
released CONCURRENCY PASS N=256 limit=1073741824 serial=256 built=256 checked=512 hot_min=11504272 peak_bytes=115836640 idle_bytes=67849376 peak_cache_bytes=3670016 peak_fds=21 baseline_fds=3 bounds_bytes=1073741824 bounds_cache=16777216 bounds_extra_fds=64 used=0 rc=0 assertion=none reached=false
released CONCURRENCY PASS N=1024 limit=1073741824 serial=1024 built=1024 checked=2048 hot_min=11504272 peak_bytes=393339616 idle_bytes=208482464 peak_cache_bytes=3670016 peak_fds=21 baseline_fds=3 bounds_bytes=1073741824 bounds_cache=16777216 bounds_extra_fds=64 used=0 rc=0 assertion=none reached=false
released RLIMIT_NOFILE=256 CONCURRENCY PASS N=1024 limit=1073741824 serial=1024 built=1024 checked=2048 hot_min=11504272 peak_bytes=393339616 idle_bytes=208482464 peak_cache_bytes=3670016 peak_fds=21 baseline_fds=3 bounds_bytes=1073741824 bounds_cache=16777216 bounds_extra_fds=64 used=0 rc=0 assertion=none reached=false
pre-fix-8b46ebb8 CONCURRENCY RED N=256 limit=1073741824 serial=256 built=3 checked=0 hot_min=11504272 peak_bytes=42121068 idle_bytes=35677092 peak_cache_bytes=18612224 peak_fds=74 baseline_fds=3 bounds_bytes=1073741824 bounds_cache=16777216 bounds_extra_fds=64 used=0 rc=0 assertion=CACHE_BYTES reached=false
skip-release CONCURRENCY RED N=256 limit=1073741824 serial=256 built=3 checked=0 hot_min=11504272 peak_bytes=36092940 idle_bytes=32532420 peak_cache_bytes=12582912 peak_fds=74 baseline_fds=3 bounds_bytes=1073741824 bounds_cache=16777216 bounds_extra_fds=64 used=0 rc=0 assertion=OPEN_DESCRIPTORS reached=true
CONCURRENCY_MATRIX PASS compilers=clang,gcc16
```


### Existing clang gates: completed step 1 and step 2

The no-selection runner currently dispatches full qualification. This round
uses the explicit scoped default set described in the round-2a handoff,
with the self-test in its own invocation. The umbrella above completed the
following existing selection under clang, at the default 4,096 generated
histories and with one worker:

```console
CC=clang python3 -B tests/test_pipeline_p6.py --step1 --step2 --controls --jobs 1
LIFE anchors_W=95 anchors_A=212 differences=0
LIFE_REBUILD histories=4096 differences=0 hash=84f22e4b318b51e9c7d17f03c853a0c78ac625ae98a7e2e3485fdc42d72b8286
OLD_NEW union=STEP1 fixtures=4281 differences=0 hash=c426990b3fb7bb18f5af406a37fb3e6b12b1102bff1ec878258eefb38bcdba8f
RANGE_EQUIVALENCE anchors_and_generated=PASS
WINDOW_BOUND N=100000 path=project work=815 bound=7232 data_items=64
WINDOW_BOUND N=100000 path=range work=3869 bound=15728 data_items=70
WINDOW_BOUND N=1000000 path=project work=965 bound=7424 data_items=64
WINDOW_BOUND N=1000000 path=range work=4643 bound=15920 data_items=70
WINDOW_VISITS PASS
REBUILD_RESIDENT bytes_100k=182468 bytes_1M=182468
LIVE_SUMMARY_BOUND N=100000 cumulative=114 trailing=114 bound=13056 resume_retained=346508 resume_peak=608660 advance=1302 advance_retained=530900 advance_peak=1579508
LIVE_SUMMARY_BOUND N=1000000 cumulative=114 trailing=114 bound=15360 resume_retained=346508 resume_peak=608660 advance=1574 advance_retained=530900 advance_peak=1579508
LIVE_SUMMARY PASS scope=unchanged_resume
RESIDENT_FLAT PASS scope=unchanged_resume
PRODUCT-full-scan-range-cursor KILLED assertion=WINDOW_VISITS project witness=fixed-calls-window-100k-1M numerical_JSON=identical
PRODUCT-full-history-cumulative-summary-refresh KILLED assertion=LIVE_SUMMARY witness=fixed-calls-live-100k-1M numerical_JSON=identical
TIMING elapsed_seconds=416.847 load_start=(8.3466796875, 42.810546875, 53.234375) load_end=(6.1513671875, 15.91796875, 35.34912109375)
ROUND2B_DEFAULT exit=0 elapsed_seconds=1247.726
```

The `ROUND2B_DEFAULT` duration includes the preceding two-compiler matrix;
`TIMING` measures only the existing step-1/step-2 invocation.


### Registration guards

```console
scripts/check-test-registration.sh
OK: test-registration guard (base a69965d7238599f11dd5cdb89d044d9b9bb83a15) — append-only invariant holds
scripts/check-runner-registration.sh
FAIL: runner-registration guard: these test files exist on disk under tests/ but are invoked by NONE of tests/run_all.sh, tests/ci_smoke.sh, or scripts/check.sh (and are not covered by a glob either runner uses) -- nothing runs them, ever:
    test_pipeline_p0.py
    test_pipeline_p1.py
    test_pipeline_p2.py
    test_pipeline_p3.py
    test_pipeline_p4.py
    test_pipeline_p6.py
  Wire each one into the runner it belongs to, or document why it is deliberately unregistered in tests/runner_registration_exemptions.list ('filename|reason', one per line).
python3 -B /private/tmp/p6-r2b/registration-base.py
RUNNER_BASELINE ref=53ee3a02 exit=1 identical_to_current=True
```

The baseline reproduction uses `git archive 53ee3a02` to export the exact
four runners, registration/exemption lists, guard and all scanned candidate
files (`tests/test_*.py`, `tests/test_*.sh`, `tests/web_unit/*.test.mjs`) into
an external scratch directory. The six orphan registrations predate this round;
the baseline guard returns the identical failure text. Repairing registrations
is outside this brief.


### Preconditions and brief validation

```console
git branch --show-current
agent/1007-pipeline-p6
git log -1 --format=%H
53ee3a023b8cd6d16b9713242153fee5870cc731
git rev-parse 53ee3a02
53ee3a023b8cd6d16b9713242153fee5870cc731
/opt/homebrew/bin/gcc-16 --version
gcc-16 (Homebrew GCC 16.2.0) 16.2.0
scripts/lead/check-brief.sh /private/tmp/pgwt-codex/agent%2F1007-pipeline-p6.lock/checked.9yYWdC
CHECK BRIEF: covered #1007
```


<!-- round-2b-default-extra-begin -->
### Supplementary scoped clang defaults: completed

The rest of the scoped round-2a default set ran serially through:

```console
scripts/check-lock.sh python3 -B /private/tmp/p6-r2b/default-extra.py > /private/tmp/p6-r2b/default-extra.log 2>&1
```

The first external-wrapper attempt failed during multiprocessing spawn setup:
it invoked the entry at import time and produced `INFRASTRUCTURE:
BrokenProcessPool`. Adding the standard `if __name__ == "__main__"` guard to
the external wrapper corrected that setup error. The successful rerun below
selects clang and invokes the self-test separately,
then the remaining existing gates. Equivalent direct selections are:

```console
CC=clang python3 -B tests/test_pipeline_p6.py --self-test
CC=clang python3 -B tests/test_pipeline_p6.py --w-scale --a-scale --io-resources --resource-foundation --limit-diagnostic --controls --jobs 1
```

Final summary and control lines (the complete per-phase/sample output was
redirected outside the checkout):

```console
DEFAULT_EXTRA_SELECTION tests/test_pipeline_p6.py --self-test
SELF_TEST PASS scope=production_counter_decisions_typed_comparator_and_migration_inventory
TIMING elapsed_seconds=1.531 load_start=(4.73095703125, 4.869140625, 8.6943359375) load_end=(4.73095703125, 4.869140625, 8.6943359375)
DEFAULT_EXTRA_SELECTION tests/test_pipeline_p6.py --w-scale --a-scale --io-resources --resource-foundation --limit-diagnostic --controls --jobs 1
LIMIT_DIAGNOSTIC PASS limit=3027478 used=2765327 requested=262152 exact_fit=PASS one_under=LIMIT cleanup=0
RESOURCE_FOUNDATION witnesses=4 injections=26612 cleanup=PASS scope=rebuild_project_replay_allocations_and_adapter_callbacks
NULL_WAITS_SINK PASS base_and_incremental zero_observation_and_provenance_work
W_SCALE_COUNTERS PASS shape=long_same_word_sources complete_batch_object=equal
PRODUCT-whole-prefix-replay KILLED assertion=W_APPEND complete_batch_object=equal
PRODUCT-lifetime-sized-resident-index KILLED assertion=W_RESIDENT complete_batch_object=equal
PRODUCT-observation-traversal-null-waits-sink KILLED assertion=NULL_WAITS_SINK complete_batch_object=equal
IO_RESOURCE injections=46884 kinds=8 cleanup=PASS candidate_publication=none_on_failure
WIDE_OFFSETS metadata_index_sources=4295032832 ordinal_bits=41 sources=2 used=0 peak=80219
CANONICAL_WORD_PADDING PASS padded_bytes=3 padding_only=equal real_field_change=rejected native_byte_guard=retained cleanup=0
COMPARISON_BRANCHES pairs=25 unpreserved=12 normal_audit=equal cleanup=0
CHANGED_BLOCKS PASS shared_generations=100k,1M fixed_delta=1 preserved=true direct=null
A_APPEND_SCALE PASS complete_batch_windows_and_range_evidence=equal independent_live=equal
A_RESIDENT_FLAT PASS fixed_rows_and_dependencies=5 before_retained_and_candidate_peak=flat
PRODUCT-A-whole-prefix-replay KILLED assertion=A_APPEND
PRODUCT-full-history-append-comparison KILLED assertion=CHANGED_BLOCKS
TIMING elapsed_seconds=553.115 load_start=(4.73095703125, 4.869140625, 8.6943359375) load_end=(7.80859375, 7.44580078125, 8.27197265625)
ROUND2B_SCOPED_DEFAULTS PASS elapsed_seconds=554.647
```

Together with the step-1/step-2 invocation above, this completes the scoped
clang default set once. Full `--all` qualification remains outside this round.
<!-- round-2b-default-extra-end -->

### Report-audit limitation

The required report-audit invocation emitted the following result:

```console
scripts/lead/audit-report.sh /private/tmp/p6-r2b/final-report.txt
PREPASS: no unevidenced absence claim found
AUDIT INCONCLUSIVE (auditor exit 1)
```

Its auditor subprocess reported:

```console
Error: failed to initialize in-process app-server client: Operation not permitted (os error 1)
```

The final hand-back carries this audit limitation.

<!-- round-2b-final-verification-begin -->
### Final lightweight verification and cost

```console
git diff --check
(empty; exit 0)
git diff --exit-code 53ee3a02 -- src/core/pure_life.c contracts
(empty; exit 0)
rg -n '[/](Users|home)[/]' tests/pipeline_p6/README.md tests/pipeline_p6/adapter.c tests/pipeline_p6/driver.c tests/pipeline_p6/concurrency.c tests/pipeline_p6/concurrency.py tests/test_pipeline_p6.py .codex-commit-msg
HOME_PATH_MATCHES=0 (rg exit 1)
```

SEARCHED: the six changed P6 test/document files, the commit-message file,
`src/core/pure_life.c` and `contracts/` in this worktree.
NOT SEARCHED: other branches, historical runs or unrelated repository files.

The requested tracked diff statistic follows. The two new files are still
untracked before the dispatch wrapper commits, so their separate statistics
and the complete working-tree inventory are included as well.

```console
git diff 53ee3a02 --stat
 tests/pipeline_p6/README.md | 287 ++++++++++++++++++++++++++++++++++++++++++++
 tests/pipeline_p6/adapter.c |   2 +
 tests/pipeline_p6/driver.c  |   2 +
 tests/test_pipeline_p6.py   |   8 +-
 4 files changed, 297 insertions(+), 2 deletions(-)
git diff --no-index --stat /dev/null tests/pipeline_p6/concurrency.c
 /dev/null => tests/pipeline_p6/concurrency.c | 225 +++++++++++++++++++++++++++
 1 file changed, 225 insertions(+)
git diff --no-index --stat /dev/null tests/pipeline_p6/concurrency.py
 /dev/null => tests/pipeline_p6/concurrency.py | 83 +++++++++++++++++++++++++++
 1 file changed, 83 insertions(+)
git status --short
 M tests/pipeline_p6/README.md
 M tests/pipeline_p6/adapter.c
 M tests/pipeline_p6/driver.c
 M tests/test_pipeline_p6.py
?? tests/pipeline_p6/concurrency.c
?? tests/pipeline_p6/concurrency.py
```

One implementation round. Verification checkpoint: 2026-12-08 05:49:36 UTC;
wall-clock through this checkpoint: 145.074 minutes, including machine-lock
waits. Tests use the local Mac; gate-box hours: 0. Token use is not exposed by
this runner. Full P6 qualification is READY-NOT-STARTED by my choice, as the
brief excludes it. The exact commit-message file is prepared for the wrapper.
<!-- round-2b-final-verification-end -->
<!-- round-2b-evidence-end -->

## Round 2a: resources between public calls (2026-12-08)

`pure_life.c` allocates each four-page cache on first page access. Public
boundaries flush and release touched caches and close descriptors, retaining
the scratch paths and logical cursors for reopening without truncation. An
intrusive, thread-local call list visits touched files rather than idle machines;
internal reducer calls retain their working set until the exported call returns.
All cache allocations use the original accountant. Cleanup tracks written
extents so a failed flush cannot leave a later preload reading discarded bytes.
Boundary failures clear newly returned candidates and reset result fields.

The descriptor go/no-go measurement passes. The concurrency and skip-release
control matrix and the complete default-gate qualification remain pending.
Full P6 re-qualification remains a later, separately authorised session.

The baseline was compiled from the 8b46ebb8 `pure_life.c` (now stored as
`tests/pipeline_p6/baselines/pure_life.c1bc9210.c`),
using the existing P6 builder under clang and the existing ordinary-call and
horizon scale gates at 100,000 and 1,000,000 records. The actual command was
`scripts/check-lock.sh python3 -B /private/tmp/p6-r2a/measure.py before`;
its `DESCRIPTOR_MEASURE before PASS` includes the existing append, replay,
audit and B descriptor assertions. Append bounds below omit the nonnegative
`8ceil(bytes/65536)` term, so they are stricter than SPEC-P6-r2 line 82.
The B replacement includes its appended record: complete N is 100,001 or
1,000,001; the table labels the original prefix size used by the existing gate.

| Counter | Prefix records | Before | Bound | After |
|---|---:|---:|---:|---:|
| Ordinary append physical calls | 100,000 | 1,053 | 3,328 | 1,086 |
| Ordinary append physical calls | 1,000,000 | 1,500 | 3,904 | 1,533 |
| Ordinary append logical descriptor work | 100,000 | 2,096 | 3,328 | 2,097 |
| Ordinary append logical descriptor work | 1,000,000 | 2,555 | 3,904 | 2,556 |
| Horizon B physical calls | 100,000 | 635 | 10,513 | 653 |
| Horizon B physical calls | 1,000,000 | 5,690 | 100,513 | 5,708 |
| Horizon B logical descriptor work | 100,000 | 86 | 10,513 | 86 |
| Horizon B logical descriptor work | 1,000,000 | 86 | 100,513 | 86 |

The matching after command is `scripts/check-lock.sh python3 -B
/private/tmp/p6-r2a/measure.py after`; it ends with
`DESCRIPTOR_MEASURE after PASS`. Horizon eligibility probes change from
physical/logical 0/4 to 8/5 at both scales, below the same append bounds.
Both versions pass the existing complete replay and full-audit bounds.

The measurement can be reproduced by saving the following as
`/private/tmp/p6-r2a/measure.py`, creating that scratch directory, and
copying `before.c` from that stored baseline. Run each mode
serially through `scripts/check-lock.sh`, redirecting output outside the
checkout. The logical-column assertion also verifies the baseline counters
shown above against the same stricter append bound.

```python
import json,os,sys,tempfile,subprocess
from pathlib import Path
sys.path.insert(0,str(Path.cwd()/'tests'))
import test_pipeline_p6 as p6
mode=sys.argv[1]
work=Path('/private/tmp/p6-r2a')/mode
work.mkdir(exist_ok=True)
binary=p6.build(work,'clang',life_source=Path('/private/tmp/p6-r2a/before.c') if mode=='before' else None)
for shape,kw in [('calls',{}),('horizon',{'horizon':True})]:
    samples=p6.a_append_samples(binary,**kw)
    (work/(shape+'.json')).write_text(json.dumps(samples))
    for s in samples:
        calls=s['work'][4];n=s['N'];bound=32*6*p6.CASES.logarithm(n+2)+64 # zero byte term is stricter
        print(f'DESCRIPTOR_APPEND {mode} shape={shape} N={n} calls={calls} logical={s["work"][5]} bound_without_bytes={bound}',flush=True)
        assert max(calls,s['work'][5])<=bound
        for i,m in enumerate(s.get('replacement_metrics',[])):
            b=(m['N']+m['P']+m['Z'])//10+512
            print(f'DESCRIPTOR_B {mode} shape={shape} N={n} build={i} physical={m["io_calls"]} logical={m["calls"]} bound={b}',flush=True)
    if shape=='calls': p6.CASES.a_append_scale_assertion(samples)
    else: p6.CASES.batch_descriptor_assertion(samples)
    p6.CASES.full_replay_assertion(samples);p6.CASES.full_audit_assertion(samples)
print('DESCRIPTOR_MEASURE '+mode+' PASS',flush=True)
```

### Completed short gates and budget hand-back

After the descriptor gate passed, the actual command was
`scripts/check-lock.sh python3 -B /private/tmp/p6-r2a/late_gates.py`.
It reuses the after clang binary, builds GCC 16 with the existing default
strict builder, runs `product_edits.resource_suite` and `limit_diagnostic`
for both compilers, then calls the existing `self_test` separately.
The allocation edit is anchored on the lazy first-page block.

```console
LATE_COMPILER clang
PRODUCT-partial-generation-publication KILLED assertion=partial-generation-publication measurements=[{"attempts": 1107, "exposed": 1004, "reached": 1004, "trusted_preserved": true, "used": 0}]
PRODUCT-uncharged-buffer KILLED assertion=uncharged-buffer measurements=[{"buffer": 256, "charged": 33, "reached": true, "required": 1057, "used": 0}, {"buffer": 65536, "charged": 33, "reached": true, "required": 262177, "used": 0}]
LIMIT_DIAGNOSTIC PASS limit=3027478 used=2765327 requested=262152 exact_fit=PASS one_under=LIMIT cleanup=0
LATE_COMPILER gcc16
PRODUCT-partial-generation-publication KILLED assertion=partial-generation-publication measurements=[{"attempts": 1107, "exposed": 1004, "reached": 1004, "trusted_preserved": true, "used": 0}]
PRODUCT-uncharged-buffer KILLED assertion=uncharged-buffer measurements=[{"buffer": 256, "charged": 33, "reached": true, "required": 1057, "used": 0}, {"buffer": 65536, "charged": 33, "reached": true, "required": 262177, "used": 0}]
LIMIT_DIAGNOSTIC PASS limit=3028822 used=2766647 requested=262176 exact_fit=PASS one_under=LIMIT cleanup=0
LATE_RESOURCE_GATES PASS compilers=clang,gcc16
SELF_TEST PASS scope=production_counter_decisions_typed_comparator_and_migration_inventory
```

This round is PARTIAL. The after measurement waited on the machine lock
until approximately 03:18 UTC, following the rig-registration and P7
holders. The required N=256/1,024 concurrent-machine matrix, old-source
RED, skip-release RED and RLIMIT_NOFILE=256 cell remain unimplemented;
the complete existing clang default gates also remain pending. These are
READY-NOT-STARTED by my choice while the required item-2 gate was queued.
No claim of concurrent-machine qualification follows from the scale gates.

Final lightweight verification: `git diff --check` passes. The home-path grep
with `[/](Users|home)[/]` reports 0 matches across the three changed files.
SEARCHED: pure_life.c, this README and product_edits.py.
NOT SEARCHED: unchanged files, other branches and historical runs.
The required report audit returned `AUDIT INCONCLUSIVE (auditor exit 1)`;
its in-process app-server initialization returned `Operation not permitted`.

## Prior round 1 worker-capture repair

Capture self-tests pass at jobs 1 and 4 under spawn, fork and forkserver;
disabling worker capture is rejected by the production inventory gate. The
full P6 driver builds with GCC 16 at `-O3 -Werror` under ASan/UBSan. The
clang jobs-4 captured-corpus comparison covers 92,045 fixtures with zero
differences and the prior serial input/result hashes. Complete compiler/jobs
hash qualification remains pending.

Migration capture now installs a fresh process-local `Capture` in every pool
worker. The initializer receives only the shared SQLite path and current binary
name; it removes any inherited patch before creating its own lock. This records
actual requests before execution under spawn, fork and forkserver. SQLite's
unique packet keys and sorted replay keep the population independent of jobs.

Complete capture requires exact, frozen distinct counts for every family,
including rejection of extra families or packets. The fixed profiles use seed
`202612026`, 600 random histories and either 4,096 or 65,536 generated streams;
other profiles fail explicitly rather than weakening the inventory gate.
The scoped `--old-new-all` entry point retains exact inventories too: without
`--b-access` or `--resource-foundation`, its original counts are 4,281 / 65,721.
Those checks add frozen contributions of 23,814 / 379,654 and 16 respectively;
the other protocol-family counts stay the same.

| Capture family | All (4,096) | Long (65,536) |
|---|---:|---:|
| original | 28,111 | 445,391 |
| generated | 4,096 | 65,536 |
| candidate | 23,637 | 23,637 |
| --p6-append-history | 27,895 | 320,811 |
| --p6-compare | 21 | 21 |
| --p6-life-history | 10,158 | 10,158 |
| --p6-live | 1,758 | 1,758 |
| --p6-range-evidence | 8 | 8 |
| --p6-w-resume | 729 | 729 |

These counts hold only for the inputs they were derived from.
`migration.INPUT_IDENTITIES` pins each input as the sha256 of `name NUL bytes`
over its sorted files. `--old-new-all` checks the identities before it builds
anything, and again before the inventory gate. A different input is refused by
name (`OLD_NEW capture inventory input changed: <input> pinned=… actual=…`), not
reported as a count mismatch hours later. Request-generating code is not part of
the identity; a code change still has to pass the exact count gate.

| Input | Files | sha256 |
|---|---:|---|
| asof-reference (`--asof-reference` five modules) | 5 | `f4e430553b9edee5dd15635f904b7fd34a98a3cc992a4acd495a24f71d488a25` |
| asof-scenarios (`--asof-scenarios`, pure-asof-v1 r4) | 88 | `881c683e9e9d24891a62280d4050f8b5e17f3de8c0889ad919de08c325466e25` |
| checkpoint-reference (`reader.py`) | 1 | `f780c3682f30ca156a400f330b3f9b910b8e91ed516a0cd33e223b992df64a7a` |
| checkpoint-scenarios (`--checkpoint-scenarios`) | 137 | `3dde58588f1fc4e4cace7248a540c87e55bbaeaf77b380554238b43567cb6e8f` |
| contract-scenarios (stream, waits, accounting v1) | 363 | `84bc4535852065ba34ab13f35d40a86ef31e9aa0bddd2629ed53bc4b0f562853` |
| p0-witnesses (`tests/pipeline_p0/witnesses`) | 38 | `2da23ab80fe59b282e18f00a1284f3c1f6641cb8809cbdf1dd45b1605c9b30cf` |
| p6-repros (`tests/pipeline_p6/repros`) | 11 | `5226a7aee79336396071cc7d7b6638f56991e47b2a8be8dd5c06434d3a115f84` |
| p6-rulings (`tests/pipeline_p6/rulings`) | 5 | `1e8eaa994dd63ade427b96930ffd73a97a6c65bd482e863d1bb3168c41ce2940` |

The in-tree contract directories (`contracts/pure-checkpoint-v1/{reference,scenarios}`,
`contracts/pure-asof-v1/{reference,scenarios}`) match these identities; the
self-test checks that, and that each changed input is refused by name.

Changes after the rebase onto c5399457:
- `--p6-compare` stays 21. The five local-comparison rulings (`f2-`, `v1-`…`v4-`)
  were read from `<--checkpoint-scenarios>/../../../impl/rulings-fable/wit`.
  With in-tree contract paths that directory did not exist, and the rig loaded
  none without saying so (24 fixtures became 19, 21 captures became 18).
  The rulings are now tracked in `rulings/`. An inventory other than those
  five files is refused.
- `--p6-live` went from 1,753 to 1,758 because the asof scenarios changed from r3
  to r4 (contract commit eb2bc6c3, scenarios 84–88 added). Five
  lifetime states appear only in 84, 85 (two), 87 and 88. Two earlier states
  (`w1d-other-pid-first` checkpoint 2, `w1-kind61-at-h-over-closing-store`
  checkpoint 1) now share a lifetime state with 87 and 86. Their one capture
  each is replaced by one capture with the union of both fixtures' windows:
  +7 −2.
- The evidence blocks below that show 1,753 ran on the pre-rebase inputs
  (asof r3 bundle, external rulings).

`--old-new-inventory-only` (diagnostic, not a qualification) runs the
`--old-new-all` capturing suites and the exact inventory gate, then stops before
the captured comparison and the native supplement. With `--b-access
--resource-foundation` it checks the complete `--all` inventory above.

The self-test exercises jobs 1 and 4 for every available start method. Its
negative control executes the same four worker requests with capture disabled,
retains all other inventory families and parent capture, and must fail the
production exact-inventory assertion. A single missing input in each family is
also rejected through `capture_inventory`, even when that family stays nonempty.

<!-- worker-capture-evidence-begin -->
The checks below ran serially through `scripts/check-lock.sh` on 2026-12-06.
The full compiler/jobs hash identity remains pending; completed controls and
build evidence do not replace the required full-command results.

```console
F='-std=c11 -Wall -Wextra -Werror -pedantic -fsanitize=address,undefined -fno-omit-frame-pointer'
$ PYENV_VERSION=3.11.7 CC=/opt/homebrew/bin/gcc-16 CFLAGS="$F -O3" python3 -B -c "import sys,tempfile,os; from pathlib import Path; sys.path.insert(0,'tests'); import test_pipeline_p6 as p6; directory=tempfile.TemporaryDirectory(prefix='pgwt-p6-O3-'); p6.build(Path(directory.name),os.environ['CC']); print('GCC16_O3 BUILD PASS full_P6_driver -O3 -Werror strict_ASan_UBSan'); directory.cleanup()"
GCC16_O3 BUILD PASS full_P6_driver -O3 -Werror strict_ASan_UBSan
exit=0 process_seconds=23.120

$ PYENV_VERSION=3.11.7 python3 -B tests/test_pipeline_p6.py --self-test
SELF_OLD_NEW missing_family=rejected PASS
SELF_OLD_NEW extra_family=rejected PASS
SELF_OLD_NEW extra_packet=rejected PASS
SELF_OLD_NEW exact_inventory every_family_one_missing=rejected PASS
SELF_OLD_NEW_WORKERS start=spawn jobs=1 worker_requests=4 exact_original=28111 result_hashes=equal PASS
SELF_OLD_NEW_WORKERS start=spawn jobs=4 worker_requests=4 exact_original=28111 result_hashes=equal PASS
CONTROL-OLD-NEW-drop-worker-capture start=spawn jobs=4 executed=4 parent_capture=28107 expected=28111 actual=28107 gate=OLD_NEW_CAPTURE_INVENTORY red=KILLED
SELF_OLD_NEW_WORKERS start=fork jobs=1 worker_requests=4 exact_original=28111 result_hashes=equal PASS
SELF_OLD_NEW_WORKERS start=fork jobs=4 worker_requests=4 exact_original=28111 result_hashes=equal PASS
CONTROL-OLD-NEW-drop-worker-capture start=fork jobs=4 executed=4 parent_capture=28107 expected=28111 actual=28107 gate=OLD_NEW_CAPTURE_INVENTORY red=KILLED
SELF_OLD_NEW_WORKERS start=forkserver jobs=1 worker_requests=4 exact_original=28111 result_hashes=equal PASS
SELF_OLD_NEW_WORKERS start=forkserver jobs=4 worker_requests=4 exact_original=28111 result_hashes=equal PASS
CONTROL-OLD-NEW-drop-worker-capture start=forkserver jobs=4 executed=4 parent_capture=28107 expected=28111 actual=28107 gate=OLD_NEW_CAPTURE_INVENTORY red=KILLED
SELF_TEST PASS scope=production_counter_decisions_typed_comparator_and_migration_inventory
TIMING elapsed_seconds=1.338 load_start=(4.23291015625, 5.29345703125, 6.16796875) load_end=(4.1337890625, 5.25537109375, 6.14892578125)
exit=0 process_seconds=1.446
```

The completed jobs-4 captured-corpus comparison now covers all 92,045
fixtures, with exact family counts and zero differences. Its input and result
hashes match the previous complete clang jobs-1 run from the final review.
The clang jobs-4 command stopped for the hand-back deadline at 02:54:00 UTC
(budget stop 124, 6733.091 process seconds), during the native
supplement after 22 of 52 validated states. All three complete `--all`
compiler/jobs results remain required; the jobs-1 and GCC jobs-4 full commands
were not started in this serial sequence.

```console
OLD_NEW_CAPTURE_INVENTORY {"--p6-append-history": 27895, "--p6-compare": 21, "--p6-life-history": 10158, "--p6-live": 1753, "--p6-range-evidence": 8, "--p6-w-resume": 729, "candidate": 23637, "generated": 4096, "original": 28111}
OLD_NEW union=CAPTURED fixtures=92045 differences=0 input_hash=6241fa763c002dcde607bc99e039cfabb873aaa4585e53d5ed4a3935917280a4 hash=2564d48394d6c0eecf0e11e3c93c67e6e9fae9996ded8d8e85ddad504bda4351
```

The full commands use the same `F`, `PYENV_VERSION=3.11.7` and five runtime
`RIG_ARGS` from the supplied qualification script. The clang jobs-4 command
started at 01:01:46 UTC and stopped as recorded above. The three commands
still requiring completed full-command results are:

```console
PYENV_VERSION=3.11.7 CC=clang CFLAGS="$F" python3 -B tests/test_pipeline_p6.py --all --round 1 --seed 202612026 --generated 4096 --jobs 4 RIG_ARGS
PYENV_VERSION=3.11.7 CC=clang CFLAGS="$F" python3 -B tests/test_pipeline_p6.py --all --round 1 --seed 202612026 --generated 4096 --jobs 1 RIG_ARGS
PYENV_VERSION=3.11.7 CC=/opt/homebrew/bin/gcc-16 CFLAGS="$F" python3 -B tests/test_pipeline_p6.py --all --round 1 --seed 202612026 --generated 4096 --jobs 4 RIG_ARGS
```

The additional release-only GCC build attempt (`-std=c11 -O3 -Wall -Wextra
-Werror -pedantic`, production object and full P6 driver) remained queued
behind P7's next machine-lock holder and stopped at 02:56:00 UTC, budget code
124, before compilation. The completed sanitizer-enabled `-O3` build above
is the successful build evidence for this repair.

Final lightweight verification:

```console
$ scripts/lead/check-brief.sh /private/tmp/pgwt-codex/agent%2F1007-pipeline-p6.lock/checked.pQEK8O
CHECK BRIEF: covered #1007
$ scripts/check-test-registration.sh
OK: test-registration guard (base a69965d7238599f11dd5cdb89d044d9b9bb83a15) — append-only invariant holds
$ scripts/check-runner-registration.sh
FAIL: runner-registration guard: unregistered test_pipeline_p0.py, test_pipeline_p1.py, test_pipeline_p2.py, test_pipeline_p3.py, test_pipeline_p4.py, test_pipeline_p6.py
```

The same runner-registration failure was reproduced from a `git archive
00a8978b tests scripts` snapshot with `Makefile` extracted from that revision.
The brief excludes changing the runners. `git diff --check` passes; the home-path
grep over the four modified files returns 0 (grep exit 1).
SEARCHED: pure_life.c, migration.py, test_pipeline_p6.py and this README.
NOT SEARCHED: unrelated repository files and historical revisions.

<!-- worker-capture-evidence-end -->

`--old-new-all` now captures numerical inputs before the clean qualification
executes: original-protocol anchors/generated requests, all P0 W/A selections,
and complete streams/windows from compare, W-resume, live, life-context,
append, frontier and audit packets. Captures are deduplicated and sorted by
their SHA-256 keys in an external SQLite database. Original resource-failure
indices are normalized to ordinary resources for this numerical migration;
the failure matrices retain their separate operational assertions. Both the
original and current four APIs run through the unchanged P3 driver, with full
representation inspection, equal execution outcomes, identity and cleanup.
Scope inventory requires every frozen per-family count to match exactly.

The native migration supplement invokes the original four APIs on the actual
complete cursors of all eleven large recipes, including each loss replacement,
the catalog's post-append state and the W-store continuation (52 states),
with original ordinals and cuts. Independent oracle/accountant state is released
before the retained build. Every W/A field, source sequence and query JSON byte
is compared directly; SHA-256 of those same bytes supports compiler/jobs
identity. A public-query-index edit must reach a numerical difference while
both original API executions succeed. This migration check supplies no expected
answers to the separate independent W/A/F checks.

The `--all` and `--long` entry points now dispatch the complete round-1 checks,
including migration. The current compiler/jobs evidence is recorded above.
Historical partial entry-point messages below describe earlier revisions.

B now resolves raw-backed support/mask keys by sorting the already charged
build nodes by original ordinal and merging them against the ordinal tape.
The merge counts every inspected raw record and page operation. It then sorts
the resolved keys into the original COW layout. No lifetime-sized workspace is
added; capped batch semantics, file layouts and retained charges are unchanged.
The build-only flag is cleared before a node is serialized. Global ordinals
remain independent of sequence numbers and may exceed 32 bits.

Initial catalog construction now reads the freshly built row-node array as a
sequential run into its existing charged workspace, computes the same reference
weights, and writes that private array back before publication. It retains the
same keys, structure and row-positive guards. It avoids per-row rank searches
and persistent path copying before any generation can share the tree.

The expanded cost gate exposed this second overrun: initial B with 100k distinct
words made 5,933,429 **physical** descriptor calls against 120,512 allowed.
After the catalog change, the focused sanitizer checks measure 30,806/120,512
at 100k and 304,976/1,200,512 at 1M. Charged workspace and numerical results are
unchanged. Complete catalog byte comparison and the restored-row-walk control
are separate requirements of `--b-catalog-access`.

A numerical range cursor reads consecutive count-index entries as a run.
Each index visit remains counted, while logical seeks occur only when another
cursor has moved the file position. Both changes use the existing four charged
pages per file and the original injected I/O wrappers.

The inherited replacement descriptor gate used counter lane 5, which is
**logical seeks**; physical descriptor operations are lane 4. The replacement
gate now checks both lanes separately against the unchanged per-B bound,
conserves each lane across all replacements, and rejects one excess physical
call even when later replacements have spare budget. The stronger inherited
logical-seek check remains required for loss/horizon replacement qualification.
Each B also records its own full work counters and observation count. Loss and
horizon shapes meet the stricter R=0 form of the specified B work bound,
`256(N+O+P+1)ceil(log2(N+O+P+2))+16Z`; no measured counter enlarges the bound.

`--b-cost` separately meters every initial/replacement/fresh B in eight scale
recipes: calls, touching intervals, masks/snapshots, failure groups, same-word
pending closure, growing catalogs, O1-only horizon and repeated store loss.
The input cursor independently counts complete N. Immediately surrounding
`pgwt_life_rebuild`, snapshots retain all seven work counters, including actual
physical descriptor calls. A subsequent complete replay obtains O/P/Z outside
that interval; its own work hooks remain active. The exact build/input inventory
is checked, including all three successive loss replacements and their fresh B.
Every build must meet the physical descriptor bound and the stricter R=0 total
work bound, with positive physical/raw instrumentation. Logical index probes
remain in total work; their count is reported separately from descriptor calls.
This cost-only invocation discards ordinary output transport. Complete numerical
validation belongs to the unchanged independent scale/differential suites.

`--b-access` compares B from revision `0295b226` (its `pure_life.c` is stored as
`tests/pipeline_p6/baselines/pure_life.82510a65.c`) with the current B on complete
anchor/generated/append-prefix objects, the extended random histories, and
100k/1M repeated-loss replacements. B output is window-independent; the new
comparison uses one full-window query per identical input while retaining every
field of its complete representation. Ordinary qualification retains all original
query windows. The initial clang run also checked those redundant windows.
Large complete typed representations,
including every source entry, stream to temporary files for a direct byte
comparison. This output staging is test-only and outside B's counter interval.
The ordinary independent W/A/F, replay, range, memory and cleanup checks remain
separate. A text edit restores per-item ordinal searches and must fail the
unchanged descriptor gate after complete numerical objects agree. A second
edit repeats key sorting and must fail B_WORK with identical numerical output.

The catalog-bulk gcc-16 qualification passes both descriptor gates at 100k
and 1M. Its first replacements use 33,737/58,013 and 332,513/575,513 logical
seeks, and 12,076/58,013 and 118,339/575,513 physical calls. The restored
per-item-lookup control is detected. Sanitizer evidence is recorded below.








<!-- sixth-verification-begin -->
## Verification checkpoint

2026-12-04T06:36:26+00:00 UTC. The header diff is against the pre-P6 public API;
this continuation changes neither header. Absence of home paths is the expected
`rg` exit 1. The status contains only intentional implementation/test/evidence
files; the wrapper owns staging and committing.

```console
$ git branch --show-current
agent/1007-pipeline-p6
exit=0

$ git log -1 --format=%H
0295b2269cc6aa58d7254c0aec8cb142c695616e
exit=0

$ git diff --check

exit=0

$ git diff 7b2b4983 --numstat -- src/core/pure_waits.h src/core/pure_accounting.h
23	0	src/core/pure_accounting.h
24	0	src/core/pure_waits.h
exit=0

$ git diff --unified=0 7b2b4983 -- src/core/pure_waits.h src/core/pure_accounting.h
diff --git a/src/core/pure_accounting.h b/src/core/pure_accounting.h
index 534f17d5..3e59ce7d 100644
--- a/src/core/pure_accounting.h
+++ b/src/core/pure_accounting.h
@@ -46,0 +47,23 @@ int pgwt_accounting_query(pgwt_stream_reason, const pgwt_a_wake *, pgwt_a_cursor
+
+typedef struct pgwt_life pgwt_life;
+typedef struct {
+    pgwt_a_window window;
+    pgwt_a_wake wake;
+    const char *scenario;
+    uint64_t window_index;
+} pgwt_life_query;
+typedef struct {
+    bool identity_equal, preserved;
+    pgwt_waits_optional first_direct_ordinal;
+} pgwt_life_comparison;
+int pgwt_life_open(const pgwt_life_config *, const pgwt_waits_input *, pgwt_life **);
+int pgwt_life_resume(const pgwt_life *, pgwt_waits_cursor *, const pgwt_life_cut *, pgwt_life **, pgwt_life_step *);
+int pgwt_life_rebuild(const pgwt_life *, pgwt_waits_cursor *, const pgwt_life_cut *, pgwt_life **);
+int pgwt_life_project(const pgwt_life *, const pgwt_life_query *, const pgwt_waits_sink *, const pgwt_a_json *);
+int pgwt_life_replay(const pgwt_life *, const pgwt_a_sink *);
+/* Whole original records, canonical tag/id order, plus indexed dependencies.
+ * Invalid helper windows return -4; public invalid-window objects use project. */
+int pgwt_life_replay_range(const pgwt_life *, pgwt_a_window, const pgwt_a_sink *);
+int pgwt_life_live_project(const pgwt_life *, const pgwt_life_query *, const pgwt_a_json *, const pgwt_a_json *);
+int pgwt_life_compare(const pgwt_life *, const pgwt_life *, pgwt_life_comparison *);
+int pgwt_life_close(pgwt_life *);
diff --git a/src/core/pure_waits.h b/src/core/pure_waits.h
index ce62e21c..1106c9f6 100644
--- a/src/core/pure_waits.h
+++ b/src/core/pure_waits.h
@@ -57,0 +58,24 @@ int pgwt_waits_evaluate(const pgwt_waits_input *, pgwt_waits_cursor *,
+
+/* Session-local retained state. The accountant is borrowed through close;
+ * scratch_dir is copied. A candidate is private until its caller commits it.
+ * NULL projection sinks suppress observation replay entirely. */
+typedef struct pgwt_waits_machine pgwt_waits_machine;
+typedef struct {
+    pgwt_waits_memory memory;
+    const char *scratch_dir;
+    size_t buffer_bytes;
+    unsigned fan_in;
+} pgwt_life_config;
+typedef struct {
+    uint64_t W, b;
+    pgwt_waits_optional h, Sc, exit_stamp;
+    bool finished;
+} pgwt_life_cut;
+typedef enum { PGWT_LIFE_READY, PGWT_LIFE_NEEDS_BATCH } pgwt_life_step;
+int pgwt_waits_machine_open(const pgwt_life_config *, const pgwt_waits_input *, pgwt_waits_machine **);
+int pgwt_waits_machine_resume(const pgwt_waits_machine *, pgwt_waits_cursor *, const pgwt_life_cut *,
+                            pgwt_waits_machine **, pgwt_life_step *);
+int pgwt_waits_machine_rebuild(const pgwt_life_config *, const pgwt_waits_input *, pgwt_waits_cursor *,
+                             const pgwt_life_cut *, pgwt_waits_machine **);
+int pgwt_waits_machine_project(const pgwt_waits_machine *, const pgwt_waits_sink *, pgwt_waits_result *);
+int pgwt_waits_machine_close(pgwt_waits_machine *);
exit=0

$ git diff --name-only -- contracts Makefile scripts/check.sh tests/unit_tests.list tests/run_all.sh src/core/pure_stream.c src/core/pure_stream.h src/core/pure_sort.c src/core/pure_sort.h src/core/pure_normalize.c src/core/pure_normalize.h src/core/pure_checkpoint.c src/core/pure_checkpoint.h tests/pipeline_p0 tests/test_pipeline_p0.py tests/pipeline_p1 tests/test_pipeline_p1.py tests/pipeline_p2 tests/test_pipeline_p2.py tests/pipeline_p3 tests/test_pipeline_p3.py tests/pipeline_p4 tests/test_pipeline_p4.py tests/pipeline_p5 tests/test_pipeline_p5.py

exit=0

$ git status --short
 M src/core/pure_life.c
 M tests/pipeline_p6/README.md
 M tests/pipeline_p6/adapter.c
 M tests/pipeline_p6/cases.py
 M tests/pipeline_p6/driver.c
 M tests/pipeline_p6/rig.py
 M tests/test_pipeline_p6.py
?? tests/pipeline_p6/migration.c
?? tests/pipeline_p6/migration.py
exit=0

$ git status --short -- tests/results

exit=0

$ rg -n '(/[U]sers/|/[h]ome/)' src/core/pure_life.c tests/pipeline_p6/README.md tests/pipeline_p6/adapter.c tests/pipeline_p6/cases.py tests/pipeline_p6/driver.c tests/pipeline_p6/migration.c tests/pipeline_p6/migration.py tests/pipeline_p6/rig.py tests/test_pipeline_p6.py

exit=1
```
<!-- sixth-verification-end -->

<!-- sixth-development-begin -->
## Qualification plumbing failures and detecting controls

The complete capture inventory caught a real harness omission: P0 deliberately
sanitizes the candidate environment, so an environment-based capture path never
reached the candidate process. The failed run is **not** OLD_NEW union=ALL.
The P6 candidate now receives an explicit external input-capture filename through
its owned CLI; P0's environment and path isolation checks are unchanged. A
focused independent-A request through that sanitized boundary records one
candidate input and compares both original API drivers successfully. The full
union requires a subsequent successful run.

A stricter native-control check initially expected an ARGUMENT diagnostic from
the append transport. That transport returns quietly after the test comparator
fails during initial B. The check was corrected from the actual control flow;
it now requires successful old/new numerical API executions, clean private-file
closure, an equal unmodified baseline, the exact witness and dedicated marker,
and the existing production semantic kill classifier. Diagnostics or failed
API executions cannot count as a kill. The interim failed check below is not
qualification evidence. Reduced-corpus full/long requests are rejected.

Three earlier migration development invocations were deliberately interrupted
while their corpus was extended; none is counted as an ALL pass. One interrupted invocation completed the 68,215-input API comparison, but
its native inventory was then expanded to include catalog continuation at both
scales (52 native states). It is component evidence, not union=ALL. The original
100k catalog cost overrun and its correcting control are documented above.

<details>
<summary>clang: --old-new-all --generated 4096 --jobs 4 RIG_ARGS — exit 1, missing capture family</summary>

```console
AUDIT_COVERAGE_SCOPE dependency_classes=12 full_row_matrix=--frontier-coverage
FAIL: OLD_NEW capture scope missing {'--p6-append-history': 27895, '--p6-compare': 21, '--p6-life-history': 10158, '--p6-live': 1753, '--p6-range-evidence': 8, '--p6-w-resume': 729, 'generated': 4096, 'original': 185}
TIMING elapsed_seconds=1921.548 load_start=(16.05615234375, 13.6357421875, 14.98095703125) load_end=(6.794921875, 9.2626953125, 11.15869140625)
RUN old-new-union-clang exit=1 elapsed_seconds=1922.044 load_start=(16.05615234375, 13.6357421875, 14.98095703125) load_end=(6.794921875, 9.2626953125, 11.15869140625)
```

</details>

<details>
<summary>clang: --old-new-control — exit 2, incorrect expected diagnostic</summary>

```console
INFRASTRUCTURE: CONTROL-OLD-NEW-query-index not a kill: execution, reach, witness or baseline
TIMING elapsed_seconds=48.324 load_start=(9.69287109375, 10.5615234375, 12.03076171875) load_end=(10.75146484375, 10.7265625, 12.01513671875)
RUN old-new-typed-control-clang exit=2 elapsed_seconds=48.811 load_start=(9.5791015625, 10.55419921875, 12.037109375) load_end=(10.75146484375, 10.7265625, 12.01513671875)
```

</details>

<details>
<summary>explicit candidate capture through the unmodified P0 pairs boundary — focused check</summary>

```console
OLD_NEW_CAPTURE_INVENTORY {"candidate": 1}
OLD_NEW union=CAPTURED fixtures=1 differences=0 input_hash=b988066f7f3e7faaee77a27eb5f3940f59c08c037fdc042492fe23327306c9f1 hash=e593075d136d0a47209b59fd13e6aa01ba351704af9686d8dd9f35bb38b9880e
CANDIDATE_CAPTURE PASS sanitized_environment=retained explicit_capture=1 independent_A=equal original_API_comparison=equal (1, 'b988066f7f3e7faaee77a27eb5f3940f59c08c037fdc042492fe23327306c9f1', 'e593075d136d0a47209b59fd13e6aa01ba351704af9686d8dd9f35bb38b9880e')
CANDIDATE_CAPTURE elapsed_seconds=12.915188624989241 load_start=(4.82080078125, 7.4619140625, 10.1337890625) load_end=(5.55517578125, 7.4892578125, 10.095703125)
```

</details>

<details>
<summary>reduced qualification request controls</summary>

```console
SCOPE_CONTROL ['--all', '--contract-filter', 'M01'] reduced_qualification=rejected exit=2
SCOPE_CONTROL ['--old-new-all', '--sample-per-class', '1'] reduced_qualification=rejected exit=2
SCOPE_CONTROL ['--old-new-all', '--generated', '1'] reduced_qualification=rejected exit=2
SCOPE_CONTROL ['--long', '--generated', '4097'] reduced_qualification=rejected exit=2
SCOPE_CONTROLS PASS elapsed_seconds=0.6209104578010738 load_start=(10.92138671875, 11.904296875, 13.71923828125) load_end=(10.92138671875, 11.904296875, 13.71923828125)
```

</details>
<!-- sixth-development-end -->


<!-- sixth-full-partial-begin -->
## Full-command partial result at the round budget

`PYENV_VERSION=3.11.7 CC=clang CFLAGS=<strict sanitizer flags above> python3 -B tests/test_pipeline_p6.py --all --round 1 --seed 202612026 --generated 4096 --jobs 4 RIG_ARGS`

This invocation was interrupted for the 300-minute round budget. It has no complete qualification result or jobs-identity claim. Completed stdout follows, including its load-tagged timings. The remaining matrix is `--all` and `--long` under clang and gcc-16, jobs 1 and 4, with required hash identity; rerun the interrupted invocation from the beginning.

```console
SELF_FRONTIER unrelated_fields_identity_and_refusal=rejected intended_kind=detected PASS
SELF_FULL_WORK name=replay-one-over rejected=PASS
SELF_FULL_WORK name=audit-one-over rejected=PASS
SELF_FULL_WORK name=missing-output-charge rejected=PASS
SELF_B_DESCRIPTORS per_replacement_one_over=rejected spare_later_budget=ignored PASS
SELF_B_PHYSICAL_DESCRIPTORS one_over=rejected spare_later_budget=ignored PASS
SELF_B_WORK one_over=rejected PASS
SELF_B_COST gate=B_DESCRIPTORS one_over=rejected PASS
SELF_B_COST gate=B_WORK one_over=rejected PASS
SELF_B_COST gate=B_COST missing_instrumentation=rejected PASS
SELF_FOOTPRINT separate_raw_and_observation_identity unchanged_t=0 changed_t=1 PASS
SELF_SEMANTIC name=survivor classification=1 PASS
SELF_SEMANTIC name=crash classification=2 PASS
SELF_SEMANTIC name=unreached classification=2 PASS
SELF_SEMANTIC name=other-request classification=2 PASS
SELF_SEMANTIC name=wrong-baseline classification=2 PASS
SELF_SEMANTIC name=unrelated classification=2 PASS
SELF_CONTROL name=survivor classification=1 PASS
SELF_CONTROL name=crash classification=2 PASS
SELF_CONTROL name=upstream-rejection classification=2 PASS
SELF_CONTROL name=unreachable classification=2 PASS
SELF_CONTROL name=another-request-reach classification=2 PASS
SELF_CONTROL name=unrelated-numerical-difference classification=2 PASS
SELF_CONTROL name=unrelated-resource-assertion classification=2 PASS
SELF_COMPARATOR name=bool-int rejected=PASS
SELF_COMPARATOR name=float-int rejected=PASS
SELF_COMPARATOR name=missing-field rejected=PASS
SELF_COMPARATOR name=array-order rejected=PASS
SELF_OLD_NEW missing_family=rejected PASS
SELF_OLD_NEW missing_generated_input=rejected PASS
SELF_TEST PASS scope=production_counter_decisions_typed_comparator_and_migration_inventory
FRONTIER_SUPPLEMENT histories=44 transitions=155 complete_B_and_independent=equal route_and_work=PASS
B_CATALOG_ACCESS N=100000 source=previous elapsed_seconds=11.720 load_start=(4.16845703125, 4.0888671875, 4.240234375) load_end=(4.14892578125, 4.08447265625, 4.23583984375)
B_CATALOG_ACCESS N=100000 source=sequential elapsed_seconds=4.235 load_start=(4.14892578125, 4.08447265625, 4.23583984375) load_end=(4.13671875, 4.0830078125, 4.234375)
B_CATALOG_BYTES N=100000 initial_and_after_append=equal bytes=208401958 differences=0 hash=14fb80361341d7b51263f0b9f7fcd1c7a530bf305087d0aa6e5c9988419fd72b
B_CATALOG_ACCESS N=1000000 source=previous elapsed_seconds=158.879 load_start=(4.13671875, 4.0830078125, 4.234375) load_end=(5.74267578125, 4.478515625, 4.34521484375)
B_CATALOG_ACCESS N=1000000 source=sequential elapsed_seconds=47.001 load_start=(5.74267578125, 4.478515625, 4.34521484375) load_end=(5.4423828125, 4.62353515625, 4.408203125)
B_CATALOG_BYTES N=1000000 initial_and_after_append=equal bytes=2084001958 differences=0 hash=a389af811abe0dff80baa4d8e7077de79d5d69bb5f0bec6b445889ff782920fc
CONTROL-B-catalog-row-walk KILLED assertion=B_DESCRIPTORS physical_calls=5933429 bound=120512 elapsed_seconds=23.028 load_start=(5.24658203125, 4.59619140625, 4.39990234375) load_end=(4.68798828125, 4.51513671875, 4.3759765625)
B_CATALOG_ACCESS PASS complete_W_A_and_sources=byte_identical continuation_after_B=equal
B_COST_SAMPLE shape=calls N=100000 build=1 complete_N=100000 physical_calls=25860 descriptor_bound=110512 logical_seeks=118669 work=82641746 work_bound=1473604976 R=0_stricter
B_COST_SAMPLE shape=calls N=100000 build=2 complete_N=100001 physical_calls=25860 descriptor_bound=110513 logical_seeks=118672 work=82642779 work_bound=1473619712 R=0_stricter
B_COST_SHAPE shape=calls N=100000 builds=2 elapsed_seconds=4.991 load_start=(4.68798828125, 4.51513671875, 4.3759765625) load_end=(4.552734375, 4.48974609375, 4.36767578125)
B_COST_SAMPLE shape=calls N=1000000 build=1 complete_N=1000000 physical_calls=255647 descriptor_bound=1100512 logical_seeks=1181369 work=894619362 work_bound=17040005744 R=0_stricter
B_COST_SAMPLE shape=calls N=1000000 build=2 complete_N=1000001 physical_calls=255646 descriptor_bound=1100513 logical_seeks=1181370 work=894617672 work_bound=17040022784 R=0_stricter
B_COST_SHAPE shape=calls N=1000000 builds=2 elapsed_seconds=55.762 load_start=(4.552734375, 4.48974609375, 4.36767578125) load_end=(4.4169921875, 4.41650390625, 4.34423828125)
B_COST_SAMPLE shape=touching N=100000 build=1 complete_N=100000 physical_calls=18949 descriptor_bound=80513 logical_seeks=113427 work=64639037 work_bound=1468805024 R=0_stricter
B_COST_SAMPLE shape=touching N=100000 build=2 complete_N=100001 physical_calls=18949 descriptor_bound=80514 logical_seeks=113430 work=64641581 work_bound=1468819760 R=0_stricter
B_COST_SHAPE shape=touching N=100000 builds=2 elapsed_seconds=4.098 load_start=(4.4169921875, 4.41650390625, 4.34423828125) load_end=(4.38330078125, 4.4091796875, 4.341796875)
B_COST_SAMPLE shape=touching N=1000000 build=1 complete_N=1000000 physical_calls=186783 descriptor_bound=800513 logical_seeks=1129104 work=702080806 work_bound=16992005792 R=0_stricter
B_COST_SAMPLE shape=touching N=1000000 build=2 complete_N=1000001 physical_calls=186781 descriptor_bound=800514 logical_seeks=1129110 work=702074943 work_bound=16992022832 R=0_stricter
B_COST_SHAPE shape=touching N=1000000 builds=2 elapsed_seconds=43.359 load_start=(4.38330078125, 4.4091796875, 4.341796875) load_end=(5.01171875, 4.556640625, 4.396484375)
B_COST_SAMPLE shape=masks N=100000 build=1 complete_N=100000 physical_calls=20909 descriptor_bound=90512 logical_seeks=65073 work=73198820 work_bound=933604720 R=0_stricter
B_COST_SAMPLE shape=masks N=100000 build=2 complete_N=100001 physical_calls=20909 descriptor_bound=90513 logical_seeks=65076 work=73200828 work_bound=933618688 R=0_stricter
B_COST_SHAPE shape=masks N=100000 builds=2 elapsed_seconds=4.352 load_start=(5.01171875, 4.556640625, 4.396484375) load_end=(5.01171875, 4.556640625, 4.396484375)
B_COST_SAMPLE shape=masks N=1000000 build=1 complete_N=1000000 physical_calls=206285 descriptor_bound=900512 logical_seeks=645527 work=803745331 work_bound=10872005488 R=0_stricter
B_COST_SAMPLE shape=masks N=1000000 build=2 complete_N=1000001 physical_calls=206285 descriptor_bound=900513 logical_seeks=645532 work=803760745 work_bound=10872021760 R=0_stricter
B_COST_SHAPE shape=masks N=1000000 builds=2 elapsed_seconds=47.665 load_start=(5.01171875, 4.556640625, 4.396484375) load_end=(5.046875, 4.60107421875, 4.41796875)
B_COST_SAMPLE shape=failures N=100000 build=1 complete_N=100000 physical_calls=13520 descriptor_bound=65512 logical_seeks=59603 work=47279826 work_bound=1159204672 R=0_stricter
B_COST_SAMPLE shape=failures N=100000 build=2 complete_N=100001 physical_calls=13520 descriptor_bound=65513 logical_seeks=59610 work=47282809 work_bound=1159213984 R=0_stricter
B_COST_SHAPE shape=failures N=100000 builds=2 elapsed_seconds=2.859 load_start=(5.046875, 4.60107421875, 4.41796875) load_end=(5.046875, 4.60107421875, 4.41796875)
B_COST_SAMPLE shape=failures N=1000000 build=1 complete_N=1000000 physical_calls=132566 descriptor_bound=650512 logical_seeks=591003 work=514968738 work_bound=14152005696 R=0_stricter
B_COST_SAMPLE shape=failures N=1000000 build=2 complete_N=1000001 physical_calls=132566 descriptor_bound=650513 logical_seeks=591008 work=514974582 work_bound=14152017056 R=0_stricter
B_COST_SHAPE shape=failures N=1000000 builds=2 elapsed_seconds=30.168 load_start=(5.046875, 4.60107421875, 4.41796875) load_end=(4.62255859375, 4.5419921875, 4.40234375)
B_COST_SAMPLE shape=closure N=100000 build=1 complete_N=100000 physical_calls=776 descriptor_bound=20513 logical_seeks=40 work=9884192 work_bound=921609440 R=0_stricter
B_COST_SAMPLE shape=closure N=100000 build=2 complete_N=100001 physical_calls=1012 descriptor_bound=20513 logical_seeks=285 work=10285466 work_bound=921618704 R=0_stricter
B_COST_SHAPE shape=closure N=100000 builds=2 elapsed_seconds=0.512 load_start=(4.62255859375, 4.5419921875, 4.40234375) load_end=(4.412109375, 4.49951171875, 4.38818359375)
B_COST_SAMPLE shape=closure N=1000000 build=1 complete_N=1000000 physical_calls=7040 descriptor_bound=200513 logical_seeks=40 work=108662284 work_bound=10752010976 R=0_stricter
B_COST_SAMPLE shape=closure N=1000000 build=2 complete_N=1000001 physical_calls=9261 descriptor_bound=200513 logical_seeks=2266 work=112671587 work_bound=10752021776 R=0_stricter
B_COST_SHAPE shape=closure N=1000000 builds=2 elapsed_seconds=4.243 load_start=(4.412109375, 4.49951171875, 4.38818359375) load_end=(4.412109375, 4.49951171875, 4.38818359375)
B_COST_SAMPLE shape=catalog N=100000 build=1 complete_N=100000 physical_calls=30806 descriptor_bound=120512 logical_seeks=121053 work=103096211 work_bound=1475204960 R=0_stricter
B_COST_SHAPE shape=catalog N=100000 builds=1 elapsed_seconds=3.636 load_start=(4.412109375, 4.49951171875, 4.38818359375) load_end=(4.298828125, 4.474609375, 4.3798828125)
B_COST_SAMPLE shape=catalog N=1000000 build=1 complete_N=1000000 physical_calls=304976 descriptor_bound=1200512 logical_seeks=1205178 work=1139865371 work_bound=17056005728 R=0_stricter
B_COST_SHAPE shape=catalog N=1000000 builds=1 elapsed_seconds=40.138 load_start=(4.298828125, 4.474609375, 4.3798828125) load_end=(3.85546875, 4.33447265625, 4.3310546875)
B_COST_SAMPLE shape=horizon N=100000 build=1 complete_N=100000 physical_calls=635 descriptor_bound=10512 logical_seeks=86 work=5914680 work_bound=435204496 R=0_stricter
B_COST_SAMPLE shape=horizon N=100000 build=2 complete_N=100001 physical_calls=635 descriptor_bound=10513 logical_seeks=86 work=5914732 work_bound=435208848 R=0_stricter
B_COST_SAMPLE shape=horizon N=100000 build=3 complete_N=100001 physical_calls=635 descriptor_bound=10513 logical_seeks=86 work=5914732 work_bound=435208848 R=0_stricter
B_COST_SHAPE shape=horizon N=100000 builds=3 elapsed_seconds=0.573 load_start=(3.85546875, 4.33447265625, 4.3310546875) load_end=(3.85546875, 4.33447265625, 4.3310546875)
B_COST_SAMPLE shape=horizon N=1000000 build=1 complete_N=1000000 physical_calls=5690 descriptor_bound=100512 logical_seeks=86 work=65706979 work_bound=5120005264 R=0_stricter
B_COST_SAMPLE shape=horizon N=1000000 build=2 complete_N=1000001 physical_calls=5690 descriptor_bound=100513 logical_seeks=86 work=65707339 work_bound=5120010384 R=0_stricter
B_COST_SAMPLE shape=horizon N=1000000 build=3 complete_N=1000001 physical_calls=5690 descriptor_bound=100513 logical_seeks=86 work=65707339 work_bound=5120010384 R=0_stricter
B_COST_SHAPE shape=horizon N=1000000 builds=3 elapsed_seconds=4.381 load_start=(3.85546875, 4.33447265625, 4.3310546875) load_end=(3.94677734375, 4.34521484375, 4.3349609375)
B_COST_SAMPLE shape=loss N=100000 build=1 complete_N=100000 physical_calls=12076 descriptor_bound=58012 logical_seeks=33739 work=50153245 work_bound=813204736 R=0_stricter
B_COST_SAMPLE shape=loss N=100000 build=2 complete_N=100001 physical_calls=12076 descriptor_bound=58013 logical_seeks=33737 work=50153520 work_bound=813209424 R=0_stricter
B_COST_SAMPLE shape=loss N=100000 build=3 complete_N=100002 physical_calls=12076 descriptor_bound=58014 logical_seeks=33739 work=50154452 work_bound=813214112 R=0_stricter
B_COST_SAMPLE shape=loss N=100000 build=4 complete_N=100003 physical_calls=12062 descriptor_bound=58014 logical_seeks=33737 work=50155663 work_bound=813218800 R=0_stricter
B_COST_SAMPLE shape=loss N=100000 build=5 complete_N=100003 physical_calls=12062 descriptor_bound=58014 logical_seeks=33737 work=50155663 work_bound=813218800 R=0_stricter
B_COST_SHAPE shape=loss N=100000 builds=5 elapsed_seconds=6.460 load_start=(3.94677734375, 4.34521484375, 4.3349609375) load_end=(3.87060546875, 4.32275390625, 4.32666015625)
B_COST_SAMPLE shape=loss N=1000000 build=1 complete_N=1000000 physical_calls=118337 descriptor_bound=575512 logical_seeks=332511 work=556823881 work_bound=9476005504 R=0_stricter
B_COST_SAMPLE shape=loss N=1000000 build=2 complete_N=1000001 physical_calls=118339 descriptor_bound=575513 logical_seeks=332513 work=556828848 work_bound=9476010960 R=0_stricter
B_COST_SAMPLE shape=loss N=1000000 build=3 complete_N=1000002 physical_calls=118336 descriptor_bound=575514 logical_seeks=332510 work=556825667 work_bound=9476016416 R=0_stricter
B_COST_SAMPLE shape=loss N=1000000 build=4 complete_N=1000003 physical_calls=118336 descriptor_bound=575514 logical_seeks=332516 work=556828204 work_bound=9476021872 R=0_stricter
B_COST_SAMPLE shape=loss N=1000000 build=5 complete_N=1000003 physical_calls=118336 descriptor_bound=575514 logical_seeks=332516 work=556828204 work_bound=9476021872 R=0_stricter
B_COST_SHAPE shape=loss N=1000000 builds=5 elapsed_seconds=72.256 load_start=(3.87060546875, 4.32275390625, 4.32666015625) load_end=(4.9052734375, 4.50830078125, 4.392578125)
B_COST PASS shapes=8 scales=100000,1000000 builds=38 physical_descriptors_and_complete_work=bounded hash=3dfa0cd635749b0a7f9a7fc24bf7559b08fd00d95fa504327dd8d624fea52fb8
B_ACCESS_PROGRESS fixtures=512
B_ACCESS_PROGRESS fixtures=1024
B_ACCESS_PROGRESS fixtures=1536
B_ACCESS_PROGRESS fixtures=2048
B_ACCESS_PROGRESS fixtures=2560
B_ACCESS_PROGRESS fixtures=3072
B_ACCESS_PROGRESS fixtures=3584
B_ACCESS_PROGRESS fixtures=4096
B_ACCESS_PROGRESS fixtures=4608
B_ACCESS_PROGRESS fixtures=5120
B_ACCESS_PROGRESS fixtures=5632
B_ACCESS_PROGRESS fixtures=6144
B_ACCESS_PROGRESS fixtures=6656
B_ACCESS_PROGRESS fixtures=7168
B_ACCESS_PROGRESS fixtures=7680
B_ACCESS_PROGRESS fixtures=8192
B_ACCESS_PROGRESS fixtures=8704
B_ACCESS_PROGRESS fixtures=9216
B_ACCESS_PROGRESS fixtures=9728
B_ACCESS_PROGRESS fixtures=10240
B_ACCESS_PROGRESS fixtures=10752
B_ACCESS_PROGRESS fixtures=11264
B_ACCESS_PROGRESS fixtures=11776
B_ACCESS_PROGRESS fixtures=12288
B_ACCESS_PROGRESS fixtures=12800
B_ACCESS_PROGRESS fixtures=13312
B_ACCESS_PROGRESS fixtures=13824
B_ACCESS_PROGRESS fixtures=14336
B_ACCESS_PROGRESS fixtures=14848
B_ACCESS_PROGRESS fixtures=15360
B_ACCESS_PROGRESS fixtures=15872
B_ACCESS_PROGRESS fixtures=16384
B_ACCESS_PROGRESS fixtures=16896
B_ACCESS_PROGRESS fixtures=17408
B_ACCESS_PROGRESS fixtures=17920
B_ACCESS_PROGRESS fixtures=18432
B_ACCESS_PROGRESS fixtures=18944
B_ACCESS_PROGRESS fixtures=19456
B_ACCESS_PROGRESS fixtures=19968
B_ACCESS_PROGRESS fixtures=20480
B_ACCESS_PROGRESS fixtures=20992
B_ACCESS_PROGRESS fixtures=21504
B_ACCESS_PROGRESS fixtures=22016
B_ACCESS_PROGRESS fixtures=22528
B_ACCESS_PROGRESS fixtures=23040
B_ACCESS_PROGRESS fixtures=23552
B_ACCESS_OBJECTS fixtures=23909 differences=0 bytes=canonical_complete_W_A query_window=full hash=6b3b7e10e893b6d50e56c8a9f11a3793ba802bacdccdd2c9c36ab0dd5c300138
APPEND_REGRESSIONS packets=11 kinds={"APPEND_WORK": 1, "B1": 6, "B2": 2, "B3": 1, "EXIT_CONFLICT": 1} differences=0
RANDOM_APPEND_PROGRESS histories=100 transitions=1200
RANDOM_APPEND_PROGRESS histories=200 transitions=2463
RANDOM_APPEND_PROGRESS histories=300 transitions=3679
RANDOM_APPEND_PROGRESS histories=400 transitions=4879
RANDOM_APPEND_PROGRESS histories=500 transitions=6116
RANDOM_APPEND_PROGRESS histories=600 transitions=7351
RANDOM_APPEND histories=600 seed=202612026 transitions=7351 differences=0 hash=69c8ea5f17b1e5c6e815f8fecfe7898b6d29a43f9ea4322c373375b4e7168aa5 corpus_hash=c0981950d000d9fda0b88f8e5afbeb41ef97d6c963caf0b0caddd4333936ba78 routes={"NEEDS_BATCH": 2194, "READY": 5157}
RANDOM_EPISODES {"call": 523, "call0": 403, "call22": 202, "callstore": 417, "cont": 183, "exit": 366, "exit_after_callstore": 58, "exit_after_hook4": 62, "exit_after_k61": 65, "exit_after_none": 122, "exit_after_store": 59, "hook1": 127, "hook4": 521, "k61": 253, "overlap": 73, "p32": 276, "raw62": 171, "raw63": 126, "retry": 197, "snap": 225, "store": 649, "store0": 267}
RANDOM_CONTEXT {"empty_moves": 3231, "jumps_ge_60s": 64, "lands_on_next_stamp": 1502, "max_chain": 4}
RANDOM_SKIPPED {}
RANDOM_RANGE_REFERENCE PASS transitions=7351 selection=independent_W_A_objects values=exact_fresh_B_bytes
RANDOM_LIVE_REFERENCE PASS transitions=7351 summaries_and_segments=cumulative_and_trailing after=EVERY_APPEND oracle=independent_F
RANDOM_APPEND_ROUTE PASS ordinary_B=0 mandatory_B=retained
RANDOM_APPEND_WORK_WORST {"bound": 2688, "d": 3, "departures": [], "family": "random", "label": "work_fragment_521:2", "n": 6, "reason": "incremental", "route": "READY", "rows": 26842464257, "t": 3, "work": [1866, 49, 0, 3, 13, 534, 0]}
RANDOM_APPEND_WORK PASS bound=128(d+t+1)ceil(log2(n+2))+8p
RANDOM_FULL_REPLAY_WORST {"I": [17, 18], "N": "random:202612026:22:18", "P": [15, 15], "R": [20, 21], "Z": [119, 120], "audit": [469, 70, 0, 20, 0, 159, 41], "bound": 544, "direct": {"C": true, "D": 0, "E": 0, "H": 1, "S": 23, "T": 2}, "generation": 1, "output": [119, 120], "replay": [[182, 86, 15, 10, 0, 133, 0], [185, 86, 15, 10, 0, 135, 0]], "work": 431}
RANDOM_FULL_AUDIT_WORST {"I": [2, 2], "N": "random:202612026:447:14", "P": [30, 30], "R": [24, 24], "Z": [130, 130], "audit": [641, 104, 60, 30, 0, 172, 48], "bound": 1536, "direct": {"C": true, "D": 0, "E": 0, "H": 1, "S": 25, "T": 0}, "output": [130, 130], "replay": [[171, 103, 30, 15, 0, 134, 0], [171, 103, 30, 15, 0, 134, 0]], "work": 1055}
RANDOM_FULL_REPLAY_AUDIT PASS replay_bound=3Z+8P+64 audit_bound=3Z+8P+3R+15I+4Q+64+J
B_ACCESS_APPEND transitions=7454 differences=0 independent_F_W_A=equal
B_ACCESS_SCALE N=100000 source=previous exit=0 elapsed_seconds=11.146 load_start=(9.83935546875, 6.83203125, 5.82568359375) load_end=(8.8544921875, 6.72119140625, 5.79833984375)
B_ACCESS_SCALE N=100000 source=sequential exit=0 elapsed_seconds=6.843 load_start=(8.8544921875, 6.72119140625, 5.79833984375) load_end=(7.95361328125, 6.59814453125, 5.76513671875)
B_ACCESS_BYTES N=100000 replacements=3 bytes=120979212 differences=0 complete_typed_representation_and_sources=equal
B_ACCESS_SCALE N=1000000 source=previous exit=0 elapsed_seconds=142.446 load_start=(7.95361328125, 6.59814453125, 5.76513671875) load_end=(5.83935546875, 5.89404296875, 5.5791015625)
B_ACCESS_SCALE N=1000000 source=sequential exit=0 elapsed_seconds=74.074 load_start=(5.83935546875, 5.89404296875, 5.5791015625) load_end=(4.42822265625, 5.4873046875, 5.45263671875)
B_ACCESS_BYTES N=1000000 replacements=3 bytes=1209754212 differences=0 complete_typed_representation_and_sources=equal
LOSS_B_SAMPLE {"I":[0,0],"N":100000,"P":[50000,50000],"R":[100000,100003],"Z":[425008,425023],"audit":[878311,349999,0,50000,1708,1498,200003],"audit_reached":false,"batch_rounds":3,"before":4900724,"comparison":[878311,349999,0,50000,1708,1498,200003],"output":[425008,425023],"peak":47669742,"project":[300,52,0,0,68,259,0],"range":[1256,48,4,2,260,889,2],"replacement":[144320082,6375300,900000,300000,1980986,2451577,750024],"replacement_metrics":[{"N":100001,"O":25000,"P":50000,"Z":425013,"calls":817159,"io_calls":659004,"reached":true,"work":[48103592,2125073,300000,100000,659004,817159,250004]},{"N":100002,"O":25000,"P":50000,"Z":425018,"calls":817187,"io_calls":663714,"reached":true,"work":[48110817,2125100,300000,100000,663714,817187,250008]},{"N":100003,"O":25000,"P":50000,"Z":425023,"calls":817231,"io_calls":658268,"reached":true,"work":[48105673,2125127,300000,100000,658268,817231,250012]}],"replay":[[229016,425008,50000,25000,2025,2025,0],[229022,425023,50000,25000,2025,2025,0]],"replay_hash":[8706805184734967516,16826492654238342168],"replay_reached":false,"retained":9801448,"sc_reached":false,"sc_work":[0,0,0,0,0,0,0],"used":0,"warm":[224,0,0,0,0,0,0],"work":[30,2,0,0,14,35,0]} route=kind61 rounds=3 elapsed_seconds=10.433 load_start=(4.3935546875, 5.46240234375, 5.44384765625) load_end=(4.47998046875, 5.4462890625, 5.43798828125)
REPLAY_AUDIT_BUDGET PASS N=100000 replay=[733074, 733095] bounds=[1675088, 1675133] audit=1481519 audit_bound=3951046
LOSS_B_SAMPLE {"I":[0,0],"N":1000000,"P":[500000,500000],"R":[1000000,1000003],"Z":[4250008,4250023],"audit":[8782655,3499999,0,500000,16771,14363,2000003],"audit_reached":false,"batch_rounds":3,"before":4900724,"comparison":[8782655,3499999,0,500000,16771,14363,2000003],"output":[4250008,4250023],"peak":389293233,"project":[360,52,0,0,139,311,0],"range":[1466,48,4,2,445,1078,2],"replacement":[1618910785,63750300,9000000,3000000,29920761,29097963,7500024],"replacement_metrics":[{"N":1000001,"O":250000,"P":500000,"Z":4250013,"calls":9699281,"io_calls":9974585,"reached":true,"work":[539640521,21250073,3000000,1000000,9974585,9699281,2500004]},{"N":1000002,"O":250000,"P":500000,"Z":4250018,"calls":9699320,"io_calls":9973038,"reached":true,"work":[539633331,21250100,3000000,1000000,9973038,9699320,2500008]},{"N":1000003,"O":250000,"P":500000,"Z":4250023,"calls":9699362,"io_calls":9973138,"reached":true,"work":[539636933,21250127,3000000,1000000,9973138,9699362,2500012]}],"replay":[[2289996,4250008,500000,250000,20267,20235,0],[2290002,4250023,500000,250000,20267,20235,0]],"replay_hash":[16243980239918030066,9198416370341544102],"replay_reached":false,"retained":9801448,"sc_reached":false,"sc_work":[0,0,0,0,0,0,0],"used":0,"warm":[224,0,0,0,0,0,0],"work":[36,2,0,0,20,41,0]} route=kind61 rounds=3 elapsed_seconds=130.951 load_start=(4.47998046875, 5.4462890625, 5.43798828125) load_end=(3.85986328125, 4.93896484375, 5.23583984375)
REPLAY_AUDIT_BUDGET PASS N=1000000 replay=[7330506, 7330527] bounds=[16750088, 16750133] audit=14813791 audit_bound=39508958
CONTROL-B-per-item-ordinal-lookups KILLED assertion=B_DESCRIPTORS
CONTROL-B-cost-per-item-ordinal-lookups KILLED assertion=B_DESCRIPTORS
CONTROL-B-repeated-key-sort KILLED assertion=B_WORK elapsed_seconds=16.079 load_start=(4.11083984375, 4.97314453125, 5.24609375) load_end=(4.03466796875, 4.89453125, 5.2109375)
CONTROL-B-cost-repeated-key-sort KILLED assertion=B_WORK
B_ACCESS PASS bound=unchanged prior_B_bytes=identical logical_and_physical_calls=bounded
WAITS expected=95/95 reference=95/95
MUTANT_CORPUS_UNION frozen-corpus=97
M01 KILLED witness=01-empty assertion=lifetimes
M02 KILLED witness=02-epoll assertion=duration_ns
M03 KILLED witness=03-file assertion=syscall
M04 KILLED witness=04-zero-call assertion=kind
M05 KILLED witness=05-unequal-order assertion=id
M06 KILLED witness=06-equal-without-retry assertion=episode
M07.1 KILLED witness=07-retry-timeout assertion=id
M07.2 KILLED witness=07-retry-timeout assertion=end
M08 KILLED witness=08-retry-latch assertion=kind
M09 KILLED witness=09-latch-without-retry assertion=notes
M10 KILLED witness=10-point assertion=duration_ns
M11 KILLED witness=11-zero-point assertion=kind
M12 KILLED witness=12-orphan-markers assertion=kind
M13.1 KILLED witness=13-bounded-next-call assertion=end
M13.2 KILLED witness=13-bounded-next-call assertion=id
M14 KILLED witness=14-zero-bound-store assertion=duration_ns
M15.1 KILLED witness=15-terminated-call assertion=end
M15.2 KILLED witness=15-terminated-call assertion=syscall
M16.1 KILLED witness=16-first-stop-epoll assertion=end_upper
M16.2 KILLED witness=16-first-stop-epoll assertion=exit_stamp
M16.3 KILLED witness=16-first-stop-epoll assertion=word_status
M17.1 KILLED witness=17-first-stop-file assertion=duration_ns
M17.2 KILLED witness=17-first-stop-file assertion=word_status
M18 KILLED witness=18-bounded-continuation assertion=source_seqs
M19.1 KILLED witness=19-continuation-wrong-word assertion=source_seqs
M19.2 KILLED witness=19-continuation-wrong-word assertion=no_kernel_wait
M20 KILLED witness=20-continuation-wrong-bound assertion=source_seqs
M21.1 KILLED witness=21-continuation-ownership assertion=source_seqs
M21.2 KILLED witness=21-continuation-ownership assertion=no_kernel_wait
M22.1 KILLED witness=22-unknown-epoll assertion=word
M22.2 KILLED witness=22-unknown-epoll assertion=source_seqs
M23 KILLED witness=23-unknown-pread assertion=syscall
M24 KILLED witness=24-unknown-preadv assertion=syscall
M25 KILLED witness=25-unknown-pwrite assertion=syscall
M26 KILLED witness=26-unknown-pwritev assertion=syscall
M27 KILLED witness=27-unknown-uring assertion=syscall
M28 KILLED witness=28-exit-word-epoll assertion=source_seqs
M29 KILLED witness=29-exit-word-file assertion=word_status
M30 KILLED witness=30-exit-nonwait-epoll assertion=kind
M31 KILLED witness=31-exit-nonio-file assertion=kind
M32.1 KILLED witness=32-missing-entry-failure assertion=syscall
M32.2 KILLED witness=32-missing-entry-failure assertion=notes
M33.1 KILLED witness=33-ambiguous-entry-failure assertion=syscall
M33.2 KILLED witness=33-ambiguous-entry-failure assertion=source_seqs
M34.1 KILLED witness=34-intervening-ra-failure assertion=syscall
M34.2 KILLED witness=34-intervening-ra-failure assertion=source_seqs
M35 KILLED witness=35-wrong-failure-stamp assertion=source_seqs
M36 KILLED witness=36-noncall-failures assertion=kind
M37 KILLED witness=37-unknown-stop assertion=kind
M38.1 KILLED witness=38-unknown-bound assertion=kind
M38.2 KILLED witness=38-unknown-bound assertion=syscall
M39 KILLED witness=39-ownership-unknown assertion=ownership
M40 KILLED witness=40-word-and-ownership-unknown assertion=ownership
M41 KILLED witness=41-store-interval assertion=end
M42 KILLED witness=42-store-word-change assertion=word
M43 KILLED witness=43-redundant-store assertion=id
M44 KILLED witness=44-first-nonzero-store assertion=start
M45 KILLED witness=45-first-zero-store assertion=kind
M46 KILLED witness=46-on-store assertion=kind
M47.1 KILLED witness=47-trailing-store-exit assertion=end_upper
M47.2 KILLED witness=47-trailing-store-exit assertion=end
M47.3 KILLED witness=47-trailing-store-exit assertion=timing_source
M48 KILLED witness=48-trailing-store-stop assertion=duration_ns
M49.1 KILLED witness=49-store-contains-call assertion=ownership
M49.2 KILLED witness=49-store-contains-call assertion=duration_ns
M49.3 KILLED witness=49-store-contains-call assertion=source_seqs
M50.1 KILLED witness=50-missing-zero-before-call assertion=end
M50.2 KILLED witness=50-missing-zero-before-call assertion=ownership
M51.1 KILLED witness=51-store-loss-recovery assertion=end
M51.2 KILLED witness=51-store-loss-recovery assertion=source_seqs
M51.3 KILLED witness=51-store-loss-recovery assertion=source_seqs
M52 KILLED witness=52-address-loss assertion=id
M53 KILLED witness=53-loss-extents-only assertion=kind
M54.1 KILLED witness=54-test-diagnostics assertion=kind
M54.2 KILLED witness=54-test-diagnostics assertion=lifetimes
M55 KILLED witness=55-unmatched-exits assertion=kind
M56.1 KILLED witness=56-run-facts assertion=end
M56.2 KILLED witness=56-run-facts assertion=schema
M57 KILLED witness=57-optional-facts-absent assertion=end
M58 KILLED witness=58-pid-reuse assertion=lifetimes
M59.2 KILLED witness=59-equal-stamp-order assertion=id
M60 KILLED witness=60-thread-counters assertion=lifetimes
M62 KILLED witness=62-unfinished assertion=status
M63 KILLED witness=63-close-failed assertion=status
M64 KILLED witness=64-refusal assertion=status
M65 KILLED witness=65-program-skip assertion=status
M66 KILLED witness=66-invalid-priority assertion=reason
M67.1 KILLED witness=67-overlapping-calls assertion=ownership
M67.2 KILLED witness=67-overlapping-calls assertion=duration_ns
M68 KILLED witness=68-call-in-loss assertion=notes
M69 KILLED witness=69-orphan-entry-failure assertion=kind
M70.1 KILLED witness=70-retry-open-stop assertion=id
M70.2 KILLED witness=70-retry-open-stop assertion=episode
M71.1 KILLED witness=71-zero-loss-same-word assertion=id
M71.2 KILLED witness=71-zero-loss-same-word assertion=source_seqs
M72 KILLED witness=72-retry-word-change assertion=episode
M73 KILLED witness=73-exit-word-ownership assertion=ownership
M75.1 KILLED witness=75-stop-before-store assertion=ownership
M75.2 KILLED witness=75-stop-before-store assertion=end
M76.1 KILLED witness=76-retry-latch-at-lifetime-start assertion=no_kernel_wait
M76.2 KILLED witness=76-retry-latch-at-lifetime-start assertion=source_seqs
M76.3 KILLED witness=76-retry-latch-at-lifetime-start assertion=start
M77.1 KILLED witness=77-unknown-word-call-retry-latch assertion=kind
M77.2 KILLED witness=77-unknown-word-call-retry-latch assertion=word
M78 KILLED witness=78-nonjoining-call-then-latch assertion=kind
M79.1 KILLED witness=79-triple-inside-armed-episode assertion=episode
M79.2 KILLED witness=79-triple-inside-armed-episode assertion=source_seqs
M80 KILLED witness=80-on-store-inside-address-loss assertion=kind
M81 KILLED witness=81-call-bound-touches-store-start assertion=ownership
M82 KILLED witness=82-pid-reuse-store-state assertion=start
M83 KILLED witness=83-retry-latch-read-failure-next-call assertion=episode
M84 KILLED witness=84-retry-entry-failure-exit-word-next-call assertion=episode
M85 KILLED witness=85-retry-zero-store-next-call assertion=episode
M86.1 KILLED witness=86-retry-latch-unequal assertion=source_seqs
M86.2 KILLED witness=86-retry-latch-unequal assertion=word
M87 KILLED witness=87-retry-latch-zero assertion=source_seqs
M88.1 KILLED witness=88-loss-start-store assertion=source_seqs
M88.2 KILLED witness=barrier-tie assertion=source_seqs
M89.1 KILLED witness=89-first-store-read-anchors assertion=start
M89.2 KILLED witness=89-first-store-read-anchors assertion=start
M89.3 KILLED witness=exit-stamp assertion=start
M89.4 KILLED witness=89-first-store-read-anchors assertion=source_seqs
M90.1 KILLED witness=90-first-store-barriers assertion=start
M90.2 KILLED witness=90-first-store-barriers assertion=start
M90.4 KILLED witness=90-first-store-barriers assertion=start
M90.3 KILLED witness=90-first-store-barriers assertion=start
M91 KILLED witness=91-first-store-later-same-word assertion=start
M92.1 KILLED witness=92-call-family-evidence assertion=call_family
M92.2 KILLED witness=92-call-family-evidence assertion=call_family
M92.3 KILLED witness=92-call-family-evidence assertion=syscall
M93.1 KILLED witness=93-on-store-zero-in-address-loss assertion=start
M93.2 KILLED witness=93-on-store-zero-in-address-loss assertion=start
M94.1 KILLED witness=94-repeated-retry assertion=source_seqs
M94.2 KILLED witness=94-repeated-retry assertion=episode
M95.1 KILLED witness=95-failure-two-outcomes assertion=source_seqs
M95.2 KILLED witness=95-failure-two-outcomes assertion=source_seqs
M96.1 KILLED witness=54-test-diagnostics assertion=identity complete_object=unchanged
M96.2 KILLED witness=56-run-facts assertion=nonmutation complete_object=unchanged
M59.1 NOT_EXPRESSIBLE reason=Physical delivery order is erased by A1 before this cursor; canonical test ordinals cannot recover it.
M61 NOT_EXPRESSIBLE reason=Scenario id/description is absent from both the wire and the C evaluator interface; 02 and 61 are byte-identical.
M74 NOT_EXPRESSIBLE reason=Missing writer count has no wire representation; the reviewed logical adapter rejects it before C.
MUTANTS ids=96 variants=141 killed=138 survived=0 invalid=0 not_expressible=3
WM_RETAINED ids=96 variants=141 stored_rebuild_resume_project=PASS upstream_composition=separate elapsed_seconds=198.473 load_start=(4.03466796875, 4.89453125, 5.2109375) load_end=(7.94140625, 6.50048828125, 5.82373046875)
M01.fields KILLED witness=1 assertion=schema
M01.no-answer KILLED witness=1 assertion=schema
M02.right-inclusive KILLED witness=2 assertion=counts
M02.left-exclusive KILLED witness=2 assertion=counts
M02.apportion KILLED witness=2 assertion=scheduler
M03.closing-values KILLED witness=3 assertion=scheduler
M04.bridge-gap KILLED witness=4 assertion=classes
M04.omit-outside KILLED witness=4 assertion=classes
M05.earlier-zero KILLED witness=5 assertion=classes
M06.invent-start KILLED witness=6 assertion=classes
M06.drop-subrow-word KILLED witness=6 assertion=classes
M07.lexical KILLED witness=lexical assertion=classes
M07.merge-counts KILLED witness=7 assertion=counts
M08.redundant-completion KILLED witness=8 assertion=counts
M08.discard-boundary KILLED witness=8 assertion=scheduler
M09.exit-as-close KILLED witness=9 assertion=counts
M09.publish-bounded KILLED witness=9 assertion=scheduler
M10.complete-at-stop KILLED witness=10 assertion=counts
M11.bound-as-return KILLED witness=11 assertion=counts
M11.named-bound KILLED witness=11 assertion=classes
M12.double-disposition KILLED witness=12 assertion=counts
M13.require-predecessor KILLED witness=13 assertion=coverage
M13.erase-known-word KILLED witness=13 assertion=classes
M14.named-file-endpoints KILLED witness=14 assertion=classes
M15.ignore-ownership-occupation KILLED witness=15 assertion=classes
M15.ignore-ownership-count KILLED witness=15 assertion=counts
M16.word-zero KILLED witness=16 assertion=classes
M16.outside KILLED witness=16 assertion=classes
M17.exclude-uncertainty KILLED witness=17 assertion=classes
M17.drop-unclassified-count KILLED witness=17 assertion=counts
M18.unknown-exit-word KILLED witness=18 assertion=classes
M18.entry-stamp KILLED witness=exit-stamp assertion=counts
M19.raw62-count KILLED witness=19 assertion=counts
M19.ignore-endpoints KILLED witness=19 assertion=scheduler
M20.raw63-named KILLED witness=20 assertion=classes
M21.point-duration KILLED witness=21 assertion=classes
M21.point-at-exit KILLED witness=21 assertion=counts
M21.omit-row-point KILLED witness=21 assertion=counts
M22.every-raw32 KILLED witness=22 assertion=counts
M23.per-episode KILLED witness=23 assertion=counts
M24.attached-latch-point KILLED witness=24 assertion=counts
M24.substitute-latch-word KILLED witness=24 assertion=classes
M25.drop-orphan-point KILLED witness=25 assertion=counts
M26.complete-bound KILLED witness=26 assertion=counts
M26.consumed-marker KILLED witness=26 assertion=counts
M27.sum-supports KILLED witness=27 assertion=classes
M27.choose-conflicting-word KILLED witness=27 assertion=classes
M28.store-priority KILLED witness=28 assertion=classes
M28.call-priority KILLED witness=28 assertion=classes
M28.restore-remainders KILLED witness=28 assertion=classes
M29.exclude-raw-remainder KILLED witness=29 assertion=classes
M30.counter-snapshots KILLED witness=30 assertion=scheduler
M30.loss-overlay KILLED witness=30 assertion=classes
M31.also-at-start KILLED witness=31 assertion=scheduler
M32.reason3-snapshot KILLED witness=reason3-end assertion=scheduler
M33.sum-mask-lengths KILLED witness=33 assertion=classes
M34.restore-before-loss KILLED witness=34 assertion=classes
M35.keep-named KILLED witness=35 assertion=counts
M35.erase-completion KILLED witness=35 assertion=counts
M35.query-clipped-mask KILLED witness=35 assertion=counts
M36.reconstruct-in-loss KILLED witness=36 assertion=counts
M36.omit-qualification KILLED witness=36 assertion=qualifications
M37.discard-empty-before-W KILLED witness=37 assertion=counts
M37.positive-empty-mask KILLED witness=37 assertion=classes
M38.ignore-hook4-mask KILLED witness=38 assertion=classes
M39.errno-snapshot KILLED witness=39 assertion=scheduler
M39.syscall-snapshot KILLED witness=39 assertion=scheduler
M40.witness-envelope KILLED witness=40 assertion=coverage
M40.scheduler-envelope KILLED witness=40 assertion=coverage
M41.diagnostic-split KILLED witness=41 assertion=scheduler
M42.carry-forward KILLED witness=42 assertion=scheduler
M42.terminal-pre1 KILLED witness=42 assertion=scheduler
M43.omit-retry KILLED witness=43 assertion=scheduler
M43.omit-timeout KILLED witness=43 assertion=scheduler
M44.zero-is-null KILLED witness=44 assertion=scheduler
M44.force-asleep KILLED witness=44 assertion=scheduler
M45.wrap-negative-P KILLED witness=45 assertion=scheduler
M45.clamp-negative-P KILLED witness=45 assertion=scheduler
M45.remove-completion KILLED witness=45 assertion=counts
M46.only-P-monotone KILLED witness=46 assertion=scheduler
M47.clamp-CPU KILLED witness=47 assertion=scheduler
M48.first KILLED witness=48 assertion=scheduler
M48.last KILLED witness=48 assertion=scheduler
M48.minimum KILLED witness=48 assertion=scheduler
M48.maximum KILLED witness=48 assertion=scheduler
M49.agreement-is-conflict KILLED witness=49 assertion=scheduler
M50.outer-endpoints-only KILLED witness=50 assertion=qualifications
M51.absent-is-zero KILLED witness=51 assertion=scheduler
M51.empty-is-unavailable KILLED witness=51 assertion=scheduler
M52.one-pid KILLED witness=52 assertion=scheduler
M52.one-segment KILLED witness=wake-local assertion=scheduler
M52.one-window KILLED witness=52 assertion=scheduler
M53.sum-counters KILLED witness=53 assertion=missing_wake
M53.select-first KILLED witness=53 assertion=missing_wake
M53.select-last KILLED witness=53 assertion=missing_wake
M53.drop-second-reason KILLED witness=53 assertion=scheduler
M54.accept-no-flag16 KILLED witness=54 assertion=status
M54.query-before-refusal KILLED witness=54 assertion=status
M55.query-before-refusal KILLED witness=55 assertion=status
M55.salvage-no-terminal KILLED witness=55 assertion=status
M56.trust-terminal-close KILLED witness=56 assertion=status
M57.default-writer-errors KILLED witness=57 assertion=status
M58.boolean KILLED witness=58 assertion=status
M58.string KILLED witness=58 assertion=status
M58.fraction KILLED witness=58 assertion=status
M58.oversized KILLED witness=oversized-window assertion=status
M58.shape KILLED witness=58 assertion=status
M59.equal-edges KILLED witness=59 assertion=status
M60.swap-reversed KILLED witness=60 assertion=status
M61.combine-cumulative-lifetimes KILLED witness=61 assertion=scheduler
M62.carry-zero-store KILLED witness=62 assertion=counts
M62.allocate-reuse-gap KILLED witness=62 assertion=coverage
M63.binary64-totals KILLED witness=63 assertion=scheduler
M64.binary64-stamps KILLED witness=64 assertion=classes
M64.boundary-overflow KILLED witness=64 assertion=classes
M65.exit-from-zero KILLED witness=65 assertion=coverage
M66.extend-boundary KILLED witness=66 assertion=coverage
M66.post-boundary-count KILLED witness=post-boundary assertion=counts
M67.require-duration KILLED witness=67 assertion=counts
M67.require-envelope-occupation KILLED witness=67 assertion=counts
M68.drop-interior-snapshot KILLED witness=68 assertion=scheduler
M68.invent-query-snapshot KILLED witness=68 assertion=scheduler
M69.uncertainty-before-loss KILLED witness=69 assertion=classes
M69.discard-secondary-reasons KILLED witness=69 assertion=scheduler
M69.double-clipped-length KILLED witness=69 assertion=classes
M70.first67-from-zero KILLED witness=first67-earlier-span assertion=classes
M70.invent-completion KILLED witness=70 assertion=counts
M70.invent-unclassified KILLED witness=70 assertion=counts
M71.thread-hits-as-waits KILLED witness=71 assertion=counts
M71.fabricate-thread-lifetimes KILLED witness=71 assertion=lifetimes
M71.post-stop-diagnostic-evidence KILLED witness=71 assertion=qualifications
M72.label-infers-missing-call KILLED witness=72 assertion=counts
M72.unsupported-correction KILLED witness=72 assertion=scheduler
M73.barrier-end-for-support KILLED witness=73 assertion=counts
M73.barrier-end-for-disposition KILLED witness=73 assertion=counts
M74.closed-address-edge KILLED witness=74 assertion=qualifications
M75.skip-conflicted-adjacency KILLED witness=75 assertion=qualifications
M76.query-local-qualifications KILLED witness=76 assertion=qualifications
M76.lifetime-failure-poisons-local-split KILLED witness=76 assertion=scheduler
M77.omit-reason2-end KILLED witness=reason2-conflict assertion=qualifications
M77.also-at-start KILLED witness=77 assertion=scheduler
M78.masked-named-completion KILLED witness=78 assertion=counts
M78.erase-unattributed-completion KILLED witness=78 assertion=counts
M79.erase-open-word KILLED witness=79 assertion=classes
M79.open-is-named KILLED witness=79 assertion=classes
M79.publish-open-split KILLED witness=79 assertion=scheduler
M79.complete-open KILLED witness=79 assertion=counts
M80.publish-CPU-alone KILLED witness=80 assertion=scheduler
M81.omit-pre67-support KILLED witness=81 assertion=classes
M81.use-unsequenced-witness KILLED witness=81 assertion=classes
M82.store-before-barrier KILLED witness=82 assertion=counts
M82.discard-empty-hook4 KILLED witness=82 assertion=counts
M83.guess-flag256-word KILLED witness=83 assertion=classes
M83.open-over-conflict KILLED witness=83 assertion=classes
M84.open-over-start-unknown KILLED witness=84 assertion=classes
M84.omit-open-disposition KILLED witness=84 assertion=counts
M85.independent-lifetime-only KILLED witness=85 assertion=counts
M85.all-on-one-word KILLED witness=85 assertion=counts
M85.one-completion-per-word KILLED witness=85 assertion=counts
M86.zero-support-inside-mask KILLED witness=86 assertion=counts
M87.require-W-for-raw-conflict KILLED witness=87 assertion=classes
M88.preceding-span-start KILLED witness=88 assertion=classes
M89.bounded-over-conflict KILLED witness=89 assertion=classes
M89.erase-unanimous-word KILLED witness=89 assertion=classes
M89.sum-overlapping-supports KILLED witness=89 assertion=classes
M90.start-unknown-over-loss KILLED witness=90 assertion=classes
M90.loss-is-end-bound KILLED witness=90 assertion=classes
M91.mutate-stream-runtime KILLED witness=2 assertion=input_unchanged complete_JSON=identical
M91.mutate-waits-runtime KILLED witness=2 assertion=input_unchanged complete_JSON=identical
M61.delivery-order NOT_EXPRESSED: The adapter supplies S-resolved lifetime records and W observations. It has no physical delivery positions; its cursor ordinals are canonical within a lifetime. P3 does not assign raw records across lifetime groups. A delivery-order assignment mutant belongs to S; an upstream admission failure would not be an accounting kill. M61.combine-cumulative-lifetimes separately tests P3 isolation.
AM_RETAINED ids=91 alternatives=170 semantic_kills=169 not_expressed=1 survived=0 invalid=0 stored_rebuild_resume_replay_query=PASS elapsed_seconds=318.457 load_start=(7.94140625, 6.50048828125, 5.82373046875) load_end=(7.67431640625, 7.46826171875, 6.47314453125)
APPEND_REGRESSIONS packets=11 kinds={"APPEND_WORK": 1, "B1": 6, "B2": 2, "B3": 1, "EXIT_CONFLICT": 1} differences=0
RANDOM_APPEND_PROGRESS histories=100 transitions=1200
RANDOM_APPEND_PROGRESS histories=200 transitions=2463
RANDOM_APPEND_PROGRESS histories=300 transitions=3679
RANDOM_APPEND_PROGRESS histories=400 transitions=4879
RANDOM_APPEND_PROGRESS histories=500 transitions=6116
RANDOM_APPEND_PROGRESS histories=600 transitions=7351
RANDOM_APPEND histories=600 seed=202612026 transitions=7351 differences=0 hash=69c8ea5f17b1e5c6e815f8fecfe7898b6d29a43f9ea4322c373375b4e7168aa5 corpus_hash=c0981950d000d9fda0b88f8e5afbeb41ef97d6c963caf0b0caddd4333936ba78 routes={"NEEDS_BATCH": 2194, "READY": 5157}
RANDOM_EPISODES {"call": 523, "call0": 403, "call22": 202, "callstore": 417, "cont": 183, "exit": 366, "exit_after_callstore": 58, "exit_after_hook4": 62, "exit_after_k61": 65, "exit_after_none": 122, "exit_after_store": 59, "hook1": 127, "hook4": 521, "k61": 253, "overlap": 73, "p32": 276, "raw62": 171, "raw63": 126, "retry": 197, "snap": 225, "store": 649, "store0": 267}
RANDOM_CONTEXT {"empty_moves": 3231, "jumps_ge_60s": 64, "lands_on_next_stamp": 1502, "max_chain": 4}
RANDOM_SKIPPED {}
RANDOM_RANGE_REFERENCE PASS transitions=7351 selection=independent_W_A_objects values=exact_fresh_B_bytes
RANDOM_LIVE_REFERENCE PASS transitions=7351 summaries_and_segments=cumulative_and_trailing after=EVERY_APPEND oracle=independent_F
RANDOM_APPEND_ROUTE PASS ordinary_B=0 mandatory_B=retained
RANDOM_APPEND_WORK_WORST {"bound": 2688, "d": 3, "departures": [], "family": "random", "label": "work_fragment_521:2", "n": 6, "reason": "incremental", "route": "READY", "rows": 26842464257, "t": 3, "work": [1866, 49, 0, 3, 13, 534, 0]}
RANDOM_DEFECT_CONTROL B1 KILLED assertion=completed_waits_category witness=random:202612026:7:12 execution=OK source=random_composition fresh_B_and_independent=equal
RANDOM_DEFECT_CONTROL B2 KILLED assertion=extended_segment_end witness=random:202612026:1:6 execution=OK source=random_composition fresh_B_and_independent=equal
RANDOM_DEFECT_CONTROL B3 KILLED assertion=independent_F_live_summary_pending_and_labels witness=random:202612026:422:1 execution=OK source=random_composition fresh_B_and_independent=equal
CONTROL-append-write-fragments KILLED assertion=APPEND_WORK witness=work_fragment_521:2 work=2706 bound=2688 complete_objects=equal
RANDOM_RANGE_CONTROL KILLED assertion=independent_dependency_closure witness=random:202612026:20:7 execution=OK complete_W_A_and_figures=equal shared_B_omission=true
FRONTIER_SUPPLEMENT histories=44 transitions=155 complete_B_and_independent=equal route_and_work=PASS
FRONTIER-W R06 KILLED assertion=zero-call-is-point witness=random:202612026:245:1 discarded_execution_probes=0 elapsed_seconds=17.324 load_start=(4.11181640625, 5.53515625, 5.8740234375) load_end=(4.0185546875, 5.443359375, 5.83447265625)
FRONTIER-W R07 KILLED assertion=retain-unique-failure-after-second-user witness=frontier:failure_multiplicities:1:0 discarded_execution_probes=0 elapsed_seconds=7.855 load_start=(4.0185546875, 5.443359375, 5.83447265625) load_end=(4.09521484375, 5.41162109375, 5.818359375)
FRONTIER-W R08 KILLED assertion=discard-raw-read-anchor witness=frontier:raw-anchor-joint:0:0 discarded_execution_probes=0 elapsed_seconds=5.58 load_start=(4.09521484375, 5.41162109375, 5.818359375) load_end=(5.04833984375, 5.58740234375, 5.8779296875)
FRONTIER-W R09 KILLED assertion=tighten-bounded-end-to-entry witness=frontier:continuation_triples:1:0 discarded_execution_probes=0 elapsed_seconds=5.342 load_start=(5.04833984375, 5.58740234375, 5.8779296875) load_end=(4.96435546875, 5.56103515625, 5.86669921875)
FRONTIER-W R10 KILLED assertion=stop-is-observed-return witness=95-failure-two-outcomes source=actual-finish-anchor
FRONTIER-W R11 KILLED assertion=forget-retained-episode-identity witness=frontier:known-retry:0:1 discarded_execution_probes=0 elapsed_seconds=5.386 load_start=(4.806640625, 5.51806640625, 5.849609375) load_end=(4.66162109375, 5.47607421875, 5.83251953125)
FRONTIER-W R12 KILLED assertion=discard-retry-source witness=frontier:retries:1:0 discarded_execution_probes=0 elapsed_seconds=5.326 load_start=(4.66162109375, 5.47607421875, 5.83251953125) load_end=(4.6083984375, 5.451171875, 5.82177734375)
FRONTIER-W R13 KILLED assertion=ignore-transparent-predecessor witness=frontier:transparent-predecessor:0:0 discarded_execution_probes=0 elapsed_seconds=5.387 load_start=(4.6083984375, 5.451171875, 5.82177734375) load_end=(4.4794921875, 5.41015625, 5.80517578125)
FRONTIER-W R14 KILLED assertion=approximate-continuation-word witness=frontier:mismatched-triple:0:0 discarded_execution_probes=0 elapsed_seconds=5.308 load_start=(4.4794921875, 5.41015625, 5.80517578125) load_end=(4.52099609375, 5.4033203125, 5.80029296875)
FRONTIER-W R15 KILLED assertion=discard-first-store-anchor witness=frontier:latest_read_ties:0:0 discarded_execution_probes=0 elapsed_seconds=5.385 load_start=(4.52099609375, 5.4033203125, 5.80029296875) load_end=(5.19970703125, 5.529296875, 5.84228515625)
FRONTIER-W R16 KILLED assertion=discard-closing-store-source witness=frontier:latest_read_ties:0:1 discarded_execution_probes=0 elapsed_seconds=5.349 load_start=(5.19970703125, 5.529296875, 5.84228515625) load_end=(5.0234375, 5.4873046875, 5.8251953125)
FRONTIER-W R17 KILLED assertion=ignore-exit-interruption witness=random:202612026:29:0 discarded_execution_probes=0 elapsed_seconds=18.096 load_start=(5.0234375, 5.4873046875, 5.8251953125) load_end=(4.58447265625, 5.357421875, 5.7705078125)
FRONTIER-W R18 KILLED assertion=skip-kind61-batch-dependency witness=frontier:store_closure_at_h:0:2 discarded_execution_probes=0 elapsed_seconds=5.555 load_start=(4.58447265625, 5.357421875, 5.7705078125) load_end=(4.45751953125, 5.31787109375, 5.75390625)
FRONTIER-W R19 KILLED assertion=ignore-open-store-overlap witness=random:202612026:157:0 discarded_execution_probes=0 elapsed_seconds=16.464 load_start=(4.45751953125, 5.31787109375, 5.75390625) load_end=(4.638671875, 5.31787109375, 5.74560546875)
FRONTIER-W R20 KILLED assertion=omit-symmetric-overlap-qualification witness=frontier:same-batch-overlap:0:0 discarded_execution_probes=0 elapsed_seconds=5.374 load_start=(4.638671875, 5.31787109375, 5.74560546875) load_end=(4.50732421875, 5.279296875, 5.7294921875)
FRONTIER-W R21 KILLED assertion=ignore-accounting-only-67 witness=frontier:masks_67:0:1 discarded_execution_probes=0 elapsed_seconds=11.812 load_start=(4.50732421875, 5.279296875, 5.7294921875) load_end=(4.40625, 5.21630859375, 5.69873046875)
FRONTIER-W R22 KILLED assertion=freeze-silent-stop-view witness=frontier:silent-stop:0:0 discarded_execution_probes=0 elapsed_seconds=5.352 load_start=(4.40625, 5.21630859375, 5.69873046875) load_end=(4.29345703125, 5.17919921875, 5.6826171875)
FRONTIER-A R05 KILLED assertion=freeze-envelope-end witness=frontier:silent_context_changes:0:0 discarded_execution_probes=124 elapsed_seconds=13.085 load_start=(4.29345703125, 5.17919921875, 5.6826171875) load_end=(4.39404296875, 5.15380859375, 5.6640625)
FRONTIER-A R06 KILLED assertion=discard-exterior-query-duration witness=frontier:failure_multiplicities:0:0 discarded_execution_probes=0 elapsed_seconds=5.318 load_start=(4.39404296875, 5.15380859375, 5.6640625) load_end=(4.6025390625, 5.18408203125, 5.671875)
FRONTIER-A R07 KILLED assertion=forget-67-predecessor-support witness=frontier:masks_67:0:1 discarded_execution_probes=0 elapsed_seconds=11.927 load_start=(4.6025390625, 5.18408203125, 5.671875) load_end=(4.8232421875, 5.21044921875, 5.6748046875)
FRONTIER-A R08 KILLED assertion=keep-hook4-mask-open-after-store witness=frontier:hook4_closures:0:2 discarded_execution_probes=0 elapsed_seconds=6.818 load_start=(4.8232421875, 5.21044921875, 5.6748046875) load_end=(4.7568359375, 5.18994140625, 5.66455078125)
FRONTIER-A R09 KILLED assertion=repartition-only-suffix-of-changed-support witness=frontier:same_word_provenance:0:3 discarded_execution_probes=0 elapsed_seconds=13.102 load_start=(4.7568359375, 5.18994140625, 5.66455078125) load_end=(4.52734375, 5.115234375, 5.62939453125)
FRONTIER-A R10 KILLED assertion=retain-old-h-evidence-boundary witness=frontier:old-h-scheduler:0:1 discarded_execution_probes=0 elapsed_seconds=5.371 load_start=(4.52734375, 5.115234375, 5.62939453125) load_end=(4.48486328125, 5.0966796875, 5.61962890625)
FRONTIER-A R11 KILLED assertion=deduplicate-snapshot-by-stamp witness=frontier:snapshot_ambiguity:0:0 discarded_execution_probes=0 elapsed_seconds=8.268 load_start=(4.48486328125, 5.0966796875, 5.61962890625) load_end=(4.32958984375, 5.04345703125, 5.59423828125)
FRONTIER-A R12 KILLED assertion=lose-wake-context witness=frontier:failure_multiplicities:0:0 discarded_execution_probes=0 elapsed_seconds=5.323 load_start=(4.32958984375, 5.04345703125, 5.59423828125) load_end=(4.943359375, 5.15869140625, 5.63134765625)
FRONTIER-A R13 KILLED assertion=forget-conflicted-adjacency witness=random:202612026:414:1 discarded_execution_probes=0 elapsed_seconds=75.116 load_start=(4.943359375, 5.15869140625, 5.63134765625) load_end=(4.9736328125, 5.16748046875, 5.59521484375)
FRONTIER-A R14 KILLED assertion=lose-Sc-band-update witness=frontier:Sc-only-advance:0:0 discarded_execution_probes=0 elapsed_seconds=5.598 load_start=(4.9736328125, 5.16748046875, 5.59521484375) load_end=(4.8154296875, 5.13134765625, 5.57958984375)
FRONTIER-A R15 KILLED assertion=omit-new-aggregate-contributions witness=frontier:new-qualification:0:0 discarded_execution_probes=0 elapsed_seconds=5.688 load_start=(4.8154296875, 5.13134765625, 5.57958984375) load_end=(4.669921875, 5.095703125, 5.564453125)
FRONTIER-A R16 KILLED assertion=omit-crossing-query-segment witness=frontier:failure_multiplicities:0:0 discarded_execution_probes=0 elapsed_seconds=5.314 load_start=(4.669921875, 5.095703125, 5.564453125) load_end=(4.6162109375, 5.0771484375, 5.55517578125)
FRONTIER-A R17 KILLED assertion=ignore-original-mask-for-completion witness=random:202612026:26:0 discarded_execution_probes=0 elapsed_seconds=16.941 load_start=(4.6162109375, 5.0771484375, 5.55517578125) load_end=(4.5400390625, 5.03955078125, 5.533203125)
FRONTIER-A R18 KILLED assertion=discard-point_events witness=frontier:mismatched-triple:0:0 discarded_execution_probes=0 elapsed_seconds=5.36 load_start=(4.5400390625, 5.03955078125, 5.533203125) load_end=(4.41650390625, 5.00537109375, 5.51806640625)
FRONTIER-A R19 KILLED assertion=discard-unclassified_calls witness=frontier:retries:1:0 discarded_execution_probes=0 elapsed_seconds=5.449 load_start=(4.41650390625, 5.00537109375, 5.51806640625) load_end=(4.2783203125, 4.955078125, 5.49365234375)
FRONTIER-A R20 KILLED assertion=move-interruption-disposition-to-current-stop witness=frontier:barrier-disposition:0:1 discarded_execution_probes=0 elapsed_seconds=5.381 load_start=(4.2783203125, 4.955078125, 5.49365234375) load_end=(4.255859375, 4.93896484375, 5.48486328125)
FRONTIER-A R21 KILLED assertion=include-count-at-h-in-final witness=frontier:failure_multiplicities:0:0 discarded_execution_probes=0 elapsed_seconds=5.258 load_start=(4.255859375, 4.93896484375, 5.48486328125) load_end=(4.1552734375, 4.90673828125, 5.47021484375)
FRONTIER-A R22 KILLED assertion=retain-stale-qualification-catalog witness=frontier:new-qualification:0:0 discarded_execution_probes=0 elapsed_seconds=5.251 load_start=(4.1552734375, 4.90673828125, 5.47021484375) load_end=(4.0625, 4.875, 5.45556640625)
FRONTIER_EDIT_RESULTS [["W R06", "KILLED"], ["W R07", "KILLED"], ["W R08", "KILLED"], ["W R09", "KILLED"], ["W R10", "KILLED"], ["W R11", "KILLED"], ["W R12", "KILLED"], ["W R13", "KILLED"], ["W R14", "KILLED"], ["W R15", "KILLED"], ["W R16", "KILLED"], ["W R17", "KILLED"], ["W R18", "KILLED"], ["W R19", "KILLED"], ["W R20", "KILLED"], ["W R21", "KILLED"], ["W R22", "KILLED"], ["A R05", "KILLED"], ["A R06", "KILLED"], ["A R07", "KILLED"], ["A R08", "KILLED"], ["A R09", "KILLED"], ["A R10", "KILLED"], ["A R11", "KILLED"], ["A R12", "KILLED"], ["A R13", "KILLED"], ["A R14", "KILLED"], ["A R15", "KILLED"], ["A R16", "KILLED"], ["A R17", "KILLED"], ["A R18", "KILLED"], ["A R19", "KILLED"], ["A R20", "KILLED"], ["A R21", "KILLED"], ["A R22", "KILLED"]]
FRONTIER_MUTANTS killed=35 survived=0 invalid=0
PRODUCT-stale-closed-fragment KILLED assertion=stale-closed-fragment witness=frontier:unknown-start-loss:0:1 discarded_execution_probes=0 elapsed_seconds=5.376 load_start=(4.0625, 4.875, 5.45556640625) load_end=(3.97705078125, 4.84375, 5.44091796875)
PRODUCT-retained-old-h KILLED assertion=retained-old-h witness=frontier:old-h-scheduler:0:1 discarded_execution_probes=0 elapsed_seconds=5.407 load_start=(3.97705078125, 4.84375, 5.44091796875) load_end=(3.8984375, 4.81298828125, 5.42626953125)
PRODUCT-stale-count-cause-after-B KILLED assertion=stale-count-cause-after-B witness=frontier:unknown-start-loss:0:1 discarded_execution_probes=0 elapsed_seconds=5.423 load_start=(3.8984375, 4.81298828125, 5.42626953125) load_end=(3.986328125, 4.81591796875, 5.42333984375)
PRODUCT-query-limited-comparison KILLED assertion=query-limited-comparison witness=frontier:observed-start-loss:0:2 discarded_execution_probes=0 elapsed_seconds=5.466 load_start=(3.986328125, 4.81591796875, 5.42333984375) load_end=(3.9873046875, 4.80224609375, 5.41455078125)
PRODUCT-stale-generation-accumulator KILLED assertion=stale-generation-accumulator witness=frontier:mismatched-triple:0:0 discarded_execution_probes=0 elapsed_seconds=5.309 load_start=(3.9873046875, 4.80224609375, 5.41455078125) load_end=(3.908203125, 4.77197265625, 5.400390625)
BUDGET_STOP wrapper_interrupted=true qualification=PARTIAL UTC=2026-12-04T06:34:32+00:00 elapsed_from_log_creation_seconds=2862.044 load_at_observation=(3.49365234375, 4.4912109375, 5.2509765625) complete_RUN_and_full_hash=absent
```
<!-- sixth-full-partial-end -->

<!-- sixth-final-evidence-begin -->
## Sixth-continuation evidence after catalog bulk initialization

These commands use the catalog-bulk implementation, strict C11 warnings,
ASan/UBSan, seed 202612026 and runtime RIG_ARGS from the brief. The final
tape-read error guard has a separate failure-matrix recheck, labelled below, along with fresh B-cost measurements.
Commands without that label preceded the error-only guard. `clang` and
`gcc-16` designate clang and the required Homebrew gcc-16 executable. No timing
is an assertion. Counter-overrun lines inside planted-control runs precede
their intended KILLED decisions; they are not positive samples.
The shared command prefix is `PYENV_VERSION=3.11.7 CC=<compiler>
CFLAGS='-std=c11 -Wall -Wextra -Werror -pedantic
-fsanitize=address,undefined -fno-omit-frame-pointer'
python3 -B tests/test_pipeline_p6.py`.

<details>
<summary>clang: --self-test (explicit capture connection cleanup) RIG_ARGS — exit 0</summary>

```console
SELF_FRONTIER unrelated_fields_identity_and_refusal=rejected intended_kind=detected PASS
SELF_FULL_WORK name=replay-one-over rejected=PASS
SELF_FULL_WORK name=audit-one-over rejected=PASS
SELF_FULL_WORK name=missing-output-charge rejected=PASS
SELF_B_DESCRIPTORS per_replacement_one_over=rejected spare_later_budget=ignored PASS
SELF_B_PHYSICAL_DESCRIPTORS one_over=rejected spare_later_budget=ignored PASS
SELF_B_WORK one_over=rejected PASS
SELF_B_COST gate=B_DESCRIPTORS one_over=rejected PASS
SELF_B_COST gate=B_WORK one_over=rejected PASS
SELF_B_COST gate=B_COST missing_instrumentation=rejected PASS
SELF_FOOTPRINT separate_raw_and_observation_identity unchanged_t=0 changed_t=1 PASS
SELF_SEMANTIC name=survivor classification=1 PASS
SELF_SEMANTIC name=crash classification=2 PASS
SELF_SEMANTIC name=unreached classification=2 PASS
SELF_SEMANTIC name=other-request classification=2 PASS
SELF_SEMANTIC name=wrong-baseline classification=2 PASS
SELF_SEMANTIC name=unrelated classification=2 PASS
SELF_CONTROL name=survivor classification=1 PASS
SELF_CONTROL name=crash classification=2 PASS
SELF_CONTROL name=upstream-rejection classification=2 PASS
SELF_CONTROL name=unreachable classification=2 PASS
SELF_CONTROL name=another-request-reach classification=2 PASS
SELF_CONTROL name=unrelated-numerical-difference classification=2 PASS
SELF_CONTROL name=unrelated-resource-assertion classification=2 PASS
SELF_COMPARATOR name=bool-int rejected=PASS
SELF_COMPARATOR name=float-int rejected=PASS
SELF_COMPARATOR name=missing-field rejected=PASS
SELF_COMPARATOR name=array-order rejected=PASS
SELF_OLD_NEW missing_family=rejected PASS
SELF_OLD_NEW missing_generated_input=rejected PASS
SELF_TEST PASS scope=production_counter_decisions_typed_comparator_and_migration_inventory
TIMING elapsed_seconds=0.067 load_start=(25.63427734375, 36.79736328125, 25.12939453125) load_end=(25.63427734375, 36.79736328125, 25.12939453125)
RUN self-current exit=0 elapsed_seconds=0.405 load_start=(25.63427734375, 36.79736328125, 25.12939453125) load_end=(25.63427734375, 36.79736328125, 25.12939453125)
```

</details>

<details>
<summary>gcc-16: --contract-accounting (tape-read guard) RIG_ARGS — exit 0</summary>

```console
M01.fields KILLED witness=1 assertion=schema
M01.no-answer KILLED witness=1 assertion=schema
M02.right-inclusive KILLED witness=2 assertion=counts
M02.left-exclusive KILLED witness=2 assertion=counts
M02.apportion KILLED witness=2 assertion=scheduler
M03.closing-values KILLED witness=3 assertion=scheduler
M04.bridge-gap KILLED witness=4 assertion=classes
M04.omit-outside KILLED witness=4 assertion=classes
M05.earlier-zero KILLED witness=5 assertion=classes
M06.invent-start KILLED witness=6 assertion=classes
M06.drop-subrow-word KILLED witness=6 assertion=classes
M07.lexical KILLED witness=lexical assertion=classes
M07.merge-counts KILLED witness=7 assertion=counts
M08.redundant-completion KILLED witness=8 assertion=counts
M08.discard-boundary KILLED witness=8 assertion=scheduler
M09.exit-as-close KILLED witness=9 assertion=counts
M09.publish-bounded KILLED witness=9 assertion=scheduler
M10.complete-at-stop KILLED witness=10 assertion=counts
M11.bound-as-return KILLED witness=11 assertion=counts
M11.named-bound KILLED witness=11 assertion=classes
M12.double-disposition KILLED witness=12 assertion=counts
M13.require-predecessor KILLED witness=13 assertion=coverage
M13.erase-known-word KILLED witness=13 assertion=classes
M14.named-file-endpoints KILLED witness=14 assertion=classes
M15.ignore-ownership-occupation KILLED witness=15 assertion=classes
M15.ignore-ownership-count KILLED witness=15 assertion=counts
M16.word-zero KILLED witness=16 assertion=classes
M16.outside KILLED witness=16 assertion=classes
M17.exclude-uncertainty KILLED witness=17 assertion=classes
M17.drop-unclassified-count KILLED witness=17 assertion=counts
M18.unknown-exit-word KILLED witness=18 assertion=classes
M18.entry-stamp KILLED witness=exit-stamp assertion=counts
M19.raw62-count KILLED witness=19 assertion=counts
M19.ignore-endpoints KILLED witness=19 assertion=scheduler
M20.raw63-named KILLED witness=20 assertion=classes
M21.point-duration KILLED witness=21 assertion=classes
M21.point-at-exit KILLED witness=21 assertion=counts
M21.omit-row-point KILLED witness=21 assertion=counts
M22.every-raw32 KILLED witness=22 assertion=counts
M23.per-episode KILLED witness=23 assertion=counts
M24.attached-latch-point KILLED witness=24 assertion=counts
M24.substitute-latch-word KILLED witness=24 assertion=classes
M25.drop-orphan-point KILLED witness=25 assertion=counts
M26.complete-bound KILLED witness=26 assertion=counts
M26.consumed-marker KILLED witness=26 assertion=counts
M27.sum-supports KILLED witness=27 assertion=classes
M27.choose-conflicting-word KILLED witness=27 assertion=classes
M28.store-priority KILLED witness=28 assertion=classes
M28.call-priority KILLED witness=28 assertion=classes
M28.restore-remainders KILLED witness=28 assertion=classes
M29.exclude-raw-remainder KILLED witness=29 assertion=classes
M30.counter-snapshots KILLED witness=30 assertion=scheduler
M30.loss-overlay KILLED witness=30 assertion=classes
M31.also-at-start KILLED witness=31 assertion=scheduler
M32.reason3-snapshot KILLED witness=reason3-end assertion=scheduler
M33.sum-mask-lengths KILLED witness=33 assertion=classes
M34.restore-before-loss KILLED witness=34 assertion=classes
M35.keep-named KILLED witness=35 assertion=counts
M35.erase-completion KILLED witness=35 assertion=counts
M35.query-clipped-mask KILLED witness=35 assertion=counts
M36.reconstruct-in-loss KILLED witness=36 assertion=counts
M36.omit-qualification KILLED witness=36 assertion=qualifications
M37.discard-empty-before-W KILLED witness=37 assertion=counts
M37.positive-empty-mask KILLED witness=37 assertion=classes
M38.ignore-hook4-mask KILLED witness=38 assertion=classes
M39.errno-snapshot KILLED witness=39 assertion=scheduler
M39.syscall-snapshot KILLED witness=39 assertion=scheduler
M40.witness-envelope KILLED witness=40 assertion=coverage
M40.scheduler-envelope KILLED witness=40 assertion=coverage
M41.diagnostic-split KILLED witness=41 assertion=scheduler
M42.carry-forward KILLED witness=42 assertion=scheduler
M42.terminal-pre1 KILLED witness=42 assertion=scheduler
M43.omit-retry KILLED witness=43 assertion=scheduler
M43.omit-timeout KILLED witness=43 assertion=scheduler
M44.zero-is-null KILLED witness=44 assertion=scheduler
M44.force-asleep KILLED witness=44 assertion=scheduler
M45.wrap-negative-P KILLED witness=45 assertion=scheduler
M45.clamp-negative-P KILLED witness=45 assertion=scheduler
M45.remove-completion KILLED witness=45 assertion=counts
M46.only-P-monotone KILLED witness=46 assertion=scheduler
M47.clamp-CPU KILLED witness=47 assertion=scheduler
M48.first KILLED witness=48 assertion=scheduler
M48.last KILLED witness=48 assertion=scheduler
M48.minimum KILLED witness=48 assertion=scheduler
M48.maximum KILLED witness=48 assertion=scheduler
M49.agreement-is-conflict KILLED witness=49 assertion=scheduler
M50.outer-endpoints-only KILLED witness=50 assertion=qualifications
M51.absent-is-zero KILLED witness=51 assertion=scheduler
M51.empty-is-unavailable KILLED witness=51 assertion=scheduler
M52.one-pid KILLED witness=52 assertion=scheduler
M52.one-segment KILLED witness=wake-local assertion=scheduler
M52.one-window KILLED witness=52 assertion=scheduler
M53.sum-counters KILLED witness=53 assertion=missing_wake
M53.select-first KILLED witness=53 assertion=missing_wake
M53.select-last KILLED witness=53 assertion=missing_wake
M53.drop-second-reason KILLED witness=53 assertion=scheduler
M54.accept-no-flag16 KILLED witness=54 assertion=status
M54.query-before-refusal KILLED witness=54 assertion=status
M55.query-before-refusal KILLED witness=55 assertion=status
M55.salvage-no-terminal KILLED witness=55 assertion=status
M56.trust-terminal-close KILLED witness=56 assertion=status
M57.default-writer-errors KILLED witness=57 assertion=status
M58.boolean KILLED witness=58 assertion=status
M58.string KILLED witness=58 assertion=status
M58.fraction KILLED witness=58 assertion=status
M58.oversized KILLED witness=oversized-window assertion=status
M58.shape KILLED witness=58 assertion=status
M59.equal-edges KILLED witness=59 assertion=status
M60.swap-reversed KILLED witness=60 assertion=status
M61.combine-cumulative-lifetimes KILLED witness=61 assertion=scheduler
M62.carry-zero-store KILLED witness=62 assertion=counts
M62.allocate-reuse-gap KILLED witness=62 assertion=coverage
M63.binary64-totals KILLED witness=63 assertion=scheduler
M64.binary64-stamps KILLED witness=64 assertion=classes
M64.boundary-overflow KILLED witness=64 assertion=classes
M65.exit-from-zero KILLED witness=65 assertion=coverage
M66.extend-boundary KILLED witness=66 assertion=coverage
M66.post-boundary-count KILLED witness=post-boundary assertion=counts
M67.require-duration KILLED witness=67 assertion=counts
M67.require-envelope-occupation KILLED witness=67 assertion=counts
M68.drop-interior-snapshot KILLED witness=68 assertion=scheduler
M68.invent-query-snapshot KILLED witness=68 assertion=scheduler
M69.uncertainty-before-loss KILLED witness=69 assertion=classes
M69.discard-secondary-reasons KILLED witness=69 assertion=scheduler
M69.double-clipped-length KILLED witness=69 assertion=classes
M70.first67-from-zero KILLED witness=first67-earlier-span assertion=classes
M70.invent-completion KILLED witness=70 assertion=counts
M70.invent-unclassified KILLED witness=70 assertion=counts
M71.thread-hits-as-waits KILLED witness=71 assertion=counts
M71.fabricate-thread-lifetimes KILLED witness=71 assertion=lifetimes
M71.post-stop-diagnostic-evidence KILLED witness=71 assertion=qualifications
M72.label-infers-missing-call KILLED witness=72 assertion=counts
M72.unsupported-correction KILLED witness=72 assertion=scheduler
M73.barrier-end-for-support KILLED witness=73 assertion=counts
M73.barrier-end-for-disposition KILLED witness=73 assertion=counts
M74.closed-address-edge KILLED witness=74 assertion=qualifications
M75.skip-conflicted-adjacency KILLED witness=75 assertion=qualifications
M76.query-local-qualifications KILLED witness=76 assertion=qualifications
M76.lifetime-failure-poisons-local-split KILLED witness=76 assertion=scheduler
M77.omit-reason2-end KILLED witness=reason2-conflict assertion=qualifications
M77.also-at-start KILLED witness=77 assertion=scheduler
M78.masked-named-completion KILLED witness=78 assertion=counts
M78.erase-unattributed-completion KILLED witness=78 assertion=counts
M79.erase-open-word KILLED witness=79 assertion=classes
M79.open-is-named KILLED witness=79 assertion=classes
M79.publish-open-split KILLED witness=79 assertion=scheduler
M79.complete-open KILLED witness=79 assertion=counts
M80.publish-CPU-alone KILLED witness=80 assertion=scheduler
M81.omit-pre67-support KILLED witness=81 assertion=classes
M81.use-unsequenced-witness KILLED witness=81 assertion=classes
M82.store-before-barrier KILLED witness=82 assertion=counts
M82.discard-empty-hook4 KILLED witness=82 assertion=counts
M83.guess-flag256-word KILLED witness=83 assertion=classes
M83.open-over-conflict KILLED witness=83 assertion=classes
M84.open-over-start-unknown KILLED witness=84 assertion=classes
M84.omit-open-disposition KILLED witness=84 assertion=counts
M85.independent-lifetime-only KILLED witness=85 assertion=counts
M85.all-on-one-word KILLED witness=85 assertion=counts
M85.one-completion-per-word KILLED witness=85 assertion=counts
M86.zero-support-inside-mask KILLED witness=86 assertion=counts
M87.require-W-for-raw-conflict KILLED witness=87 assertion=classes
M88.preceding-span-start KILLED witness=88 assertion=classes
M89.bounded-over-conflict KILLED witness=89 assertion=classes
M89.erase-unanimous-word KILLED witness=89 assertion=classes
M89.sum-overlapping-supports KILLED witness=89 assertion=classes
M90.start-unknown-over-loss KILLED witness=90 assertion=classes
M90.loss-is-end-bound KILLED witness=90 assertion=classes
M91.mutate-stream-runtime KILLED witness=2 assertion=input_unchanged complete_JSON=identical
M91.mutate-waits-runtime KILLED witness=2 assertion=input_unchanged complete_JSON=identical
M61.delivery-order NOT_EXPRESSED: The adapter supplies S-resolved lifetime records and W observations. It has no physical delivery positions; its cursor ordinals are canonical within a lifetime. P3 does not assign raw records across lifetime groups. A delivery-order assignment mutant belongs to S; an upstream admission failure would not be an accounting kill. M61.combine-cumulative-lifetimes separately tests P3 isolation.
AM_RETAINED ids=91 alternatives=170 semantic_kills=169 not_expressed=1 survived=0 invalid=0 stored_rebuild_resume_replay_query=PASS elapsed_seconds=1974.478 load_start=(7.38671875, 6.998046875, 9.04296875) load_end=(12.4501953125, 22.19384765625, 29.1826171875)
TIMING elapsed_seconds=2002.077 load_start=(5.77099609375, 6.71435546875, 9.00927734375) load_end=(12.4501953125, 22.19384765625, 29.1826171875)
RUN am-guard-gcc exit=0 elapsed_seconds=2002.332 load_start=(5.77099609375, 6.71435546875, 9.00927734375) load_end=(12.4501953125, 22.19384765625, 29.1826171875)
```

</details>

<details>
<summary>clang: --contract-accounting (tape-read guard) RIG_ARGS — exit 0</summary>

```console
M01.fields KILLED witness=1 assertion=schema
M01.no-answer KILLED witness=1 assertion=schema
M02.right-inclusive KILLED witness=2 assertion=counts
M02.left-exclusive KILLED witness=2 assertion=counts
M02.apportion KILLED witness=2 assertion=scheduler
M03.closing-values KILLED witness=3 assertion=scheduler
M04.bridge-gap KILLED witness=4 assertion=classes
M04.omit-outside KILLED witness=4 assertion=classes
M05.earlier-zero KILLED witness=5 assertion=classes
M06.invent-start KILLED witness=6 assertion=classes
M06.drop-subrow-word KILLED witness=6 assertion=classes
M07.lexical KILLED witness=lexical assertion=classes
M07.merge-counts KILLED witness=7 assertion=counts
M08.redundant-completion KILLED witness=8 assertion=counts
M08.discard-boundary KILLED witness=8 assertion=scheduler
M09.exit-as-close KILLED witness=9 assertion=counts
M09.publish-bounded KILLED witness=9 assertion=scheduler
M10.complete-at-stop KILLED witness=10 assertion=counts
M11.bound-as-return KILLED witness=11 assertion=counts
M11.named-bound KILLED witness=11 assertion=classes
M12.double-disposition KILLED witness=12 assertion=counts
M13.require-predecessor KILLED witness=13 assertion=coverage
M13.erase-known-word KILLED witness=13 assertion=classes
M14.named-file-endpoints KILLED witness=14 assertion=classes
M15.ignore-ownership-occupation KILLED witness=15 assertion=classes
M15.ignore-ownership-count KILLED witness=15 assertion=counts
M16.word-zero KILLED witness=16 assertion=classes
M16.outside KILLED witness=16 assertion=classes
M17.exclude-uncertainty KILLED witness=17 assertion=classes
M17.drop-unclassified-count KILLED witness=17 assertion=counts
M18.unknown-exit-word KILLED witness=18 assertion=classes
M18.entry-stamp KILLED witness=exit-stamp assertion=counts
M19.raw62-count KILLED witness=19 assertion=counts
M19.ignore-endpoints KILLED witness=19 assertion=scheduler
M20.raw63-named KILLED witness=20 assertion=classes
M21.point-duration KILLED witness=21 assertion=classes
M21.point-at-exit KILLED witness=21 assertion=counts
M21.omit-row-point KILLED witness=21 assertion=counts
M22.every-raw32 KILLED witness=22 assertion=counts
M23.per-episode KILLED witness=23 assertion=counts
M24.attached-latch-point KILLED witness=24 assertion=counts
M24.substitute-latch-word KILLED witness=24 assertion=classes
M25.drop-orphan-point KILLED witness=25 assertion=counts
M26.complete-bound KILLED witness=26 assertion=counts
M26.consumed-marker KILLED witness=26 assertion=counts
M27.sum-supports KILLED witness=27 assertion=classes
M27.choose-conflicting-word KILLED witness=27 assertion=classes
M28.store-priority KILLED witness=28 assertion=classes
M28.call-priority KILLED witness=28 assertion=classes
M28.restore-remainders KILLED witness=28 assertion=classes
M29.exclude-raw-remainder KILLED witness=29 assertion=classes
M30.counter-snapshots KILLED witness=30 assertion=scheduler
M30.loss-overlay KILLED witness=30 assertion=classes
M31.also-at-start KILLED witness=31 assertion=scheduler
M32.reason3-snapshot KILLED witness=reason3-end assertion=scheduler
M33.sum-mask-lengths KILLED witness=33 assertion=classes
M34.restore-before-loss KILLED witness=34 assertion=classes
M35.keep-named KILLED witness=35 assertion=counts
M35.erase-completion KILLED witness=35 assertion=counts
M35.query-clipped-mask KILLED witness=35 assertion=counts
M36.reconstruct-in-loss KILLED witness=36 assertion=counts
M36.omit-qualification KILLED witness=36 assertion=qualifications
M37.discard-empty-before-W KILLED witness=37 assertion=counts
M37.positive-empty-mask KILLED witness=37 assertion=classes
M38.ignore-hook4-mask KILLED witness=38 assertion=classes
M39.errno-snapshot KILLED witness=39 assertion=scheduler
M39.syscall-snapshot KILLED witness=39 assertion=scheduler
M40.witness-envelope KILLED witness=40 assertion=coverage
M40.scheduler-envelope KILLED witness=40 assertion=coverage
M41.diagnostic-split KILLED witness=41 assertion=scheduler
M42.carry-forward KILLED witness=42 assertion=scheduler
M42.terminal-pre1 KILLED witness=42 assertion=scheduler
M43.omit-retry KILLED witness=43 assertion=scheduler
M43.omit-timeout KILLED witness=43 assertion=scheduler
M44.zero-is-null KILLED witness=44 assertion=scheduler
M44.force-asleep KILLED witness=44 assertion=scheduler
M45.wrap-negative-P KILLED witness=45 assertion=scheduler
M45.clamp-negative-P KILLED witness=45 assertion=scheduler
M45.remove-completion KILLED witness=45 assertion=counts
M46.only-P-monotone KILLED witness=46 assertion=scheduler
M47.clamp-CPU KILLED witness=47 assertion=scheduler
M48.first KILLED witness=48 assertion=scheduler
M48.last KILLED witness=48 assertion=scheduler
M48.minimum KILLED witness=48 assertion=scheduler
M48.maximum KILLED witness=48 assertion=scheduler
M49.agreement-is-conflict KILLED witness=49 assertion=scheduler
M50.outer-endpoints-only KILLED witness=50 assertion=qualifications
M51.absent-is-zero KILLED witness=51 assertion=scheduler
M51.empty-is-unavailable KILLED witness=51 assertion=scheduler
M52.one-pid KILLED witness=52 assertion=scheduler
M52.one-segment KILLED witness=wake-local assertion=scheduler
M52.one-window KILLED witness=52 assertion=scheduler
M53.sum-counters KILLED witness=53 assertion=missing_wake
M53.select-first KILLED witness=53 assertion=missing_wake
M53.select-last KILLED witness=53 assertion=missing_wake
M53.drop-second-reason KILLED witness=53 assertion=scheduler
M54.accept-no-flag16 KILLED witness=54 assertion=status
M54.query-before-refusal KILLED witness=54 assertion=status
M55.query-before-refusal KILLED witness=55 assertion=status
M55.salvage-no-terminal KILLED witness=55 assertion=status
M56.trust-terminal-close KILLED witness=56 assertion=status
M57.default-writer-errors KILLED witness=57 assertion=status
M58.boolean KILLED witness=58 assertion=status
M58.string KILLED witness=58 assertion=status
M58.fraction KILLED witness=58 assertion=status
M58.oversized KILLED witness=oversized-window assertion=status
M58.shape KILLED witness=58 assertion=status
M59.equal-edges KILLED witness=59 assertion=status
M60.swap-reversed KILLED witness=60 assertion=status
M61.combine-cumulative-lifetimes KILLED witness=61 assertion=scheduler
M62.carry-zero-store KILLED witness=62 assertion=counts
M62.allocate-reuse-gap KILLED witness=62 assertion=coverage
M63.binary64-totals KILLED witness=63 assertion=scheduler
M64.binary64-stamps KILLED witness=64 assertion=classes
M64.boundary-overflow KILLED witness=64 assertion=classes
M65.exit-from-zero KILLED witness=65 assertion=coverage
M66.extend-boundary KILLED witness=66 assertion=coverage
M66.post-boundary-count KILLED witness=post-boundary assertion=counts
M67.require-duration KILLED witness=67 assertion=counts
M67.require-envelope-occupation KILLED witness=67 assertion=counts
M68.drop-interior-snapshot KILLED witness=68 assertion=scheduler
M68.invent-query-snapshot KILLED witness=68 assertion=scheduler
M69.uncertainty-before-loss KILLED witness=69 assertion=classes
M69.discard-secondary-reasons KILLED witness=69 assertion=scheduler
M69.double-clipped-length KILLED witness=69 assertion=classes
M70.first67-from-zero KILLED witness=first67-earlier-span assertion=classes
M70.invent-completion KILLED witness=70 assertion=counts
M70.invent-unclassified KILLED witness=70 assertion=counts
M71.thread-hits-as-waits KILLED witness=71 assertion=counts
M71.fabricate-thread-lifetimes KILLED witness=71 assertion=lifetimes
M71.post-stop-diagnostic-evidence KILLED witness=71 assertion=qualifications
M72.label-infers-missing-call KILLED witness=72 assertion=counts
M72.unsupported-correction KILLED witness=72 assertion=scheduler
M73.barrier-end-for-support KILLED witness=73 assertion=counts
M73.barrier-end-for-disposition KILLED witness=73 assertion=counts
M74.closed-address-edge KILLED witness=74 assertion=qualifications
M75.skip-conflicted-adjacency KILLED witness=75 assertion=qualifications
M76.query-local-qualifications KILLED witness=76 assertion=qualifications
M76.lifetime-failure-poisons-local-split KILLED witness=76 assertion=scheduler
M77.omit-reason2-end KILLED witness=reason2-conflict assertion=qualifications
M77.also-at-start KILLED witness=77 assertion=scheduler
M78.masked-named-completion KILLED witness=78 assertion=counts
M78.erase-unattributed-completion KILLED witness=78 assertion=counts
M79.erase-open-word KILLED witness=79 assertion=classes
M79.open-is-named KILLED witness=79 assertion=classes
M79.publish-open-split KILLED witness=79 assertion=scheduler
M79.complete-open KILLED witness=79 assertion=counts
M80.publish-CPU-alone KILLED witness=80 assertion=scheduler
M81.omit-pre67-support KILLED witness=81 assertion=classes
M81.use-unsequenced-witness KILLED witness=81 assertion=classes
M82.store-before-barrier KILLED witness=82 assertion=counts
M82.discard-empty-hook4 KILLED witness=82 assertion=counts
M83.guess-flag256-word KILLED witness=83 assertion=classes
M83.open-over-conflict KILLED witness=83 assertion=classes
M84.open-over-start-unknown KILLED witness=84 assertion=classes
M84.omit-open-disposition KILLED witness=84 assertion=counts
M85.independent-lifetime-only KILLED witness=85 assertion=counts
M85.all-on-one-word KILLED witness=85 assertion=counts
M85.one-completion-per-word KILLED witness=85 assertion=counts
M86.zero-support-inside-mask KILLED witness=86 assertion=counts
M87.require-W-for-raw-conflict KILLED witness=87 assertion=classes
M88.preceding-span-start KILLED witness=88 assertion=classes
M89.bounded-over-conflict KILLED witness=89 assertion=classes
M89.erase-unanimous-word KILLED witness=89 assertion=classes
M89.sum-overlapping-supports KILLED witness=89 assertion=classes
M90.start-unknown-over-loss KILLED witness=90 assertion=classes
M90.loss-is-end-bound KILLED witness=90 assertion=classes
M91.mutate-stream-runtime KILLED witness=2 assertion=input_unchanged complete_JSON=identical
M91.mutate-waits-runtime KILLED witness=2 assertion=input_unchanged complete_JSON=identical
M61.delivery-order NOT_EXPRESSED: The adapter supplies S-resolved lifetime records and W observations. It has no physical delivery positions; its cursor ordinals are canonical within a lifetime. P3 does not assign raw records across lifetime groups. A delivery-order assignment mutant belongs to S; an upstream admission failure would not be an accounting kill. M61.combine-cumulative-lifetimes separately tests P3 isolation.
AM_RETAINED ids=91 alternatives=170 semantic_kills=169 not_expressed=1 survived=0 invalid=0 stored_rebuild_resume_replay_query=PASS elapsed_seconds=335.179 load_start=(2.9443359375, 9.84423828125, 21.08935546875) load_end=(6.99755859375, 8.03466796875, 16.5380859375)
TIMING elapsed_seconds=340.844 load_start=(2.8525390625, 9.943359375, 21.1904296875) load_end=(6.99755859375, 8.03466796875, 16.5380859375)
RUN am-guard-clang exit=0 elapsed_seconds=340.992 load_start=(2.8525390625, 9.943359375, 21.1904296875) load_end=(6.99755859375, 8.03466796875, 16.5380859375)
```

</details>

<details>
<summary>clang: --contract-waits (tape-read guard) RIG_ARGS — exit 0</summary>

```console
WAITS expected=95/95 reference=95/95
MUTANT_CORPUS_UNION frozen-corpus=97
M01 KILLED witness=01-empty assertion=lifetimes
M02 KILLED witness=02-epoll assertion=duration_ns
M03 KILLED witness=03-file assertion=syscall
M04 KILLED witness=04-zero-call assertion=kind
M05 KILLED witness=05-unequal-order assertion=id
M06 KILLED witness=06-equal-without-retry assertion=episode
M07.1 KILLED witness=07-retry-timeout assertion=id
M07.2 KILLED witness=07-retry-timeout assertion=end
M08 KILLED witness=08-retry-latch assertion=kind
M09 KILLED witness=09-latch-without-retry assertion=notes
M10 KILLED witness=10-point assertion=duration_ns
M11 KILLED witness=11-zero-point assertion=kind
M12 KILLED witness=12-orphan-markers assertion=kind
M13.1 KILLED witness=13-bounded-next-call assertion=end
M13.2 KILLED witness=13-bounded-next-call assertion=id
M14 KILLED witness=14-zero-bound-store assertion=duration_ns
M15.1 KILLED witness=15-terminated-call assertion=end
M15.2 KILLED witness=15-terminated-call assertion=syscall
M16.1 KILLED witness=16-first-stop-epoll assertion=end_upper
M16.2 KILLED witness=16-first-stop-epoll assertion=exit_stamp
M16.3 KILLED witness=16-first-stop-epoll assertion=word_status
M17.1 KILLED witness=17-first-stop-file assertion=duration_ns
M17.2 KILLED witness=17-first-stop-file assertion=word_status
M18 KILLED witness=18-bounded-continuation assertion=source_seqs
M19.1 KILLED witness=19-continuation-wrong-word assertion=source_seqs
M19.2 KILLED witness=19-continuation-wrong-word assertion=no_kernel_wait
M20 KILLED witness=20-continuation-wrong-bound assertion=source_seqs
M21.1 KILLED witness=21-continuation-ownership assertion=source_seqs
M21.2 KILLED witness=21-continuation-ownership assertion=no_kernel_wait
M22.1 KILLED witness=22-unknown-epoll assertion=word
M22.2 KILLED witness=22-unknown-epoll assertion=source_seqs
M23 KILLED witness=23-unknown-pread assertion=syscall
M24 KILLED witness=24-unknown-preadv assertion=syscall
M25 KILLED witness=25-unknown-pwrite assertion=syscall
M26 KILLED witness=26-unknown-pwritev assertion=syscall
M27 KILLED witness=27-unknown-uring assertion=syscall
M28 KILLED witness=28-exit-word-epoll assertion=source_seqs
M29 KILLED witness=29-exit-word-file assertion=word_status
M30 KILLED witness=30-exit-nonwait-epoll assertion=kind
M31 KILLED witness=31-exit-nonio-file assertion=kind
M32.1 KILLED witness=32-missing-entry-failure assertion=syscall
M32.2 KILLED witness=32-missing-entry-failure assertion=notes
M33.1 KILLED witness=33-ambiguous-entry-failure assertion=syscall
M33.2 KILLED witness=33-ambiguous-entry-failure assertion=source_seqs
M34.1 KILLED witness=34-intervening-ra-failure assertion=syscall
M34.2 KILLED witness=34-intervening-ra-failure assertion=source_seqs
M35 KILLED witness=35-wrong-failure-stamp assertion=source_seqs
M36 KILLED witness=36-noncall-failures assertion=kind
M37 KILLED witness=37-unknown-stop assertion=kind
M38.1 KILLED witness=38-unknown-bound assertion=kind
M38.2 KILLED witness=38-unknown-bound assertion=syscall
M39 KILLED witness=39-ownership-unknown assertion=ownership
M40 KILLED witness=40-word-and-ownership-unknown assertion=ownership
M41 KILLED witness=41-store-interval assertion=end
M42 KILLED witness=42-store-word-change assertion=word
M43 KILLED witness=43-redundant-store assertion=id
M44 KILLED witness=44-first-nonzero-store assertion=start
M45 KILLED witness=45-first-zero-store assertion=kind
M46 KILLED witness=46-on-store assertion=kind
M47.1 KILLED witness=47-trailing-store-exit assertion=end_upper
M47.2 KILLED witness=47-trailing-store-exit assertion=end
M47.3 KILLED witness=47-trailing-store-exit assertion=timing_source
M48 KILLED witness=48-trailing-store-stop assertion=duration_ns
M49.1 KILLED witness=49-store-contains-call assertion=ownership
M49.2 KILLED witness=49-store-contains-call assertion=duration_ns
M49.3 KILLED witness=49-store-contains-call assertion=source_seqs
M50.1 KILLED witness=50-missing-zero-before-call assertion=end
M50.2 KILLED witness=50-missing-zero-before-call assertion=ownership
M51.1 KILLED witness=51-store-loss-recovery assertion=end
M51.2 KILLED witness=51-store-loss-recovery assertion=source_seqs
M51.3 KILLED witness=51-store-loss-recovery assertion=source_seqs
M52 KILLED witness=52-address-loss assertion=id
M53 KILLED witness=53-loss-extents-only assertion=kind
M54.1 KILLED witness=54-test-diagnostics assertion=kind
M54.2 KILLED witness=54-test-diagnostics assertion=lifetimes
M55 KILLED witness=55-unmatched-exits assertion=kind
M56.1 KILLED witness=56-run-facts assertion=end
M56.2 KILLED witness=56-run-facts assertion=schema
M57 KILLED witness=57-optional-facts-absent assertion=end
M58 KILLED witness=58-pid-reuse assertion=lifetimes
M59.2 KILLED witness=59-equal-stamp-order assertion=id
M60 KILLED witness=60-thread-counters assertion=lifetimes
M62 KILLED witness=62-unfinished assertion=status
M63 KILLED witness=63-close-failed assertion=status
M64 KILLED witness=64-refusal assertion=status
M65 KILLED witness=65-program-skip assertion=status
M66 KILLED witness=66-invalid-priority assertion=reason
M67.1 KILLED witness=67-overlapping-calls assertion=ownership
M67.2 KILLED witness=67-overlapping-calls assertion=duration_ns
M68 KILLED witness=68-call-in-loss assertion=notes
M69 KILLED witness=69-orphan-entry-failure assertion=kind
M70.1 KILLED witness=70-retry-open-stop assertion=id
M70.2 KILLED witness=70-retry-open-stop assertion=episode
M71.1 KILLED witness=71-zero-loss-same-word assertion=id
M71.2 KILLED witness=71-zero-loss-same-word assertion=source_seqs
M72 KILLED witness=72-retry-word-change assertion=episode
M73 KILLED witness=73-exit-word-ownership assertion=ownership
M75.1 KILLED witness=75-stop-before-store assertion=ownership
M75.2 KILLED witness=75-stop-before-store assertion=end
M76.1 KILLED witness=76-retry-latch-at-lifetime-start assertion=no_kernel_wait
M76.2 KILLED witness=76-retry-latch-at-lifetime-start assertion=source_seqs
M76.3 KILLED witness=76-retry-latch-at-lifetime-start assertion=start
M77.1 KILLED witness=77-unknown-word-call-retry-latch assertion=kind
M77.2 KILLED witness=77-unknown-word-call-retry-latch assertion=word
M78 KILLED witness=78-nonjoining-call-then-latch assertion=kind
M79.1 KILLED witness=79-triple-inside-armed-episode assertion=episode
M79.2 KILLED witness=79-triple-inside-armed-episode assertion=source_seqs
M80 KILLED witness=80-on-store-inside-address-loss assertion=kind
M81 KILLED witness=81-call-bound-touches-store-start assertion=ownership
M82 KILLED witness=82-pid-reuse-store-state assertion=start
M83 KILLED witness=83-retry-latch-read-failure-next-call assertion=episode
M84 KILLED witness=84-retry-entry-failure-exit-word-next-call assertion=episode
M85 KILLED witness=85-retry-zero-store-next-call assertion=episode
M86.1 KILLED witness=86-retry-latch-unequal assertion=source_seqs
M86.2 KILLED witness=86-retry-latch-unequal assertion=word
M87 KILLED witness=87-retry-latch-zero assertion=source_seqs
M88.1 KILLED witness=88-loss-start-store assertion=source_seqs
M88.2 KILLED witness=barrier-tie assertion=source_seqs
M89.1 KILLED witness=89-first-store-read-anchors assertion=start
M89.2 KILLED witness=89-first-store-read-anchors assertion=start
M89.3 KILLED witness=exit-stamp assertion=start
M89.4 KILLED witness=89-first-store-read-anchors assertion=source_seqs
M90.1 KILLED witness=90-first-store-barriers assertion=start
M90.2 KILLED witness=90-first-store-barriers assertion=start
M90.4 KILLED witness=90-first-store-barriers assertion=start
M90.3 KILLED witness=90-first-store-barriers assertion=start
M91 KILLED witness=91-first-store-later-same-word assertion=start
M92.1 KILLED witness=92-call-family-evidence assertion=call_family
M92.2 KILLED witness=92-call-family-evidence assertion=call_family
M92.3 KILLED witness=92-call-family-evidence assertion=syscall
M93.1 KILLED witness=93-on-store-zero-in-address-loss assertion=start
M93.2 KILLED witness=93-on-store-zero-in-address-loss assertion=start
M94.1 KILLED witness=94-repeated-retry assertion=source_seqs
M94.2 KILLED witness=94-repeated-retry assertion=episode
M95.1 KILLED witness=95-failure-two-outcomes assertion=source_seqs
M95.2 KILLED witness=95-failure-two-outcomes assertion=source_seqs
M96.1 KILLED witness=54-test-diagnostics assertion=identity complete_object=unchanged
M96.2 KILLED witness=56-run-facts assertion=nonmutation complete_object=unchanged
M59.1 NOT_EXPRESSIBLE reason=Physical delivery order is erased by A1 before this cursor; canonical test ordinals cannot recover it.
M61 NOT_EXPRESSIBLE reason=Scenario id/description is absent from both the wire and the C evaluator interface; 02 and 61 are byte-identical.
M74 NOT_EXPRESSIBLE reason=Missing writer count has no wire representation; the reviewed logical adapter rejects it before C.
MUTANTS ids=96 variants=141 killed=138 survived=0 invalid=0 not_expressible=3
WM_RETAINED ids=96 variants=141 stored_rebuild_resume_project=PASS upstream_composition=separate elapsed_seconds=466.816 load_start=(6.029296875, 6.751953125, 9.0087890625) load_end=(50.701171875, 42.40771484375, 26.20361328125)
TIMING elapsed_seconds=474.400 load_start=(5.77099609375, 6.71435546875, 9.00927734375) load_end=(47.60205078125, 41.90283203125, 26.1201171875)
RUN wm-guard-clang exit=0 elapsed_seconds=474.586 load_start=(5.77099609375, 6.71435546875, 9.00927734375) load_end=(47.60205078125, 41.90283203125, 26.1201171875)
```

</details>

<details>
<summary>gcc-16: --contract-waits (tape-read guard) RIG_ARGS — exit 0</summary>

```console
WAITS expected=95/95 reference=95/95
MUTANT_CORPUS_UNION frozen-corpus=97
M01 KILLED witness=01-empty assertion=lifetimes
M02 KILLED witness=02-epoll assertion=duration_ns
M03 KILLED witness=03-file assertion=syscall
M04 KILLED witness=04-zero-call assertion=kind
M05 KILLED witness=05-unequal-order assertion=id
M06 KILLED witness=06-equal-without-retry assertion=episode
M07.1 KILLED witness=07-retry-timeout assertion=id
M07.2 KILLED witness=07-retry-timeout assertion=end
M08 KILLED witness=08-retry-latch assertion=kind
M09 KILLED witness=09-latch-without-retry assertion=notes
M10 KILLED witness=10-point assertion=duration_ns
M11 KILLED witness=11-zero-point assertion=kind
M12 KILLED witness=12-orphan-markers assertion=kind
M13.1 KILLED witness=13-bounded-next-call assertion=end
M13.2 KILLED witness=13-bounded-next-call assertion=id
M14 KILLED witness=14-zero-bound-store assertion=duration_ns
M15.1 KILLED witness=15-terminated-call assertion=end
M15.2 KILLED witness=15-terminated-call assertion=syscall
M16.1 KILLED witness=16-first-stop-epoll assertion=end_upper
M16.2 KILLED witness=16-first-stop-epoll assertion=exit_stamp
M16.3 KILLED witness=16-first-stop-epoll assertion=word_status
M17.1 KILLED witness=17-first-stop-file assertion=duration_ns
M17.2 KILLED witness=17-first-stop-file assertion=word_status
M18 KILLED witness=18-bounded-continuation assertion=source_seqs
M19.1 KILLED witness=19-continuation-wrong-word assertion=source_seqs
M19.2 KILLED witness=19-continuation-wrong-word assertion=no_kernel_wait
M20 KILLED witness=20-continuation-wrong-bound assertion=source_seqs
M21.1 KILLED witness=21-continuation-ownership assertion=source_seqs
M21.2 KILLED witness=21-continuation-ownership assertion=no_kernel_wait
M22.1 KILLED witness=22-unknown-epoll assertion=word
M22.2 KILLED witness=22-unknown-epoll assertion=source_seqs
M23 KILLED witness=23-unknown-pread assertion=syscall
M24 KILLED witness=24-unknown-preadv assertion=syscall
M25 KILLED witness=25-unknown-pwrite assertion=syscall
M26 KILLED witness=26-unknown-pwritev assertion=syscall
M27 KILLED witness=27-unknown-uring assertion=syscall
M28 KILLED witness=28-exit-word-epoll assertion=source_seqs
M29 KILLED witness=29-exit-word-file assertion=word_status
M30 KILLED witness=30-exit-nonwait-epoll assertion=kind
M31 KILLED witness=31-exit-nonio-file assertion=kind
M32.1 KILLED witness=32-missing-entry-failure assertion=syscall
M32.2 KILLED witness=32-missing-entry-failure assertion=notes
M33.1 KILLED witness=33-ambiguous-entry-failure assertion=syscall
M33.2 KILLED witness=33-ambiguous-entry-failure assertion=source_seqs
M34.1 KILLED witness=34-intervening-ra-failure assertion=syscall
M34.2 KILLED witness=34-intervening-ra-failure assertion=source_seqs
M35 KILLED witness=35-wrong-failure-stamp assertion=source_seqs
M36 KILLED witness=36-noncall-failures assertion=kind
M37 KILLED witness=37-unknown-stop assertion=kind
M38.1 KILLED witness=38-unknown-bound assertion=kind
M38.2 KILLED witness=38-unknown-bound assertion=syscall
M39 KILLED witness=39-ownership-unknown assertion=ownership
M40 KILLED witness=40-word-and-ownership-unknown assertion=ownership
M41 KILLED witness=41-store-interval assertion=end
M42 KILLED witness=42-store-word-change assertion=word
M43 KILLED witness=43-redundant-store assertion=id
M44 KILLED witness=44-first-nonzero-store assertion=start
M45 KILLED witness=45-first-zero-store assertion=kind
M46 KILLED witness=46-on-store assertion=kind
M47.1 KILLED witness=47-trailing-store-exit assertion=end_upper
M47.2 KILLED witness=47-trailing-store-exit assertion=end
M47.3 KILLED witness=47-trailing-store-exit assertion=timing_source
M48 KILLED witness=48-trailing-store-stop assertion=duration_ns
M49.1 KILLED witness=49-store-contains-call assertion=ownership
M49.2 KILLED witness=49-store-contains-call assertion=duration_ns
M49.3 KILLED witness=49-store-contains-call assertion=source_seqs
M50.1 KILLED witness=50-missing-zero-before-call assertion=end
M50.2 KILLED witness=50-missing-zero-before-call assertion=ownership
M51.1 KILLED witness=51-store-loss-recovery assertion=end
M51.2 KILLED witness=51-store-loss-recovery assertion=source_seqs
M51.3 KILLED witness=51-store-loss-recovery assertion=source_seqs
M52 KILLED witness=52-address-loss assertion=id
M53 KILLED witness=53-loss-extents-only assertion=kind
M54.1 KILLED witness=54-test-diagnostics assertion=kind
M54.2 KILLED witness=54-test-diagnostics assertion=lifetimes
M55 KILLED witness=55-unmatched-exits assertion=kind
M56.1 KILLED witness=56-run-facts assertion=end
M56.2 KILLED witness=56-run-facts assertion=schema
M57 KILLED witness=57-optional-facts-absent assertion=end
M58 KILLED witness=58-pid-reuse assertion=lifetimes
M59.2 KILLED witness=59-equal-stamp-order assertion=id
M60 KILLED witness=60-thread-counters assertion=lifetimes
M62 KILLED witness=62-unfinished assertion=status
M63 KILLED witness=63-close-failed assertion=status
M64 KILLED witness=64-refusal assertion=status
M65 KILLED witness=65-program-skip assertion=status
M66 KILLED witness=66-invalid-priority assertion=reason
M67.1 KILLED witness=67-overlapping-calls assertion=ownership
M67.2 KILLED witness=67-overlapping-calls assertion=duration_ns
M68 KILLED witness=68-call-in-loss assertion=notes
M69 KILLED witness=69-orphan-entry-failure assertion=kind
M70.1 KILLED witness=70-retry-open-stop assertion=id
M70.2 KILLED witness=70-retry-open-stop assertion=episode
M71.1 KILLED witness=71-zero-loss-same-word assertion=id
M71.2 KILLED witness=71-zero-loss-same-word assertion=source_seqs
M72 KILLED witness=72-retry-word-change assertion=episode
M73 KILLED witness=73-exit-word-ownership assertion=ownership
M75.1 KILLED witness=75-stop-before-store assertion=ownership
M75.2 KILLED witness=75-stop-before-store assertion=end
M76.1 KILLED witness=76-retry-latch-at-lifetime-start assertion=no_kernel_wait
M76.2 KILLED witness=76-retry-latch-at-lifetime-start assertion=source_seqs
M76.3 KILLED witness=76-retry-latch-at-lifetime-start assertion=start
M77.1 KILLED witness=77-unknown-word-call-retry-latch assertion=kind
M77.2 KILLED witness=77-unknown-word-call-retry-latch assertion=word
M78 KILLED witness=78-nonjoining-call-then-latch assertion=kind
M79.1 KILLED witness=79-triple-inside-armed-episode assertion=episode
M79.2 KILLED witness=79-triple-inside-armed-episode assertion=source_seqs
M80 KILLED witness=80-on-store-inside-address-loss assertion=kind
M81 KILLED witness=81-call-bound-touches-store-start assertion=ownership
M82 KILLED witness=82-pid-reuse-store-state assertion=start
M83 KILLED witness=83-retry-latch-read-failure-next-call assertion=episode
M84 KILLED witness=84-retry-entry-failure-exit-word-next-call assertion=episode
M85 KILLED witness=85-retry-zero-store-next-call assertion=episode
M86.1 KILLED witness=86-retry-latch-unequal assertion=source_seqs
M86.2 KILLED witness=86-retry-latch-unequal assertion=word
M87 KILLED witness=87-retry-latch-zero assertion=source_seqs
M88.1 KILLED witness=88-loss-start-store assertion=source_seqs
M88.2 KILLED witness=barrier-tie assertion=source_seqs
M89.1 KILLED witness=89-first-store-read-anchors assertion=start
M89.2 KILLED witness=89-first-store-read-anchors assertion=start
M89.3 KILLED witness=exit-stamp assertion=start
M89.4 KILLED witness=89-first-store-read-anchors assertion=source_seqs
M90.1 KILLED witness=90-first-store-barriers assertion=start
M90.2 KILLED witness=90-first-store-barriers assertion=start
M90.4 KILLED witness=90-first-store-barriers assertion=start
M90.3 KILLED witness=90-first-store-barriers assertion=start
M91 KILLED witness=91-first-store-later-same-word assertion=start
M92.1 KILLED witness=92-call-family-evidence assertion=call_family
M92.2 KILLED witness=92-call-family-evidence assertion=call_family
M92.3 KILLED witness=92-call-family-evidence assertion=syscall
M93.1 KILLED witness=93-on-store-zero-in-address-loss assertion=start
M93.2 KILLED witness=93-on-store-zero-in-address-loss assertion=start
M94.1 KILLED witness=94-repeated-retry assertion=source_seqs
M94.2 KILLED witness=94-repeated-retry assertion=episode
M95.1 KILLED witness=95-failure-two-outcomes assertion=source_seqs
M95.2 KILLED witness=95-failure-two-outcomes assertion=source_seqs
M96.1 KILLED witness=54-test-diagnostics assertion=identity complete_object=unchanged
M96.2 KILLED witness=56-run-facts assertion=nonmutation complete_object=unchanged
M59.1 NOT_EXPRESSIBLE reason=Physical delivery order is erased by A1 before this cursor; canonical test ordinals cannot recover it.
M61 NOT_EXPRESSIBLE reason=Scenario id/description is absent from both the wire and the C evaluator interface; 02 and 61 are byte-identical.
M74 NOT_EXPRESSIBLE reason=Missing writer count has no wire representation; the reviewed logical adapter rejects it before C.
MUTANTS ids=96 variants=141 killed=138 survived=0 invalid=0 not_expressible=3
WM_RETAINED ids=96 variants=141 stored_rebuild_resume_project=PASS upstream_composition=separate elapsed_seconds=1165.405 load_start=(18.04150390625, 33.4248046875, 24.4267578125) load_end=(34.87353515625, 33.85986328125, 34.56396484375)
TIMING elapsed_seconds=1198.714 load_start=(22.99609375, 35.86474609375, 24.9345703125) load_end=(34.87353515625, 33.85986328125, 34.56396484375)
RUN wm-guard-gcc exit=0 elapsed_seconds=1199.030 load_start=(22.99609375, 35.86474609375, 24.9345703125) load_end=(34.87353515625, 33.85986328125, 34.56396484375)
```

</details>

<details>
<summary>clang: --old-new-control (typed decision and clean baseline) RIG_ARGS — exit 0</summary>

```console
CONTROL-OLD-NEW-query-index KILLED assertion=OLD_NEW_JSON_INDEX original_API_execution=0,0 reached=true complete_byte_comparison=different baseline=equal cleanup=true elapsed_seconds=0.422 load_start=(5.7001953125, 8.71142578125, 10.880859375) load_end=(5.7001953125, 8.71142578125, 10.880859375)
TIMING elapsed_seconds=21.886 load_start=(6.3583984375, 9.0888671875, 11.07470703125) load_end=(5.7001953125, 8.71142578125, 10.880859375)
RUN old-new-typed-control-fixed-clang exit=0 elapsed_seconds=22.049 load_start=(6.3583984375, 9.0888671875, 11.07470703125) load_end=(5.7001953125, 8.71142578125, 10.880859375)
```

</details>

<details>
<summary>gcc-16: --old-new-control (typed decision and clean baseline) RIG_ARGS — exit 0</summary>

```console
CONTROL-OLD-NEW-query-index KILLED assertion=OLD_NEW_JSON_INDEX original_API_execution=0,0 reached=true complete_byte_comparison=different baseline=equal cleanup=true elapsed_seconds=0.275 load_start=(5.99169921875, 7.236328125, 9.8203125) load_end=(5.99169921875, 7.236328125, 9.8203125)
TIMING elapsed_seconds=73.671 load_start=(4.82080078125, 7.4619140625, 10.1337890625) load_end=(5.99169921875, 7.236328125, 9.8203125)
RUN old-new-typed-control-fixed-gcc exit=0 elapsed_seconds=73.854 load_start=(4.82080078125, 7.4619140625, 10.1337890625) load_end=(5.99169921875, 7.236328125, 9.8203125)
```

</details>

<details>
<summary>clang: --b-cost (tape-read guard) RIG_ARGS — exit 0</summary>

```console
B_COST_SAMPLE shape=calls N=100000 build=1 complete_N=100000 physical_calls=25860 descriptor_bound=110512 logical_seeks=118669 work=82641746 work_bound=1473604976 R=0_stricter
B_COST_SAMPLE shape=calls N=100000 build=2 complete_N=100001 physical_calls=25860 descriptor_bound=110513 logical_seeks=118672 work=82642779 work_bound=1473619712 R=0_stricter
B_COST_SHAPE shape=calls N=100000 builds=2 elapsed_seconds=11.017 load_start=(14.791015625, 12.65478515625, 13.41748046875) load_end=(14.55712890625, 12.6806640625, 13.41748046875)
B_COST_SAMPLE shape=calls N=1000000 build=1 complete_N=1000000 physical_calls=255647 descriptor_bound=1100512 logical_seeks=1181369 work=894619362 work_bound=17040005744 R=0_stricter
B_COST_SAMPLE shape=calls N=1000000 build=2 complete_N=1000001 physical_calls=255646 descriptor_bound=1100513 logical_seeks=1181370 work=894617672 work_bound=17040022784 R=0_stricter
B_COST_SHAPE shape=calls N=1000000 builds=2 elapsed_seconds=111.419 load_start=(14.55712890625, 12.6806640625, 13.41748046875) load_end=(11.7197265625, 12.2724609375, 13.16064453125)
B_COST_SAMPLE shape=touching N=100000 build=1 complete_N=100000 physical_calls=18949 descriptor_bound=80513 logical_seeks=113427 work=64639037 work_bound=1468805024 R=0_stricter
B_COST_SAMPLE shape=touching N=100000 build=2 complete_N=100001 physical_calls=18949 descriptor_bound=80514 logical_seeks=113430 work=64641581 work_bound=1468819760 R=0_stricter
B_COST_SHAPE shape=touching N=100000 builds=2 elapsed_seconds=7.687 load_start=(11.7197265625, 12.2724609375, 13.16064453125) load_end=(11.90185546875, 12.30078125, 13.16552734375)
B_COST_SAMPLE shape=touching N=1000000 build=1 complete_N=1000000 physical_calls=186783 descriptor_bound=800513 logical_seeks=1129104 work=702080806 work_bound=16992005792 R=0_stricter
B_COST_SAMPLE shape=touching N=1000000 build=2 complete_N=1000001 physical_calls=186781 descriptor_bound=800514 logical_seeks=1129110 work=702074943 work_bound=16992022832 R=0_stricter
B_COST_SHAPE shape=touching N=1000000 builds=2 elapsed_seconds=84.530 load_start=(11.90185546875, 12.30078125, 13.16552734375) load_end=(11.546875, 12.17529296875, 13.03759765625)
B_COST_SAMPLE shape=masks N=100000 build=1 complete_N=100000 physical_calls=20909 descriptor_bound=90512 logical_seeks=65073 work=73198820 work_bound=933604720 R=0_stricter
B_COST_SAMPLE shape=masks N=100000 build=2 complete_N=100001 physical_calls=20909 descriptor_bound=90513 logical_seeks=65076 work=73200828 work_bound=933618688 R=0_stricter
B_COST_SHAPE shape=masks N=100000 builds=2 elapsed_seconds=7.735 load_start=(11.546875, 12.17529296875, 13.03759765625) load_end=(11.2626953125, 12.10595703125, 13.0078125)
B_COST_SAMPLE shape=masks N=1000000 build=1 complete_N=1000000 physical_calls=206285 descriptor_bound=900512 logical_seeks=645527 work=803745331 work_bound=10872005488 R=0_stricter
B_COST_SAMPLE shape=masks N=1000000 build=2 complete_N=1000001 physical_calls=206285 descriptor_bound=900513 logical_seeks=645532 work=803760745 work_bound=10872021760 R=0_stricter
B_COST_SHAPE shape=masks N=1000000 builds=2 elapsed_seconds=90.077 load_start=(11.2626953125, 12.10595703125, 13.0078125) load_end=(10.94970703125, 11.79296875, 12.7900390625)
B_COST_SAMPLE shape=failures N=100000 build=1 complete_N=100000 physical_calls=13520 descriptor_bound=65512 logical_seeks=59603 work=47279826 work_bound=1159204672 R=0_stricter
B_COST_SAMPLE shape=failures N=100000 build=2 complete_N=100001 physical_calls=13520 descriptor_bound=65513 logical_seeks=59610 work=47282809 work_bound=1159213984 R=0_stricter
B_COST_SHAPE shape=failures N=100000 builds=2 elapsed_seconds=5.234 load_start=(10.94970703125, 11.79296875, 12.7900390625) load_end=(11.03369140625, 11.79638671875, 12.78515625)
B_COST_SAMPLE shape=failures N=1000000 build=1 complete_N=1000000 physical_calls=132566 descriptor_bound=650512 logical_seeks=591003 work=514968738 work_bound=14152005696 R=0_stricter
B_COST_SAMPLE shape=failures N=1000000 build=2 complete_N=1000001 physical_calls=132566 descriptor_bound=650513 logical_seeks=591008 work=514974582 work_bound=14152017056 R=0_stricter
B_COST_SHAPE shape=failures N=1000000 builds=2 elapsed_seconds=51.658 load_start=(11.03369140625, 11.79638671875, 12.78515625) load_end=(10.52392578125, 11.53369140625, 12.6298828125)
B_COST_SAMPLE shape=closure N=100000 build=1 complete_N=100000 physical_calls=776 descriptor_bound=20513 logical_seeks=40 work=9884192 work_bound=921609440 R=0_stricter
B_COST_SAMPLE shape=closure N=100000 build=2 complete_N=100001 physical_calls=1012 descriptor_bound=20513 logical_seeks=285 work=10285466 work_bound=921618704 R=0_stricter
B_COST_SHAPE shape=closure N=100000 builds=2 elapsed_seconds=0.605 load_start=(10.52392578125, 11.53369140625, 12.6298828125) load_end=(10.52392578125, 11.53369140625, 12.6298828125)
B_COST_SAMPLE shape=closure N=1000000 build=1 complete_N=1000000 physical_calls=7040 descriptor_bound=200513 logical_seeks=40 work=108662284 work_bound=10752010976 R=0_stricter
B_COST_SAMPLE shape=closure N=1000000 build=2 complete_N=1000001 physical_calls=9261 descriptor_bound=200513 logical_seeks=2266 work=112671587 work_bound=10752021776 R=0_stricter
B_COST_SHAPE shape=closure N=1000000 builds=2 elapsed_seconds=7.128 load_start=(10.52392578125, 11.53369140625, 12.6298828125) load_end=(10.24169921875, 11.4580078125, 12.5966796875)
B_COST_SAMPLE shape=catalog N=100000 build=1 complete_N=100000 physical_calls=30806 descriptor_bound=120512 logical_seeks=121053 work=103096211 work_bound=1475204960 R=0_stricter
B_COST_SHAPE shape=catalog N=100000 builds=1 elapsed_seconds=6.880 load_start=(10.24169921875, 11.4580078125, 12.5966796875) load_end=(10.056640625, 11.376953125, 12.55419921875)
B_COST_SAMPLE shape=catalog N=1000000 build=1 complete_N=1000000 physical_calls=304976 descriptor_bound=1200512 logical_seeks=1205178 work=1139865371 work_bound=17056005728 R=0_stricter
B_COST_SHAPE shape=catalog N=1000000 builds=1 elapsed_seconds=68.631 load_start=(10.056640625, 11.376953125, 12.55419921875) load_end=(9.19189453125, 10.81005859375, 12.2431640625)
B_COST_SAMPLE shape=horizon N=100000 build=1 complete_N=100000 physical_calls=635 descriptor_bound=10512 logical_seeks=86 work=5914680 work_bound=435204496 R=0_stricter
B_COST_SAMPLE shape=horizon N=100000 build=2 complete_N=100001 physical_calls=635 descriptor_bound=10513 logical_seeks=86 work=5914732 work_bound=435208848 R=0_stricter
B_COST_SAMPLE shape=horizon N=100000 build=3 complete_N=100001 physical_calls=635 descriptor_bound=10513 logical_seeks=86 work=5914732 work_bound=435208848 R=0_stricter
B_COST_SHAPE shape=horizon N=100000 builds=3 elapsed_seconds=0.850 load_start=(9.19189453125, 10.81005859375, 12.2431640625) load_end=(9.19189453125, 10.81005859375, 12.2431640625)
B_COST_SAMPLE shape=horizon N=1000000 build=1 complete_N=1000000 physical_calls=5690 descriptor_bound=100512 logical_seeks=86 work=65706979 work_bound=5120005264 R=0_stricter
B_COST_SAMPLE shape=horizon N=1000000 build=2 complete_N=1000001 physical_calls=5690 descriptor_bound=100513 logical_seeks=86 work=65707339 work_bound=5120010384 R=0_stricter
B_COST_SAMPLE shape=horizon N=1000000 build=3 complete_N=1000001 physical_calls=5690 descriptor_bound=100513 logical_seeks=86 work=65707339 work_bound=5120010384 R=0_stricter
B_COST_SHAPE shape=horizon N=1000000 builds=3 elapsed_seconds=7.371 load_start=(9.19189453125, 10.81005859375, 12.2431640625) load_end=(9.09619140625, 10.76318359375, 12.21826171875)
B_COST_SAMPLE shape=loss N=100000 build=1 complete_N=100000 physical_calls=12076 descriptor_bound=58012 logical_seeks=33739 work=50153245 work_bound=813204736 R=0_stricter
B_COST_SAMPLE shape=loss N=100000 build=2 complete_N=100001 physical_calls=12076 descriptor_bound=58013 logical_seeks=33737 work=50153520 work_bound=813209424 R=0_stricter
B_COST_SAMPLE shape=loss N=100000 build=3 complete_N=100002 physical_calls=12076 descriptor_bound=58014 logical_seeks=33739 work=50154452 work_bound=813214112 R=0_stricter
B_COST_SAMPLE shape=loss N=100000 build=4 complete_N=100003 physical_calls=12062 descriptor_bound=58014 logical_seeks=33737 work=50155663 work_bound=813218800 R=0_stricter
B_COST_SAMPLE shape=loss N=100000 build=5 complete_N=100003 physical_calls=12062 descriptor_bound=58014 logical_seeks=33737 work=50155663 work_bound=813218800 R=0_stricter
B_COST_SHAPE shape=loss N=100000 builds=5 elapsed_seconds=11.556 load_start=(9.09619140625, 10.76318359375, 12.21826171875) load_end=(9.39501953125, 10.77099609375, 12.20361328125)
B_COST_SAMPLE shape=loss N=1000000 build=1 complete_N=1000000 physical_calls=118337 descriptor_bound=575512 logical_seeks=332511 work=556823881 work_bound=9476005504 R=0_stricter
B_COST_SAMPLE shape=loss N=1000000 build=2 complete_N=1000001 physical_calls=118339 descriptor_bound=575513 logical_seeks=332513 work=556828848 work_bound=9476010960 R=0_stricter
B_COST_SAMPLE shape=loss N=1000000 build=3 complete_N=1000002 physical_calls=118336 descriptor_bound=575514 logical_seeks=332510 work=556825667 work_bound=9476016416 R=0_stricter
B_COST_SAMPLE shape=loss N=1000000 build=4 complete_N=1000003 physical_calls=118336 descriptor_bound=575514 logical_seeks=332516 work=556828204 work_bound=9476021872 R=0_stricter
B_COST_SAMPLE shape=loss N=1000000 build=5 complete_N=1000003 physical_calls=118336 descriptor_bound=575514 logical_seeks=332516 work=556828204 work_bound=9476021872 R=0_stricter
B_COST_SHAPE shape=loss N=1000000 builds=5 elapsed_seconds=130.117 load_start=(9.39501953125, 10.77099609375, 12.20361328125) load_end=(10.0126953125, 10.54541015625, 11.9033203125)
B_COST PASS shapes=8 scales=100000,1000000 builds=38 physical_descriptors_and_complete_work=bounded hash=3dfa0cd635749b0a7f9a7fc24bf7559b08fd00d95fa504327dd8d624fea52fb8
TIMING elapsed_seconds=617.606 load_start=(11.25830078125, 11.900390625, 13.1708984375) load_end=(10.0126953125, 10.54541015625, 11.9033203125)
RUN b-cost-guard-clang exit=0 elapsed_seconds=618.448 load_start=(11.25830078125, 11.900390625, 13.1708984375) load_end=(10.0126953125, 10.54541015625, 11.9033203125)
```

</details>

<details>
<summary>gcc-16: --b-cost (tape-read guard) RIG_ARGS — exit 0</summary>

```console
B_COST_SAMPLE shape=calls N=100000 build=1 complete_N=100000 physical_calls=25860 descriptor_bound=110512 logical_seeks=118669 work=82641746 work_bound=1473604976 R=0_stricter
B_COST_SAMPLE shape=calls N=100000 build=2 complete_N=100001 physical_calls=25860 descriptor_bound=110513 logical_seeks=118672 work=82642779 work_bound=1473619712 R=0_stricter
B_COST_SHAPE shape=calls N=100000 builds=2 elapsed_seconds=5.446 load_start=(6.3583984375, 9.0888671875, 11.07470703125) load_end=(6.16943359375, 9.00390625, 11.033203125)
B_COST_SAMPLE shape=calls N=1000000 build=1 complete_N=1000000 physical_calls=255647 descriptor_bound=1100512 logical_seeks=1181369 work=894619362 work_bound=17040005744 R=0_stricter
B_COST_SAMPLE shape=calls N=1000000 build=2 complete_N=1000001 physical_calls=255646 descriptor_bound=1100513 logical_seeks=1181370 work=894617672 work_bound=17040022784 R=0_stricter
B_COST_SHAPE shape=calls N=1000000 builds=2 elapsed_seconds=59.783 load_start=(6.16943359375, 9.00390625, 11.033203125) load_end=(4.8955078125, 8.13232421875, 10.568359375)
B_COST_SAMPLE shape=touching N=100000 build=1 complete_N=100000 physical_calls=18949 descriptor_bound=80513 logical_seeks=113427 work=64639037 work_bound=1468805024 R=0_stricter
B_COST_SAMPLE shape=touching N=100000 build=2 complete_N=100001 physical_calls=18949 descriptor_bound=80514 logical_seeks=113430 work=64641581 work_bound=1468819760 R=0_stricter
B_COST_SHAPE shape=touching N=100000 builds=2 elapsed_seconds=4.680 load_start=(4.8955078125, 8.13232421875, 10.568359375) load_end=(4.74365234375, 8.046875, 10.52392578125)
B_COST_SAMPLE shape=touching N=1000000 build=1 complete_N=1000000 physical_calls=186783 descriptor_bound=800513 logical_seeks=1129104 work=702080806 work_bound=16992005792 R=0_stricter
B_COST_SAMPLE shape=touching N=1000000 build=2 complete_N=1000001 physical_calls=186781 descriptor_bound=800514 logical_seeks=1129110 work=702074943 work_bound=16992022832 R=0_stricter
B_COST_SHAPE shape=touching N=1000000 builds=2 elapsed_seconds=42.225 load_start=(4.74365234375, 8.046875, 10.52392578125) load_end=(5.0517578125, 7.685546875, 10.27490234375)
B_COST_SAMPLE shape=masks N=100000 build=1 complete_N=100000 physical_calls=20909 descriptor_bound=90512 logical_seeks=65073 work=73198820 work_bound=933604720 R=0_stricter
B_COST_SAMPLE shape=masks N=100000 build=2 complete_N=100001 physical_calls=20909 descriptor_bound=90513 logical_seeks=65076 work=73200828 work_bound=933618688 R=0_stricter
B_COST_SHAPE shape=masks N=100000 builds=2 elapsed_seconds=4.038 load_start=(5.0517578125, 7.685546875, 10.27490234375) load_end=(5.04736328125, 7.640625, 10.24365234375)
B_COST_SAMPLE shape=masks N=1000000 build=1 complete_N=1000000 physical_calls=206285 descriptor_bound=900512 logical_seeks=645527 work=803745331 work_bound=10872005488 R=0_stricter
B_COST_SAMPLE shape=masks N=1000000 build=2 complete_N=1000001 physical_calls=206285 descriptor_bound=900513 logical_seeks=645532 work=803760745 work_bound=10872021760 R=0_stricter
B_COST_SHAPE shape=masks N=1000000 builds=2 elapsed_seconds=51.109 load_start=(5.04736328125, 7.640625, 10.24365234375) load_end=(5.52587890625, 7.35888671875, 9.98779296875)
B_COST_SAMPLE shape=failures N=100000 build=1 complete_N=100000 physical_calls=13520 descriptor_bound=65512 logical_seeks=59603 work=47279826 work_bound=1159204672 R=0_stricter
B_COST_SAMPLE shape=failures N=100000 build=2 complete_N=100001 physical_calls=13520 descriptor_bound=65513 logical_seeks=59610 work=47282809 work_bound=1159213984 R=0_stricter
B_COST_SHAPE shape=failures N=100000 builds=2 elapsed_seconds=3.020 load_start=(5.52587890625, 7.35888671875, 9.98779296875) load_end=(5.4833984375, 7.3193359375, 9.95849609375)
B_COST_SAMPLE shape=failures N=1000000 build=1 complete_N=1000000 physical_calls=132566 descriptor_bound=650512 logical_seeks=591003 work=514968738 work_bound=14152005696 R=0_stricter
B_COST_SAMPLE shape=failures N=1000000 build=2 complete_N=1000001 physical_calls=132566 descriptor_bound=650513 logical_seeks=591008 work=514974582 work_bound=14152017056 R=0_stricter
B_COST_SHAPE shape=failures N=1000000 builds=2 elapsed_seconds=34.645 load_start=(5.4833984375, 7.3193359375, 9.95849609375) load_end=(5.99169921875, 7.236328125, 9.8203125)
B_COST_SAMPLE shape=closure N=100000 build=1 complete_N=100000 physical_calls=776 descriptor_bound=20513 logical_seeks=40 work=9884192 work_bound=921609440 R=0_stricter
B_COST_SAMPLE shape=closure N=100000 build=2 complete_N=100001 physical_calls=1012 descriptor_bound=20513 logical_seeks=285 work=10285466 work_bound=921618704 R=0_stricter
B_COST_SHAPE shape=closure N=100000 builds=2 elapsed_seconds=0.457 load_start=(5.99169921875, 7.236328125, 9.8203125) load_end=(5.99169921875, 7.236328125, 9.8203125)
B_COST_SAMPLE shape=closure N=1000000 build=1 complete_N=1000000 physical_calls=7040 descriptor_bound=200513 logical_seeks=40 work=108662284 work_bound=10752010976 R=0_stricter
B_COST_SAMPLE shape=closure N=1000000 build=2 complete_N=1000001 physical_calls=9261 descriptor_bound=200513 logical_seeks=2266 work=112671587 work_bound=10752021776 R=0_stricter
B_COST_SHAPE shape=closure N=1000000 builds=2 elapsed_seconds=4.024 load_start=(5.99169921875, 7.236328125, 9.8203125) load_end=(5.912109375, 7.19873046875, 9.7919921875)
B_COST_SAMPLE shape=catalog N=100000 build=1 complete_N=100000 physical_calls=30806 descriptor_bound=120512 logical_seeks=121053 work=103096211 work_bound=1475204960 R=0_stricter
B_COST_SHAPE shape=catalog N=100000 builds=1 elapsed_seconds=4.093 load_start=(5.912109375, 7.19873046875, 9.7919921875) load_end=(5.8388671875, 7.162109375, 9.763671875)
B_COST_SAMPLE shape=catalog N=1000000 build=1 complete_N=1000000 physical_calls=304976 descriptor_bound=1200512 logical_seeks=1205178 work=1139865371 work_bound=17056005728 R=0_stricter
B_COST_SHAPE shape=catalog N=1000000 builds=1 elapsed_seconds=44.620 load_start=(5.8388671875, 7.162109375, 9.763671875) load_end=(6.14892578125, 7.08935546875, 9.6171875)
B_COST_SAMPLE shape=horizon N=100000 build=1 complete_N=100000 physical_calls=635 descriptor_bound=10512 logical_seeks=86 work=5914680 work_bound=435204496 R=0_stricter
B_COST_SAMPLE shape=horizon N=100000 build=2 complete_N=100001 physical_calls=635 descriptor_bound=10513 logical_seeks=86 work=5914732 work_bound=435208848 R=0_stricter
B_COST_SAMPLE shape=horizon N=100000 build=3 complete_N=100001 physical_calls=635 descriptor_bound=10513 logical_seeks=86 work=5914732 work_bound=435208848 R=0_stricter
B_COST_SHAPE shape=horizon N=100000 builds=3 elapsed_seconds=0.435 load_start=(6.14892578125, 7.08935546875, 9.6171875) load_end=(6.056640625, 7.05419921875, 9.58984375)
B_COST_SAMPLE shape=horizon N=1000000 build=1 complete_N=1000000 physical_calls=5690 descriptor_bound=100512 logical_seeks=86 work=65706979 work_bound=5120005264 R=0_stricter
B_COST_SAMPLE shape=horizon N=1000000 build=2 complete_N=1000001 physical_calls=5690 descriptor_bound=100513 logical_seeks=86 work=65707339 work_bound=5120010384 R=0_stricter
B_COST_SAMPLE shape=horizon N=1000000 build=3 complete_N=1000001 physical_calls=5690 descriptor_bound=100513 logical_seeks=86 work=65707339 work_bound=5120010384 R=0_stricter
B_COST_SHAPE shape=horizon N=1000000 builds=3 elapsed_seconds=4.087 load_start=(6.056640625, 7.05419921875, 9.58984375) load_end=(6.056640625, 7.05419921875, 9.58984375)
B_COST_SAMPLE shape=loss N=100000 build=1 complete_N=100000 physical_calls=12076 descriptor_bound=58012 logical_seeks=33739 work=50153245 work_bound=813204736 R=0_stricter
B_COST_SAMPLE shape=loss N=100000 build=2 complete_N=100001 physical_calls=12076 descriptor_bound=58013 logical_seeks=33737 work=50153520 work_bound=813209424 R=0_stricter
B_COST_SAMPLE shape=loss N=100000 build=3 complete_N=100002 physical_calls=12076 descriptor_bound=58014 logical_seeks=33739 work=50154452 work_bound=813214112 R=0_stricter
B_COST_SAMPLE shape=loss N=100000 build=4 complete_N=100003 physical_calls=12062 descriptor_bound=58014 logical_seeks=33737 work=50155663 work_bound=813218800 R=0_stricter
B_COST_SAMPLE shape=loss N=100000 build=5 complete_N=100003 physical_calls=12062 descriptor_bound=58014 logical_seeks=33737 work=50155663 work_bound=813218800 R=0_stricter
B_COST_SHAPE shape=loss N=100000 builds=5 elapsed_seconds=6.993 load_start=(6.056640625, 7.05419921875, 9.58984375) load_end=(6.041015625, 7.01904296875, 9.54736328125)
B_COST_SAMPLE shape=loss N=1000000 build=1 complete_N=1000000 physical_calls=118337 descriptor_bound=575512 logical_seeks=332511 work=556823881 work_bound=9476005504 R=0_stricter
B_COST_SAMPLE shape=loss N=1000000 build=2 complete_N=1000001 physical_calls=118339 descriptor_bound=575513 logical_seeks=332513 work=556828848 work_bound=9476010960 R=0_stricter
B_COST_SAMPLE shape=loss N=1000000 build=3 complete_N=1000002 physical_calls=118336 descriptor_bound=575514 logical_seeks=332510 work=556825667 work_bound=9476016416 R=0_stricter
B_COST_SAMPLE shape=loss N=1000000 build=4 complete_N=1000003 physical_calls=118336 descriptor_bound=575514 logical_seeks=332516 work=556828204 work_bound=9476021872 R=0_stricter
B_COST_SAMPLE shape=loss N=1000000 build=5 complete_N=1000003 physical_calls=118336 descriptor_bound=575514 logical_seeks=332516 work=556828204 work_bound=9476021872 R=0_stricter
B_COST_SHAPE shape=loss N=1000000 builds=5 elapsed_seconds=80.464 load_start=(6.041015625, 7.01904296875, 9.54736328125) load_end=(6.56298828125, 6.94287109375, 9.28857421875)
B_COST PASS shapes=8 scales=100000,1000000 builds=38 physical_descriptors_and_complete_work=bounded hash=3dfa0cd635749b0a7f9a7fc24bf7559b08fd00d95fa504327dd8d624fea52fb8
TIMING elapsed_seconds=369.538 load_start=(7.0419921875, 9.3916015625, 11.22607421875) load_end=(6.56298828125, 6.94287109375, 9.28857421875)
RUN b-cost-guard-gcc exit=0 elapsed_seconds=369.960 load_start=(7.0419921875, 9.3916015625, 11.22607421875) load_end=(6.56298828125, 6.94287109375, 9.28857421875)
```

</details>

<details>
<summary>clang: --self-test RIG_ARGS — exit 0</summary>

```console
SELF_FRONTIER unrelated_fields_identity_and_refusal=rejected intended_kind=detected PASS
SELF_FULL_WORK name=replay-one-over rejected=PASS
SELF_FULL_WORK name=audit-one-over rejected=PASS
SELF_FULL_WORK name=missing-output-charge rejected=PASS
SELF_B_DESCRIPTORS per_replacement_one_over=rejected spare_later_budget=ignored PASS
SELF_B_PHYSICAL_DESCRIPTORS one_over=rejected spare_later_budget=ignored PASS
SELF_B_WORK one_over=rejected PASS
SELF_B_COST gate=B_DESCRIPTORS one_over=rejected PASS
SELF_B_COST gate=B_WORK one_over=rejected PASS
SELF_B_COST gate=B_COST missing_instrumentation=rejected PASS
SELF_FOOTPRINT separate_raw_and_observation_identity unchanged_t=0 changed_t=1 PASS
SELF_SEMANTIC name=survivor classification=1 PASS
SELF_SEMANTIC name=crash classification=2 PASS
SELF_SEMANTIC name=unreached classification=2 PASS
SELF_SEMANTIC name=other-request classification=2 PASS
SELF_SEMANTIC name=wrong-baseline classification=2 PASS
SELF_SEMANTIC name=unrelated classification=2 PASS
SELF_CONTROL name=survivor classification=1 PASS
SELF_CONTROL name=crash classification=2 PASS
SELF_CONTROL name=upstream-rejection classification=2 PASS
SELF_CONTROL name=unreachable classification=2 PASS
SELF_CONTROL name=another-request-reach classification=2 PASS
SELF_CONTROL name=unrelated-numerical-difference classification=2 PASS
SELF_CONTROL name=unrelated-resource-assertion classification=2 PASS
SELF_COMPARATOR name=bool-int rejected=PASS
SELF_COMPARATOR name=float-int rejected=PASS
SELF_COMPARATOR name=missing-field rejected=PASS
SELF_COMPARATOR name=array-order rejected=PASS
SELF_OLD_NEW missing_family=rejected PASS
SELF_OLD_NEW missing_generated_input=rejected PASS
SELF_TEST PASS scope=production_counter_decisions_typed_comparator_and_migration_inventory
TIMING elapsed_seconds=0.075 load_start=(9.708984375, 12.828125, 14.33642578125) load_end=(9.708984375, 12.828125, 14.33642578125)
RUN self-union exit=0 elapsed_seconds=0.396 load_start=(9.708984375, 12.828125, 14.33642578125) load_end=(9.708984375, 12.828125, 14.33642578125)
```

</details>

<details>
<summary>clang: --old-new-control RIG_ARGS — exit 0</summary>

```console
CONTROL-OLD-NEW-query-index KILLED original_API_execution=0,0 reached=true complete_byte_comparison=different elapsed_seconds=0.284 load_start=(13.67626953125, 14.345703125, 14.36572265625) load_end=(13.67626953125, 14.345703125, 14.36572265625)
TIMING elapsed_seconds=29.665 load_start=(14.8251953125, 14.61083984375, 14.45751953125) load_end=(13.67626953125, 14.345703125, 14.36572265625)
RUN old-new-control-clang exit=0 elapsed_seconds=30.232 load_start=(14.8251953125, 14.61083984375, 14.45751953125) load_end=(13.67626953125, 14.345703125, 14.36572265625)
```

</details>

<details>
<summary>gcc-16: --old-new-control RIG_ARGS — exit 0</summary>

```console
CONTROL-OLD-NEW-query-index KILLED original_API_execution=0,0 reached=true complete_byte_comparison=different elapsed_seconds=0.331 load_start=(11.69970703125, 12.01708984375, 13.2412109375) load_end=(11.69970703125, 12.01708984375, 13.2412109375)
TIMING elapsed_seconds=83.903 load_start=(9.57958984375, 12.1533203125, 13.4296875) load_end=(11.69970703125, 12.01708984375, 13.2412109375)
RUN old-new-control-gcc exit=0 elapsed_seconds=84.247 load_start=(9.57958984375, 12.1533203125, 13.4296875) load_end=(11.69970703125, 12.01708984375, 13.2412109375)
```

</details>

<details>
<summary>clang: --io-resources --resource-foundation --limit-diagnostic (tape-read guard) RIG_ARGS — exit 0</summary>

```console
LIMIT_DIAGNOSTIC PASS limit=9913510 used=9827719 requested=85792 exact_fit=PASS one_under=LIMIT cleanup=0
RESOURCE_INJECTIONS {"allocations":169,"callbacks":[9,0,0,54,296,1117],"tested":3290}
RESOURCE_INJECTIONS {"allocations":192,"callbacks":[8,0,0,61,331,1612],"tested":4408}
RESOURCE_INJECTIONS {"allocations":192,"callbacks":[9,0,0,55,301,1552],"tested":4218}
RESOURCE_INJECTIONS {"allocations":224,"callbacks":[138,0,0,942,4744,1287],"tested":14670}
RESOURCE_FOUNDATION witnesses=4 injections=26586 cleanup=PASS scope=rebuild_project_replay_allocations_and_adapter_callbacks
IO_PHASE phase=0 events=[18,36,30,452,257,402,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
IO_PHASE phase=1 events=[0,0,5,30,17,39,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
IO_PHASE phase=2 events=[0,0,6,141,0,66,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
IO_PHASE phase=3 events=[0,0,7,290,0,119,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
IO_PHASE phase=4 events=[0,0,0,0,0,18,18,18] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
IO_PHASE phase=5 events=[0,0,0,0,0,0,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
IO_PHASE phase=6 events=[0,0,2,1,24,14,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
IO_PHASE phase=7 events=[0,0,0,9,0,6,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
A_ALLOCATION_PHASE phase=8 allocations=20 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
A_CALLBACK_PHASE phase=8 callbacks=8 IO_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=8 events=[0,0,122,392,178,337,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
IO_PHASE phase=9 events=[0,0,0,0,0,0,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
A_ALLOCATION_PHASE phase=10 allocations=9 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
A_CALLBACK_PHASE phase=10 callbacks=556 IO_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=10 events=[0,0,52,282,0,165,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
IO_PHASE phase=11 events=[0,0,10,61,0,37,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
A_ALLOCATION_PHASE phase=12 allocations=25 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
A_CALLBACK_PHASE phase=12 callbacks=8 IO_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=12 events=[0,0,58,197,121,208,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
A_ALLOCATION_PHASE phase=13 allocations=4 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
A_CALLBACK_PHASE phase=13 callbacks=17 IO_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=13 events=[0,0,31,172,0,123,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
A_ALLOCATION_PHASE phase=14 allocations=14 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
A_CALLBACK_PHASE phase=14 callbacks=8 IO_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=14 events=[0,0,41,155,65,148,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
A_ALLOCATION_PHASE phase=15 allocations=0 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=15 events=[0,0,8,48,0,30,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
A_ALLOCATION_PHASE phase=16 allocations=9 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
A_CALLBACK_PHASE phase=16 callbacks=477 IO_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=16 events=[0,0,19,215,0,124,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
A_ALLOCATION_PHASE phase=17 allocations=4 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
A_CALLBACK_PHASE phase=17 callbacks=26 IO_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=17 events=[0,0,55,301,0,205,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
A_ALLOCATION_PHASE phase=18 allocations=22 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
A_CALLBACK_PHASE phase=18 callbacks=8 IO_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=18 events=[0,0,62,220,89,195,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
A_ALLOCATION_PHASE phase=19 allocations=0 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=19 events=[0,0,6,43,0,28,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
A_ALLOCATION_PHASE phase=20 allocations=9 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
A_CALLBACK_PHASE phase=20 callbacks=414 IO_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=20 events=[0,0,20,149,0,78,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
A_ALLOCATION_PHASE phase=21 allocations=4 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
A_CALLBACK_PHASE phase=21 callbacks=20 IO_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=21 events=[0,0,39,220,0,148,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
A_ALLOCATION_PHASE phase=22 allocations=20 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
A_CALLBACK_PHASE phase=22 callbacks=8 IO_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=22 events=[0,0,111,350,177,310,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
INDEX_IO_SHAPE shape=touching_calls operation=append all_reached_failures=PASS
A_ALLOCATION_PHASE phase=23 allocations=0 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=23 events=[0,0,8,45,0,20,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
INDEX_IO_SHAPE shape=touching_calls operation=compare all_reached_failures=PASS
A_ALLOCATION_PHASE phase=24 allocations=9 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
A_CALLBACK_PHASE phase=24 callbacks=514 IO_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=24 events=[0,0,63,249,0,141,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
INDEX_IO_SHAPE shape=touching_calls operation=live all_reached_failures=PASS
A_ALLOCATION_PHASE phase=25 allocations=6 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
A_CALLBACK_PHASE phase=25 callbacks=36 IO_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=25 events=[0,0,95,469,0,288,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
INDEX_IO_SHAPE shape=touching_calls operation=range all_reached_failures=PASS
A_ALLOCATION_PHASE phase=26 allocations=20 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
A_CALLBACK_PHASE phase=26 callbacks=8 IO_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=26 events=[0,0,123,369,170,338,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
INDEX_IO_SHAPE shape=masks_snapshots operation=append all_reached_failures=PASS
A_ALLOCATION_PHASE phase=27 allocations=0 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=27 events=[0,0,11,57,0,38,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
INDEX_IO_SHAPE shape=masks_snapshots operation=compare all_reached_failures=PASS
A_ALLOCATION_PHASE phase=28 allocations=9 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
A_CALLBACK_PHASE phase=28 callbacks=564 IO_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=28 events=[0,0,58,267,0,165,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
INDEX_IO_SHAPE shape=masks_snapshots operation=live all_reached_failures=PASS
A_ALLOCATION_PHASE phase=29 allocations=6 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
A_CALLBACK_PHASE phase=29 callbacks=31 IO_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=29 events=[0,0,97,408,0,250,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
INDEX_IO_SHAPE shape=masks_snapshots operation=range all_reached_failures=PASS
A_ALLOCATION_PHASE phase=30 allocations=22 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
A_CALLBACK_PHASE phase=30 callbacks=8 IO_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=30 events=[0,0,125,392,189,345,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
INDEX_IO_SHAPE shape=catalog_growth operation=append all_reached_failures=PASS
A_ALLOCATION_PHASE phase=31 allocations=0 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=31 events=[0,0,16,58,0,34,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
INDEX_IO_SHAPE shape=catalog_growth operation=compare all_reached_failures=PASS
A_ALLOCATION_PHASE phase=32 allocations=11 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
A_CALLBACK_PHASE phase=32 callbacks=757 IO_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=32 events=[0,0,69,312,0,183,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
INDEX_IO_SHAPE shape=catalog_growth operation=live all_reached_failures=PASS
A_ALLOCATION_PHASE phase=33 allocations=6 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
A_CALLBACK_PHASE phase=33 callbacks=37 IO_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=33 events=[0,0,114,470,0,310,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
INDEX_IO_SHAPE shape=catalog_growth operation=range all_reached_failures=PASS
A_ALLOCATION_PHASE phase=34 allocations=69 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
A_CALLBACK_PHASE phase=34 callbacks=6 IO_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=34 events=[18,36,21,108,108,136,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
INDEX_IO_SHAPE shape=O1_only_h_B operation=append all_reached_failures=PASS
A_ALLOCATION_PHASE phase=35 allocations=0 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=35 events=[0,0,1,17,0,8,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
INDEX_IO_SHAPE shape=O1_only_h_B operation=compare all_reached_failures=PASS
A_ALLOCATION_PHASE phase=36 allocations=9 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
A_CALLBACK_PHASE phase=36 callbacks=371 IO_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=36 events=[0,0,12,81,0,36,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
INDEX_IO_SHAPE shape=O1_only_h_B operation=live all_reached_failures=PASS
A_ALLOCATION_PHASE phase=37 allocations=2 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
A_CALLBACK_PHASE phase=37 callbacks=9 IO_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=37 events=[0,0,4,51,0,23,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
INDEX_IO_SHAPE shape=O1_only_h_B operation=range all_reached_failures=PASS
A_ALLOCATION_PHASE phase=38 allocations=96 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
A_CALLBACK_PHASE phase=38 callbacks=12 IO_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=38 events=[18,36,25,303,203,302,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
INDEX_IO_SHAPE shape=store_loss_B operation=append all_reached_failures=PASS
A_ALLOCATION_PHASE phase=39 allocations=0 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=39 events=[0,0,4,43,0,24,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
INDEX_IO_SHAPE shape=store_loss_B operation=compare all_reached_failures=PASS
A_ALLOCATION_PHASE phase=40 allocations=9 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
A_CALLBACK_PHASE phase=40 callbacks=559 IO_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=40 events=[0,0,6,132,0,66,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
INDEX_IO_SHAPE shape=store_loss_B operation=live all_reached_failures=PASS
A_ALLOCATION_PHASE phase=41 allocations=6 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
A_CALLBACK_PHASE phase=41 callbacks=27 IO_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=41 events=[0,0,8,206,0,90,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
INDEX_IO_SHAPE shape=store_loss_B operation=range all_reached_failures=PASS
IO_RESOURCE injections=43642 kinds=8 cleanup=PASS candidate_publication=none_on_failure
WIDE_OFFSETS metadata_index_sources=4295032832 ordinal_bits=41 sources=2 used=0 peak=80099
CANONICAL_WORD_PADDING PASS padded_bytes=3 padding_only=equal real_field_change=rejected native_byte_guard=retained cleanup=0
TIMING elapsed_seconds=711.037 load_start=(9.95556640625, 13.37841796875, 14.609375) load_end=(9.978515625, 12.2744140625, 13.4794921875)
RUN io-guard-clang exit=0 elapsed_seconds=711.376 load_start=(9.95556640625, 13.37841796875, 14.609375) load_end=(9.978515625, 12.2744140625, 13.4794921875)
```

</details>

<details>
<summary>gcc-16: --io-resources --resource-foundation --limit-diagnostic (tape-read guard) RIG_ARGS — exit 0</summary>

```console
LIMIT_DIAGNOSTIC PASS limit=9915598 used=9829783 requested=85816 exact_fit=PASS one_under=LIMIT cleanup=0
RESOURCE_INJECTIONS {"allocations":169,"callbacks":[9,0,0,54,296,1117],"tested":3290}
RESOURCE_INJECTIONS {"allocations":192,"callbacks":[8,0,0,61,331,1612],"tested":4408}
RESOURCE_INJECTIONS {"allocations":192,"callbacks":[9,0,0,55,301,1552],"tested":4218}
RESOURCE_INJECTIONS {"allocations":224,"callbacks":[138,0,0,942,4744,1287],"tested":14670}
RESOURCE_FOUNDATION witnesses=4 injections=26586 cleanup=PASS scope=rebuild_project_replay_allocations_and_adapter_callbacks
IO_PHASE phase=0 events=[18,36,30,452,257,402,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
IO_PHASE phase=1 events=[0,0,5,30,17,39,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
IO_PHASE phase=2 events=[0,0,6,141,0,66,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
IO_PHASE phase=3 events=[0,0,7,290,0,119,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
IO_PHASE phase=4 events=[0,0,0,0,0,18,18,18] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
IO_PHASE phase=5 events=[0,0,0,0,0,0,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
IO_PHASE phase=6 events=[0,0,2,1,24,14,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
IO_PHASE phase=7 events=[0,0,0,9,0,6,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
A_ALLOCATION_PHASE phase=8 allocations=20 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
A_CALLBACK_PHASE phase=8 callbacks=8 IO_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=8 events=[0,0,122,392,178,337,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
IO_PHASE phase=9 events=[0,0,0,0,0,0,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
A_ALLOCATION_PHASE phase=10 allocations=9 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
A_CALLBACK_PHASE phase=10 callbacks=556 IO_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=10 events=[0,0,52,282,0,165,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
IO_PHASE phase=11 events=[0,0,10,61,0,37,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
A_ALLOCATION_PHASE phase=12 allocations=25 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
A_CALLBACK_PHASE phase=12 callbacks=8 IO_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=12 events=[0,0,58,197,121,208,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
A_ALLOCATION_PHASE phase=13 allocations=4 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
A_CALLBACK_PHASE phase=13 callbacks=17 IO_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=13 events=[0,0,31,172,0,123,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
A_ALLOCATION_PHASE phase=14 allocations=14 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
A_CALLBACK_PHASE phase=14 callbacks=8 IO_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=14 events=[0,0,41,155,65,148,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
A_ALLOCATION_PHASE phase=15 allocations=0 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=15 events=[0,0,8,48,0,30,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
A_ALLOCATION_PHASE phase=16 allocations=9 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
A_CALLBACK_PHASE phase=16 callbacks=477 IO_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=16 events=[0,0,19,215,0,124,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
A_ALLOCATION_PHASE phase=17 allocations=4 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
A_CALLBACK_PHASE phase=17 callbacks=26 IO_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=17 events=[0,0,55,301,0,205,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
A_ALLOCATION_PHASE phase=18 allocations=22 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
A_CALLBACK_PHASE phase=18 callbacks=8 IO_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=18 events=[0,0,62,220,89,195,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
A_ALLOCATION_PHASE phase=19 allocations=0 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=19 events=[0,0,6,43,0,28,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
A_ALLOCATION_PHASE phase=20 allocations=9 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
A_CALLBACK_PHASE phase=20 callbacks=414 IO_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=20 events=[0,0,20,149,0,78,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
A_ALLOCATION_PHASE phase=21 allocations=4 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
A_CALLBACK_PHASE phase=21 callbacks=20 IO_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=21 events=[0,0,39,220,0,148,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
A_ALLOCATION_PHASE phase=22 allocations=20 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
A_CALLBACK_PHASE phase=22 callbacks=8 IO_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=22 events=[0,0,111,350,177,310,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
INDEX_IO_SHAPE shape=touching_calls operation=append all_reached_failures=PASS
A_ALLOCATION_PHASE phase=23 allocations=0 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=23 events=[0,0,8,45,0,20,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
INDEX_IO_SHAPE shape=touching_calls operation=compare all_reached_failures=PASS
A_ALLOCATION_PHASE phase=24 allocations=9 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
A_CALLBACK_PHASE phase=24 callbacks=514 IO_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=24 events=[0,0,63,249,0,141,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
INDEX_IO_SHAPE shape=touching_calls operation=live all_reached_failures=PASS
A_ALLOCATION_PHASE phase=25 allocations=6 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
A_CALLBACK_PHASE phase=25 callbacks=36 IO_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=25 events=[0,0,95,469,0,288,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
INDEX_IO_SHAPE shape=touching_calls operation=range all_reached_failures=PASS
A_ALLOCATION_PHASE phase=26 allocations=20 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
A_CALLBACK_PHASE phase=26 callbacks=8 IO_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=26 events=[0,0,123,369,170,338,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
INDEX_IO_SHAPE shape=masks_snapshots operation=append all_reached_failures=PASS
A_ALLOCATION_PHASE phase=27 allocations=0 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=27 events=[0,0,11,57,0,38,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
INDEX_IO_SHAPE shape=masks_snapshots operation=compare all_reached_failures=PASS
A_ALLOCATION_PHASE phase=28 allocations=9 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
A_CALLBACK_PHASE phase=28 callbacks=564 IO_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=28 events=[0,0,58,267,0,165,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
INDEX_IO_SHAPE shape=masks_snapshots operation=live all_reached_failures=PASS
A_ALLOCATION_PHASE phase=29 allocations=6 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
A_CALLBACK_PHASE phase=29 callbacks=31 IO_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=29 events=[0,0,97,408,0,250,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
INDEX_IO_SHAPE shape=masks_snapshots operation=range all_reached_failures=PASS
A_ALLOCATION_PHASE phase=30 allocations=22 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
A_CALLBACK_PHASE phase=30 callbacks=8 IO_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=30 events=[0,0,125,392,189,345,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
INDEX_IO_SHAPE shape=catalog_growth operation=append all_reached_failures=PASS
A_ALLOCATION_PHASE phase=31 allocations=0 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=31 events=[0,0,16,58,0,34,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
INDEX_IO_SHAPE shape=catalog_growth operation=compare all_reached_failures=PASS
A_ALLOCATION_PHASE phase=32 allocations=11 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
A_CALLBACK_PHASE phase=32 callbacks=757 IO_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=32 events=[0,0,69,312,0,183,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
INDEX_IO_SHAPE shape=catalog_growth operation=live all_reached_failures=PASS
A_ALLOCATION_PHASE phase=33 allocations=6 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
A_CALLBACK_PHASE phase=33 callbacks=37 IO_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=33 events=[0,0,114,470,0,310,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
INDEX_IO_SHAPE shape=catalog_growth operation=range all_reached_failures=PASS
A_ALLOCATION_PHASE phase=34 allocations=69 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
A_CALLBACK_PHASE phase=34 callbacks=6 IO_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=34 events=[18,36,21,108,108,136,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
INDEX_IO_SHAPE shape=O1_only_h_B operation=append all_reached_failures=PASS
A_ALLOCATION_PHASE phase=35 allocations=0 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=35 events=[0,0,1,17,0,8,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
INDEX_IO_SHAPE shape=O1_only_h_B operation=compare all_reached_failures=PASS
A_ALLOCATION_PHASE phase=36 allocations=9 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
A_CALLBACK_PHASE phase=36 callbacks=371 IO_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=36 events=[0,0,12,81,0,36,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
INDEX_IO_SHAPE shape=O1_only_h_B operation=live all_reached_failures=PASS
A_ALLOCATION_PHASE phase=37 allocations=2 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
A_CALLBACK_PHASE phase=37 callbacks=9 IO_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=37 events=[0,0,4,51,0,23,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
INDEX_IO_SHAPE shape=O1_only_h_B operation=range all_reached_failures=PASS
A_ALLOCATION_PHASE phase=38 allocations=96 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
A_CALLBACK_PHASE phase=38 callbacks=12 IO_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=38 events=[18,36,25,303,203,302,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
INDEX_IO_SHAPE shape=store_loss_B operation=append all_reached_failures=PASS
A_ALLOCATION_PHASE phase=39 allocations=0 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=39 events=[0,0,4,43,0,24,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
INDEX_IO_SHAPE shape=store_loss_B operation=compare all_reached_failures=PASS
A_ALLOCATION_PHASE phase=40 allocations=9 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
A_CALLBACK_PHASE phase=40 callbacks=559 IO_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=40 events=[0,0,6,132,0,66,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
INDEX_IO_SHAPE shape=store_loss_B operation=live all_reached_failures=PASS
A_ALLOCATION_PHASE phase=41 allocations=6 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
A_CALLBACK_PHASE phase=41 callbacks=27 IO_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=41 events=[0,0,8,206,0,90,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
INDEX_IO_SHAPE shape=store_loss_B operation=range all_reached_failures=PASS
IO_RESOURCE injections=43642 kinds=8 cleanup=PASS candidate_publication=none_on_failure
WIDE_OFFSETS metadata_index_sources=4295032832 ordinal_bits=41 sources=2 used=0 peak=80291
CANONICAL_WORD_PADDING PASS padded_bytes=3 padding_only=equal real_field_change=rejected native_byte_guard=retained cleanup=0
TIMING elapsed_seconds=741.844 load_start=(8.94189453125, 11.93310546875, 13.33642578125) load_end=(9.84326171875, 10.4833984375, 11.83544921875)
RUN io-guard-gcc exit=0 elapsed_seconds=742.185 load_start=(8.94189453125, 11.93310546875, 13.33642578125) load_end=(9.84326171875, 10.4833984375, 11.83544921875)
```

</details>

<details>
<summary>clang: --b-cost RIG_ARGS — exit 0</summary>

```console
B_COST_SAMPLE shape=calls N=100000 build=1 complete_N=100000 physical_calls=25860 descriptor_bound=110512 logical_seeks=118669 work=82641746 work_bound=1473604976 R=0_stricter
B_COST_SAMPLE shape=calls N=100000 build=2 complete_N=100001 physical_calls=25860 descriptor_bound=110513 logical_seeks=118672 work=82642779 work_bound=1473619712 R=0_stricter
B_COST_SHAPE shape=calls N=100000 builds=2 elapsed_seconds=8.278 load_start=(6.71923828125, 16.04638671875, 29.65673828125) load_end=(7.06982421875, 15.81396484375, 29.4150390625)
B_COST_SAMPLE shape=calls N=1000000 build=1 complete_N=1000000 physical_calls=255647 descriptor_bound=1100512 logical_seeks=1181369 work=894619362 work_bound=17040005744 R=0_stricter
B_COST_SAMPLE shape=calls N=1000000 build=2 complete_N=1000001 physical_calls=255646 descriptor_bound=1100513 logical_seeks=1181370 work=894617672 work_bound=17040022784 R=0_stricter
B_COST_SHAPE shape=calls N=1000000 builds=2 elapsed_seconds=100.632 load_start=(7.06982421875, 15.81396484375, 29.4150390625) load_end=(21.7568359375, 18.0966796875, 28.76806640625)
B_COST_SAMPLE shape=touching N=100000 build=1 complete_N=100000 physical_calls=18949 descriptor_bound=80513 logical_seeks=113427 work=64639037 work_bound=1468805024 R=0_stricter
B_COST_SAMPLE shape=touching N=100000 build=2 complete_N=100001 physical_calls=18949 descriptor_bound=80514 logical_seeks=113430 work=64641581 work_bound=1468819760 R=0_stricter
B_COST_SHAPE shape=touching N=100000 builds=2 elapsed_seconds=7.392 load_start=(21.7568359375, 18.0966796875, 28.76806640625) load_end=(21.37548828125, 18.078125, 28.69873046875)
B_COST_SAMPLE shape=touching N=1000000 build=1 complete_N=1000000 physical_calls=186783 descriptor_bound=800513 logical_seeks=1129104 work=702080806 work_bound=16992005792 R=0_stricter
B_COST_SAMPLE shape=touching N=1000000 build=2 complete_N=1000001 physical_calls=186781 descriptor_bound=800514 logical_seeks=1129110 work=702074943 work_bound=16992022832 R=0_stricter
B_COST_SHAPE shape=touching N=1000000 builds=2 elapsed_seconds=76.179 load_start=(21.37548828125, 18.078125, 28.69873046875) load_end=(17.90625, 17.6904296875, 27.6513671875)
B_COST_SAMPLE shape=masks N=100000 build=1 complete_N=100000 physical_calls=20909 descriptor_bound=90512 logical_seeks=65073 work=73198820 work_bound=933604720 R=0_stricter
B_COST_SAMPLE shape=masks N=100000 build=2 complete_N=100001 physical_calls=20909 descriptor_bound=90513 logical_seeks=65076 work=73200828 work_bound=933618688 R=0_stricter
B_COST_SHAPE shape=masks N=100000 builds=2 elapsed_seconds=8.501 load_start=(17.90625, 17.6904296875, 27.6513671875) load_end=(20.9697265625, 18.3310546875, 27.7607421875)
B_COST_SAMPLE shape=masks N=1000000 build=1 complete_N=1000000 physical_calls=206285 descriptor_bound=900512 logical_seeks=645527 work=803745331 work_bound=10872005488 R=0_stricter
B_COST_SAMPLE shape=masks N=1000000 build=2 complete_N=1000001 physical_calls=206285 descriptor_bound=900513 logical_seeks=645532 work=803760745 work_bound=10872021760 R=0_stricter
B_COST_SHAPE shape=masks N=1000000 builds=2 elapsed_seconds=114.918 load_start=(20.9697265625, 18.3310546875, 27.7607421875) load_end=(31.23828125, 22.94140625, 28.3857421875)
B_COST_SAMPLE shape=failures N=100000 build=1 complete_N=100000 physical_calls=13520 descriptor_bound=65512 logical_seeks=59603 work=47279826 work_bound=1159204672 R=0_stricter
B_COST_SAMPLE shape=failures N=100000 build=2 complete_N=100001 physical_calls=13520 descriptor_bound=65513 logical_seeks=59610 work=47282809 work_bound=1159213984 R=0_stricter
B_COST_SHAPE shape=failures N=100000 builds=2 elapsed_seconds=8.781 load_start=(31.23828125, 22.94140625, 28.3857421875) load_end=(31.86376953125, 23.35302734375, 28.46826171875)
B_COST_SAMPLE shape=failures N=1000000 build=1 complete_N=1000000 physical_calls=132566 descriptor_bound=650512 logical_seeks=591003 work=514968738 work_bound=14152005696 R=0_stricter
B_COST_SAMPLE shape=failures N=1000000 build=2 complete_N=1000001 physical_calls=132566 descriptor_bound=650513 logical_seeks=591008 work=514974582 work_bound=14152017056 R=0_stricter
B_COST_SHAPE shape=failures N=1000000 builds=2 elapsed_seconds=94.313 load_start=(31.86376953125, 23.35302734375, 28.46826171875) load_end=(30.94921875, 24.97119140625, 28.52880859375)
B_COST_SAMPLE shape=closure N=100000 build=1 complete_N=100000 physical_calls=776 descriptor_bound=20513 logical_seeks=40 work=9884192 work_bound=921609440 R=0_stricter
B_COST_SAMPLE shape=closure N=100000 build=2 complete_N=100001 physical_calls=1012 descriptor_bound=20513 logical_seeks=285 work=10285466 work_bound=921618704 R=0_stricter
B_COST_SHAPE shape=closure N=100000 builds=2 elapsed_seconds=1.511 load_start=(30.94921875, 24.97119140625, 28.52880859375) load_end=(30.94921875, 24.97119140625, 28.52880859375)
B_COST_SAMPLE shape=closure N=1000000 build=1 complete_N=1000000 physical_calls=7040 descriptor_bound=200513 logical_seeks=40 work=108662284 work_bound=10752010976 R=0_stricter
B_COST_SAMPLE shape=closure N=1000000 build=2 complete_N=1000001 physical_calls=9261 descriptor_bound=200513 logical_seeks=2266 work=112671587 work_bound=10752021776 R=0_stricter
B_COST_SHAPE shape=closure N=1000000 builds=2 elapsed_seconds=14.287 load_start=(30.94921875, 24.97119140625, 28.52880859375) load_end=(32.3408203125, 25.53515625, 28.66552734375)
B_COST_SAMPLE shape=catalog N=100000 build=1 complete_N=100000 physical_calls=30806 descriptor_bound=120512 logical_seeks=121053 work=103096211 work_bound=1475204960 R=0_stricter
B_COST_SHAPE shape=catalog N=100000 builds=1 elapsed_seconds=11.914 load_start=(32.3408203125, 25.53515625, 28.66552734375) load_end=(32.54736328125, 25.7978515625, 28.7216796875)
B_COST_SAMPLE shape=catalog N=1000000 build=1 complete_N=1000000 physical_calls=304976 descriptor_bound=1200512 logical_seeks=1205178 work=1139865371 work_bound=17056005728 R=0_stricter
B_COST_SHAPE shape=catalog N=1000000 builds=1 elapsed_seconds=132.691 load_start=(32.54736328125, 25.7978515625, 28.7216796875) load_end=(28.5244140625, 26.1279296875, 28.380859375)
B_COST_SAMPLE shape=horizon N=100000 build=1 complete_N=100000 physical_calls=635 descriptor_bound=10512 logical_seeks=86 work=5914680 work_bound=435204496 R=0_stricter
B_COST_SAMPLE shape=horizon N=100000 build=2 complete_N=100001 physical_calls=635 descriptor_bound=10513 logical_seeks=86 work=5914732 work_bound=435208848 R=0_stricter
B_COST_SAMPLE shape=horizon N=100000 build=3 complete_N=100001 physical_calls=635 descriptor_bound=10513 logical_seeks=86 work=5914732 work_bound=435208848 R=0_stricter
B_COST_SHAPE shape=horizon N=100000 builds=3 elapsed_seconds=1.738 load_start=(28.5244140625, 26.1279296875, 28.380859375) load_end=(28.5244140625, 26.1279296875, 28.380859375)
B_COST_SAMPLE shape=horizon N=1000000 build=1 complete_N=1000000 physical_calls=5690 descriptor_bound=100512 logical_seeks=86 work=65706979 work_bound=5120005264 R=0_stricter
B_COST_SAMPLE shape=horizon N=1000000 build=2 complete_N=1000001 physical_calls=5690 descriptor_bound=100513 logical_seeks=86 work=65707339 work_bound=5120010384 R=0_stricter
B_COST_SAMPLE shape=horizon N=1000000 build=3 complete_N=1000001 physical_calls=5690 descriptor_bound=100513 logical_seeks=86 work=65707339 work_bound=5120010384 R=0_stricter
B_COST_SHAPE shape=horizon N=1000000 builds=3 elapsed_seconds=17.006 load_start=(28.5244140625, 26.1279296875, 28.380859375) load_end=(27.3720703125, 26.0078125, 28.2841796875)
B_COST_SAMPLE shape=loss N=100000 build=1 complete_N=100000 physical_calls=12076 descriptor_bound=58012 logical_seeks=33739 work=50153245 work_bound=813204736 R=0_stricter
B_COST_SAMPLE shape=loss N=100000 build=2 complete_N=100001 physical_calls=12076 descriptor_bound=58013 logical_seeks=33737 work=50153520 work_bound=813209424 R=0_stricter
B_COST_SAMPLE shape=loss N=100000 build=3 complete_N=100002 physical_calls=12076 descriptor_bound=58014 logical_seeks=33739 work=50154452 work_bound=813214112 R=0_stricter
B_COST_SAMPLE shape=loss N=100000 build=4 complete_N=100003 physical_calls=12062 descriptor_bound=58014 logical_seeks=33737 work=50155663 work_bound=813218800 R=0_stricter
B_COST_SAMPLE shape=loss N=100000 build=5 complete_N=100003 physical_calls=12062 descriptor_bound=58014 logical_seeks=33737 work=50155663 work_bound=813218800 R=0_stricter
B_COST_SHAPE shape=loss N=100000 builds=5 elapsed_seconds=23.358 load_start=(27.3720703125, 26.0078125, 28.2841796875) load_end=(31.3759765625, 26.9970703125, 28.5849609375)
B_COST_SAMPLE shape=loss N=1000000 build=1 complete_N=1000000 physical_calls=118337 descriptor_bound=575512 logical_seeks=332511 work=556823881 work_bound=9476005504 R=0_stricter
B_COST_SAMPLE shape=loss N=1000000 build=2 complete_N=1000001 physical_calls=118339 descriptor_bound=575513 logical_seeks=332513 work=556828848 work_bound=9476010960 R=0_stricter
B_COST_SAMPLE shape=loss N=1000000 build=3 complete_N=1000002 physical_calls=118336 descriptor_bound=575514 logical_seeks=332510 work=556825667 work_bound=9476016416 R=0_stricter
B_COST_SAMPLE shape=loss N=1000000 build=4 complete_N=1000003 physical_calls=118336 descriptor_bound=575514 logical_seeks=332516 work=556828204 work_bound=9476021872 R=0_stricter
B_COST_SAMPLE shape=loss N=1000000 build=5 complete_N=1000003 physical_calls=118336 descriptor_bound=575514 logical_seeks=332516 work=556828204 work_bound=9476021872 R=0_stricter
B_COST_SHAPE shape=loss N=1000000 builds=5 elapsed_seconds=212.567 load_start=(31.3759765625, 26.9970703125, 28.5849609375) load_end=(28.45947265625, 28.08203125, 28.71826171875)
B_COST PASS shapes=8 scales=100000,1000000 builds=38 physical_descriptors_and_complete_work=bounded hash=3dfa0cd635749b0a7f9a7fc24bf7559b08fd00d95fa504327dd8d624fea52fb8
TIMING elapsed_seconds=841.636 load_start=(6.376953125, 16.30322265625, 29.9072265625) load_end=(28.45947265625, 28.08203125, 28.71826171875)
RUN b-cost-final-clang exit=0 elapsed_seconds=841.726 load_start=(6.376953125, 16.30322265625, 29.9072265625) load_end=(28.45947265625, 28.08203125, 28.71826171875)
```

</details>

<details>
<summary>gcc-16: --b-cost RIG_ARGS — exit 0</summary>

```console
B_COST_SAMPLE shape=calls N=100000 build=1 complete_N=100000 physical_calls=25860 descriptor_bound=110512 logical_seeks=118669 work=82641746 work_bound=1473604976 R=0_stricter
B_COST_SAMPLE shape=calls N=100000 build=2 complete_N=100001 physical_calls=25860 descriptor_bound=110513 logical_seeks=118672 work=82642779 work_bound=1473619712 R=0_stricter
B_COST_SHAPE shape=calls N=100000 builds=2 elapsed_seconds=8.893 load_start=(9.60205078125, 18.98828125, 24.73046875) load_end=(9.72998046875, 18.7080078125, 24.56396484375)
B_COST_SAMPLE shape=calls N=1000000 build=1 complete_N=1000000 physical_calls=255647 descriptor_bound=1100512 logical_seeks=1181369 work=894619362 work_bound=17040005744 R=0_stricter
B_COST_SAMPLE shape=calls N=1000000 build=2 complete_N=1000001 physical_calls=255646 descriptor_bound=1100513 logical_seeks=1181370 work=894617672 work_bound=17040022784 R=0_stricter
B_COST_SHAPE shape=calls N=1000000 builds=2 elapsed_seconds=74.532 load_start=(9.72998046875, 18.7080078125, 24.56396484375) load_end=(8.79150390625, 16.46044921875, 23.2177734375)
B_COST_SAMPLE shape=touching N=100000 build=1 complete_N=100000 physical_calls=18949 descriptor_bound=80513 logical_seeks=113427 work=64639037 work_bound=1468805024 R=0_stricter
B_COST_SAMPLE shape=touching N=100000 build=2 complete_N=100001 physical_calls=18949 descriptor_bound=80514 logical_seeks=113430 work=64641581 work_bound=1468819760 R=0_stricter
B_COST_SHAPE shape=touching N=100000 builds=2 elapsed_seconds=5.013 load_start=(8.79150390625, 16.46044921875, 23.2177734375) load_end=(8.72802734375, 16.31982421875, 23.12841796875)
B_COST_SAMPLE shape=touching N=1000000 build=1 complete_N=1000000 physical_calls=186783 descriptor_bound=800513 logical_seeks=1129104 work=702080806 work_bound=16992005792 R=0_stricter
B_COST_SAMPLE shape=touching N=1000000 build=2 complete_N=1000001 physical_calls=186781 descriptor_bound=800514 logical_seeks=1129110 work=702074943 work_bound=16992022832 R=0_stricter
B_COST_SHAPE shape=touching N=1000000 builds=2 elapsed_seconds=52.625 load_start=(8.72802734375, 16.31982421875, 23.12841796875) load_end=(7.09716796875, 14.58203125, 22.0537109375)
B_COST_SAMPLE shape=masks N=100000 build=1 complete_N=100000 physical_calls=20909 descriptor_bound=90512 logical_seeks=65073 work=73198820 work_bound=933604720 R=0_stricter
B_COST_SAMPLE shape=masks N=100000 build=2 complete_N=100001 physical_calls=20909 descriptor_bound=90513 logical_seeks=65076 work=73200828 work_bound=933618688 R=0_stricter
B_COST_SHAPE shape=masks N=100000 builds=2 elapsed_seconds=5.161 load_start=(7.09716796875, 14.58203125, 22.0537109375) load_end=(7.16943359375, 14.47265625, 21.97119140625)
B_COST_SAMPLE shape=masks N=1000000 build=1 complete_N=1000000 physical_calls=206285 descriptor_bound=900512 logical_seeks=645527 work=803745331 work_bound=10872005488 R=0_stricter
B_COST_SAMPLE shape=masks N=1000000 build=2 complete_N=1000001 physical_calls=206285 descriptor_bound=900513 logical_seeks=645532 work=803760745 work_bound=10872021760 R=0_stricter
B_COST_SHAPE shape=masks N=1000000 builds=2 elapsed_seconds=58.119 load_start=(7.16943359375, 14.47265625, 21.97119140625) load_end=(6.34033203125, 13.0380859375, 20.96826171875)
B_COST_SAMPLE shape=failures N=100000 build=1 complete_N=100000 physical_calls=13520 descriptor_bound=65512 logical_seeks=59603 work=47279826 work_bound=1159204672 R=0_stricter
B_COST_SAMPLE shape=failures N=100000 build=2 complete_N=100001 physical_calls=13520 descriptor_bound=65513 logical_seeks=59610 work=47282809 work_bound=1159213984 R=0_stricter
B_COST_SHAPE shape=failures N=100000 builds=2 elapsed_seconds=3.514 load_start=(6.34033203125, 13.0380859375, 20.96826171875) load_end=(6.23291015625, 12.904296875, 20.87451171875)
B_COST_SAMPLE shape=failures N=1000000 build=1 complete_N=1000000 physical_calls=132566 descriptor_bound=650512 logical_seeks=591003 work=514968738 work_bound=14152005696 R=0_stricter
B_COST_SAMPLE shape=failures N=1000000 build=2 complete_N=1000001 physical_calls=132566 descriptor_bound=650513 logical_seeks=591008 work=514974582 work_bound=14152017056 R=0_stricter
B_COST_SHAPE shape=failures N=1000000 builds=2 elapsed_seconds=36.451 load_start=(6.23291015625, 12.904296875, 20.87451171875) load_end=(6.3623046875, 12.20068359375, 20.29638671875)
B_COST_SAMPLE shape=closure N=100000 build=1 complete_N=100000 physical_calls=776 descriptor_bound=20513 logical_seeks=40 work=9884192 work_bound=921609440 R=0_stricter
B_COST_SAMPLE shape=closure N=100000 build=2 complete_N=100001 physical_calls=1012 descriptor_bound=20513 logical_seeks=285 work=10285466 work_bound=921618704 R=0_stricter
B_COST_SHAPE shape=closure N=100000 builds=2 elapsed_seconds=0.463 load_start=(6.3623046875, 12.20068359375, 20.29638671875) load_end=(6.3623046875, 12.20068359375, 20.29638671875)
B_COST_SAMPLE shape=closure N=1000000 build=1 complete_N=1000000 physical_calls=7040 descriptor_bound=200513 logical_seeks=40 work=108662284 work_bound=10752010976 R=0_stricter
B_COST_SAMPLE shape=closure N=1000000 build=2 complete_N=1000001 physical_calls=9261 descriptor_bound=200513 logical_seeks=2266 work=112671587 work_bound=10752021776 R=0_stricter
B_COST_SHAPE shape=closure N=1000000 builds=2 elapsed_seconds=4.415 load_start=(6.3623046875, 12.20068359375, 20.29638671875) load_end=(6.3330078125, 12.09765625, 20.21240234375)
B_COST_SAMPLE shape=catalog N=100000 build=1 complete_N=100000 physical_calls=30806 descriptor_bound=120512 logical_seeks=121053 work=103096211 work_bound=1475204960 R=0_stricter
B_COST_SHAPE shape=catalog N=100000 builds=1 elapsed_seconds=4.442 load_start=(6.3330078125, 12.09765625, 20.21240234375) load_end=(6.38623046875, 12.0126953125, 20.134765625)
B_COST_SAMPLE shape=catalog N=1000000 build=1 complete_N=1000000 physical_calls=304976 descriptor_bound=1200512 logical_seeks=1205178 work=1139865371 work_bound=17056005728 R=0_stricter
B_COST_SHAPE shape=catalog N=1000000 builds=1 elapsed_seconds=51.041 load_start=(6.38623046875, 12.0126953125, 20.134765625) load_end=(6.6689453125, 11.17236328125, 19.35595703125)
B_COST_SAMPLE shape=horizon N=100000 build=1 complete_N=100000 physical_calls=635 descriptor_bound=10512 logical_seeks=86 work=5914680 work_bound=435204496 R=0_stricter
B_COST_SAMPLE shape=horizon N=100000 build=2 complete_N=100001 physical_calls=635 descriptor_bound=10513 logical_seeks=86 work=5914732 work_bound=435208848 R=0_stricter
B_COST_SAMPLE shape=horizon N=100000 build=3 complete_N=100001 physical_calls=635 descriptor_bound=10513 logical_seeks=86 work=5914732 work_bound=435208848 R=0_stricter
B_COST_SHAPE shape=horizon N=100000 builds=3 elapsed_seconds=0.533 load_start=(6.6689453125, 11.17236328125, 19.35595703125) load_end=(6.6689453125, 11.17236328125, 19.35595703125)
B_COST_SAMPLE shape=horizon N=1000000 build=1 complete_N=1000000 physical_calls=5690 descriptor_bound=100512 logical_seeks=86 work=65706979 work_bound=5120005264 R=0_stricter
B_COST_SAMPLE shape=horizon N=1000000 build=2 complete_N=1000001 physical_calls=5690 descriptor_bound=100513 logical_seeks=86 work=65707339 work_bound=5120010384 R=0_stricter
B_COST_SAMPLE shape=horizon N=1000000 build=3 complete_N=1000001 physical_calls=5690 descriptor_bound=100513 logical_seeks=86 work=65707339 work_bound=5120010384 R=0_stricter
B_COST_SHAPE shape=horizon N=1000000 builds=3 elapsed_seconds=5.017 load_start=(6.6689453125, 11.17236328125, 19.35595703125) load_end=(6.85546875, 11.13623046875, 19.294921875)
B_COST_SAMPLE shape=loss N=100000 build=1 complete_N=100000 physical_calls=12076 descriptor_bound=58012 logical_seeks=33739 work=50153245 work_bound=813204736 R=0_stricter
B_COST_SAMPLE shape=loss N=100000 build=2 complete_N=100001 physical_calls=12076 descriptor_bound=58013 logical_seeks=33737 work=50153520 work_bound=813209424 R=0_stricter
B_COST_SAMPLE shape=loss N=100000 build=3 complete_N=100002 physical_calls=12076 descriptor_bound=58014 logical_seeks=33739 work=50154452 work_bound=813214112 R=0_stricter
B_COST_SAMPLE shape=loss N=100000 build=4 complete_N=100003 physical_calls=12062 descriptor_bound=58014 logical_seeks=33737 work=50155663 work_bound=813218800 R=0_stricter
B_COST_SAMPLE shape=loss N=100000 build=5 complete_N=100003 physical_calls=12062 descriptor_bound=58014 logical_seeks=33737 work=50155663 work_bound=813218800 R=0_stricter
B_COST_SHAPE shape=loss N=100000 builds=5 elapsed_seconds=8.253 load_start=(6.85546875, 11.13623046875, 19.294921875) load_end=(6.87060546875, 10.99951171875, 19.15087890625)
B_COST_SAMPLE shape=loss N=1000000 build=1 complete_N=1000000 physical_calls=118337 descriptor_bound=575512 logical_seeks=332511 work=556823881 work_bound=9476005504 R=0_stricter
B_COST_SAMPLE shape=loss N=1000000 build=2 complete_N=1000001 physical_calls=118339 descriptor_bound=575513 logical_seeks=332513 work=556828848 work_bound=9476010960 R=0_stricter
B_COST_SAMPLE shape=loss N=1000000 build=3 complete_N=1000002 physical_calls=118336 descriptor_bound=575514 logical_seeks=332510 work=556825667 work_bound=9476016416 R=0_stricter
B_COST_SAMPLE shape=loss N=1000000 build=4 complete_N=1000003 physical_calls=118336 descriptor_bound=575514 logical_seeks=332516 work=556828204 work_bound=9476021872 R=0_stricter
B_COST_SAMPLE shape=loss N=1000000 build=5 complete_N=1000003 physical_calls=118336 descriptor_bound=575514 logical_seeks=332516 work=556828204 work_bound=9476021872 R=0_stricter
B_COST_SHAPE shape=loss N=1000000 builds=5 elapsed_seconds=89.180 load_start=(6.87060546875, 10.99951171875, 19.15087890625) load_end=(6.30859375, 9.81494140625, 17.87890625)
B_COST PASS shapes=8 scales=100000,1000000 builds=38 physical_descriptors_and_complete_work=bounded hash=3dfa0cd635749b0a7f9a7fc24bf7559b08fd00d95fa504327dd8d624fea52fb8
TIMING elapsed_seconds=439.622 load_start=(9.4833984375, 19.97265625, 25.27197265625) load_end=(6.30859375, 9.81494140625, 17.87890625)
RUN b-cost-final-gcc exit=0 elapsed_seconds=439.764 load_start=(9.4833984375, 19.97265625, 25.27197265625) load_end=(6.30859375, 9.81494140625, 17.87890625)
```

</details>

<details>
<summary>clang: --b-catalog-access --catalog-scale --controls RIG_ARGS — exit 0</summary>

```console
B_CATALOG_ACCESS N=100000 source=previous elapsed_seconds=21.168 load_start=(7.06982421875, 15.81396484375, 29.4150390625) load_end=(10.4716796875, 16.02099609375, 29.17236328125)
B_CATALOG_ACCESS N=100000 source=sequential elapsed_seconds=8.307 load_start=(10.4716796875, 16.02099609375, 29.17236328125) load_end=(10.75390625, 15.9873046875, 29.0830078125)
B_CATALOG_BYTES N=100000 initial_and_after_append=equal bytes=208401958 differences=0 hash=14fb80361341d7b51263f0b9f7fcd1c7a530bf305087d0aa6e5c9988419fd72b
B_CATALOG_ACCESS N=1000000 source=previous elapsed_seconds=363.334 load_start=(10.75390625, 15.9873046875, 29.0830078125) load_end=(31.09765625, 24.6025390625, 28.48779296875)
B_CATALOG_ACCESS N=1000000 source=sequential elapsed_seconds=153.611 load_start=(31.09765625, 24.6025390625, 28.48779296875) load_end=(28.4228515625, 25.91064453125, 28.37548828125)
B_CATALOG_BYTES N=1000000 initial_and_after_append=equal bytes=2084001958 differences=0 hash=a389af811abe0dff80baa4d8e7077de79d5d69bb5f0bec6b445889ff782920fc
CONTROL-B-catalog-row-walk KILLED assertion=B_DESCRIPTORS physical_calls=5933429 bound=120512 elapsed_seconds=83.679 load_start=(27.92138671875, 26.04248046875, 28.33740234375) load_end=(28.9658203125, 27.16845703125, 28.56591796875)
B_CATALOG_ACCESS PASS complete_W_A_and_sources=byte_identical continuation_after_B=equal
CATALOG_SAMPLE {"N": 100000, "W_observations": 100001, "before": 107654900, "numerical_hash": "abf2bcb758cc6127f73ad31982564dc1e17cde45fd9a2d9371d40ca6c9f373b1", "peak": 107841564, "queries": [[2000116, 0, 0, 0, 0, 0, 0], [2000115, 0, 0, 0, 0, 0, 0]], "reached": false, "retained": 107832844, "status": "OK", "used": 0, "work": [3188, 41, 0, 1, 1122, 2209, 0]} elapsed_seconds=24.513 load_start=(28.9658203125, 27.16845703125, 28.56591796875) load_end=(30.634765625, 27.77783203125, 28.7490234375)
CATALOG_SAMPLE {"N": 1000000, "W_observations": 1000001, "before": 826978036, "numerical_hash": "46f3960a7cf194a40ec4223bd92a6037d8a7a6a241781f89c27767674fe4c793", "peak": 827164700, "queries": [[20000116, 0, 0, 0, 0, 0, 0], [20000115, 0, 0, 0, 0, 0, 0]], "reached": false, "retained": 827155980, "status": "OK", "used": 0, "work": [3744, 41, 0, 1, 1609, 2698, 0]} elapsed_seconds=167.495 load_start=(30.634765625, 27.77783203125, 28.7490234375) load_end=(21.85888671875, 26.53759765625, 28.13671875)
CATALOG_SAMPLE {"N": 100000, "W_observations": 100001, "before": 107654900, "numerical_hash": "abf2bcb758cc6127f73ad31982564dc1e17cde45fd9a2d9371d40ca6c9f373b1", "peak": 107841564, "queries": [[2000116, 0, 0, 0, 0, 0, 0], [2000115, 0, 0, 0, 0, 0, 0]], "reached": true, "retained": 107832844, "status": "OK", "used": 0, "work": [1403001, 41, 0, 1, 1122, 2209, 0]} elapsed_seconds=10.044 load_start=(20.7490234375, 26.2294921875, 28.0185546875) load_end=(18.794921875, 25.62939453125, 27.7841796875)
CONTROL-catalog-linear-lookup KILLED assertion=APPEND_WORK complete_independent_rows_and_typed_W=equal
CATALOG_SCALE PASS records=100000,1000000 complete_rows=streamed real_cardinality=charged clean_LIMIT_separate_from_semantic_depth results=OK,OK
TIMING elapsed_seconds=890.629 load_start=(6.376953125, 16.30322265625, 29.9072265625) load_end=(18.794921875, 25.62939453125, 27.7841796875)
RUN b-catalog-clang exit=0 elapsed_seconds=890.734 load_start=(6.376953125, 16.30322265625, 29.9072265625) load_end=(18.794921875, 25.62939453125, 27.7841796875)
```

</details>

<details>
<summary>gcc-16: --b-catalog-access RIG_ARGS — exit 0</summary>

```console
B_CATALOG_ACCESS N=100000 source=previous elapsed_seconds=19.196 load_start=(10.4208984375, 10.27685546875, 17.40869140625) load_end=(9.6591796875, 10.11181640625, 17.18359375)
B_CATALOG_ACCESS N=100000 source=sequential elapsed_seconds=6.511 load_start=(9.6591796875, 10.11181640625, 17.18359375) load_end=(9.52587890625, 10.07666015625, 17.12939453125)
B_CATALOG_BYTES N=100000 initial_and_after_append=equal bytes=208401958 differences=0 hash=14fb80361341d7b51263f0b9f7fcd1c7a530bf305087d0aa6e5c9988419fd72b
B_CATALOG_ACCESS N=1000000 source=previous elapsed_seconds=271.678 load_start=(9.52587890625, 10.07666015625, 17.12939453125) load_end=(14.02978515625, 10.744140625, 15.3974609375)
B_CATALOG_ACCESS N=1000000 source=sequential elapsed_seconds=100.136 load_start=(14.02978515625, 10.744140625, 15.3974609375) load_end=(19.26708984375, 14.74755859375, 16.52392578125)
B_CATALOG_BYTES N=1000000 initial_and_after_append=equal bytes=2084001958 differences=0 hash=a389af811abe0dff80baa4d8e7077de79d5d69bb5f0bec6b445889ff782920fc
CONTROL-B-catalog-row-walk KILLED assertion=B_DESCRIPTORS physical_calls=5933429 bound=120512 elapsed_seconds=53.363 load_start=(19.62744140625, 15.5791015625, 16.71728515625) load_end=(17.46826171875, 15.7333984375, 16.70703125)
B_CATALOG_ACCESS PASS complete_W_A_and_sources=byte_identical continuation_after_B=equal
TIMING elapsed_seconds=565.491 load_start=(6.193359375, 9.6728515625, 17.73388671875) load_end=(17.46826171875, 15.7333984375, 16.70703125)
RUN b-catalog-gcc exit=0 elapsed_seconds=566.082 load_start=(6.193359375, 9.6728515625, 17.73388671875) load_end=(17.46826171875, 15.7333984375, 16.70703125)
```

</details>

<details>
<summary>clang: --contract-accounting RIG_ARGS — exit 0</summary>

```console
M01.fields KILLED witness=1 assertion=schema
M01.no-answer KILLED witness=1 assertion=schema
M02.right-inclusive KILLED witness=2 assertion=counts
M02.left-exclusive KILLED witness=2 assertion=counts
M02.apportion KILLED witness=2 assertion=scheduler
M03.closing-values KILLED witness=3 assertion=scheduler
M04.bridge-gap KILLED witness=4 assertion=classes
M04.omit-outside KILLED witness=4 assertion=classes
M05.earlier-zero KILLED witness=5 assertion=classes
M06.invent-start KILLED witness=6 assertion=classes
M06.drop-subrow-word KILLED witness=6 assertion=classes
M07.lexical KILLED witness=lexical assertion=classes
M07.merge-counts KILLED witness=7 assertion=counts
M08.redundant-completion KILLED witness=8 assertion=counts
M08.discard-boundary KILLED witness=8 assertion=scheduler
M09.exit-as-close KILLED witness=9 assertion=counts
M09.publish-bounded KILLED witness=9 assertion=scheduler
M10.complete-at-stop KILLED witness=10 assertion=counts
M11.bound-as-return KILLED witness=11 assertion=counts
M11.named-bound KILLED witness=11 assertion=classes
M12.double-disposition KILLED witness=12 assertion=counts
M13.require-predecessor KILLED witness=13 assertion=coverage
M13.erase-known-word KILLED witness=13 assertion=classes
M14.named-file-endpoints KILLED witness=14 assertion=classes
M15.ignore-ownership-occupation KILLED witness=15 assertion=classes
M15.ignore-ownership-count KILLED witness=15 assertion=counts
M16.word-zero KILLED witness=16 assertion=classes
M16.outside KILLED witness=16 assertion=classes
M17.exclude-uncertainty KILLED witness=17 assertion=classes
M17.drop-unclassified-count KILLED witness=17 assertion=counts
M18.unknown-exit-word KILLED witness=18 assertion=classes
M18.entry-stamp KILLED witness=exit-stamp assertion=counts
M19.raw62-count KILLED witness=19 assertion=counts
M19.ignore-endpoints KILLED witness=19 assertion=scheduler
M20.raw63-named KILLED witness=20 assertion=classes
M21.point-duration KILLED witness=21 assertion=classes
M21.point-at-exit KILLED witness=21 assertion=counts
M21.omit-row-point KILLED witness=21 assertion=counts
M22.every-raw32 KILLED witness=22 assertion=counts
M23.per-episode KILLED witness=23 assertion=counts
M24.attached-latch-point KILLED witness=24 assertion=counts
M24.substitute-latch-word KILLED witness=24 assertion=classes
M25.drop-orphan-point KILLED witness=25 assertion=counts
M26.complete-bound KILLED witness=26 assertion=counts
M26.consumed-marker KILLED witness=26 assertion=counts
M27.sum-supports KILLED witness=27 assertion=classes
M27.choose-conflicting-word KILLED witness=27 assertion=classes
M28.store-priority KILLED witness=28 assertion=classes
M28.call-priority KILLED witness=28 assertion=classes
M28.restore-remainders KILLED witness=28 assertion=classes
M29.exclude-raw-remainder KILLED witness=29 assertion=classes
M30.counter-snapshots KILLED witness=30 assertion=scheduler
M30.loss-overlay KILLED witness=30 assertion=classes
M31.also-at-start KILLED witness=31 assertion=scheduler
M32.reason3-snapshot KILLED witness=reason3-end assertion=scheduler
M33.sum-mask-lengths KILLED witness=33 assertion=classes
M34.restore-before-loss KILLED witness=34 assertion=classes
M35.keep-named KILLED witness=35 assertion=counts
M35.erase-completion KILLED witness=35 assertion=counts
M35.query-clipped-mask KILLED witness=35 assertion=counts
M36.reconstruct-in-loss KILLED witness=36 assertion=counts
M36.omit-qualification KILLED witness=36 assertion=qualifications
M37.discard-empty-before-W KILLED witness=37 assertion=counts
M37.positive-empty-mask KILLED witness=37 assertion=classes
M38.ignore-hook4-mask KILLED witness=38 assertion=classes
M39.errno-snapshot KILLED witness=39 assertion=scheduler
M39.syscall-snapshot KILLED witness=39 assertion=scheduler
M40.witness-envelope KILLED witness=40 assertion=coverage
M40.scheduler-envelope KILLED witness=40 assertion=coverage
M41.diagnostic-split KILLED witness=41 assertion=scheduler
M42.carry-forward KILLED witness=42 assertion=scheduler
M42.terminal-pre1 KILLED witness=42 assertion=scheduler
M43.omit-retry KILLED witness=43 assertion=scheduler
M43.omit-timeout KILLED witness=43 assertion=scheduler
M44.zero-is-null KILLED witness=44 assertion=scheduler
M44.force-asleep KILLED witness=44 assertion=scheduler
M45.wrap-negative-P KILLED witness=45 assertion=scheduler
M45.clamp-negative-P KILLED witness=45 assertion=scheduler
M45.remove-completion KILLED witness=45 assertion=counts
M46.only-P-monotone KILLED witness=46 assertion=scheduler
M47.clamp-CPU KILLED witness=47 assertion=scheduler
M48.first KILLED witness=48 assertion=scheduler
M48.last KILLED witness=48 assertion=scheduler
M48.minimum KILLED witness=48 assertion=scheduler
M48.maximum KILLED witness=48 assertion=scheduler
M49.agreement-is-conflict KILLED witness=49 assertion=scheduler
M50.outer-endpoints-only KILLED witness=50 assertion=qualifications
M51.absent-is-zero KILLED witness=51 assertion=scheduler
M51.empty-is-unavailable KILLED witness=51 assertion=scheduler
M52.one-pid KILLED witness=52 assertion=scheduler
M52.one-segment KILLED witness=wake-local assertion=scheduler
M52.one-window KILLED witness=52 assertion=scheduler
M53.sum-counters KILLED witness=53 assertion=missing_wake
M53.select-first KILLED witness=53 assertion=missing_wake
M53.select-last KILLED witness=53 assertion=missing_wake
M53.drop-second-reason KILLED witness=53 assertion=scheduler
M54.accept-no-flag16 KILLED witness=54 assertion=status
M54.query-before-refusal KILLED witness=54 assertion=status
M55.query-before-refusal KILLED witness=55 assertion=status
M55.salvage-no-terminal KILLED witness=55 assertion=status
M56.trust-terminal-close KILLED witness=56 assertion=status
M57.default-writer-errors KILLED witness=57 assertion=status
M58.boolean KILLED witness=58 assertion=status
M58.string KILLED witness=58 assertion=status
M58.fraction KILLED witness=58 assertion=status
M58.oversized KILLED witness=oversized-window assertion=status
M58.shape KILLED witness=58 assertion=status
M59.equal-edges KILLED witness=59 assertion=status
M60.swap-reversed KILLED witness=60 assertion=status
M61.combine-cumulative-lifetimes KILLED witness=61 assertion=scheduler
M62.carry-zero-store KILLED witness=62 assertion=counts
M62.allocate-reuse-gap KILLED witness=62 assertion=coverage
M63.binary64-totals KILLED witness=63 assertion=scheduler
M64.binary64-stamps KILLED witness=64 assertion=classes
M64.boundary-overflow KILLED witness=64 assertion=classes
M65.exit-from-zero KILLED witness=65 assertion=coverage
M66.extend-boundary KILLED witness=66 assertion=coverage
M66.post-boundary-count KILLED witness=post-boundary assertion=counts
M67.require-duration KILLED witness=67 assertion=counts
M67.require-envelope-occupation KILLED witness=67 assertion=counts
M68.drop-interior-snapshot KILLED witness=68 assertion=scheduler
M68.invent-query-snapshot KILLED witness=68 assertion=scheduler
M69.uncertainty-before-loss KILLED witness=69 assertion=classes
M69.discard-secondary-reasons KILLED witness=69 assertion=scheduler
M69.double-clipped-length KILLED witness=69 assertion=classes
M70.first67-from-zero KILLED witness=first67-earlier-span assertion=classes
M70.invent-completion KILLED witness=70 assertion=counts
M70.invent-unclassified KILLED witness=70 assertion=counts
M71.thread-hits-as-waits KILLED witness=71 assertion=counts
M71.fabricate-thread-lifetimes KILLED witness=71 assertion=lifetimes
M71.post-stop-diagnostic-evidence KILLED witness=71 assertion=qualifications
M72.label-infers-missing-call KILLED witness=72 assertion=counts
M72.unsupported-correction KILLED witness=72 assertion=scheduler
M73.barrier-end-for-support KILLED witness=73 assertion=counts
M73.barrier-end-for-disposition KILLED witness=73 assertion=counts
M74.closed-address-edge KILLED witness=74 assertion=qualifications
M75.skip-conflicted-adjacency KILLED witness=75 assertion=qualifications
M76.query-local-qualifications KILLED witness=76 assertion=qualifications
M76.lifetime-failure-poisons-local-split KILLED witness=76 assertion=scheduler
M77.omit-reason2-end KILLED witness=reason2-conflict assertion=qualifications
M77.also-at-start KILLED witness=77 assertion=scheduler
M78.masked-named-completion KILLED witness=78 assertion=counts
M78.erase-unattributed-completion KILLED witness=78 assertion=counts
M79.erase-open-word KILLED witness=79 assertion=classes
M79.open-is-named KILLED witness=79 assertion=classes
M79.publish-open-split KILLED witness=79 assertion=scheduler
M79.complete-open KILLED witness=79 assertion=counts
M80.publish-CPU-alone KILLED witness=80 assertion=scheduler
M81.omit-pre67-support KILLED witness=81 assertion=classes
M81.use-unsequenced-witness KILLED witness=81 assertion=classes
M82.store-before-barrier KILLED witness=82 assertion=counts
M82.discard-empty-hook4 KILLED witness=82 assertion=counts
M83.guess-flag256-word KILLED witness=83 assertion=classes
M83.open-over-conflict KILLED witness=83 assertion=classes
M84.open-over-start-unknown KILLED witness=84 assertion=classes
M84.omit-open-disposition KILLED witness=84 assertion=counts
M85.independent-lifetime-only KILLED witness=85 assertion=counts
M85.all-on-one-word KILLED witness=85 assertion=counts
M85.one-completion-per-word KILLED witness=85 assertion=counts
M86.zero-support-inside-mask KILLED witness=86 assertion=counts
M87.require-W-for-raw-conflict KILLED witness=87 assertion=classes
M88.preceding-span-start KILLED witness=88 assertion=classes
M89.bounded-over-conflict KILLED witness=89 assertion=classes
M89.erase-unanimous-word KILLED witness=89 assertion=classes
M89.sum-overlapping-supports KILLED witness=89 assertion=classes
M90.start-unknown-over-loss KILLED witness=90 assertion=classes
M90.loss-is-end-bound KILLED witness=90 assertion=classes
M91.mutate-stream-runtime KILLED witness=2 assertion=input_unchanged complete_JSON=identical
M91.mutate-waits-runtime KILLED witness=2 assertion=input_unchanged complete_JSON=identical
M61.delivery-order NOT_EXPRESSED: The adapter supplies S-resolved lifetime records and W observations. It has no physical delivery positions; its cursor ordinals are canonical within a lifetime. P3 does not assign raw records across lifetime groups. A delivery-order assignment mutant belongs to S; an upstream admission failure would not be an accounting kill. M61.combine-cumulative-lifetimes separately tests P3 isolation.
AM_RETAINED ids=91 alternatives=170 semantic_kills=169 not_expressed=1 survived=0 invalid=0 stored_rebuild_resume_replay_query=PASS elapsed_seconds=826.272 load_start=(6.90185546875, 15.92919921875, 29.53564453125) load_end=(29.9794921875, 28.37060546875, 28.82275390625)
TIMING elapsed_seconds=835.378 load_start=(6.3466796875, 16.1318359375, 29.76708984375) load_end=(29.9794921875, 28.37060546875, 28.82275390625)
RUN am-final-clang exit=0 elapsed_seconds=835.484 load_start=(6.3466796875, 16.1318359375, 29.76708984375) load_end=(29.9794921875, 28.37060546875, 28.82275390625)
```

</details>

<details>
<summary>clang: --io-resources --resource-foundation --limit-diagnostic RIG_ARGS — exit 0</summary>

```console
LIMIT_DIAGNOSTIC PASS limit=9913510 used=9827719 requested=85792 exact_fit=PASS one_under=LIMIT cleanup=0
RESOURCE_INJECTIONS {"allocations":169,"callbacks":[9,0,0,54,296,1117],"tested":3290}
RESOURCE_INJECTIONS {"allocations":192,"callbacks":[8,0,0,61,331,1612],"tested":4408}
RESOURCE_INJECTIONS {"allocations":192,"callbacks":[9,0,0,55,301,1552],"tested":4218}
RESOURCE_INJECTIONS {"allocations":224,"callbacks":[138,0,0,942,4744,1287],"tested":14670}
RESOURCE_FOUNDATION witnesses=4 injections=26586 cleanup=PASS scope=rebuild_project_replay_allocations_and_adapter_callbacks
IO_PHASE phase=0 events=[18,36,30,452,257,402,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
IO_PHASE phase=1 events=[0,0,5,30,17,39,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
IO_PHASE phase=2 events=[0,0,6,141,0,66,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
IO_PHASE phase=3 events=[0,0,7,290,0,119,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
IO_PHASE phase=4 events=[0,0,0,0,0,18,18,18] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
IO_PHASE phase=5 events=[0,0,0,0,0,0,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
IO_PHASE phase=6 events=[0,0,2,1,24,14,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
IO_PHASE phase=7 events=[0,0,0,9,0,6,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
A_ALLOCATION_PHASE phase=8 allocations=20 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
A_CALLBACK_PHASE phase=8 callbacks=8 IO_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=8 events=[0,0,122,392,178,337,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
IO_PHASE phase=9 events=[0,0,0,0,0,0,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
A_ALLOCATION_PHASE phase=10 allocations=9 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
A_CALLBACK_PHASE phase=10 callbacks=556 IO_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=10 events=[0,0,52,282,0,165,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
IO_PHASE phase=11 events=[0,0,10,61,0,37,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
A_ALLOCATION_PHASE phase=12 allocations=25 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
A_CALLBACK_PHASE phase=12 callbacks=8 IO_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=12 events=[0,0,58,197,121,208,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
A_ALLOCATION_PHASE phase=13 allocations=4 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
A_CALLBACK_PHASE phase=13 callbacks=17 IO_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=13 events=[0,0,31,172,0,123,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
A_ALLOCATION_PHASE phase=14 allocations=14 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
A_CALLBACK_PHASE phase=14 callbacks=8 IO_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=14 events=[0,0,41,155,65,148,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
A_ALLOCATION_PHASE phase=15 allocations=0 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=15 events=[0,0,8,48,0,30,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
A_ALLOCATION_PHASE phase=16 allocations=9 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
A_CALLBACK_PHASE phase=16 callbacks=477 IO_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=16 events=[0,0,19,215,0,124,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
A_ALLOCATION_PHASE phase=17 allocations=4 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
A_CALLBACK_PHASE phase=17 callbacks=26 IO_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=17 events=[0,0,55,301,0,205,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
A_ALLOCATION_PHASE phase=18 allocations=22 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
A_CALLBACK_PHASE phase=18 callbacks=8 IO_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=18 events=[0,0,62,220,89,195,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
A_ALLOCATION_PHASE phase=19 allocations=0 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=19 events=[0,0,6,43,0,28,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
A_ALLOCATION_PHASE phase=20 allocations=9 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
A_CALLBACK_PHASE phase=20 callbacks=414 IO_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=20 events=[0,0,20,149,0,78,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
A_ALLOCATION_PHASE phase=21 allocations=4 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
A_CALLBACK_PHASE phase=21 callbacks=20 IO_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=21 events=[0,0,39,220,0,148,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
A_ALLOCATION_PHASE phase=22 allocations=20 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
A_CALLBACK_PHASE phase=22 callbacks=8 IO_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=22 events=[0,0,111,350,177,310,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
INDEX_IO_SHAPE shape=touching_calls operation=append all_reached_failures=PASS
A_ALLOCATION_PHASE phase=23 allocations=0 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=23 events=[0,0,8,45,0,20,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
INDEX_IO_SHAPE shape=touching_calls operation=compare all_reached_failures=PASS
A_ALLOCATION_PHASE phase=24 allocations=9 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
A_CALLBACK_PHASE phase=24 callbacks=514 IO_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=24 events=[0,0,63,249,0,141,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
INDEX_IO_SHAPE shape=touching_calls operation=live all_reached_failures=PASS
A_ALLOCATION_PHASE phase=25 allocations=6 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
A_CALLBACK_PHASE phase=25 callbacks=36 IO_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=25 events=[0,0,95,469,0,288,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
INDEX_IO_SHAPE shape=touching_calls operation=range all_reached_failures=PASS
A_ALLOCATION_PHASE phase=26 allocations=20 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
A_CALLBACK_PHASE phase=26 callbacks=8 IO_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=26 events=[0,0,123,369,170,338,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
INDEX_IO_SHAPE shape=masks_snapshots operation=append all_reached_failures=PASS
A_ALLOCATION_PHASE phase=27 allocations=0 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=27 events=[0,0,11,57,0,38,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
INDEX_IO_SHAPE shape=masks_snapshots operation=compare all_reached_failures=PASS
A_ALLOCATION_PHASE phase=28 allocations=9 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
A_CALLBACK_PHASE phase=28 callbacks=564 IO_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=28 events=[0,0,58,267,0,165,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
INDEX_IO_SHAPE shape=masks_snapshots operation=live all_reached_failures=PASS
A_ALLOCATION_PHASE phase=29 allocations=6 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
A_CALLBACK_PHASE phase=29 callbacks=31 IO_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=29 events=[0,0,97,408,0,250,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
INDEX_IO_SHAPE shape=masks_snapshots operation=range all_reached_failures=PASS
A_ALLOCATION_PHASE phase=30 allocations=22 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
A_CALLBACK_PHASE phase=30 callbacks=8 IO_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=30 events=[0,0,125,392,189,345,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
INDEX_IO_SHAPE shape=catalog_growth operation=append all_reached_failures=PASS
A_ALLOCATION_PHASE phase=31 allocations=0 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=31 events=[0,0,16,58,0,34,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
INDEX_IO_SHAPE shape=catalog_growth operation=compare all_reached_failures=PASS
A_ALLOCATION_PHASE phase=32 allocations=11 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
A_CALLBACK_PHASE phase=32 callbacks=757 IO_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=32 events=[0,0,69,312,0,183,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
INDEX_IO_SHAPE shape=catalog_growth operation=live all_reached_failures=PASS
A_ALLOCATION_PHASE phase=33 allocations=6 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
A_CALLBACK_PHASE phase=33 callbacks=37 IO_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=33 events=[0,0,114,470,0,310,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
INDEX_IO_SHAPE shape=catalog_growth operation=range all_reached_failures=PASS
A_ALLOCATION_PHASE phase=34 allocations=69 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
A_CALLBACK_PHASE phase=34 callbacks=6 IO_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=34 events=[18,36,21,108,108,136,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
INDEX_IO_SHAPE shape=O1_only_h_B operation=append all_reached_failures=PASS
A_ALLOCATION_PHASE phase=35 allocations=0 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=35 events=[0,0,1,17,0,8,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
INDEX_IO_SHAPE shape=O1_only_h_B operation=compare all_reached_failures=PASS
A_ALLOCATION_PHASE phase=36 allocations=9 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
A_CALLBACK_PHASE phase=36 callbacks=371 IO_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=36 events=[0,0,12,81,0,36,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
INDEX_IO_SHAPE shape=O1_only_h_B operation=live all_reached_failures=PASS
A_ALLOCATION_PHASE phase=37 allocations=2 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
A_CALLBACK_PHASE phase=37 callbacks=9 IO_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=37 events=[0,0,4,51,0,23,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
INDEX_IO_SHAPE shape=O1_only_h_B operation=range all_reached_failures=PASS
A_ALLOCATION_PHASE phase=38 allocations=96 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
A_CALLBACK_PHASE phase=38 callbacks=12 IO_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=38 events=[18,36,25,303,203,302,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
INDEX_IO_SHAPE shape=store_loss_B operation=append all_reached_failures=PASS
A_ALLOCATION_PHASE phase=39 allocations=0 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=39 events=[0,0,4,43,0,24,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
INDEX_IO_SHAPE shape=store_loss_B operation=compare all_reached_failures=PASS
A_ALLOCATION_PHASE phase=40 allocations=9 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
A_CALLBACK_PHASE phase=40 callbacks=559 IO_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=40 events=[0,0,6,132,0,66,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
INDEX_IO_SHAPE shape=store_loss_B operation=live all_reached_failures=PASS
A_ALLOCATION_PHASE phase=41 allocations=6 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
A_CALLBACK_PHASE phase=41 callbacks=27 IO_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=41 events=[0,0,8,206,0,90,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
INDEX_IO_SHAPE shape=store_loss_B operation=range all_reached_failures=PASS
IO_RESOURCE injections=43642 kinds=8 cleanup=PASS candidate_publication=none_on_failure
WIDE_OFFSETS metadata_index_sources=4295032832 ordinal_bits=41 sources=2 used=0 peak=80099
CANONICAL_WORD_PADDING PASS padded_bytes=3 padding_only=equal real_field_change=rejected native_byte_guard=retained cleanup=0
TIMING elapsed_seconds=869.504 load_start=(17.142578125, 17.56640625, 27.78759765625) load_end=(10.47216796875, 18.71240234375, 24.53125)
RUN io-final-clang exit=0 elapsed_seconds=869.720 load_start=(17.142578125, 17.56640625, 27.78759765625) load_end=(10.47216796875, 18.71240234375, 24.53125)
```

</details>

<details>
<summary>gcc-16: --io-resources --resource-foundation --limit-diagnostic RIG_ARGS — exit 0</summary>

```console
LIMIT_DIAGNOSTIC PASS limit=9915598 used=9829783 requested=85816 exact_fit=PASS one_under=LIMIT cleanup=0
RESOURCE_INJECTIONS {"allocations":169,"callbacks":[9,0,0,54,296,1117],"tested":3290}
RESOURCE_INJECTIONS {"allocations":192,"callbacks":[8,0,0,61,331,1612],"tested":4408}
RESOURCE_INJECTIONS {"allocations":192,"callbacks":[9,0,0,55,301,1552],"tested":4218}
RESOURCE_INJECTIONS {"allocations":224,"callbacks":[138,0,0,942,4744,1287],"tested":14670}
RESOURCE_FOUNDATION witnesses=4 injections=26586 cleanup=PASS scope=rebuild_project_replay_allocations_and_adapter_callbacks
IO_PHASE phase=0 events=[18,36,30,452,257,402,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
IO_PHASE phase=1 events=[0,0,5,30,17,39,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
IO_PHASE phase=2 events=[0,0,6,141,0,66,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
IO_PHASE phase=3 events=[0,0,7,290,0,119,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
IO_PHASE phase=4 events=[0,0,0,0,0,18,18,18] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
IO_PHASE phase=5 events=[0,0,0,0,0,0,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
IO_PHASE phase=6 events=[0,0,2,1,24,14,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
IO_PHASE phase=7 events=[0,0,0,9,0,6,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
A_ALLOCATION_PHASE phase=8 allocations=20 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
A_CALLBACK_PHASE phase=8 callbacks=8 IO_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=8 events=[0,0,122,392,178,337,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
IO_PHASE phase=9 events=[0,0,0,0,0,0,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
A_ALLOCATION_PHASE phase=10 allocations=9 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
A_CALLBACK_PHASE phase=10 callbacks=556 IO_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=10 events=[0,0,52,282,0,165,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
IO_PHASE phase=11 events=[0,0,10,61,0,37,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
A_ALLOCATION_PHASE phase=12 allocations=25 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
A_CALLBACK_PHASE phase=12 callbacks=8 IO_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=12 events=[0,0,58,197,121,208,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
A_ALLOCATION_PHASE phase=13 allocations=4 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
A_CALLBACK_PHASE phase=13 callbacks=17 IO_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=13 events=[0,0,31,172,0,123,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
A_ALLOCATION_PHASE phase=14 allocations=14 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
A_CALLBACK_PHASE phase=14 callbacks=8 IO_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=14 events=[0,0,41,155,65,148,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
A_ALLOCATION_PHASE phase=15 allocations=0 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=15 events=[0,0,8,48,0,30,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
A_ALLOCATION_PHASE phase=16 allocations=9 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
A_CALLBACK_PHASE phase=16 callbacks=477 IO_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=16 events=[0,0,19,215,0,124,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
A_ALLOCATION_PHASE phase=17 allocations=4 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
A_CALLBACK_PHASE phase=17 callbacks=26 IO_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=17 events=[0,0,55,301,0,205,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
A_ALLOCATION_PHASE phase=18 allocations=22 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
A_CALLBACK_PHASE phase=18 callbacks=8 IO_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=18 events=[0,0,62,220,89,195,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
A_ALLOCATION_PHASE phase=19 allocations=0 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=19 events=[0,0,6,43,0,28,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
A_ALLOCATION_PHASE phase=20 allocations=9 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
A_CALLBACK_PHASE phase=20 callbacks=414 IO_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=20 events=[0,0,20,149,0,78,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
A_ALLOCATION_PHASE phase=21 allocations=4 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
A_CALLBACK_PHASE phase=21 callbacks=20 IO_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=21 events=[0,0,39,220,0,148,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
A_ALLOCATION_PHASE phase=22 allocations=20 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
A_CALLBACK_PHASE phase=22 callbacks=8 IO_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=22 events=[0,0,111,350,177,310,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
INDEX_IO_SHAPE shape=touching_calls operation=append all_reached_failures=PASS
A_ALLOCATION_PHASE phase=23 allocations=0 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=23 events=[0,0,8,45,0,20,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
INDEX_IO_SHAPE shape=touching_calls operation=compare all_reached_failures=PASS
A_ALLOCATION_PHASE phase=24 allocations=9 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
A_CALLBACK_PHASE phase=24 callbacks=514 IO_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=24 events=[0,0,63,249,0,141,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
INDEX_IO_SHAPE shape=touching_calls operation=live all_reached_failures=PASS
A_ALLOCATION_PHASE phase=25 allocations=6 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
A_CALLBACK_PHASE phase=25 callbacks=36 IO_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=25 events=[0,0,95,469,0,288,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
INDEX_IO_SHAPE shape=touching_calls operation=range all_reached_failures=PASS
A_ALLOCATION_PHASE phase=26 allocations=20 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
A_CALLBACK_PHASE phase=26 callbacks=8 IO_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=26 events=[0,0,123,369,170,338,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
INDEX_IO_SHAPE shape=masks_snapshots operation=append all_reached_failures=PASS
A_ALLOCATION_PHASE phase=27 allocations=0 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=27 events=[0,0,11,57,0,38,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
INDEX_IO_SHAPE shape=masks_snapshots operation=compare all_reached_failures=PASS
A_ALLOCATION_PHASE phase=28 allocations=9 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
A_CALLBACK_PHASE phase=28 callbacks=564 IO_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=28 events=[0,0,58,267,0,165,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
INDEX_IO_SHAPE shape=masks_snapshots operation=live all_reached_failures=PASS
A_ALLOCATION_PHASE phase=29 allocations=6 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
A_CALLBACK_PHASE phase=29 callbacks=31 IO_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=29 events=[0,0,97,408,0,250,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
INDEX_IO_SHAPE shape=masks_snapshots operation=range all_reached_failures=PASS
A_ALLOCATION_PHASE phase=30 allocations=22 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
A_CALLBACK_PHASE phase=30 callbacks=8 IO_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=30 events=[0,0,125,392,189,345,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
INDEX_IO_SHAPE shape=catalog_growth operation=append all_reached_failures=PASS
A_ALLOCATION_PHASE phase=31 allocations=0 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=31 events=[0,0,16,58,0,34,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
INDEX_IO_SHAPE shape=catalog_growth operation=compare all_reached_failures=PASS
A_ALLOCATION_PHASE phase=32 allocations=11 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
A_CALLBACK_PHASE phase=32 callbacks=757 IO_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=32 events=[0,0,69,312,0,183,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
INDEX_IO_SHAPE shape=catalog_growth operation=live all_reached_failures=PASS
A_ALLOCATION_PHASE phase=33 allocations=6 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
A_CALLBACK_PHASE phase=33 callbacks=37 IO_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=33 events=[0,0,114,470,0,310,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
INDEX_IO_SHAPE shape=catalog_growth operation=range all_reached_failures=PASS
A_ALLOCATION_PHASE phase=34 allocations=69 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
A_CALLBACK_PHASE phase=34 callbacks=6 IO_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=34 events=[18,36,21,108,108,136,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
INDEX_IO_SHAPE shape=O1_only_h_B operation=append all_reached_failures=PASS
A_ALLOCATION_PHASE phase=35 allocations=0 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=35 events=[0,0,1,17,0,8,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
INDEX_IO_SHAPE shape=O1_only_h_B operation=compare all_reached_failures=PASS
A_ALLOCATION_PHASE phase=36 allocations=9 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
A_CALLBACK_PHASE phase=36 callbacks=371 IO_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=36 events=[0,0,12,81,0,36,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
INDEX_IO_SHAPE shape=O1_only_h_B operation=live all_reached_failures=PASS
A_ALLOCATION_PHASE phase=37 allocations=2 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
A_CALLBACK_PHASE phase=37 callbacks=9 IO_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=37 events=[0,0,4,51,0,23,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
INDEX_IO_SHAPE shape=O1_only_h_B operation=range all_reached_failures=PASS
A_ALLOCATION_PHASE phase=38 allocations=96 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
A_CALLBACK_PHASE phase=38 callbacks=12 IO_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=38 events=[18,36,25,303,203,302,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
INDEX_IO_SHAPE shape=store_loss_B operation=append all_reached_failures=PASS
A_ALLOCATION_PHASE phase=39 allocations=0 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=39 events=[0,0,4,43,0,24,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
INDEX_IO_SHAPE shape=store_loss_B operation=compare all_reached_failures=PASS
A_ALLOCATION_PHASE phase=40 allocations=9 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
A_CALLBACK_PHASE phase=40 callbacks=559 IO_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=40 events=[0,0,6,132,0,66,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
INDEX_IO_SHAPE shape=store_loss_B operation=live all_reached_failures=PASS
A_ALLOCATION_PHASE phase=41 allocations=6 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
A_CALLBACK_PHASE phase=41 callbacks=27 IO_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=41 events=[0,0,8,206,0,90,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
INDEX_IO_SHAPE shape=store_loss_B operation=range all_reached_failures=PASS
IO_RESOURCE injections=43642 kinds=8 cleanup=PASS candidate_publication=none_on_failure
WIDE_OFFSETS metadata_index_sources=4295032832 ordinal_bits=41 sources=2 used=0 peak=80291
CANONICAL_WORD_PADDING PASS padded_bytes=3 padding_only=equal real_field_change=rejected native_byte_guard=retained cleanup=0
TIMING elapsed_seconds=689.394 load_start=(6.193359375, 9.6728515625, 17.73388671875) load_end=(10.91748046875, 13.62548828125, 15.71875)
RUN io-final-gcc exit=0 elapsed_seconds=689.711 load_start=(6.193359375, 9.6728515625, 17.73388671875) load_end=(10.91748046875, 13.62548828125, 15.71875)
```

</details>

<details>
<summary>gcc-16: --frontier-edits --product-edits --controls --horizon-work --frontier-coverage --audit-coverage --random-histories 600 --jobs 4 RIG_ARGS — exit 0</summary>

```console
APPEND_REGRESSIONS packets=11 kinds={"APPEND_WORK": 1, "B1": 6, "B2": 2, "B3": 1, "EXIT_CONFLICT": 1} differences=0
RANDOM_APPEND_PROGRESS histories=100 transitions=1200
RANDOM_APPEND_PROGRESS histories=200 transitions=2463
RANDOM_APPEND_PROGRESS histories=300 transitions=3679
RANDOM_APPEND_PROGRESS histories=400 transitions=4879
RANDOM_APPEND_PROGRESS histories=500 transitions=6116
RANDOM_APPEND_PROGRESS histories=600 transitions=7351
RANDOM_APPEND histories=600 seed=202612026 transitions=7351 differences=0 hash=69c8ea5f17b1e5c6e815f8fecfe7898b6d29a43f9ea4322c373375b4e7168aa5 corpus_hash=c0981950d000d9fda0b88f8e5afbeb41ef97d6c963caf0b0caddd4333936ba78 routes={"NEEDS_BATCH": 2194, "READY": 5157}
RANDOM_EPISODES {"call": 523, "call0": 403, "call22": 202, "callstore": 417, "cont": 183, "exit": 366, "exit_after_callstore": 58, "exit_after_hook4": 62, "exit_after_k61": 65, "exit_after_none": 122, "exit_after_store": 59, "hook1": 127, "hook4": 521, "k61": 253, "overlap": 73, "p32": 276, "raw62": 171, "raw63": 126, "retry": 197, "snap": 225, "store": 649, "store0": 267}
RANDOM_CONTEXT {"empty_moves": 3231, "jumps_ge_60s": 64, "lands_on_next_stamp": 1502, "max_chain": 4}
RANDOM_SKIPPED {}
RANDOM_RANGE_REFERENCE PASS transitions=7351 selection=independent_W_A_objects values=exact_fresh_B_bytes
RANDOM_LIVE_REFERENCE PASS transitions=7351 summaries_and_segments=cumulative_and_trailing after=EVERY_APPEND oracle=independent_F
RANDOM_APPEND_ROUTE PASS ordinary_B=0 mandatory_B=retained
RANDOM_APPEND_WORK_WORST {"bound": 2688, "d": 3, "departures": [], "family": "random", "label": "work_fragment_521:2", "n": 6, "reason": "incremental", "route": "READY", "rows": 26842464257, "t": 3, "work": [1866, 49, 0, 3, 13, 534, 0]}
RANDOM_DEFECT_CONTROL B1 KILLED assertion=completed_waits_category witness=random:202612026:7:12 execution=OK source=random_composition fresh_B_and_independent=equal
RANDOM_DEFECT_CONTROL B2 KILLED assertion=extended_segment_end witness=random:202612026:1:6 execution=OK source=random_composition fresh_B_and_independent=equal
RANDOM_DEFECT_CONTROL B3 KILLED assertion=independent_F_live_summary_pending_and_labels witness=random:202612026:422:1 execution=OK source=random_composition fresh_B_and_independent=equal
CONTROL-append-write-fragments KILLED assertion=APPEND_WORK witness=work_fragment_521:2 work=2706 bound=2688 complete_objects=equal
RANDOM_RANGE_CONTROL KILLED assertion=independent_dependency_closure witness=random:202612026:20:7 execution=OK complete_W_A_and_figures=equal shared_B_omission=true
FRONTIER_SUPPLEMENT histories=44 transitions=155 complete_B_and_independent=equal route_and_work=PASS
FRONTIER-W R06 KILLED assertion=zero-call-is-point witness=random:202612026:245:1 discarded_execution_probes=0 elapsed_seconds=46.898 load_start=(10.21630859375, 21.00439453125, 25.78271484375) load_end=(9.443359375, 19.27783203125, 24.89892578125)
FRONTIER-W R07 KILLED assertion=retain-unique-failure-after-second-user witness=frontier:failure_multiplicities:1:0 discarded_execution_probes=0 elapsed_seconds=35.257 load_start=(9.443359375, 19.27783203125, 24.89892578125) load_end=(10.01171875, 18.34228515625, 24.33154296875)
FRONTIER-W R08 KILLED assertion=discard-raw-read-anchor witness=frontier:raw-anchor-joint:0:0 discarded_execution_probes=0 elapsed_seconds=25.816 load_start=(10.01171875, 18.34228515625, 24.33154296875) load_end=(9.16455078125, 17.4775390625, 23.84619140625)
FRONTIER-W R09 KILLED assertion=tighten-bounded-end-to-entry witness=frontier:continuation_triples:1:0 discarded_execution_probes=0 elapsed_seconds=26.814 load_start=(9.16455078125, 17.4775390625, 23.84619140625) load_end=(8.6865234375, 16.56982421875, 23.2958984375)
FRONTIER-W R10 KILLED assertion=stop-is-observed-return witness=95-failure-two-outcomes source=actual-finish-anchor
FRONTIER-W R11 KILLED assertion=forget-retained-episode-identity witness=frontier:known-retry:0:1 discarded_execution_probes=0 elapsed_seconds=24.536 load_start=(7.962890625, 15.7802734375, 22.81640625) load_end=(7.3310546875, 15.00830078125, 22.333984375)
FRONTIER-W R12 KILLED assertion=discard-retry-source witness=frontier:retries:1:0 discarded_execution_probes=0 elapsed_seconds=24.443 load_start=(7.3310546875, 15.00830078125, 22.333984375) load_end=(7.07568359375, 14.33154296875, 21.87744140625)
FRONTIER-W R13 KILLED assertion=ignore-transparent-predecessor witness=frontier:transparent-predecessor:0:0 discarded_execution_probes=0 elapsed_seconds=24.415 load_start=(7.07568359375, 14.33154296875, 21.87744140625) load_end=(7.09130859375, 13.87060546875, 21.53662109375)
FRONTIER-W R14 KILLED assertion=approximate-continuation-word witness=frontier:mismatched-triple:0:0 discarded_execution_probes=0 elapsed_seconds=24.971 load_start=(7.09130859375, 13.87060546875, 21.53662109375) load_end=(6.45703125, 13.173828125, 21.0625)
FRONTIER-W R15 KILLED assertion=discard-first-store-anchor witness=frontier:latest_read_ties:0:0 discarded_execution_probes=0 elapsed_seconds=24.27 load_start=(6.45703125, 13.173828125, 21.0625) load_end=(6.31005859375, 12.59716796875, 20.62548828125)
FRONTIER-W R16 KILLED assertion=discard-closing-store-source witness=frontier:latest_read_ties:0:1 discarded_execution_probes=0 elapsed_seconds=24.185 load_start=(6.31005859375, 12.59716796875, 20.62548828125) load_end=(6.3330078125, 12.09765625, 20.21240234375)
FRONTIER-W R17 KILLED assertion=ignore-exit-interruption witness=random:202612026:29:0 discarded_execution_probes=0 elapsed_seconds=39.138 load_start=(6.3330078125, 12.09765625, 20.21240234375) load_end=(6.1162109375, 11.31640625, 19.55224609375)
FRONTIER-W R18 KILLED assertion=skip-kind61-batch-dependency witness=frontier:store_closure_at_h:0:2 discarded_execution_probes=0 elapsed_seconds=27.049 load_start=(6.1162109375, 11.31640625, 19.55224609375) load_end=(6.94677734375, 11.083984375, 19.228515625)
FRONTIER-W R19 KILLED assertion=ignore-open-store-overlap witness=random:202612026:157:0 discarded_execution_probes=0 elapsed_seconds=40.408 load_start=(6.94677734375, 11.083984375, 19.228515625) load_end=(7.095703125, 10.626953125, 18.68701171875)
FRONTIER-W R20 KILLED assertion=omit-symmetric-overlap-qualification witness=frontier:same-batch-overlap:0:0 discarded_execution_probes=0 elapsed_seconds=24.783 load_start=(7.095703125, 10.626953125, 18.68701171875) load_end=(6.72021484375, 10.25439453125, 18.318359375)
FRONTIER-W R21 KILLED assertion=ignore-accounting-only-67 witness=frontier:masks_67:0:1 discarded_execution_probes=0 elapsed_seconds=32.616 load_start=(6.72021484375, 10.25439453125, 18.318359375) load_end=(6.12353515625, 9.71826171875, 17.79736328125)
FRONTIER-W R22 KILLED assertion=freeze-silent-stop-view witness=frontier:silent-stop:0:0 discarded_execution_probes=0 elapsed_seconds=26.569 load_start=(6.12353515625, 9.71826171875, 17.79736328125) load_end=(6.33544921875, 9.48193359375, 17.4775390625)
FRONTIER-A R05 KILLED assertion=freeze-envelope-end witness=frontier:silent_context_changes:0:0 discarded_execution_probes=124 elapsed_seconds=44.64 load_start=(6.33544921875, 9.48193359375, 17.4775390625) load_end=(10.2265625, 10.23876953125, 17.353515625)
FRONTIER-A R06 KILLED assertion=discard-exterior-query-duration witness=frontier:failure_multiplicities:0:0 discarded_execution_probes=0 elapsed_seconds=30.086 load_start=(10.2265625, 10.23876953125, 17.353515625) load_end=(9.66552734375, 10.08984375, 17.05126953125)
FRONTIER-A R07 KILLED assertion=forget-67-predecessor-support witness=frontier:masks_67:0:1 discarded_execution_probes=0 elapsed_seconds=41.799 load_start=(9.66552734375, 10.08984375, 17.05126953125) load_end=(9.0068359375, 9.84619140625, 16.64013671875)
FRONTIER-A R08 KILLED assertion=keep-hook4-mask-open-after-store witness=frontier:hook4_closures:0:2 discarded_execution_probes=0 elapsed_seconds=37.225 load_start=(9.0068359375, 9.84619140625, 16.64013671875) load_end=(9.05419921875, 9.7412109375, 16.2880859375)
FRONTIER-A R09 KILLED assertion=repartition-only-suffix-of-changed-support witness=frontier:same_word_provenance:0:3 discarded_execution_probes=0 elapsed_seconds=43.314 load_start=(9.05419921875, 9.7412109375, 16.2880859375) load_end=(9.72216796875, 9.84521484375, 16.025390625)
FRONTIER-A R10 KILLED assertion=retain-old-h-evidence-boundary witness=frontier:old-h-scheduler:0:1 discarded_execution_probes=0 elapsed_seconds=31.358 load_start=(9.72216796875, 9.84521484375, 16.025390625) load_end=(9.61376953125, 9.798828125, 15.75830078125)
FRONTIER-A R11 KILLED assertion=deduplicate-snapshot-by-stamp witness=frontier:snapshot_ambiguity:0:0 discarded_execution_probes=0 elapsed_seconds=35.272 load_start=(9.61376953125, 9.798828125, 15.75830078125) load_end=(9.0927734375, 9.63232421875, 15.4560546875)
FRONTIER-A R12 KILLED assertion=lose-wake-context witness=frontier:failure_multiplicities:0:0 discarded_execution_probes=0 elapsed_seconds=31.137 load_start=(9.0927734375, 9.63232421875, 15.4560546875) load_end=(9.1748046875, 9.6015625, 15.2421875)
FRONTIER-A R13 KILLED assertion=forget-conflicted-adjacency witness=random:202612026:414:1 discarded_execution_probes=0 elapsed_seconds=179.01 load_start=(9.1748046875, 9.6015625, 15.2421875) load_end=(20.85693359375, 15.5791015625, 16.7373046875)
FRONTIER-A R14 KILLED assertion=lose-Sc-band-update witness=frontier:Sc-only-advance:0:0 discarded_execution_probes=0 elapsed_seconds=47.306 load_start=(20.85693359375, 15.5791015625, 16.7373046875) load_end=(19.3291015625, 15.916015625, 16.7998046875)
FRONTIER-A R15 KILLED assertion=omit-new-aggregate-contributions witness=frontier:new-qualification:0:0 discarded_execution_probes=0 elapsed_seconds=42.309 load_start=(19.3291015625, 15.916015625, 16.7998046875) load_end=(15.482421875, 15.3935546875, 16.5615234375)
FRONTIER-A R16 KILLED assertion=omit-crossing-query-segment witness=frontier:failure_multiplicities:0:0 discarded_execution_probes=0 elapsed_seconds=33.39 load_start=(15.482421875, 15.3935546875, 16.5615234375) load_end=(12.0048828125, 14.54541015625, 16.21240234375)
FRONTIER-A R17 KILLED assertion=ignore-original-mask-for-completion witness=random:202612026:26:0 discarded_execution_probes=0 elapsed_seconds=59.617 load_start=(12.0048828125, 14.54541015625, 16.21240234375) load_end=(10.68896484375, 13.712890625, 15.7861328125)
FRONTIER-A R18 KILLED assertion=discard-point_events witness=frontier:mismatched-triple:0:0 discarded_execution_probes=0 elapsed_seconds=34.21 load_start=(10.68896484375, 13.712890625, 15.7861328125) load_end=(10.5087890625, 13.3564453125, 15.5732421875)
FRONTIER-A R19 KILLED assertion=discard-unclassified_calls witness=frontier:retries:1:0 discarded_execution_probes=0 elapsed_seconds=31.477 load_start=(10.5087890625, 13.3564453125, 15.5732421875) load_end=(9.31494140625, 12.80810546875, 15.29736328125)
FRONTIER-A R20 KILLED assertion=move-interruption-disposition-to-current-stop witness=frontier:barrier-disposition:0:1 discarded_execution_probes=0 elapsed_seconds=28.893 load_start=(9.31494140625, 12.80810546875, 15.29736328125) load_end=(8.4501953125, 12.2666015625, 15.01416015625)
FRONTIER-A R21 KILLED assertion=include-count-at-h-in-final witness=frontier:failure_multiplicities:0:0 discarded_execution_probes=0 elapsed_seconds=24.577 load_start=(8.4501953125, 12.2666015625, 15.01416015625) load_end=(7.85791015625, 11.8251953125, 14.77490234375)
FRONTIER-A R22 KILLED assertion=retain-stale-qualification-catalog witness=frontier:new-qualification:0:0 discarded_execution_probes=0 elapsed_seconds=25.381 load_start=(7.85791015625, 11.8251953125, 14.77490234375) load_end=(7.2333984375, 11.3564453125, 14.52001953125)
FRONTIER_EDIT_RESULTS [["W R06", "KILLED"], ["W R07", "KILLED"], ["W R08", "KILLED"], ["W R09", "KILLED"], ["W R10", "KILLED"], ["W R11", "KILLED"], ["W R12", "KILLED"], ["W R13", "KILLED"], ["W R14", "KILLED"], ["W R15", "KILLED"], ["W R16", "KILLED"], ["W R17", "KILLED"], ["W R18", "KILLED"], ["W R19", "KILLED"], ["W R20", "KILLED"], ["W R21", "KILLED"], ["W R22", "KILLED"], ["A R05", "KILLED"], ["A R06", "KILLED"], ["A R07", "KILLED"], ["A R08", "KILLED"], ["A R09", "KILLED"], ["A R10", "KILLED"], ["A R11", "KILLED"], ["A R12", "KILLED"], ["A R13", "KILLED"], ["A R14", "KILLED"], ["A R15", "KILLED"], ["A R16", "KILLED"], ["A R17", "KILLED"], ["A R18", "KILLED"], ["A R19", "KILLED"], ["A R20", "KILLED"], ["A R21", "KILLED"], ["A R22", "KILLED"]]
FRONTIER_MUTANTS killed=35 survived=0 invalid=0
PRODUCT-stale-closed-fragment KILLED assertion=stale-closed-fragment witness=frontier:unknown-start-loss:0:1 discarded_execution_probes=0 elapsed_seconds=47.634 load_start=(7.2333984375, 11.3564453125, 14.52001953125) load_end=(13.23193359375, 12.310546875, 14.6884765625)
PRODUCT-retained-old-h KILLED assertion=retained-old-h witness=frontier:old-h-scheduler:0:1 discarded_execution_probes=0 elapsed_seconds=48.051 load_start=(13.23193359375, 12.310546875, 14.6884765625) load_end=(16.7734375, 13.4326171875, 14.98095703125)
PRODUCT-stale-count-cause-after-B KILLED assertion=stale-count-cause-after-B witness=frontier:unknown-start-loss:0:1 discarded_execution_probes=0 elapsed_seconds=46.014 load_start=(16.7734375, 13.4326171875, 14.98095703125) load_end=(15.49072265625, 13.55859375, 14.94580078125)
PRODUCT-query-limited-comparison KILLED assertion=query-limited-comparison witness=frontier:observed-start-loss:0:2 discarded_execution_probes=0 elapsed_seconds=48.233 load_start=(15.49072265625, 13.55859375, 14.94580078125) load_end=(15.96826171875, 14.041015625, 15.04736328125)
PRODUCT-stale-generation-accumulator KILLED assertion=stale-generation-accumulator witness=frontier:mismatched-triple:0:0 discarded_execution_probes=0 elapsed_seconds=53.282 load_start=(15.96826171875, 14.041015625, 15.04736328125) load_end=(17.3203125, 14.6015625, 15.18359375)
PRODUCT-omitted-WINDOW_CUT KILLED assertion=omitted-WINDOW_CUT witness=random:202612026:157:0 discarded_execution_probes=0 elapsed_seconds=83.716 load_start=(17.3203125, 14.6015625, 15.18359375) load_end=(15.83837890625, 14.67822265625, 15.1484375)
PRODUCT-subtraction-of-published-answers KILLED assertion=subtraction-of-published-answers witness=random:202612026:145:0 discarded_execution_probes=0 elapsed_seconds=68.746 load_start=(15.83837890625, 14.67822265625, 15.1484375) load_end=(14.5048828125, 14.74267578125, 15.14990234375)
PRODUCT-partial-generation-publication KILLED assertion=partial-generation-publication measurements=[{"attempts": 1049, "exposed": 990, "reached": 990, "trusted_preserved": true, "used": 0}]
PRODUCT-uncharged-buffer KILLED assertion=uncharged-buffer measurements=[{"buffer": 256, "charged": 33, "reached": true, "required": 1057, "used": 0}, {"buffer": 65536, "charged": 33, "reached": true, "required": 262177, "used": 0}]
RANDOM_APPEND_WORK PASS bound=128(d+t+1)ceil(log2(n+2))+8p
RANDOM_FULL_REPLAY_WORST {"I": [17, 18], "N": "random:202612026:22:18", "P": [15, 15], "R": [20, 21], "Z": [119, 120], "audit": [469, 70, 0, 20, 0, 159, 41], "bound": 544, "direct": {"C": true, "D": 0, "E": 0, "H": 1, "S": 23, "T": 2}, "generation": 1, "output": [119, 120], "replay": [[182, 86, 15, 10, 0, 133, 0], [185, 86, 15, 10, 0, 135, 0]], "work": 431}
RANDOM_FULL_AUDIT_WORST {"I": [2, 2], "N": "random:202612026:447:14", "P": [30, 30], "R": [24, 24], "Z": [130, 130], "audit": [641, 104, 60, 30, 0, 172, 48], "bound": 1536, "direct": {"C": true, "D": 0, "E": 0, "H": 1, "S": 25, "T": 0}, "output": [130, 130], "replay": [[171, 103, 30, 15, 0, 134, 0], [171, 103, 30, 15, 0, 134, 0]], "work": 1055}
RANDOM_FULL_REPLAY_AUDIT PASS replay_bound=3Z+8P+64 audit_bound=3Z+8P+3R+15I+4Q+64+J
HORIZON_INPUT_REMOVAL PASS horizon_driver=gone complete_independent_and_B=equal replay_and_audit_work=bounded
HORIZON_NUMERICS PASS records=102 complete_independent_W_A_F_B=equal
HORIZON_REPLAY_WORK PASS bound=3Z+8P+64
HORIZON_AUDIT_SAMPLE {"I": [0, 0], "N": "horizon-only-long-prefix:0", "P": [0, 0], "R": [101, 102], "Z": [9, 9], "audit": [112, 2, 0, 0, 0, 6, 203], "bound": 735, "direct": {"C": false, "D": 0, "E": 0, "H": 0, "S": 1, "T": 0}, "output": [9, 9], "replay": [[16, 9, 0, 0, 0, 0, 0], [25, 9, 0, 0, 0, 0, 0]], "work": 323}
HORIZON_AUDIT_SAMPLE {"I": [0, 0], "N": "horizon-only-long-prefix:1", "P": [0, 0], "R": [102, 102], "Z": [9, 9], "audit": [114, 2, 0, 0, 0, 6, 204], "bound": 738, "direct": {"C": false, "D": 0, "E": 0, "H": 0, "S": 1, "T": 0}, "output": [9, 9], "replay": [[25, 9, 0, 0, 0, 0, 0], [16, 9, 0, 0, 0, 0, 0]], "work": 326}
HORIZON_AUDIT_WORK PASS bound=3Z+8P+3R+15I+4Q+64+J raw_walk=retained
HORIZON_QUADRATIC_SAMPLE work=32351 bound=735
HORIZON_QUADRATIC_SAMPLE work=32660 bound=738
CONTROL-horizon-quadratic-raw-audit KILLED assertion=FULL_AUDIT complete_independent_and_B=equal
RAW_INDEX_INPUT_REMOVAL drivers=gone index_entries=0 complete_independent_W_A_F_B=equal
RAW_INDEX_AUDIT_SAMPLE {"I": [0, 6000], "N": "raw-only-shuffled-ordinals:0", "P": [0, 0], "R": [1, 6001], "Z": [9, 9], "audit": [19642, 1, 0, 0, 9639, 14496, 6002], "bound": 108132, "direct": {"C": false, "D": 0, "E": 0, "H": 1, "S": 1, "T": 0}, "output": [9, 9], "replay": [[16, 9, 0, 0, 0, 0, 0], [18, 8, 0, 0, 0, 8, 0]], "work": 49780}
RAW_INDEX_AUDIT_SAMPLE {"I": [6000, 0], "N": "raw-only-shuffled-ordinals:1", "P": [0, 0], "R": [6001, 6001], "Z": [9, 9], "audit": [19657, 1, 0, 0, 9642, 14497, 12002], "bound": 126156, "direct": {"C": true, "D": 0, "E": 0, "H": 1, "S": 1, "T": 0}, "output": [9, 9], "replay": [[18, 8, 0, 0, 0, 8, 0], [16, 9, 0, 0, 0, 0, 0]], "work": 55799}
RAW_INDEX_AUDIT PASS raw_records=6001 shuffled_ordinals=6000 page_fragment_and_descriptor_work=counted complete_independent_W_A_F_B=equal append_work=bounded
DENSE_PAIR_AUDIT_SAMPLE {"I": [0, 0], "N": "dense-B-removed:0", "P": [0, 0], "R": [128, 128], "Z": [267, 267], "audit": [152, 3, 0, 0, 0, 158, 256], "bound": 2442, "direct": {"C": false, "D": 0, "E": 0, "H": 128, "S": 128, "T": 0}, "lookup_bound": 0, "output": [267, 267], "replay": [[20, 267, 0, 0, 0, 1, 0], [287, 267, 0, 0, 0, 1, 0]], "work": 569}
DENSE_PAIR_AUDIT_SAMPLE {"I": [0, 0], "N": "dense-B-removed:1", "P": [0, 0], "R": [128, 128], "Z": [267, 267], "audit": [168, 3, 0, 0, 0, 31, 256], "bound": 2442, "direct": {"C": true, "D": 0, "E": 0, "H": 128, "S": 128, "T": 0}, "lookup_bound": 0, "output": [267, 267], "replay": [[287, 267, 0, 0, 0, 1, 0], [20, 267, 0, 0, 0, 1, 0]], "work": 458}
DENSE_PAIR_INPUT_REMOVAL dense-B-removed direct_lookup_drivers=gone independent_W_A_F_B=equal
DENSE_PAIR_AUDIT_SAMPLE {"I": [0, 0], "N": "dense-B:0", "P": [0, 0], "R": [128, 256], "Z": [267, 523], "audit": [1176, 899, 0, 0, 0, 31, 384], "bound": 13834, "direct": {"C": false, "D": 128, "E": 0, "H": 128, "S": 128, "T": 0}, "lookup_bound": 10240, "output": [267, 523], "replay": [[20, 267, 0, 0, 0, 1, 0], [545, 523, 0, 0, 0, 2, 0]], "work": 2490}
DENSE_PAIR_AUDIT_SAMPLE {"I": [0, 0], "N": "dense-B:1", "P": [0, 0], "R": [256, 256], "Z": [523, 523], "audit": [300, 3, 0, 0, 0, 35, 512], "bound": 4746, "direct": {"C": false, "D": 0, "E": 0, "H": 256, "S": 256, "T": 0}, "lookup_bound": 0, "output": [523, 523], "replay": [[545, 523, 0, 0, 0, 2, 0], [22, 523, 0, 0, 0, 2, 0]], "work": 850}
CONTROL-linear-horizon-pair-lookup KILLED assertion=FULL_AUDIT complete_independent_W_A_F_B=equal
DENSE_PAIR_AUDIT_SAMPLE {"I": [0, 256], "N": "dense-COW-removed:0", "P": [0, 0], "R": [1, 257], "Z": [9, 526], "audit": [532, 1, 0, 0, 26, 276, 258], "bound": 6291, "direct": {"C": false, "D": 0, "E": 0, "H": 1, "S": 1, "T": 0}, "lookup_bound": 0, "output": [9, 526], "replay": [[16, 9, 0, 0, 0, 0, 0], [583, 269, 0, 0, 86, 570, 0]], "work": 1093}
DENSE_PAIR_AUDIT_SAMPLE {"I": [256, 256], "N": "dense-COW-removed:1", "P": [0, 0], "R": [257, 257], "Z": [526, 526], "audit": [821, 5, 0, 0, 44, 816, 514], "bound": 12450, "direct": {"C": true, "D": 0, "E": 0, "H": 256, "S": 257, "T": 0}, "lookup_bound": 0, "output": [526, 526], "replay": [[584, 269, 0, 0, 88, 571, 0], [583, 269, 0, 0, 86, 570, 0]], "work": 2200}
DENSE_PAIR_AUDIT_SAMPLE {"I": [256, 0], "N": "dense-COW-removed:2", "P": [0, 0], "R": [257, 257], "Z": [526, 526], "audit": [558, 5, 0, 0, 32, 295, 514], "bound": 8610, "direct": {"C": true, "D": 0, "E": 0, "H": 256, "S": 257, "T": 0}, "lookup_bound": 0, "output": [526, 526], "replay": [[584, 269, 0, 0, 88, 571, 0], [23, 526, 0, 0, 0, 2, 0]], "work": 1404}
DENSE_PAIR_INPUT_REMOVAL dense-COW-removed direct_lookup_drivers=gone independent_W_A_F_B=equal
DENSE_PAIR_AUDIT_SAMPLE {"I": [0, 256], "N": "dense-COW:0", "P": [0, 0], "R": [1, 257], "Z": [9, 526], "audit": [532, 1, 0, 0, 26, 276, 258], "bound": 6291, "direct": {"C": false, "D": 0, "E": 0, "H": 1, "S": 1, "T": 0}, "lookup_bound": 0, "output": [9, 526], "replay": [[16, 9, 0, 0, 0, 0, 0], [583, 269, 0, 0, 86, 570, 0]], "work": 1093}
DENSE_PAIR_AUDIT_SAMPLE {"I": [256, 0], "N": "dense-COW:1", "P": [0, 0], "R": [257, 513], "Z": [526, 1038], "audit": [19762, 5, 0, 0, 3620, 17193, 770], "bound": 407202, "direct": {"C": true, "D": 256, "E": 0, "H": 256, "S": 257, "T": 0}, "lookup_bound": 396288, "output": [526, 1038], "replay": [[584, 269, 0, 0, 88, 571, 0], [1065, 1038, 0, 0, 2, 4, 0]], "work": 41350}
DENSE_PAIR_AUDIT_SAMPLE {"I": [0, 0], "N": "dense-COW:2", "P": [0, 0], "R": [513, 513], "Z": [1038, 1038], "audit": [566, 5, 0, 0, 0, 39, 1026], "bound": 9378, "direct": {"C": false, "D": 0, "E": 0, "H": 512, "S": 513, "T": 0}, "lookup_bound": 0, "output": [1038, 1038], "replay": [[1065, 1038, 0, 0, 4, 4, 0], [27, 1038, 0, 0, 2, 4, 0]], "work": 1636}
CONTROL-omitted-direct-lookup-term KILLED assertion=FULL_AUDIT
DENSE_PAIR_AUDIT PASS B=128 COW=256 direct_lookup_term=input_derived replay_bound=unchanged no_ordinary_append_exemption=PASS
WINDOW_SAMPLE {"N":100000,"advance":[696,7,0,0,154,409,0],"advance_peak":5249516,"advance_retained":5249516,"cumulative_work":[112,0,0,0,0,0,0],"hash":17435133388545095222,"live_hash":"605b10c89aa85b28dcdf642c7bb3bf3cbb15a438b501bfa553c96a3f2b8ef3c7","peak":80027508,"project":[354,64,0,0,96,278,0],"range":[1937,70,6,6,455,1341,3],"rebuild":[76297343,4800050,600002,400000,25917,118673,400000],"resume":[2,0,0,0,2,0,0],"resume_peak":5065412,"resume_retained":5065412,"retained":4901804,"trailing_work":[112,0,0,0,0,0,0]} elapsed_seconds=4.905 load_average=(10.50634765625, 12.59228515625, 14.1767578125)
WINDOW_SAMPLE {"N":1000000,"advance":[812,7,0,0,238,481,0],"advance_peak":5249516,"advance_retained":5249516,"cumulative_work":[112,0,0,0,0,0,0],"hash":9242868433365584876,"live_hash":"3aad8279eeef69f370942f8fe246e1687216c163acdfbbcf6a1356767e4d15a7","peak":579149684,"project":[406,64,0,0,152,320,0],"range":[2228,70,6,6,713,1566,3],"rebuild":[831182472,48000050,6000002,4000000,255704,1181373,4000000],"resume":[2,0,0,0,2,0,0],"resume_peak":5065412,"resume_retained":5065412,"retained":4901804,"trailing_work":[112,0,0,0,0,0,0]} elapsed_seconds=54.634 load_average=(9.49267578125, 12.0517578125, 13.88818359375)
WINDOW_BOUND N=100000 path=project work=792 bound=7232 data_items=64
WINDOW_BOUND N=100000 path=range work=3818 bound=15728 data_items=70
WINDOW_BOUND N=1000000 path=project work=942 bound=7424 data_items=64
WINDOW_BOUND N=1000000 path=range work=4592 bound=15920 data_items=70
WINDOW_VISITS PASS
REBUILD_RESIDENT bytes_100k=4901804 bytes_1M=4901804
LIVE_SUMMARY_BOUND N=100000 cumulative=112 trailing=112 bound=13056 resume_retained=5065412 resume_peak=5065412 advance=1266 advance_retained=5249516 advance_peak=5249516
LIVE_SUMMARY_BOUND N=1000000 cumulative=112 trailing=112 bound=15360 resume_retained=5065412 resume_peak=5065412 advance=1538 advance_retained=5249516 advance_peak=5249516
LIVE_SUMMARY PASS scope=unchanged_resume
RESIDENT_FLAT PASS scope=unchanged_resume
WINDOW_SAMPLE {"N":100000,"advance":[696,7,0,0,154,409,0],"advance_peak":5249516,"advance_retained":5249516,"cumulative_work":[112,0,0,0,0,0,0],"hash":17435133388545095222,"live_hash":"605b10c89aa85b28dcdf642c7bb3bf3cbb15a438b501bfa553c96a3f2b8ef3c7","peak":80027508,"project":[1205733,1200024,0,0,2862,2859,0],"range":[1939,70,6,6,459,1343,3],"rebuild":[76297343,4800050,600002,400000,25917,118673,400000],"resume":[2,0,0,0,2,0,0],"resume_peak":5065412,"resume_retained":5065412,"retained":4901804,"trailing_work":[112,0,0,0,0,0,0]} elapsed_seconds=4.821 load_average=(9.0869140625, 11.6083984375, 13.63916015625)
WINDOW_SAMPLE {"N":1000000,"advance":[812,7,0,0,238,481,0],"advance_peak":5249516,"advance_retained":5249516,"cumulative_work":[112,0,0,0,0,0,0],"hash":9242868433365584876,"live_hash":"3aad8279eeef69f370942f8fe246e1687216c163acdfbbcf6a1356767e4d15a7","peak":579149684,"project":[12056491,12000024,0,0,28570,28567,0],"range":[2230,70,6,6,717,1568,3],"rebuild":[831182472,48000050,6000002,4000000,255704,1181373,4000000],"resume":[2,0,0,0,2,0,0],"resume_peak":5065412,"resume_retained":5065412,"retained":4901804,"trailing_work":[112,0,0,0,0,0,0]} elapsed_seconds=69.567 load_average=(13.8251953125, 12.6318359375, 13.87060546875)
PRODUCT-full-scan-range-cursor KILLED assertion=WINDOW_VISITS project witness=fixed-calls-window-100k-1M numerical_JSON=identical
WINDOW_SAMPLE {"N":100000,"advance":[696,7,0,0,154,409,0],"advance_peak":5249516,"advance_retained":5249516,"cumulative_work":[12606255,600012,0,0,3072,203133,0],"hash":17435133388545095222,"live_hash":"605b10c89aa85b28dcdf642c7bb3bf3cbb15a438b501bfa553c96a3f2b8ef3c7","peak":80027508,"project":[354,64,0,0,96,278,0],"range":[1937,70,6,6,455,1341,3],"rebuild":[76297343,4800050,600002,400000,25917,118673,400000],"resume":[2,0,0,0,2,0,0],"resume_peak":5065412,"resume_retained":5065412,"retained":4901804,"trailing_work":[558,14,0,0,100,270,0]} elapsed_seconds=7.324 load_average=(13.90576171875, 12.91943359375, 13.9013671875)
WINDOW_SAMPLE {"N":1000000,"advance":[812,7,0,0,238,481,0],"advance_peak":5249516,"advance_retained":5249516,"cumulative_work":[126057965,6000012,0,0,29710,2028889,0],"hash":9242868433365584876,"live_hash":"3aad8279eeef69f370942f8fe246e1687216c163acdfbbcf6a1356767e4d15a7","peak":579149684,"project":[406,64,0,0,152,320,0],"range":[2228,70,6,6,713,1566,3],"rebuild":[831182472,48000050,6000002,4000000,255704,1181373,4000000],"resume":[2,0,0,0,2,0,0],"resume_peak":5065412,"resume_retained":5065412,"retained":4901804,"trailing_work":[634,14,0,0,156,318,0]} elapsed_seconds=79.552 load_average=(15.53271484375, 13.75, 14.13427734375)
PRODUCT-full-history-cumulative-summary-refresh KILLED assertion=LIVE_SUMMARY witness=fixed-calls-live-100k-1M numerical_JSON=identical
W_SCALE_SAMPLE {"N":100000,"before":3232742,"null_waits":[[0,0,0,0,0,0,0],[0,0,0,0,0,0,0]],"peak":3319742,"replay":[109285,1,100004,2,6225,180408,0],"retained":3318558,"sources":100001,"work":[86,1,0,1,24,62,0]} append_bound=6528 audit_bound=800099 elapsed_seconds=0.308 load_average=(15.53271484375, 13.75, 14.13427734375)
W_SCALE_SAMPLE {"N":1000000,"before":3232742,"null_waits":[[0,0,0,0,0,0,0],[0,0,0,0,0,0,0]],"peak":3319742,"replay":[1119316,1,1000004,2,90052,1712209,0],"retained":3318558,"sources":1000001,"work":[97,1,0,1,42,79,0]} append_bound=7680 audit_bound=8000099 elapsed_seconds=2.110 load_average=(15.56982421875, 13.787109375, 14.14501953125)
NULL_WAITS_SINK PASS base_and_incremental zero_observation_and_provenance_work
W_SCALE_COUNTERS PASS shape=long_same_word_sources complete_batch_object=equal
W_SCALE_SAMPLE {"N":100000,"before":3232742,"null_waits":[[0,0,0,0,0,0,0],[0,0,0,0,0,0,0]],"peak":37868990,"replay":[109285,1,100004,2,6225,180408,0],"retained":3318558,"sources":100001,"work":[1700292,1,0,1,135,63,100000]} append_bound=6528 audit_bound=800099 elapsed_seconds=0.577 load_average=(20.849609375, 15.298828125, 14.671875)
W_SCALE_SAMPLE {"N":1000000,"before":3232742,"null_waits":[[0,0,0,0,0,0,0],[0,0,0,0,0,0,0]],"peak":280090046,"replay":[1119316,1,1000004,2,90052,1712209,0],"retained":3318558,"sources":1000001,"work":[17002171,1,0,1,1142,80,1000000]} append_bound=7680 audit_bound=8000099 elapsed_seconds=2.695 load_average=(20.849609375, 15.298828125, 14.671875)
PRODUCT-whole-prefix-replay KILLED assertion=W_APPEND complete_batch_object=equal
W_SCALE_SAMPLE {"N":100000,"before":4032782,"null_waits":[[0,0,0,0,0,0,0],[0,0,0,0,0,0,0]],"peak":4119790,"replay":[109285,1,100004,2,6225,180408,0],"retained":4118606,"sources":100001,"work":[86,1,0,1,24,62,0]} append_bound=6528 audit_bound=800099 elapsed_seconds=0.435 load_average=(16.57470703125, 14.89794921875, 14.552734375)
W_SCALE_SAMPLE {"N":1000000,"before":11232782,"null_waits":[[0,0,0,0,0,0,0],[0,0,0,0,0,0,0]],"peak":11319790,"replay":[1119316,1,1000004,2,90052,1712209,0],"retained":11318606,"sources":1000001,"work":[97,1,0,1,42,79,0]} append_bound=7680 audit_bound=8000099 elapsed_seconds=1.851 load_average=(16.1279296875, 14.8330078125, 14.53173828125)
PRODUCT-lifetime-sized-resident-index KILLED assertion=W_RESIDENT complete_batch_object=equal
W_SCALE_SAMPLE {"N":100000,"before":3232742,"null_waits":[[5,1,0,1,0,0,0],[9,1,0,2,0,1,0]],"peak":3319742,"replay":[109285,1,100004,2,6225,180408,0],"retained":3318558,"sources":100001,"work":[86,1,0,1,24,62,0]} append_bound=6528 audit_bound=800099 elapsed_seconds=0.470 load_average=(13.99658203125, 14.41943359375, 14.3916015625)
W_SCALE_SAMPLE {"N":1000000,"before":3232742,"null_waits":[[5,1,0,1,0,0,0],[9,1,0,2,0,1,0]],"peak":3319742,"replay":[1119316,1,1000004,2,90052,1712209,0],"retained":3318558,"sources":1000001,"work":[97,1,0,1,42,79,0]} append_bound=7680 audit_bound=8000099 elapsed_seconds=2.094 load_average=(13.99658203125, 14.41943359375, 14.3916015625)
PRODUCT-observation-traversal-null-waits-sink KILLED assertion=NULL_WAITS_SINK complete_batch_object=equal
COMPARISON_BRANCHES pairs=25 unpreserved=12 normal_audit=equal cleanup=0
SC_APPEND_SAMPLE {"I":[0,1],"N":100000,"P":[100000,100001],"R":[100000,100001],"Z":[900007,900016],"audit":[2208599,799998,0,200000,2922,504149,200001],"audit_reached":false,"batch_rounds":0,"before":4901804,"comparison":[1513,2,0,0,148,874,2],"output":[900007,900016],"peak":5254916,"project":[373,64,0,0,10,235,0],"range":[2371,86,6,6,46,1024,3],"replacement":[0,0,0,0,0,0,0],"replacement_metrics":[],"replay":[[508482,900007,100000,100000,4294,4286,0],[510086,700013,100001,100001,5187,905084,0]],"replay_hash":[17163691401830925841,3938131304015818936],"replay_reached":false,"retained":5079540,"sc_reached":false,"sc_work":[358,6,0,0,166,269,0],"used":0,"warm":[230,0,0,0,0,0,0],"work":[2853,39,0,1,1053,2096,0]} bound=13056 d=1 t=4 r=0 elapsed_seconds=8.352 load_start=(13.99658203125, 14.41943359375, 14.3916015625) load_end=(13.3818359375, 14.2734375, 14.33984375)
REPLAY_AUDIT_BUDGET PASS N=100000 replay=[1617069, 2320372] bounds=[3500085, 3500120] audit=3915669 audit_bound=7601039
SC_APPEND_SAMPLE {"I":[0,1],"N":1000000,"P":[1000000,1000001],"R":[1000000,1000001],"Z":[9000007,9000016],"audit":[22084347,7999998,0,2000000,28152,5040436,2000001],"audit_reached":false,"batch_rounds":0,"before":4901804,"comparison":[2044,2,0,0,223,1165,2],"output":[9000007,9000016],"peak":5254916,"project":[405,64,0,0,9,265,0],"range":[2659,86,6,6,56,1209,3],"replacement":[0,0,0,0,0,0,0],"replacement_metrics":[],"replay":[[5084672,9000007,1000000,1000000,42911,42848,0],[5098108,7000013,1000001,1000001,50171,9049950,0]],"replay_hash":[8936266939150598649,353115991817011030],"replay_reached":false,"retained":5079540,"sc_reached":false,"sc_work":[409,6,0,0,216,320,0],"used":0,"warm":[230,0,0,0,0,0,0],"work":[3325,39,0,1,1500,2555,0]} bound=15360 d=1 t=4 r=0 elapsed_seconds=83.302 load_start=(13.3818359375, 14.2734375, 14.33984375) load_end=(11.1455078125, 13.22216796875, 13.92236328125)
REPLAY_AUDIT_BUDGET PASS N=1000000 replay=[16170438, 23198244] bounds=[35000085, 35000120] audit=39152934 audit_bound=76008951
SC_CONTEXT_BOUND N=100000 work=799 bound=4352 d=0 t=1 ancient_segment=[99,101)
SC_CONTEXT_BOUND N=1000000 work=951 bound=5120 d=0 t=1 ancient_segment=[99,101)
SC_CONTEXT PASS prior_accounting_append=true exact_batch_and_independent_geometry=equal
CHANGED_BLOCKS PASS shared_generations=100k,1M fixed_delta=1 preserved=true direct=null
A_APPEND_SCALE PASS complete_batch_windows_and_range_evidence=equal independent_live=equal
A_RESIDENT_FLAT PASS fixed_rows_and_dependencies=5 before_retained_and_candidate_peak=flat
SC_APPEND_SAMPLE {"I":[0,1],"N":100000,"P":[100000,100001],"R":[100000,100001],"Z":[900007,900016],"audit":[2208599,799998,0,200000,2922,504149,200001],"audit_reached":false,"batch_rounds":0,"before":4901804,"comparison":[1513,2,0,0,148,874,2],"output":[900007,900016],"peak":39793580,"project":[373,64,0,0,10,235,0],"range":[2371,86,6,6,46,1024,3],"replacement":[0,0,0,0,0,0,0],"replacement_metrics":[],"replay":[[508482,900007,100000,100000,4294,4286,0],[510086,700013,100001,100001,5187,905084,0]],"replay_hash":[17163691401830925841,3938131304015818936],"replay_reached":false,"retained":5079540,"sc_reached":false,"sc_work":[1600580,6,0,0,277,272,100001],"used":0,"warm":[230,0,0,0,0,0,0],"work":[1603058,39,0,1,1164,2097,100000]} bound=13056 d=1 t=4 r=0 elapsed_seconds=8.346 load_start=(10.8388671875, 12.8798828125, 13.76318359375) load_end=(10.69140625, 12.8154296875, 13.73486328125)
REPLAY_AUDIT_BUDGET PASS N=100000 replay=[1617069, 2320372] bounds=[3500085, 3500120] audit=3915669 audit_bound=7601039
SC_APPEND_SAMPLE {"I":[0,1],"N":1000000,"P":[1000000,1000001],"R":[1000000,1000001],"Z":[9000007,9000016],"audit":[22084347,7999998,0,2000000,28152,5040436,2000001],"audit_reached":false,"batch_rounds":0,"before":4901804,"comparison":[2044,2,0,0,223,1165,2],"output":[9000007,9000016],"peak":282014636,"project":[405,64,0,0,9,265,0],"range":[2659,86,6,6,56,1209,3],"replacement":[0,0,0,0,0,0,0],"replacement_metrics":[],"replay":[[5084672,9000007,1000000,1000000,42911,42848,0],[5098108,7000013,1000001,1000001,50171,9049950,0]],"replay_hash":[8936266939150598649,353115991817011030],"replay_reached":false,"retained":5079540,"sc_reached":false,"sc_work":[16002499,6,0,0,1316,323,1000001],"used":0,"warm":[230,0,0,0,0,0,0],"work":[16005398,39,0,1,2600,2556,1000000]} bound=15360 d=1 t=4 r=0 elapsed_seconds=82.982 load_start=(10.69140625, 12.8154296875, 13.73486328125) load_end=(9.00244140625, 11.7568359375, 13.240234375)
REPLAY_AUDIT_BUDGET PASS N=1000000 replay=[16170438, 23198244] bounds=[35000085, 35000120] audit=39152934 audit_bound=76008951
CONTROL-Sc-whole-prefix-replay KILLED assertion=SC_CONTEXT
SC_APPEND_SAMPLE {"I":[0,1],"N":100000,"P":[100000,100001],"R":[100000,100001],"Z":[900007,900016],"audit":[2208599,799998,0,200000,2922,504149,200001],"audit_reached":false,"batch_rounds":0,"before":4901804,"comparison":[1513,2,0,0,148,874,2],"output":[900007,900016],"peak":5254444,"project":[373,64,0,0,10,235,0],"range":[2371,86,6,6,46,1024,3],"replacement":[0,0,0,0,0,0,0],"replacement_metrics":[],"replay":[[508482,900007,100000,100000,4294,4286,0],[510086,700013,100001,100001,5187,905084,0]],"replay_hash":[17163691401830925841,3938131304015818936],"replay_reached":false,"retained":5079540,"sc_reached":true,"sc_work":[25,2,0,0,4,19,0],"used":0,"warm":[230,0,0,0,0,0,0],"work":[2853,39,0,1,1053,2096,0]} bound=13056 d=1 t=4 r=0 elapsed_seconds=9.333 load_start=(10.76171875, 11.8642578125, 13.21044921875) load_end=(11.49951171875, 11.98388671875, 13.23681640625)
REPLAY_AUDIT_BUDGET PASS N=100000 replay=[1617069, 2320372] bounds=[3500085, 3500120] audit=3915669 audit_bound=7601039
SC_APPEND_SAMPLE {"I":[0,1],"N":1000000,"P":[1000000,1000001],"R":[1000000,1000001],"Z":[9000007,9000016],"audit":[22084347,7999998,0,2000000,28152,5040436,2000001],"audit_reached":false,"batch_rounds":0,"before":4901804,"comparison":[2044,2,0,0,223,1165,2],"output":[9000007,9000016],"peak":5254444,"project":[405,64,0,0,9,265,0],"range":[2659,86,6,6,56,1209,3],"replacement":[0,0,0,0,0,0,0],"replacement_metrics":[],"replay":[[5084672,9000007,1000000,1000000,42911,42848,0],[5098108,7000013,1000001,1000001,50171,9049950,0]],"replay_hash":[8936266939150598649,353115991817011030],"replay_reached":false,"retained":5079540,"sc_reached":true,"sc_work":[28,2,0,0,4,22,0],"used":0,"warm":[230,0,0,0,0,0,0],"work":[3325,39,0,1,1500,2555,0]} bound=15360 d=1 t=4 r=0 elapsed_seconds=98.261 load_start=(11.49951171875, 11.98388671875, 13.23681640625) load_end=(12.40283203125, 12.3994140625, 13.27099609375)
REPLAY_AUDIT_BUDGET PASS N=1000000 replay=[16170438, 23198244] bounds=[35000085, 35000120] audit=39152934 audit_bound=76008951
PRODUCT-lost-Sc-advance KILLED assertion=SC_ELIGIBILITY complete_batch=equal only_cumulative_outside_scheduler=changed
SC_FEATURE_REMOVAL PASS empty_Sc_advance=removed reach=false complete_figures=equal
APPEND_BATCH histories=16 transitions=61 differences=0 hash=edfa749068d28520b961925790dcb40c295213178f11b973bd3728e6b148f0e1 routes={'NEEDS_BATCH': 23, 'READY': 38} scope=private_generations_with_B
APPEND_CLASSES {"calls": 1, "continuation_triples": 1, "exit_reuse_extreme_stamps": 1, "failure_multiplicities": 1, "hook4_closures": 1, "latest_read_ties": 1, "masks_67": 1, "non_hook4_horizons": 1, "overlaps": 1, "points": 1, "raw_anchors": 1, "retries": 1, "same_word_provenance": 1, "silent_context_changes": 1, "snapshot_ambiguity": 1, "store_closure_at_h": 1}
APPEND_CLASS family=calls incremental=1 B=2 ordinary_B=1 reasons={"CONTROL_forced_ordinary_B": 1, "actual_finish": 1}
APPEND_CLASS family=points incremental=2 B=1 ordinary_B=0 reasons={"actual_finish": 1}
APPEND_CLASS family=retries incremental=3 B=1 ordinary_B=0 reasons={"actual_finish": 1}
APPEND_CLASS family=continuation_triples incremental=2 B=1 ordinary_B=0 reasons={"actual_finish": 1}
APPEND_CLASS family=failure_multiplicities incremental=0 B=2 ordinary_B=0 reasons={"O1_only_old_h": 1, "actual_finish": 1}
APPEND_CLASS family=latest_read_ties incremental=2 B=1 ordinary_B=0 reasons={"actual_finish": 1}
APPEND_CLASS family=same_word_provenance incremental=4 B=1 ordinary_B=0 reasons={"actual_finish": 1}
APPEND_CLASS family=store_closure_at_h incremental=2 B=2 ordinary_B=0 reasons={"actual_finish": 1, "kind61": 1}
APPEND_CLASS family=hook4_closures incremental=4 B=1 ordinary_B=0 reasons={"actual_finish": 1}
APPEND_CLASS family=non_hook4_horizons incremental=3 B=2 ordinary_B=0 reasons={"O1_only_old_h": 1, "actual_finish": 1}
APPEND_CLASS family=raw_anchors incremental=3 B=1 ordinary_B=0 reasons={"actual_finish": 1}
APPEND_CLASS family=overlaps incremental=0 B=2 ordinary_B=0 reasons={"actual_finish": 1, "strict_support_overlap": 1}
APPEND_CLASS family=masks_67 incremental=3 B=1 ordinary_B=0 reasons={"actual_finish": 1}
APPEND_CLASS family=snapshot_ambiguity incremental=1 B=2 ordinary_B=1 reasons={"CONTROL_forced_ordinary_B": 1, "actual_finish": 1}
APPEND_CLASS family=silent_context_changes incremental=4 B=1 ordinary_B=0 reasons={"actual_finish": 1}
APPEND_CLASS family=exit_reuse_extreme_stamps incremental=4 B=2 ordinary_B=1 reasons={"CONTROL_forced_ordinary_B": 1, "actual_finish": 1}
APPEND_ROW row="W R06" incremental=8 B=0 reasons={}
APPEND_ROW row="W R07" incremental=0 B=0 reasons={}
APPEND_ROW row="W R08" incremental=0 B=0 reasons={}
APPEND_ROW row="W R09" incremental=0 B=0 reasons={}
APPEND_ROW row="W R10" incremental=0 B=16 reasons={"actual_finish": 16}
APPEND_ROW row="W R11" incremental=2 B=0 reasons={}
APPEND_ROW row="W R12" incremental=2 B=0 reasons={}
APPEND_ROW row="W R13" incremental=3 B=0 reasons={}
APPEND_ROW row="W R14" incremental=3 B=0 reasons={}
APPEND_ROW row="W R15" incremental=13 B=0 reasons={}
APPEND_ROW row="W R16" incremental=4 B=0 reasons={}
APPEND_ROW row="W R17" incremental=3 B=0 reasons={}
APPEND_ROW row="W R18" incremental=0 B=1 reasons={"kind61": 1}
APPEND_ROW row="W R19" incremental=0 B=1 reasons={"strict_support_overlap": 1}
APPEND_ROW row="W R20" incremental=0 B=1 reasons={"strict_support_overlap": 1}
APPEND_ROW row="W R21" incremental=35 B=23 reasons={"CONTROL_forced_ordinary_B": 3, "O1_only_old_h": 2, "actual_finish": 16, "kind61": 1, "strict_support_overlap": 1}
APPEND_ROW row="W R22" incremental=38 B=18 reasons={"actual_finish": 16, "kind61": 1, "strict_support_overlap": 1}
APPEND_ROW row="A R05" incremental=35 B=23 reasons={"CONTROL_forced_ordinary_B": 3, "O1_only_old_h": 2, "actual_finish": 16, "kind61": 1, "strict_support_overlap": 1}
APPEND_ROW row="A R06" incremental=38 B=23 reasons={"CONTROL_forced_ordinary_B": 3, "O1_only_old_h": 2, "actual_finish": 16, "kind61": 1, "strict_support_overlap": 1}
APPEND_ROW row="A R07" incremental=23 B=22 reasons={"CONTROL_forced_ordinary_B": 3, "O1_only_old_h": 2, "actual_finish": 15, "kind61": 1, "strict_support_overlap": 1}
APPEND_ROW row="A R08" incremental=2 B=3 reasons={"actual_finish": 2, "kind61": 1}
APPEND_ROW row="A R09" incremental=31 B=22 reasons={"CONTROL_forced_ordinary_B": 3, "O1_only_old_h": 2, "actual_finish": 15, "kind61": 1, "strict_support_overlap": 1}
APPEND_ROW row="A R10" incremental=31 B=22 reasons={"CONTROL_forced_ordinary_B": 3, "O1_only_old_h": 2, "actual_finish": 15, "kind61": 1, "strict_support_overlap": 1}
APPEND_ROW row="A R11" incremental=27 B=22 reasons={"CONTROL_forced_ordinary_B": 3, "O1_only_old_h": 2, "actual_finish": 15, "kind61": 1, "strict_support_overlap": 1}
APPEND_ROW row="A R12" incremental=38 B=7 reasons={"CONTROL_forced_ordinary_B": 3, "O1_only_old_h": 2, "kind61": 1, "strict_support_overlap": 1}
APPEND_ROW row="A R13" incremental=27 B=23 reasons={"CONTROL_forced_ordinary_B": 3, "O1_only_old_h": 2, "actual_finish": 16, "kind61": 1, "strict_support_overlap": 1}
APPEND_ROW row="A R14" incremental=31 B=22 reasons={"CONTROL_forced_ordinary_B": 3, "O1_only_old_h": 2, "actual_finish": 15, "kind61": 1, "strict_support_overlap": 1}
APPEND_ROW row="A R15" incremental=35 B=23 reasons={"CONTROL_forced_ordinary_B": 3, "O1_only_old_h": 2, "actual_finish": 16, "kind61": 1, "strict_support_overlap": 1}
APPEND_ROW row="A R16" incremental=38 B=23 reasons={"CONTROL_forced_ordinary_B": 3, "O1_only_old_h": 2, "actual_finish": 16, "kind61": 1, "strict_support_overlap": 1}
APPEND_ROW row="A R17" incremental=12 B=15 reasons={"CONTROL_forced_ordinary_B": 3, "O1_only_old_h": 1, "actual_finish": 10, "strict_support_overlap": 1}
APPEND_ROW row="A R18" incremental=2 B=1 reasons={"actual_finish": 1}
APPEND_ROW row="A R19" incremental=0 B=2 reasons={"O1_only_old_h": 1, "actual_finish": 1}
APPEND_ROW row="A R20" incremental=11 B=4 reasons={"actual_finish": 3, "kind61": 1}
APPEND_ROW row="A R21" incremental=38 B=21 reasons={"CONTROL_forced_ordinary_B": 3, "O1_only_old_h": 2, "actual_finish": 14, "kind61": 1, "strict_support_overlap": 1}
APPEND_ROW row="A R22" incremental=35 B=4 reasons={"CONTROL_forced_ordinary_B": 1, "actual_finish": 2, "strict_support_overlap": 1}
APPEND_WORK_WORST {"bound": 1280, "d": 1, "departures": [], "family": "raw_anchors", "label": "raw_anchors:0:0", "n": 2, "reason": "incremental", "route": "READY", "rows": 30600561152, "t": 3, "work": [662, 34, 0, 1, 11, 123, 0]}
PRODUCT-forced-ordinary-B KILLED assertion=APPEND_ROUTE
CONTROL_FAIL: APPEND_ROUTE ordinary append took B: calls:0:0 reason=CONTROL_forced_ordinary_B
APPEND_BATCH histories=16 transitions=61 differences=0 hash=edfa749068d28520b961925790dcb40c295213178f11b973bd3728e6b148f0e1 routes={'READY': 39, 'NEEDS_BATCH': 22} scope=private_generations_with_B
APPEND_CLASSES {"calls": 1, "continuation_triples": 1, "exit_reuse_extreme_stamps": 1, "failure_multiplicities": 1, "hook4_closures": 1, "latest_read_ties": 1, "masks_67": 1, "non_hook4_horizons": 1, "overlaps": 1, "points": 1, "raw_anchors": 1, "retries": 1, "same_word_provenance": 1, "silent_context_changes": 1, "snapshot_ambiguity": 1, "store_closure_at_h": 1}
APPEND_CLASS family=calls incremental=2 B=1 ordinary_B=0 reasons={"actual_finish": 1}
APPEND_CLASS family=points incremental=2 B=1 ordinary_B=0 reasons={"actual_finish": 1}
APPEND_CLASS family=retries incremental=3 B=1 ordinary_B=0 reasons={"actual_finish": 1}
APPEND_CLASS family=continuation_triples incremental=2 B=1 ordinary_B=0 reasons={"actual_finish": 1}
APPEND_CLASS family=failure_multiplicities incremental=0 B=2 ordinary_B=0 reasons={"O1_only_old_h": 1, "actual_finish": 1}
APPEND_CLASS family=latest_read_ties incremental=2 B=1 ordinary_B=0 reasons={"actual_finish": 1}
APPEND_CLASS family=same_word_provenance incremental=4 B=1 ordinary_B=0 reasons={"actual_finish": 1}
APPEND_CLASS family=store_closure_at_h incremental=2 B=2 ordinary_B=0 reasons={"actual_finish": 1, "kind61": 1}
APPEND_CLASS family=hook4_closures incremental=4 B=1 ordinary_B=0 reasons={"actual_finish": 1}
APPEND_CLASS family=non_hook4_horizons incremental=3 B=2 ordinary_B=0 reasons={"O1_only_old_h": 1, "actual_finish": 1}
APPEND_CLASS family=raw_anchors incremental=3 B=1 ordinary_B=0 reasons={"actual_finish": 1}
APPEND_CLASS family=overlaps incremental=0 B=2 ordinary_B=0 reasons={"actual_finish": 1, "strict_support_overlap": 1}
APPEND_CLASS family=masks_67 incremental=2 B=2 ordinary_B=1 reasons={"CONTROL_forced_exit_B": 1, "actual_finish": 1}
APPEND_CLASS family=snapshot_ambiguity incremental=2 B=1 ordinary_B=0 reasons={"actual_finish": 1}
APPEND_CLASS family=silent_context_changes incremental=4 B=1 ordinary_B=0 reasons={"actual_finish": 1}
APPEND_CLASS family=exit_reuse_extreme_stamps incremental=4 B=2 ordinary_B=1 reasons={"CONTROL_forced_exit_B": 1, "actual_finish": 1}
APPEND_ROW row="W R06" incremental=11 B=0 reasons={}
APPEND_ROW row="W R07" incremental=0 B=0 reasons={}
APPEND_ROW row="W R08" incremental=0 B=0 reasons={}
APPEND_ROW row="W R09" incremental=0 B=0 reasons={}
APPEND_ROW row="W R10" incremental=0 B=16 reasons={"actual_finish": 16}
APPEND_ROW row="W R11" incremental=2 B=0 reasons={}
APPEND_ROW row="W R12" incremental=2 B=0 reasons={}
APPEND_ROW row="W R13" incremental=3 B=0 reasons={}
APPEND_ROW row="W R14" incremental=3 B=0 reasons={}
APPEND_ROW row="W R15" incremental=13 B=0 reasons={}
APPEND_ROW row="W R16" incremental=4 B=0 reasons={}
APPEND_ROW row="W R17" incremental=1 B=0 reasons={}
APPEND_ROW row="W R18" incremental=0 B=1 reasons={"kind61": 1}
APPEND_ROW row="W R19" incremental=0 B=1 reasons={"strict_support_overlap": 1}
APPEND_ROW row="W R20" incremental=0 B=1 reasons={"strict_support_overlap": 1}
APPEND_ROW row="W R21" incremental=36 B=22 reasons={"CONTROL_forced_exit_B": 2, "O1_only_old_h": 2, "actual_finish": 16, "kind61": 1, "strict_support_overlap": 1}
APPEND_ROW row="W R22" incremental=39 B=18 reasons={"actual_finish": 16, "kind61": 1, "strict_support_overlap": 1}
APPEND_ROW row="A R05" incremental=36 B=22 reasons={"CONTROL_forced_exit_B": 2, "O1_only_old_h": 2, "actual_finish": 16, "kind61": 1, "strict_support_overlap": 1}
APPEND_ROW row="A R06" incremental=39 B=22 reasons={"CONTROL_forced_exit_B": 2, "O1_only_old_h": 2, "actual_finish": 16, "kind61": 1, "strict_support_overlap": 1}
APPEND_ROW row="A R07" incremental=26 B=21 reasons={"CONTROL_forced_exit_B": 2, "O1_only_old_h": 2, "actual_finish": 15, "kind61": 1, "strict_support_overlap": 1}
APPEND_ROW row="A R08" incremental=2 B=3 reasons={"actual_finish": 2, "kind61": 1}
APPEND_ROW row="A R09" incremental=32 B=21 reasons={"CONTROL_forced_exit_B": 2, "O1_only_old_h": 2, "actual_finish": 15, "kind61": 1, "strict_support_overlap": 1}
APPEND_ROW row="A R10" incremental=32 B=21 reasons={"CONTROL_forced_exit_B": 2, "O1_only_old_h": 2, "actual_finish": 15, "kind61": 1, "strict_support_overlap": 1}
APPEND_ROW row="A R11" incremental=28 B=21 reasons={"CONTROL_forced_exit_B": 2, "O1_only_old_h": 2, "actual_finish": 15, "kind61": 1, "strict_support_overlap": 1}
APPEND_ROW row="A R12" incremental=39 B=6 reasons={"CONTROL_forced_exit_B": 2, "O1_only_old_h": 2, "kind61": 1, "strict_support_overlap": 1}
APPEND_ROW row="A R13" incremental=28 B=22 reasons={"CONTROL_forced_exit_B": 2, "O1_only_old_h": 2, "actual_finish": 16, "kind61": 1, "strict_support_overlap": 1}
APPEND_ROW row="A R14" incremental=32 B=21 reasons={"CONTROL_forced_exit_B": 2, "O1_only_old_h": 2, "actual_finish": 15, "kind61": 1, "strict_support_overlap": 1}
APPEND_ROW row="A R15" incremental=36 B=22 reasons={"CONTROL_forced_exit_B": 2, "O1_only_old_h": 2, "actual_finish": 16, "kind61": 1, "strict_support_overlap": 1}
APPEND_ROW row="A R16" incremental=39 B=22 reasons={"CONTROL_forced_exit_B": 2, "O1_only_old_h": 2, "actual_finish": 16, "kind61": 1, "strict_support_overlap": 1}
APPEND_ROW row="A R17" incremental=15 B=13 reasons={"CONTROL_forced_exit_B": 1, "O1_only_old_h": 1, "actual_finish": 10, "strict_support_overlap": 1}
APPEND_ROW row="A R18" incremental=2 B=1 reasons={"actual_finish": 1}
APPEND_ROW row="A R19" incremental=0 B=2 reasons={"O1_only_old_h": 1, "actual_finish": 1}
APPEND_ROW row="A R20" incremental=11 B=4 reasons={"actual_finish": 3, "kind61": 1}
APPEND_ROW row="A R21" incremental=39 B=20 reasons={"CONTROL_forced_exit_B": 2, "O1_only_old_h": 2, "actual_finish": 14, "kind61": 1, "strict_support_overlap": 1}
APPEND_ROW row="A R22" incremental=36 B=3 reasons={"actual_finish": 2, "strict_support_overlap": 1}
APPEND_WORK_WORST {"bound": 1024, "d": 1, "departures": [], "family": "exit_reuse_extreme_stamps", "label": "exit_reuse_extreme_stamps:0:0", "n": 2, "reason": "incremental", "route": "READY", "rows": 26842464257, "t": 2, "work": [549, 25, 0, 1, 11, 104, 0]}
CONTROL-forced-exit-B KILLED assertion=APPEND_ROUTE
CONTROL_FAIL: APPEND_ROUTE ordinary append took B: masks_67:0:2 reason=CONTROL_forced_exit_B
PRODUCT-nearest-failure-match KILLED assertion=MATCH_MULTIPLICITY complete_batch_and_numeric=equal old_call_sources=[2]->[1,2]
PRODUCT-wrong-F-count-finality KILLED assertion=COUNT_FINALITY complete_batch_and_observed=equal only_F_point_events=changed
COUNT_FINALITY_FEATURE_REMOVAL PASS point_at_h=removed reach=false complete_figures=equal
RANGE_EVIDENCE queries=16 ancient_supports=6 differences=0 hash=3def06da33b38effaec6c5aca68921df896eae74623852212bd31bee2885238c
PRODUCT-lost-anchor-link KILLED assertion=original_ancient_anchor_support complete_object_paths=6
PRODUCT_INVENTORY ["full-history-cumulative-summary-refresh", "full-scan-range-cursor", "lifetime-sized-resident-index", "lost-Sc-advance", "lost-anchor-link", "nearest-failure-match", "observation-traversal-null-waits-sink", "omitted-WINDOW_CUT", "partial-generation-publication", "query-limited-comparison", "retained-old-h", "stale-closed-fragment", "stale-count-cause-after-B", "stale-generation-accumulator", "subtraction-of-published-answers", "uncharged-buffer", "whole-prefix-replay", "wrong-F-count-finality"]
PRODUCT_MUTANTS killed=18 survived=0 invalid=0
FRONTIER_ROW W R06 normal=matrix-calls exception=matrix-zero-call removal=matrix-remove-calls reached_results=PASS complete_independent_W_A_F_B=equal
FRONTIER_ROW W R07 normal=matrix-unique-failure exception=matrix-second-outcome removal=matrix-remove-failure reached_results=PASS complete_independent_W_A_F_B=equal
FRONTIER_ROW W R08 normal=matrix-read-anchor exception=matrix-read-anchor-same-word removal=matrix-remove-raw-read reached_results=PASS complete_independent_W_A_F_B=equal
FRONTIER_ROW W R09 normal=matrix-bounded exception=matrix-bounded-unknown removal=matrix-remove-bounded reached_results=PASS complete_independent_W_A_F_B=equal
FRONTIER_ROW W R10 normal=matrix-actual-open-call exception=matrix-actual-open-unknown removal=matrix-remove-open-call reached_results=PASS complete_independent_W_A_F_B=equal
FRONTIER_ROW W R11 normal=matrix-retry exception=matrix-retry-different-word removal=matrix-remove-episode reached_results=PASS complete_independent_W_A_F_B=equal
FRONTIER_ROW W R12 normal=matrix-retry exception=matrix-retry-different-word removal=matrix-remove-retry-source reached_results=PASS complete_independent_W_A_F_B=equal
FRONTIER_ROW W R13 normal=matrix-transparent exception=matrix-nontransparent removal=matrix-remove-nearest-retry reached_results=PASS complete_independent_W_A_F_B=equal
FRONTIER_ROW W R14 normal=matrix-triple exception=matrix-triple-mismatch removal=matrix-remove-triple reached_results=PASS complete_independent_W_A_F_B=equal
FRONTIER_ROW W R15 normal=matrix-read-anchor exception=matrix-read-anchor-same-word removal=matrix-remove-first-store-anchor reached_results=PASS complete_independent_W_A_F_B=equal
FRONTIER_ROW W R16 normal=matrix-store-close exception=matrix-store-barrier removal=matrix-remove-close-source reached_results=PASS complete_independent_W_A_F_B=equal
FRONTIER_ROW W R17 normal=matrix-store-exit exception=matrix-store-stop removal=matrix-remove-exit reached_results=PASS complete_independent_W_A_F_B=equal
FRONTIER_ROW W R18 normal=matrix-loss-known exception=matrix-loss-unknown removal=matrix-remove-loss reached_results=PASS complete_independent_W_A_F_B=equal
FRONTIER_ROW W R19 normal=matrix-store-call-overlap exception=matrix-store-call-touch removal=matrix-remove-store-conflict reached_results=PASS complete_independent_W_A_F_B=equal
FRONTIER_ROW W R20 normal=matrix-call-overlap exception=matrix-call-touch removal=matrix-remove-call-conflict reached_results=PASS complete_independent_W_A_F_B=equal
FRONTIER_ROW W R21 normal=matrix-unmatched-exit exception=matrix-first-unmatched-exit removal=matrix-remove-accounting-only reached_results=PASS complete_independent_W_A_F_B=equal
FRONTIER_ROW W R22 normal=matrix-silent-movement exception=matrix-store-exit removal=matrix-silent-movement-no-empty-cut reached_results=PASS complete_independent_W_A_F_B=equal
FRONTIER_ROW A R05 normal=matrix-silent-movement exception=matrix-store-exit removal=matrix-silent-movement-no-empty-cut reached_results=PASS complete_independent_W_A_F_B=equal
FRONTIER_ROW A R06 normal=matrix-calls-exterior exception=matrix-calls-cut removal=matrix-calls-interior reached_results=PASS complete_independent_W_A_F_B=equal
FRONTIER_ROW A R07 normal=matrix-unmatched-exit exception=matrix-first-unmatched-exit removal=matrix-remove-67-support reached_results=PASS complete_independent_W_A_F_B=equal
FRONTIER_ROW A R08 normal=matrix-masked-completion exception=matrix-empty-masked-completion removal=matrix-remove-mask reached_results=PASS complete_independent_W_A_F_B=equal
FRONTIER_ROW A R09 normal=matrix-store-close exception=matrix-store-call-overlap removal=matrix-remove-store-support reached_results=PASS complete_independent_W_A_F_B=equal
FRONTIER_ROW A R10 normal=matrix-transient-h exception=matrix-genuine-h removal=matrix-remove-transient-h reached_results=PASS complete_independent_W_A_F_B=equal
FRONTIER_ROW A R11 normal=matrix-conflicting-pairs exception=matrix-conflicting-pairs-duplicate removal=matrix-remove-distinct-pair reached_results=PASS complete_independent_W_A_F_B=equal
FRONTIER_ROW A R12 normal=matrix-calls-positive-wake exception=matrix-calls-absent-wake removal=matrix-calls reached_results=PASS complete_independent_W_A_F_B=equal
FRONTIER_ROW A R13 normal=matrix-conflicting-pairs exception=matrix-conflicting-pairs-duplicate removal=matrix-remove-snapshot-adjacency reached_results=PASS complete_independent_W_A_F_B=equal
FRONTIER_ROW A R14 normal=matrix-calls-cut exception=matrix-calls-interior removal=matrix-calls-interior reached_results=PASS complete_independent_W_A_F_B=equal
FRONTIER_ROW A R15 normal=matrix-calls-mixed-split exception=matrix-calls-whole-split removal=matrix-remove-aggregate-cut-call reached_results=PASS complete_independent_W_A_F_B=equal
FRONTIER_ROW A R16 normal=matrix-calls-cut exception=matrix-calls-exterior removal=matrix-calls-interior reached_results=PASS complete_independent_W_A_F_B=equal
FRONTIER_ROW A R17 normal=matrix-masked-completion exception=matrix-empty-masked-completion removal=matrix-remove-completion-mask reached_results=PASS complete_independent_W_A_F_B=equal
FRONTIER_ROW A R18 normal=matrix-points exception=matrix-triple removal=matrix-remove-point-count reached_results=PASS complete_independent_W_A_F_B=equal
FRONTIER_ROW A R19 normal=matrix-unknown exception=matrix-bounded-unknown removal=matrix-remove-unclassified-count reached_results=PASS complete_independent_W_A_F_B=equal
FRONTIER_ROW A R20 normal=matrix-store-exit exception=matrix-store-stop removal=matrix-remove-interruption-count reached_results=PASS complete_independent_W_A_F_B=equal
FRONTIER_ROW A R21 normal=matrix-points exception=matrix-points removal=matrix-remove-count-finality reached_results=PASS complete_independent_W_A_F_B=equal
FRONTIER_ROW A R22 normal=matrix-conflicting-pairs-outside-query exception=matrix-conflicting-pairs-duplicate-outside-query removal=matrix-remove-qualification reached_results=PASS complete_independent_W_A_F_B=equal
FRONTIER rows=35 uncovered=0 normal=35 exception=35 input_removal=35 histories=76 differences=0 hash=4efa6b640049a9397405e2dc6704fa83a24aaf3c13dce8a4eb6b2c1d8d358a9d
AUDIT_INPUT_REMOVAL class=kind61-at-h-known feature=gone complete_B_and_independent=equal
AUDIT_INPUT_REMOVAL class=kind61-at-h-unknown feature=gone complete_B_and_independent=equal
AUDIT_INPUT_REMOVAL class=transient-h feature=gone complete_B_and_independent=equal
AUDIT_INPUT_REMOVAL class=ancient-anchor feature=gone complete_B_and_independent=equal
AUDIT_INPUT_REMOVAL class=overlap feature=gone complete_B_and_independent=equal
AUDIT_INPUT_REMOVAL class=failure-multiplicity feature=gone complete_B_and_independent=equal
AUDIT_INPUT_REMOVAL class=zero-support feature=gone complete_B_and_independent=equal
AUDIT_INPUT_REMOVAL class=open-mask feature=gone complete_B_and_independent=equal
AUDIT_INPUT_REMOVAL class=post-B-view-extension feature=gone complete_B_and_independent=equal
AUDIT_INPUT_REMOVAL class=distinct-snapshot-pair feature=gone complete_B_and_independent=equal
AUDIT_INPUT_REMOVAL class=point-count feature=gone complete_B_and_independent=equal
AUDIT_INPUT_REMOVAL class=exit-interruption feature=gone complete_B_and_independent=equal
AUDIT_INPUT_REMOVAL class=retry-episode-and-sources feature=gone complete_B_and_independent=equal
AUDIT_INPUT_REMOVAL class=exact-continuation-triple feature=gone complete_B_and_independent=equal
AUDIT_COVERAGE classes=12 input_removal_controls=14 complete_objects=equal append_and_replay_work=PASS
AUDIT_COVERAGE_SCOPE dependency_classes=12 full_row_matrix=--frontier-coverage
TIMING elapsed_seconds=3909.164 load_start=(6.3466796875, 16.1318359375, 29.76708984375) load_end=(10.54345703125, 11.61865234375, 12.69189453125)
RUN frontier-products-gcc exit=0 elapsed_seconds=3909.306 load_start=(6.3466796875, 16.1318359375, 29.76708984375) load_end=(10.54345703125, 11.61865234375, 12.69189453125)
```

</details>

<details>
<summary>gcc-16: --touching-scale --mask-scale --catalog-scale --replay-audit --exit-scale --failure-scale --closure-scale --controls RIG_ARGS — exit 0</summary>

```console
CATALOG_SAMPLE {"N": 100000, "W_observations": 100001, "before": 107655980, "numerical_hash": "abf2bcb758cc6127f73ad31982564dc1e17cde45fd9a2d9371d40ca6c9f373b1", "peak": 107842956, "queries": [[2000116, 0, 0, 0, 0, 0, 0], [2000115, 0, 0, 0, 0, 0, 0]], "reached": false, "retained": 107834188, "status": "OK", "used": 0, "work": [3188, 41, 0, 1, 1122, 2209, 0]} elapsed_seconds=11.805 load_start=(9.7939453125, 18.8720703125, 24.65576171875) load_end=(10.47216796875, 18.71240234375, 24.53125)
CATALOG_SAMPLE {"N": 1000000, "W_observations": 1000001, "before": 826979116, "numerical_hash": "46f3960a7cf194a40ec4223bd92a6037d8a7a6a241781f89c27767674fe4c793", "peak": 827166092, "queries": [[20000116, 0, 0, 0, 0, 0, 0], [20000115, 0, 0, 0, 0, 0, 0]], "reached": false, "retained": 827157324, "status": "OK", "used": 0, "work": [3744, 41, 0, 1, 1609, 2698, 0]} elapsed_seconds=96.563 load_start=(10.47216796875, 18.71240234375, 24.53125) load_end=(7.7255859375, 15.60107421875, 22.7119140625)
CATALOG_SAMPLE {"N": 100000, "W_observations": 100001, "before": 107655980, "numerical_hash": "abf2bcb758cc6127f73ad31982564dc1e17cde45fd9a2d9371d40ca6c9f373b1", "peak": 107842956, "queries": [[2000116, 0, 0, 0, 0, 0, 0], [2000115, 0, 0, 0, 0, 0, 0]], "reached": true, "retained": 107834188, "status": "OK", "used": 0, "work": [1403001, 41, 0, 1, 1122, 2209, 0]} elapsed_seconds=8.426 load_start=(7.30419921875, 14.875, 22.24365234375) load_end=(7.09716796875, 14.58203125, 22.0537109375)
CONTROL-catalog-linear-lookup KILLED assertion=APPEND_WORK complete_independent_rows_and_typed_W=equal
CATALOG_SCALE PASS records=100000,1000000 complete_rows=streamed real_cardinality=charged clean_LIMIT_separate_from_semantic_depth results=OK,OK
METADATA_CODES values=256 lanes=32 invalid_rejected=PASS
A_APPEND_SAMPLE {"I":[0,1],"N":100000,"P":[100000,100001],"R":[100000,100001],"Z":[900007,900016],"audit":[2208599,799998,0,200000,2922,504149,200001],"audit_reached":false,"batch_rounds":0,"before":4901804,"comparison":[1513,2,0,0,148,874,2],"output":[900007,900016],"peak":5083924,"project":[373,64,0,0,10,235,0],"range":[2371,86,6,6,46,1024,3],"replacement":[0,0,0,0,0,0,0],"replacement_metrics":[],"replay":[[508482,900007,100000,100000,4294,4286,0],[510086,700013,100001,100001,5187,905084,0]],"replay_hash":[17163691401830925841,3938131304015818936],"replay_reached":false,"retained":5079540,"sc_reached":false,"sc_work":[0,0,0,0,0,0,0],"used":0,"warm":[230,0,0,0,0,0,0],"work":[2847,39,0,1,1053,2096,0]} bound=13056 d=1 t=4 r=0 elapsed_seconds=5.562 load_start=(7.09716796875, 14.58203125, 22.0537109375) load_end=(7.16943359375, 14.47265625, 21.97119140625)
REPLAY_AUDIT_BUDGET PASS N=100000 replay=[1617069, 2320372] bounds=[3500085, 3500120] audit=3915669 audit_bound=7601039
A_APPEND_SAMPLE {"I":[0,1],"N":1000000,"P":[1000000,1000001],"R":[1000000,1000001],"Z":[9000007,9000016],"audit":[22084347,7999998,0,2000000,28152,5040436,2000001],"audit_reached":false,"batch_rounds":0,"before":4901804,"comparison":[2044,2,0,0,223,1165,2],"output":[9000007,9000016],"peak":5083924,"project":[405,64,0,0,9,265,0],"range":[2659,86,6,6,56,1209,3],"replacement":[0,0,0,0,0,0,0],"replacement_metrics":[],"replay":[[5084672,9000007,1000000,1000000,42911,42848,0],[5098108,7000013,1000001,1000001,50171,9049950,0]],"replay_hash":[8936266939150598649,353115991817011030],"replay_reached":false,"retained":5079540,"sc_reached":false,"sc_work":[0,0,0,0,0,0,0],"used":0,"warm":[230,0,0,0,0,0,0],"work":[3319,39,0,1,1500,2555,0]} bound=15360 d=1 t=4 r=0 elapsed_seconds=62.068 load_start=(7.16943359375, 14.47265625, 21.97119140625) load_end=(6.23291015625, 12.904296875, 20.87451171875)
REPLAY_AUDIT_BUDGET PASS N=1000000 replay=[16170438, 23198244] bounds=[35000085, 35000120] audit=39152934 audit_bound=76008951
FULL_REPLAY PASS generations=base,COW bound=3Z+8P+64 complete_B_fingerprint=equal
FULL_AUDIT PASS bound=3Z+8P+3R+15I+4Q+64+J comparison=equal
A_APPEND_SAMPLE {"I":[0,1],"N":100000,"P":[100000,100001],"R":[100000,100001],"Z":[900007,900016],"audit":[2208599,799998,0,200000,2922,504149,200001],"audit_reached":false,"batch_rounds":0,"before":4901804,"comparison":[1513,2,0,0,148,874,2],"output":[900007,900016],"peak":5083924,"project":[373,64,0,0,10,235,0],"range":[2371,86,6,6,46,1024,3],"replacement":[0,0,0,0,0,0,0],"replacement_metrics":[],"replay":[[1916964,1800014,100000,200000,8580,8571,0],[1920178,1400026,100001,200002,10364,1810165,0]],"replay_hash":[17163691401830925841,3938131304015818936],"replay_reached":true,"retained":5079540,"sc_reached":false,"sc_work":[0,0,0,0,0,0,0],"used":0,"warm":[230,0,0,0,0,0,0],"work":[2847,39,0,1,1053,2096,0]} bound=13056 d=1 t=4 r=0 elapsed_seconds=6.344 load_start=(6.4287109375, 12.41259765625, 20.4658203125) load_end=(6.39404296875, 12.3056640625, 20.380859375)
REPLAY_AUDIT_BUDGET UNQUALIFIED N=100000 replay=[4034129, 5440736] bounds=[3500085, 3500120] audit=3915669 audit_bound=7601039
A_APPEND_SAMPLE {"I":[0,1],"N":1000000,"P":[1000000,1000001],"R":[1000000,1000001],"Z":[9000007,9000016],"audit":[22084347,7999998,0,2000000,28152,5040436,2000001],"audit_reached":false,"batch_rounds":0,"before":4901804,"comparison":[2044,2,0,0,223,1165,2],"output":[9000007,9000016],"peak":5083924,"project":[405,64,0,0,9,265,0],"range":[2659,86,6,6,56,1209,3],"replacement":[0,0,0,0,0,0,0],"replacement_metrics":[],"replay":[[19169289,18000014,1000000,2000000,85759,85695,0],[19196167,14000026,1000001,2000002,100277,18099897,0]],"replay_hash":[8936266939150598649,353115991817011030],"replay_reached":true,"retained":5079540,"sc_reached":false,"sc_work":[0,0,0,0,0,0,0],"used":0,"warm":[230,0,0,0,0,0,0],"work":[3319,39,0,1,1500,2555,0]} bound=15360 d=1 t=4 r=0 elapsed_seconds=67.020 load_start=(6.39404296875, 12.3056640625, 20.380859375) load_end=(6.85546875, 11.13623046875, 19.294921875)
REPLAY_AUDIT_BUDGET UNQUALIFIED N=1000000 replay=[40340757, 54396370] bounds=[35000085, 35000120] audit=39152934 audit_bound=76008951
CONTROL-full-replay-rescan KILLED assertion=FULL_REPLAY complete_representation_fingerprints_and_numerics=equal
A_APPEND_SAMPLE {"I":[0,1],"N":100000,"P":[100000,100001],"R":[100000,100001],"Z":[900007,900016],"audit":[4417198,1599996,0,400000,5844,1008298,400002],"audit_reached":true,"batch_rounds":0,"before":4901804,"comparison":[1513,2,0,0,148,874,2],"output":[900007,900016],"peak":5083924,"project":[373,64,0,0,10,235,0],"range":[2371,86,6,6,46,1024,3],"replacement":[0,0,0,0,0,0,0],"replacement_metrics":[],"replay":[[508482,900007,100000,100000,4294,4286,0],[510086,700013,100001,100001,5187,905084,0]],"replay_hash":[17163691401830925841,3938131304015818936],"replay_reached":false,"retained":5079540,"sc_reached":false,"sc_work":[0,0,0,0,0,0,0],"used":0,"warm":[230,0,0,0,0,0,0],"work":[2847,39,0,1,1053,2096,0]} bound=13056 d=1 t=4 r=0 elapsed_seconds=6.125 load_start=(7.373046875, 10.91552734375, 18.978515625) load_end=(7.5029296875, 10.88330078125, 18.919921875)
REPLAY_AUDIT_BUDGET UNQUALIFIED N=100000 replay=[1617069, 2320372] bounds=[3500085, 3500120] audit=7831338 audit_bound=7601039
A_APPEND_SAMPLE {"I":[0,1],"N":1000000,"P":[1000000,1000001],"R":[1000000,1000001],"Z":[9000007,9000016],"audit":[44168694,15999996,0,4000000,56303,10080872,4000002],"audit_reached":true,"batch_rounds":0,"before":4901804,"comparison":[2044,2,0,0,223,1165,2],"output":[9000007,9000016],"peak":5083924,"project":[405,64,0,0,9,265,0],"range":[2659,86,6,6,56,1209,3],"replacement":[0,0,0,0,0,0,0],"replacement_metrics":[],"replay":[[5084672,9000007,1000000,1000000,42911,42848,0],[5098108,7000013,1000001,1000001,50171,9049950,0]],"replay_hash":[8936266939150598649,353115991817011030],"replay_reached":false,"retained":5079540,"sc_reached":false,"sc_work":[0,0,0,0,0,0,0],"used":0,"warm":[230,0,0,0,0,0,0],"work":[3319,39,0,1,1500,2555,0]} bound=15360 d=1 t=4 r=0 elapsed_seconds=63.321 load_start=(7.5029296875, 10.88330078125, 18.919921875) load_end=(6.4228515625, 9.896484375, 17.955078125)
REPLAY_AUDIT_BUDGET UNQUALIFIED N=1000000 replay=[16170438, 23198244] bounds=[35000085, 35000120] audit=78305867 audit_bound=76008951
CONTROL-full-audit-rescan KILLED assertion=FULL_AUDIT complete_representation_fingerprints_and_numerics=equal
INDEX_GEOMETRY PASS shape=touching_calls counts=100,102 oracle=independent_F complete_cumulative_and_trailing=equal
TOUCHING_APPEND_SAMPLE {"I":[0,1],"N":100000,"P":[100000,100001],"R":[100000,100001],"Z":[600010,600019],"audit":[1806377,600000,0,200000,2257,403021,200001],"audit_reached":false,"batch_rounds":0,"before":4901804,"comparison":[1434,2,0,0,141,829,2],"output":[600010,600019],"peak":5083924,"project":[343,52,0,0,12,227,0],"range":[2189,69,8,8,51,884,4],"replacement":[0,0,0,0,0,0,0],"replacement_metrics":[],"replay":[[405664,600010,100000,100000,2866,2858,0],[407143,500015,100001,100001,3685,603588,0]],"replay_hash":[14226914495873765859,12688255201544724556],"replay_reached":false,"retained":5079540,"sc_reached":false,"sc_work":[0,0,0,0,0,0,0],"used":0,"warm":[230,0,0,0,0,0,0],"work":[2796,41,0,1,975,2003,0]} bound=13056 d=1 t=4 r=0 elapsed_seconds=4.697 load_start=(6.4228515625, 9.896484375, 17.955078125) load_end=(6.30859375, 9.81494140625, 17.87890625)
REPLAY_AUDIT_BUDGET PASS N=100000 replay=[1211398, 1714433] bounds=[2600094, 2600129] audit=3211656 audit_bound=5801057
TOUCHING_APPEND_SAMPLE {"I":[0,1],"N":1000000,"P":[1000000,1000001],"R":[1000000,1000001],"Z":[6000010,6000019],"audit":[18062122,6000000,0,2000000,21547,4029197,2000001],"audit_reached":false,"batch_rounds":0,"before":4901804,"comparison":[1949,2,0,0,210,1112,2],"output":[6000010,6000019],"peak":5083924,"project":[376,52,0,0,8,264,0],"range":[2364,69,8,8,53,1050,4],"replacement":[0,0,0,0,0,0,0],"replacement_metrics":[],"replay":[[4056475,6000010,1000000,1000000,28629,28566,0],[4068678,5000015,1000001,1000001,35132,6034930,0]],"replay_hash":[13039803207841755187,17901404746453131492],"replay_reached":false,"retained":5079540,"sc_reached":false,"sc_work":[0,0,0,0,0,0,0],"used":0,"warm":[230,0,0,0,0,0,0],"work":[3263,41,0,1,1432,2468,0]} bound=15360 d=1 t=4 r=0 elapsed_seconds=52.557 load_start=(6.30859375, 9.81494140625, 17.87890625) load_end=(10.74267578125, 10.31640625, 17.59228515625)
REPLAY_AUDIT_BUDGET PASS N=1000000 replay=[12113680, 17138757] bounds=[26000094, 26000129] audit=32112867 audit_bound=58008969
TOUCHING_INDEX PASS N=100000,1000000 nonempty_range=PASS independent_complete_summaries=equal complete_replay_and_range_vs_B=equal append_comparison_replay_audit=bounded resident=flat
TOUCHING_APPEND_SAMPLE {"I":[0,1],"N":100000,"P":[100000,100001],"R":[100000,100001],"Z":[600010,600019],"audit":[1806377,600000,0,200000,2257,403021,200001],"audit_reached":false,"batch_rounds":0,"before":4901804,"comparison":[1434,2,0,0,141,829,2],"output":[600010,600019],"peak":5083924,"project":[805470,800040,0,0,2770,402716,0],"range":[2191,69,8,8,55,886,4],"replacement":[0,0,0,0,0,0,0],"replacement_metrics":[],"replay":[[405664,600010,100000,100000,2866,2858,0],[407143,500015,100001,100001,3685,603588,0]],"replay_hash":[14226914495873765859,12688255201544724556],"replay_reached":false,"retained":5079540,"sc_reached":false,"sc_work":[0,0,0,0,0,0,0],"used":0,"warm":[230,0,0,0,0,0,0],"work":[2796,41,0,1,975,2003,0]} bound=13056 d=1 t=4 r=0 elapsed_seconds=5.442 load_start=(10.0478515625, 10.201171875, 17.29833984375) load_end=(9.8037109375, 10.14794921875, 17.23779296875)
REPLAY_AUDIT_BUDGET PASS N=100000 replay=[1211398, 1714433] bounds=[2600094, 2600129] audit=3211656 audit_bound=5801057
TOUCHING_APPEND_SAMPLE {"I":[0,1],"N":1000000,"P":[1000000,1000001],"R":[1000000,1000001],"Z":[6000010,6000019],"audit":[18062122,6000000,0,2000000,21547,4029197,2000001],"audit_reached":false,"batch_rounds":0,"before":4901804,"comparison":[1949,2,0,0,210,1112,2],"output":[6000010,6000019],"peak":5083924,"project":[8052092,8000040,0,0,26550,4026466,0],"range":[2367,69,8,8,59,1053,4],"replacement":[0,0,0,0,0,0,0],"replacement_metrics":[],"replay":[[4056475,6000010,1000000,1000000,28629,28566,0],[4068678,5000015,1000001,1000001,35132,6034930,0]],"replay_hash":[13039803207841755187,17901404746453131492],"replay_reached":false,"retained":5079540,"sc_reached":false,"sc_work":[0,0,0,0,0,0,0],"used":0,"warm":[230,0,0,0,0,0,0],"work":[3263,41,0,1,1432,2468,0]} bound=15360 d=1 t=4 r=0 elapsed_seconds=58.928 load_start=(9.8037109375, 10.14794921875, 17.23779296875) load_end=(9.0068359375, 9.84619140625, 16.64013671875)
REPLAY_AUDIT_BUDGET PASS N=1000000 replay=[12113680, 17138757] bounds=[26000094, 26000129] audit=32112867 audit_bound=58008969
CONTROL-TOUCHING_INDEX-full-range KILLED assertion=WINDOW_VISITS independent_complete_summaries_and_B=equal
INDEX_GEOMETRY PASS shape=masks_snapshots counts=100,102 oracle=independent_F complete_cumulative_and_trailing=equal
MASK_APPEND_SAMPLE {"I":[0,1],"N":100000,"P":[50000,50001],"R":[100000,100001],"Z":[750007,750016],"audit":[1556813,599999,0,100000,2231,403248,200001],"audit_reached":false,"batch_rounds":0,"before":4901804,"comparison":[1440,2,0,0,142,830,2],"output":[750007,750016],"peak":5084396,"project":[336,52,0,0,8,222,0],"range":[1720,67,2,2,94,827,1],"replacement":[0,0,0,0,0,0,0],"replacement_metrics":[],"replay":[[357068,750007,50000,50000,3571,3571,0],[358602,600013,50001,50001,4415,754330,0]],"replay_hash":[4366006827363188095,4838922461028065033],"replay_reached":false,"retained":5080012,"sc_reached":false,"sc_work":[0,0,0,0,0,0,0],"used":0,"warm":[231,0,0,0,0,0,0],"work":[2782,36,0,1,1015,2072,0]} bound=13056 d=1 t=4 r=0 elapsed_seconds=5.633 load_start=(9.0068359375, 9.84619140625, 16.64013671875) load_end=(9.005859375, 9.83203125, 16.59521484375)
REPLAY_AUDIT_BUDGET PASS N=100000 replay=[1214217, 1817362] bounds=[2650085, 2650120] audit=2862292 audit_bound=5901039
MASK_APPEND_SAMPLE {"I":[0,1],"N":1000000,"P":[500000,500001],"R":[1000000,1000001],"Z":[7500007,7500016],"audit":[15566527,5999999,0,1000000,21302,4031521,2000001],"audit_reached":false,"batch_rounds":0,"before":4901804,"comparison":[1959,2,0,0,213,1115,2],"output":[7500007,7500016],"peak":5084396,"project":[374,52,0,0,12,262,0],"range":[1938,67,2,2,127,996,1],"replacement":[0,0,0,0,0,0,0],"replacement_metrics":[],"replay":[[3570541,7500007,500000,500000,35738,35706,0],[3583363,6000013,500001,500001,42621,7542442,0]],"replay_hash":[12717981194415342569,11586734004085442010],"replay_reached":false,"retained":5080012,"sc_reached":false,"sc_work":[0,0,0,0,0,0,0],"used":0,"warm":[231,0,0,0,0,0,0],"work":[3250,36,0,1,1451,2542,0]} bound=15360 d=1 t=4 r=0 elapsed_seconds=64.724 load_start=(9.005859375, 9.83203125, 16.59521484375) load_end=(10.13037109375, 9.92578125, 16.12646484375)
REPLAY_AUDIT_BUDGET PASS N=1000000 replay=[12141992, 18168441] bounds=[26500085, 26500120] audit=28619350 audit_bound=59008951
MASK_SNAPSHOT_INDEX PASS N=100000,1000000 nonempty_range=PASS independent_complete_summaries=equal complete_replay_and_range_vs_B=equal append_comparison_replay_audit=bounded resident=flat
MASK_APPEND_SAMPLE {"I":[0,1],"N":100000,"P":[50000,50001],"R":[100000,100001],"Z":[750007,750016],"audit":[1556813,599999,0,100000,2231,403248,200001],"audit_reached":false,"batch_rounds":0,"before":4901804,"comparison":[1440,2,0,0,142,830,2],"output":[750007,750016],"peak":5084396,"project":[1006752,1000036,0,0,3422,503370,0],"range":[1722,67,2,2,98,829,1],"replacement":[0,0,0,0,0,0,0],"replacement_metrics":[],"replay":[[357068,750007,50000,50000,3571,3571,0],[358602,600013,50001,50001,4415,754330,0]],"replay_hash":[4366006827363188095,4838922461028065033],"replay_reached":false,"retained":5080012,"sc_reached":false,"sc_work":[0,0,0,0,0,0,0],"used":0,"warm":[231,0,0,0,0,0,0],"work":[2782,36,0,1,1015,2072,0]} bound=13056 d=1 t=4 r=0 elapsed_seconds=6.381 load_start=(9.64599609375, 9.81005859375, 15.83251953125) load_end=(9.75439453125, 9.82958984375, 15.80419921875)
REPLAY_AUDIT_BUDGET PASS N=100000 replay=[1214217, 1817362] bounds=[2650085, 2650120] audit=2862292 audit_bound=5901039
MASK_APPEND_SAMPLE {"I":[0,1],"N":1000000,"P":[500000,500001],"R":[1000000,1000001],"Z":[7500007,7500016],"audit":[15566527,5999999,0,1000000,21302,4031521,2000001],"audit_reached":false,"batch_rounds":0,"before":4901804,"comparison":[1959,2,0,0,213,1115,2],"output":[7500007,7500016],"peak":5084396,"project":[10065034,10000036,0,0,33158,5033062,0],"range":[1942,67,2,2,135,1000,1],"replacement":[0,0,0,0,0,0,0],"replacement_metrics":[],"replay":[[3570541,7500007,500000,500000,35738,35706,0],[3583363,6000013,500001,500001,42621,7542442,0]],"replay_hash":[12717981194415342569,11586734004085442010],"replay_reached":false,"retained":5080012,"sc_reached":false,"sc_work":[0,0,0,0,0,0,0],"used":0,"warm":[231,0,0,0,0,0,0],"work":[3250,36,0,1,1451,2542,0]} bound=15360 d=1 t=4 r=0 elapsed_seconds=66.185 load_start=(9.75439453125, 9.82958984375, 15.80419921875) load_end=(9.1904296875, 9.61181640625, 15.279296875)
REPLAY_AUDIT_BUDGET PASS N=1000000 replay=[12141992, 18168441] bounds=[26500085, 26500120] audit=28619350 audit_bound=59008951
CONTROL-MASK_SNAPSHOT_INDEX-full-range KILLED assertion=WINDOW_VISITS independent_complete_summaries_and_B=equal
CLOSURE_SAMPLE {"I":[0,1],"N":100000,"P":[100000,100001],"R":[100000,100001],"Z":[14,17],"audit":[100422,3,0,2,111,100009,200001],"before":4901804,"hash":"494bb6f9630a443defc6d43b56a7a0f1892cea917a47793e124278afadcf2b1e","output":[14,17],"peak":5092692,"replay":[[31,14,100000,1,8,1,0],[200404,15,100001,1,332,100289,0]],"retained":5079540,"t":6,"used":0,"work":[881,33,0,3,29,181,1]} bound=17408 d=1 t=6 p=0 elapsed_seconds=0.759 load_start=(9.1904296875, 9.61181640625, 15.279296875) load_end=(9.1904296875, 9.61181640625, 15.279296875)
CLOSURE_SAMPLE {"I":[0,1],"N":1000000,"P":[1000000,1000001],"R":[1000000,1000001],"Z":[14,17],"audit":[1004048,3,0,2,1100,1000009,2000001],"before":4901804,"hash":"6a87ec31c83809c70f3948b94312267ca8d0e2b72c732b01cfb0628f5274b2b9","output":[14,17],"peak":5092692,"replay":[[86,14,1000000,1,63,1,0],[2003740,15,1000001,1,3358,1002746,0]],"retained":5079540,"t":6,"used":0,"work":[892,33,0,3,47,198,1]} bound=20480 d=1 t=6 p=0 elapsed_seconds=6.418 load_start=(9.1904296875, 9.61181640625, 15.279296875) load_end=(9.32080078125, 9.62451171875, 15.21728515625)
CLOSURE_FULL_REPLAY_AUDIT PASS replay_bound=3Z+8P+64 audit_bound=3Z+8P+3R+15I+4Q+64+J complete_B_fingerprint=equal
CLOSURE_APPEND PASS complete_batch_representation_and_live=equal independent_geometry=equal
CLOSURE_RESIDENT PASS historical_sources=100k,1M fixed_boundaries_and_active_dependencies=true
CLOSURE_SAMPLE {"I":[0,1],"N":100000,"P":[100000,100001],"R":[100000,100001],"Z":[14,17],"audit":[100422,3,0,2,111,100009,200001],"before":4901804,"hash":"494bb6f9630a443defc6d43b56a7a0f1892cea917a47793e124278afadcf2b1e","output":[14,17],"peak":39615844,"replay":[[31,14,100000,1,8,1,0],[200404,15,100001,1,332,100289,0]],"retained":5079540,"t":6,"used":0,"work":[1701087,33,0,3,140,182,100001]} bound=17408 d=1 t=6 p=0 elapsed_seconds=1.195 load_start=(14.5078125, 10.8974609375, 15.42431640625) load_end=(14.947265625, 11.04833984375, 15.45068359375)
CLOSURE_SAMPLE {"I":[0,1],"N":1000000,"P":[1000000,1000001],"R":[1000000,1000001],"Z":[14,17],"audit":[1004048,3,0,2,1100,1000009,2000001],"before":4901804,"hash":"6a87ec31c83809c70f3948b94312267ca8d0e2b72c732b01cfb0628f5274b2b9","output":[14,17],"peak":281836900,"replay":[[86,14,1000000,1,63,1,0],[2003740,15,1000001,1,3358,1002746,0]],"retained":5079540,"t":6,"used":0,"work":[17002966,33,0,3,1147,199,1000001]} bound=20480 d=1 t=6 p=0 elapsed_seconds=11.291 load_start=(14.947265625, 11.04833984375, 15.45068359375) load_end=(24.85205078125, 13.31396484375, 16.2041015625)
CONTROL-closure-whole-prefix-replay KILLED assertion=CLOSURE_APPEND
FAILURE_FOOTPRINT PASS changed_old_objects=5 all_earlier_groups=unchanged
FAILURE_APPEND_SAMPLE {"I":[0,1],"N":100000,"P":[100000,100000],"R":[100000,100001],"Z":[450004,450010],"audit":[1254578,399996,0,100000,1564,302123,200001],"audit_reached":false,"batch_rounds":0,"before":4901804,"comparison":[1464,4,0,2,158,864,2],"output":[450004,450010],"peak":5083452,"project":[296,40,0,0,8,206,0],"range":[1152,44,4,2,44,547,2],"replacement":[0,0,0,0,0,0,0],"replacement_metrics":[],"replay":[[304252,450004,100000,50000,2152,2144,0],[305181,350008,100000,50001,2669,452579,0]],"replay_hash":[11925426421112815290,3473942161184919779],"replay_reached":false,"retained":5079068,"sc_reached":false,"sc_work":[0,0,0,0,0,0,0],"used":0,"warm":[229,0,0,0,0,0,0],"work":[2612,40,0,3,872,1894,1]} bound=15232 d=1 t=5 r=0 elapsed_seconds=6.572 load_start=(24.85205078125, 13.31396484375, 16.2041015625) load_end=(25.66455078125, 13.673828125, 16.31396484375)
REPLAY_AUDIT_BUDGET PASS N=100000 replay=[908552, 1260438] bounds=[2150076, 2150094] audit=2258262 audit_bound=4901004
FAILURE_APPEND_SAMPLE {"I":[0,1],"N":1000000,"P":[1000000,1000000],"R":[1000000,1000001],"Z":[4500004,4500010],"audit":[12544289,3999996,0,1000000,14697,3020283,2000001],"audit_reached":false,"batch_rounds":0,"before":4901804,"comparison":[1989,4,0,2,242,1157,2],"output":[4500004,4500010],"peak":5083452,"project":[340,40,0,0,12,252,0],"range":[1302,44,4,2,58,661,2],"replacement":[0,0,0,0,0,0,0],"replacement_metrics":[],"replay":[[3042375,4500004,1000000,500000,21488,21425,0],[3049261,3500008,1000000,500001,25241,4525035,0]],"replay_hash":[7040600165800558696,6178448353004910985],"replay_reached":false,"retained":5079068,"sc_reached":false,"sc_work":[0,0,0,0,0,0,0],"used":0,"warm":[229,0,0,0,0,0,0],"work":[3066,40,0,3,1327,2336,1]} bound=17920 d=1 t=5 r=0 elapsed_seconds=60.830 load_start=(25.66455078125, 13.673828125, 16.31396484375) load_end=(20.96630859375, 14.8212890625, 16.5810546875)
REPLAY_AUDIT_BUDGET PASS N=1000000 replay=[9085292, 12599546] bounds=[21500076, 21500094] audit=22579266 audit_bound=49008916
FAILURE_GROUPS_APPEND PASS 100k_and_1M_records complete_W_and_batch_windows=equal independent_geometry=equal d=1 t=5
FAILURE_GROUPS_RESIDENT PASS historical_groups_grow fixed_live_multiplicity_and_rows=true
FAILURE_APPEND_SAMPLE {"I":[0,1],"N":100000,"P":[100000,100000],"R":[100000,100001],"Z":[450004,450010],"audit":[1254578,399996,0,100000,1564,302123,200001],"audit_reached":false,"batch_rounds":0,"before":4901804,"comparison":[1464,4,0,2,158,864,2],"output":[450004,450010],"peak":39615844,"project":[296,40,0,0,8,206,0],"range":[1152,44,4,2,44,547,2],"replacement":[0,0,0,0,0,0,0],"replacement_metrics":[],"replay":[[304252,450004,100000,50000,2152,2144,0],[305181,350008,100000,50001,2669,452579,0]],"replay_hash":[11925426421112815290,3473942161184919779],"replay_reached":false,"retained":5079068,"sc_reached":false,"sc_work":[0,0,0,0,0,0,0],"used":0,"warm":[229,0,0,0,0,0,0],"work":[3371745,40,0,3,983,1895,100001]} bound=15232 d=1 t=5 r=0 elapsed_seconds=6.010 load_start=(18.08349609375, 14.8837890625, 16.51025390625) load_end=(20.85693359375, 15.5791015625, 16.7373046875)
REPLAY_AUDIT_BUDGET PASS N=100000 replay=[908552, 1260438] bounds=[2150076, 2150094] audit=2258262 audit_bound=4901004
FAILURE_APPEND_SAMPLE {"I":[0,1],"N":1000000,"P":[1000000,1000000],"R":[1000000,1000001],"Z":[4500004,4500010],"audit":[12544289,3999996,0,1000000,14697,3020283,2000001],"audit_reached":false,"batch_rounds":0,"before":4901804,"comparison":[1989,4,0,2,242,1157,2],"output":[4500004,4500010],"peak":281836900,"project":[340,40,0,0,12,252,0],"range":[1302,44,4,2,58,661,2],"replacement":[0,0,0,0,0,0,0],"replacement_metrics":[],"replay":[[3042375,4500004,1000000,500000,21488,21425,0],[3049261,3500008,1000000,500001,25241,4525035,0]],"replay_hash":[7040600165800558696,6178448353004910985],"replay_reached":false,"retained":5079068,"sc_reached":false,"sc_work":[0,0,0,0,0,0,0],"used":0,"warm":[229,0,0,0,0,0,0],"work":[36956563,40,0,3,2427,2337,1000001]} bound=17920 d=1 t=5 r=0 elapsed_seconds=60.824 load_start=(20.85693359375, 15.5791015625, 16.7373046875) load_end=(18.01171875, 15.77587890625, 16.7333984375)
REPLAY_AUDIT_BUDGET PASS N=1000000 replay=[9085292, 12599546] bounds=[21500076, 21500094] audit=22579266 audit_bound=49008916
CONTROL-failure-whole-prefix-replay KILLED assertion=FAILURE_APPEND
EXIT_APPEND_SAMPLE {"I":[0,1],"N":100000,"P":[100000,100000],"R":[100000,100001],"Z":[900007,900008],"audit":[2208508,799998,0,200000,2869,504121,200001],"audit_reached":false,"batch_rounds":0,"before":4901804,"comparison":[848,2,0,0,102,514,2],"output":[900007,900008],"peak":5083452,"project":[366,64,0,0,72,238,0],"range":[2531,86,6,6,350,1189,3],"replacement":[0,0,0,0,0,0,0],"replacement_metrics":[],"replay":[[508482,900007,100000,100000,4294,4286,0],[509937,700007,100000,100000,5101,905037,0]],"replay_hash":[17163691401830925841,14987032877085932200],"replay_reached":false,"retained":5079068,"sc_reached":false,"sc_work":[0,0,0,0,0,0,0],"used":0,"warm":[229,0,0,0,0,0,0],"work":[1674,32,0,0,586,1198,0]} bound=13056 d=1 t=4 r=0 elapsed_seconds=9.079 load_start=(18.01171875, 15.77587890625, 16.7333984375) load_end=(17.46826171875, 15.7333984375, 16.70703125)
REPLAY_AUDIT_BUDGET PASS N=100000 replay=[1617069, 2320082] bounds=[3500085, 3500088] audit=3915497 audit_bound=7601007
EXIT_APPEND_SAMPLE {"I":[0,1],"N":1000000,"P":[1000000,1000000],"R":[1000000,1000001],"Z":[9000007,9000008],"audit":[22084230,7999998,0,2000000,28059,5040394,2000001],"audit_reached":false,"batch_rounds":0,"before":4901804,"comparison":[1131,2,0,0,148,671,2],"output":[9000007,9000008],"peak":5083452,"project":[410,64,0,0,104,282,0],"range":[2888,86,6,6,509,1438,3],"replacement":[0,0,0,0,0,0,0],"replacement_metrics":[],"replay":[[5084672,9000007,1000000,1000000,42911,42848,0],[5097917,7000007,1000000,1000000,50023,9049878,0]],"replay_hash":[8936266939150598649,10267937126458728418],"replay_reached":false,"retained":5079068,"sc_reached":false,"sc_work":[0,0,0,0,0,0,0],"used":0,"warm":[229,0,0,0,0,0,0],"work":[1951,32,0,0,849,1459,0]} bound=15360 d=1 t=4 r=0 elapsed_seconds=85.027 load_start=(17.46826171875, 15.7333984375, 16.70703125) load_end=(11.1767578125, 14.056640625, 15.9658203125)
REPLAY_AUDIT_BUDGET PASS N=1000000 replay=[16170438, 23197825] bounds=[35000085, 35000088] audit=39152682 audit_bound=76008919
EXIT_INCREMENTAL PASS records=100k,1M append_and_comparison=bounded fresh_B_and_independent_geometry=equal footprint=4 resident=flat
EXIT_APPEND_SAMPLE {"I":[0,1],"N":100000,"P":[100000,100000],"R":[100000,100001],"Z":[900007,900008],"audit":[2208508,799998,0,200000,2869,504121,200001],"audit_reached":false,"batch_rounds":0,"before":4901804,"comparison":[2208507,799998,0,200000,2867,504120,200001],"output":[900007,900008],"peak":5083452,"project":[366,64,0,0,72,238,0],"range":[2531,86,6,6,350,1189,3],"replacement":[0,0,0,0,0,0,0],"replacement_metrics":[],"replay":[[508482,900007,100000,100000,4294,4286,0],[509937,700007,100000,100000,5101,905037,0]],"replay_hash":[17163691401830925841,14987032877085932200],"replay_reached":false,"retained":5079068,"sc_reached":false,"sc_work":[0,0,0,0,0,0,0],"used":0,"warm":[229,0,0,0,0,0,0],"work":[1674,32,0,0,586,1198,0]} bound=13056 d=1 t=4 r=0 elapsed_seconds=8.242 load_start=(10.91748046875, 13.62548828125, 15.71875) load_end=(10.84375, 13.56494140625, 15.68505859375)
REPLAY_AUDIT_BUDGET PASS N=100000 replay=[1617069, 2320082] bounds=[3500085, 3500088] audit=3915497 audit_bound=7601007
EXIT_APPEND_SAMPLE {"I":[0,1],"N":1000000,"P":[1000000,1000000],"R":[1000000,1000001],"Z":[9000007,9000008],"audit":[22084230,7999998,0,2000000,28059,5040394,2000001],"audit_reached":false,"batch_rounds":0,"before":4901804,"comparison":[22084229,7999998,0,2000000,28057,5040393,2000001],"output":[9000007,9000008],"peak":5083452,"project":[410,64,0,0,104,282,0],"range":[2888,86,6,6,509,1438,3],"replacement":[0,0,0,0,0,0,0],"replacement_metrics":[],"replay":[[5084672,9000007,1000000,1000000,42911,42848,0],[5097917,7000007,1000000,1000000,50023,9049878,0]],"replay_hash":[8936266939150598649,10267937126458728418],"replay_reached":false,"retained":5079068,"sc_reached":false,"sc_work":[0,0,0,0,0,0,0],"used":0,"warm":[229,0,0,0,0,0,0],"work":[1951,32,0,0,849,1459,0]} bound=15360 d=1 t=4 r=0 elapsed_seconds=81.174 load_start=(10.84375, 13.56494140625, 15.68505859375) load_end=(8.4140625, 12.1953125, 14.97265625)
REPLAY_AUDIT_BUDGET PASS N=1000000 replay=[16170438, 23197825] bounds=[35000085, 35000088] audit=39152682 audit_bound=76008919
CONTROL-exit-full-comparison KILLED assertion=CHANGED_BLOCKS
TIMING elapsed_seconds=1227.326 load_start=(9.4833984375, 19.97265625, 25.27197265625) load_end=(8.4140625, 12.1953125, 14.97265625)
RUN scales-final-gcc exit=0 elapsed_seconds=1227.460 load_start=(9.4833984375, 19.97265625, 25.27197265625) load_end=(8.4140625, 12.1953125, 14.97265625)
```

</details>

<details>
<summary>gcc-16: --b-access --horizon-scale --loss-scale --generated 4096 --jobs 4 RIG_ARGS — exit 0</summary>

```console
B_ACCESS_PROGRESS fixtures=512
B_ACCESS_PROGRESS fixtures=1024
B_ACCESS_PROGRESS fixtures=1536
B_ACCESS_PROGRESS fixtures=2048
B_ACCESS_PROGRESS fixtures=2560
B_ACCESS_PROGRESS fixtures=3072
B_ACCESS_PROGRESS fixtures=3584
B_ACCESS_PROGRESS fixtures=4096
B_ACCESS_PROGRESS fixtures=4608
B_ACCESS_PROGRESS fixtures=5120
B_ACCESS_PROGRESS fixtures=5632
B_ACCESS_PROGRESS fixtures=6144
B_ACCESS_PROGRESS fixtures=6656
B_ACCESS_PROGRESS fixtures=7168
B_ACCESS_PROGRESS fixtures=7680
B_ACCESS_PROGRESS fixtures=8192
B_ACCESS_PROGRESS fixtures=8704
B_ACCESS_PROGRESS fixtures=9216
B_ACCESS_PROGRESS fixtures=9728
B_ACCESS_PROGRESS fixtures=10240
B_ACCESS_PROGRESS fixtures=10752
B_ACCESS_PROGRESS fixtures=11264
B_ACCESS_PROGRESS fixtures=11776
B_ACCESS_PROGRESS fixtures=12288
B_ACCESS_PROGRESS fixtures=12800
B_ACCESS_PROGRESS fixtures=13312
B_ACCESS_PROGRESS fixtures=13824
B_ACCESS_PROGRESS fixtures=14336
B_ACCESS_PROGRESS fixtures=14848
B_ACCESS_PROGRESS fixtures=15360
B_ACCESS_PROGRESS fixtures=15872
B_ACCESS_PROGRESS fixtures=16384
B_ACCESS_PROGRESS fixtures=16896
B_ACCESS_PROGRESS fixtures=17408
B_ACCESS_PROGRESS fixtures=17920
B_ACCESS_PROGRESS fixtures=18432
B_ACCESS_PROGRESS fixtures=18944
B_ACCESS_PROGRESS fixtures=19456
B_ACCESS_PROGRESS fixtures=19968
B_ACCESS_PROGRESS fixtures=20480
B_ACCESS_PROGRESS fixtures=20992
B_ACCESS_PROGRESS fixtures=21504
B_ACCESS_PROGRESS fixtures=22016
B_ACCESS_PROGRESS fixtures=22528
B_ACCESS_PROGRESS fixtures=23040
B_ACCESS_PROGRESS fixtures=23552
B_ACCESS_OBJECTS fixtures=23909 differences=0 bytes=canonical_complete_W_A query_window=full hash=6b3b7e10e893b6d50e56c8a9f11a3793ba802bacdccdd2c9c36ab0dd5c300138
APPEND_REGRESSIONS packets=11 kinds={"APPEND_WORK": 1, "B1": 6, "B2": 2, "B3": 1, "EXIT_CONFLICT": 1} differences=0
RANDOM_APPEND_PROGRESS histories=100 transitions=1200
RANDOM_APPEND_PROGRESS histories=200 transitions=2463
RANDOM_APPEND_PROGRESS histories=300 transitions=3679
RANDOM_APPEND_PROGRESS histories=400 transitions=4879
RANDOM_APPEND_PROGRESS histories=500 transitions=6116
RANDOM_APPEND_PROGRESS histories=600 transitions=7351
RANDOM_APPEND histories=600 seed=202612026 transitions=7351 differences=0 hash=69c8ea5f17b1e5c6e815f8fecfe7898b6d29a43f9ea4322c373375b4e7168aa5 corpus_hash=c0981950d000d9fda0b88f8e5afbeb41ef97d6c963caf0b0caddd4333936ba78 routes={"NEEDS_BATCH": 2194, "READY": 5157}
RANDOM_EPISODES {"call": 523, "call0": 403, "call22": 202, "callstore": 417, "cont": 183, "exit": 366, "exit_after_callstore": 58, "exit_after_hook4": 62, "exit_after_k61": 65, "exit_after_none": 122, "exit_after_store": 59, "hook1": 127, "hook4": 521, "k61": 253, "overlap": 73, "p32": 276, "raw62": 171, "raw63": 126, "retry": 197, "snap": 225, "store": 649, "store0": 267}
RANDOM_CONTEXT {"empty_moves": 3231, "jumps_ge_60s": 64, "lands_on_next_stamp": 1502, "max_chain": 4}
RANDOM_SKIPPED {}
RANDOM_RANGE_REFERENCE PASS transitions=7351 selection=independent_W_A_objects values=exact_fresh_B_bytes
RANDOM_LIVE_REFERENCE PASS transitions=7351 summaries_and_segments=cumulative_and_trailing after=EVERY_APPEND oracle=independent_F
RANDOM_APPEND_ROUTE PASS ordinary_B=0 mandatory_B=retained
RANDOM_APPEND_WORK_WORST {"bound": 2688, "d": 3, "departures": [], "family": "random", "label": "work_fragment_521:2", "n": 6, "reason": "incremental", "route": "READY", "rows": 26842464257, "t": 3, "work": [1866, 49, 0, 3, 13, 534, 0]}
RANDOM_APPEND_WORK PASS bound=128(d+t+1)ceil(log2(n+2))+8p
RANDOM_FULL_REPLAY_WORST {"I": [17, 18], "N": "random:202612026:22:18", "P": [15, 15], "R": [20, 21], "Z": [119, 120], "audit": [469, 70, 0, 20, 0, 159, 41], "bound": 544, "direct": {"C": true, "D": 0, "E": 0, "H": 1, "S": 23, "T": 2}, "generation": 1, "output": [119, 120], "replay": [[182, 86, 15, 10, 0, 133, 0], [185, 86, 15, 10, 0, 135, 0]], "work": 431}
RANDOM_FULL_AUDIT_WORST {"I": [2, 2], "N": "random:202612026:447:14", "P": [30, 30], "R": [24, 24], "Z": [130, 130], "audit": [641, 104, 60, 30, 0, 172, 48], "bound": 1536, "direct": {"C": true, "D": 0, "E": 0, "H": 1, "S": 25, "T": 0}, "output": [130, 130], "replay": [[171, 103, 30, 15, 0, 134, 0], [171, 103, 30, 15, 0, 134, 0]], "work": 1055}
RANDOM_FULL_REPLAY_AUDIT PASS replay_bound=3Z+8P+64 audit_bound=3Z+8P+3R+15I+4Q+64+J
B_ACCESS_APPEND transitions=7454 differences=0 independent_F_W_A=equal
B_ACCESS_SCALE N=100000 source=previous exit=0 elapsed_seconds=14.394 load_start=(7.095703125, 10.626953125, 18.68701171875) load_end=(6.85888671875, 10.39990234375, 18.46435546875)
B_ACCESS_SCALE N=100000 source=sequential exit=0 elapsed_seconds=7.767 load_start=(6.85888671875, 10.39990234375, 18.46435546875) load_end=(6.8701171875, 10.34326171875, 18.39697265625)
B_ACCESS_BYTES N=100000 replacements=3 bytes=120979212 differences=0 complete_typed_representation_and_sources=equal
B_ACCESS_SCALE N=1000000 source=previous exit=0 elapsed_seconds=200.167 load_start=(6.8701171875, 10.34326171875, 18.39697265625) load_end=(8.8564453125, 9.7578125, 16.4501953125)
B_ACCESS_SCALE N=1000000 source=sequential exit=0 elapsed_seconds=104.124 load_start=(8.8564453125, 9.7578125, 16.4501953125) load_end=(9.21142578125, 9.7060546875, 15.6552734375)
B_ACCESS_BYTES N=1000000 replacements=3 bytes=1209754212 differences=0 complete_typed_representation_and_sources=equal
LOSS_B_SAMPLE {"I":[0,0],"N":100000,"P":[50000,50000],"R":[100000,100003],"Z":[425008,425023],"audit":[878311,349999,0,50000,1708,1498,200003],"audit_reached":false,"batch_rounds":3,"before":4901804,"comparison":[878311,349999,0,50000,1708,1498,200003],"output":[425008,425023],"peak":47672598,"project":[300,52,0,0,68,259,0],"range":[1256,48,4,2,260,889,2],"replacement":[144320082,6375300,900000,300000,1980986,2451577,750024],"replacement_metrics":[{"N":100001,"O":25000,"P":50000,"Z":425013,"calls":817159,"io_calls":659004,"reached":true,"work":[48103592,2125073,300000,100000,659004,817159,250004]},{"N":100002,"O":25000,"P":50000,"Z":425018,"calls":817187,"io_calls":663714,"reached":true,"work":[48110817,2125100,300000,100000,663714,817187,250008]},{"N":100003,"O":25000,"P":50000,"Z":425023,"calls":817231,"io_calls":658268,"reached":true,"work":[48105673,2125127,300000,100000,658268,817231,250012]}],"replay":[[229016,425008,50000,25000,2025,2025,0],[229022,425023,50000,25000,2025,2025,0]],"replay_hash":[8706805184734967516,16826492654238342168],"replay_reached":false,"retained":9803608,"sc_reached":false,"sc_work":[0,0,0,0,0,0,0],"used":0,"warm":[224,0,0,0,0,0,0],"work":[30,2,0,0,14,35,0]} route=kind61 rounds=3 elapsed_seconds=17.399 load_start=(9.158203125, 9.62744140625, 15.3857421875) load_end=(9.1904296875, 9.61181640625, 15.279296875)
REPLAY_AUDIT_BUDGET PASS N=100000 replay=[733074, 733095] bounds=[1675088, 1675133] audit=1481519 audit_bound=3951046
LOSS_B_SAMPLE {"I":[0,0],"N":1000000,"P":[500000,500000],"R":[1000000,1000003],"Z":[4250008,4250023],"audit":[8782655,3499999,0,500000,16771,14363,2000003],"audit_reached":false,"batch_rounds":3,"before":4901804,"comparison":[8782655,3499999,0,500000,16771,14363,2000003],"output":[4250008,4250023],"peak":389296449,"project":[360,52,0,0,139,311,0],"range":[1466,48,4,2,445,1078,2],"replacement":[1618910785,63750300,9000000,3000000,29920761,29097963,7500024],"replacement_metrics":[{"N":1000001,"O":250000,"P":500000,"Z":4250013,"calls":9699281,"io_calls":9974585,"reached":true,"work":[539640521,21250073,3000000,1000000,9974585,9699281,2500004]},{"N":1000002,"O":250000,"P":500000,"Z":4250018,"calls":9699320,"io_calls":9973038,"reached":true,"work":[539633331,21250100,3000000,1000000,9973038,9699320,2500008]},{"N":1000003,"O":250000,"P":500000,"Z":4250023,"calls":9699362,"io_calls":9973138,"reached":true,"work":[539636933,21250127,3000000,1000000,9973138,9699362,2500012]}],"replay":[[2289996,4250008,500000,250000,20267,20235,0],[2290002,4250023,500000,250000,20267,20235,0]],"replay_hash":[16243980239918030066,9198416370341544102],"replay_reached":false,"retained":9803608,"sc_reached":false,"sc_work":[0,0,0,0,0,0,0],"used":0,"warm":[224,0,0,0,0,0,0],"work":[36,2,0,0,20,41,0]} route=kind61 rounds=3 elapsed_seconds=283.933 load_start=(9.1904296875, 9.61181640625, 15.279296875) load_end=(13.63623046875, 15.00146484375, 16.40869140625)
REPLAY_AUDIT_BUDGET PASS N=1000000 replay=[7330506, 7330527] bounds=[16750088, 16750133] audit=14813791 audit_bound=39508958
CONTROL-B-per-item-ordinal-lookups KILLED assertion=B_DESCRIPTORS
CONTROL-B-cost-per-item-ordinal-lookups KILLED assertion=B_DESCRIPTORS
CONTROL-B-repeated-key-sort KILLED assertion=B_WORK elapsed_seconds=34.715 load_start=(11.70751953125, 14.35498046875, 16.11474609375) load_end=(10.90966796875, 13.85693359375, 15.86083984375)
CONTROL-B-cost-repeated-key-sort KILLED assertion=B_WORK
B_ACCESS PASS bound=unchanged prior_B_bytes=identical logical_and_physical_calls=bounded
HORIZON_GEOMETRY PASS counts=100,102 exact_B_dependency=O1_only_old_h complete_cumulative_and_trailing=independent_F
HORIZON_B_SAMPLE {"I":[0,0],"N":100000,"P":[0,0],"R":[100000,100001],"Z":[9,9],"audit":[100424,2,0,0,222,6,200001],"audit_reached":false,"batch_rounds":1,"before":4901804,"comparison":[100424,2,0,0,222,6,200001],"output":[9,9],"peak":42770794,"project":[59,24,0,0,0,7,0],"range":[172,16,0,0,0,20,0],"replacement":[5713957,52,0,0,635,86,200002],"replacement_metrics":[{"N":100001,"O":0,"P":0,"Z":9,"calls":86,"io_calls":635,"reached":false,"work":[5713957,52,0,0,635,86,200002]}],"replay":[[16,9,0,0,0,0,0],[16,9,0,0,0,0,0]],"replay_hash":[6605505989252998340,17508664565116999028],"replay_reached":false,"retained":9803608,"sc_reached":false,"sc_work":[0,0,0,0,0,0,0],"used":0,"warm":[184,0,0,0,0,0,0],"work":[2,1,0,0,0,4,0]} route=O1_only_old_h delta=1 elapsed_seconds=0.704 load_start=(10.90966796875, 13.85693359375, 15.86083984375) load_end=(10.90966796875, 13.85693359375, 15.86083984375)
REPLAY_AUDIT_BUDGET PASS N=100000 replay=[25, 25] bounds=[91, 91] audit=300655 audit_bound=601001
HORIZON_B_SAMPLE {"I":[0,0],"N":1000000,"P":[0,0],"R":[1000000,1000001],"Z":[9,9],"audit":[1004160,2,0,0,2200,6,2000001],"audit_reached":false,"batch_rounds":1,"before":4901804,"comparison":[1004160,2,0,0,2200,6,2000001],"output":[9,9],"peak":284991850,"project":[59,24,0,0,0,7,0],"range":[172,16,0,0,0,20,0],"replacement":[63701509,52,0,0,5690,86,2000002],"replacement_metrics":[{"N":1000001,"O":0,"P":0,"Z":9,"calls":86,"io_calls":5690,"reached":false,"work":[63701509,52,0,0,5690,86,2000002]}],"replay":[[16,9,0,0,0,0,0],[16,9,0,0,0,0,0]],"replay_hash":[14697989683167440368,9242138466068420776],"replay_reached":false,"retained":9803608,"sc_reached":false,"sc_work":[0,0,0,0,0,0,0],"used":0,"warm":[184,0,0,0,0,0,0],"work":[2,1,0,0,0,4,0]} route=O1_only_old_h delta=1 elapsed_seconds=7.012 load_start=(10.90966796875, 13.85693359375, 15.86083984375) load_end=(10.83642578125, 13.79248046875, 15.826171875)
REPLAY_AUDIT_BUDGET PASS N=1000000 replay=[25, 25] bounds=[91, 91] audit=3006369 audit_bound=6008913
B_DESCRIPTOR_SAMPLE N=100000 calls=86 sum_per_B_bounds=10513 rounds=1 bound=0.1(N+P+Z)+512_per_B
B_DESCRIPTOR_SAMPLE N=1000000 calls=86 sum_per_B_bounds=100513 rounds=1 bound=0.1(N+P+Z)+512_per_B
B_WORK_SAMPLE N=100001 replacement=1 work=5914732 bound=435208848 R=0_stricter physical_calls=635 descriptor_bound=10513
B_WORK_SAMPLE N=1000001 replacement=1 work=65707339 bound=5120010384 R=0_stricter physical_calls=5690 descriptor_bound=100513
HORIZON_B_SCALE PASS N=100000,1000000 route=O1_only_old_h candidate_null_before_B=PASS complete_independent_summaries_and_B=equal replay_audit=bounded resident=flat B_peak=within_cap
LOSS_GEOMETRY PASS counts=100,104 exact_B_dependency=kind61 rounds=3 complete_cumulative_and_trailing=independent_F
LOSS_B_SAMPLE {"I":[0,0],"N":100000,"P":[50000,50000],"R":[100000,100003],"Z":[425008,425023],"audit":[878311,349999,0,50000,1708,1498,200003],"audit_reached":false,"batch_rounds":3,"before":4901804,"comparison":[878311,349999,0,50000,1708,1498,200003],"output":[425008,425023],"peak":47672598,"project":[300,52,0,0,68,259,0],"range":[1256,48,4,2,260,889,2],"replacement":[141550884,6375300,900000,300000,36214,101213,1200024],"replacement_metrics":[{"N":100001,"O":25000,"P":50000,"Z":425013,"calls":33737,"io_calls":12076,"reached":false,"work":[47182630,2125073,300000,100000,12076,33737,400004]},{"N":100002,"O":25000,"P":50000,"Z":425018,"calls":33739,"io_calls":12076,"reached":false,"work":[47183529,2125100,300000,100000,12076,33739,400008]},{"N":100003,"O":25000,"P":50000,"Z":425023,"calls":33737,"io_calls":12062,"reached":false,"work":[47184725,2125127,300000,100000,12062,33737,400012]}],"replay":[[229016,425008,50000,25000,2025,2025,0],[229022,425023,50000,25000,2025,2025,0]],"replay_hash":[8706805184734967516,16826492654238342168],"replay_reached":false,"retained":9803608,"sc_reached":false,"sc_work":[0,0,0,0,0,0,0],"used":0,"warm":[224,0,0,0,0,0,0],"work":[30,2,0,0,14,35,0]} route=kind61 rounds=3 elapsed_seconds=10.590 load_start=(10.83642578125, 13.79248046875, 15.826171875) load_end=(11.2744140625, 13.78369140625, 15.798828125)
REPLAY_AUDIT_BUDGET PASS N=100000 replay=[733074, 733095] bounds=[1675088, 1675133] audit=1481519 audit_bound=3951046
LOSS_B_SAMPLE {"I":[0,0],"N":1000000,"P":[500000,500000],"R":[1000000,1000003],"Z":[4250008,4250023],"audit":[8782655,3499999,0,500000,16771,14363,2000003],"audit_reached":false,"batch_rounds":3,"before":4901804,"comparison":[8782655,3499999,0,500000,16771,14363,2000003],"output":[4250008,4250023],"peak":389296449,"project":[360,52,0,0,139,311,0],"range":[1466,48,4,2,445,1078,2],"replacement":[1581379845,63750300,9000000,3000000,355011,997539,12000024],"replacement_metrics":[{"N":1000001,"O":250000,"P":500000,"Z":4250013,"calls":332513,"io_calls":118339,"reached":false,"work":[527127919,21250073,3000000,1000000,118339,332513,4000004]},{"N":1000002,"O":250000,"P":500000,"Z":4250018,"calls":332510,"io_calls":118336,"reached":false,"work":[527124713,21250100,3000000,1000000,118336,332510,4000008]},{"N":1000003,"O":250000,"P":500000,"Z":4250023,"calls":332516,"io_calls":118336,"reached":false,"work":[527127213,21250127,3000000,1000000,118336,332516,4000012]}],"replay":[[2289996,4250008,500000,250000,20267,20235,0],[2290002,4250023,500000,250000,20267,20235,0]],"replay_hash":[16243980239918030066,9198416370341544102],"replay_reached":false,"retained":9803608,"sc_reached":false,"sc_work":[0,0,0,0,0,0,0],"used":0,"warm":[224,0,0,0,0,0,0],"work":[36,2,0,0,20,41,0]} route=kind61 rounds=3 elapsed_seconds=102.196 load_start=(11.2744140625, 13.78369140625, 15.798828125) load_end=(8.1962890625, 12.02392578125, 14.87890625)
REPLAY_AUDIT_BUDGET PASS N=1000000 replay=[7330506, 7330527] bounds=[16750088, 16750133] audit=14813791 audit_bound=39508958
B_DESCRIPTOR_SAMPLE N=100000 calls=101213 sum_per_B_bounds=174041 rounds=3 bound=0.1(N+P+Z)+512_per_B
B_DESCRIPTOR_SAMPLE N=1000000 calls=997539 sum_per_B_bounds=1726541 rounds=3 bound=0.1(N+P+Z)+512_per_B
B_WORK_SAMPLE N=100001 replacement=1 work=50153520 bound=813209424 R=0_stricter physical_calls=12076 descriptor_bound=58013
B_WORK_SAMPLE N=100002 replacement=2 work=50154452 bound=813214112 R=0_stricter physical_calls=12076 descriptor_bound=58014
B_WORK_SAMPLE N=100003 replacement=3 work=50155663 bound=813218800 R=0_stricter physical_calls=12062 descriptor_bound=58014
B_WORK_SAMPLE N=1000001 replacement=1 work=556828848 bound=9476010960 R=0_stricter physical_calls=118339 descriptor_bound=575513
B_WORK_SAMPLE N=1000002 replacement=2 work=556825667 bound=9476016416 R=0_stricter physical_calls=118336 descriptor_bound=575514
B_WORK_SAMPLE N=1000003 replacement=3 work=556828204 bound=9476021872 R=0_stricter physical_calls=118336 descriptor_bound=575514
LOSS_B_SCALE PASS N=100000,1000000 route=kind61 rounds=3 candidate_null_before_B=PASS complete_independent_summaries_and_B=equal replay_audit=bounded resident=flat B_peak=within_cap
TIMING elapsed_seconds=2058.692 load_start=(17.50341796875, 17.6435546875, 27.875) load_end=(8.1962890625, 12.02392578125, 14.87890625)
RUN b-final-gcc exit=0 elapsed_seconds=2058.966 load_start=(17.50341796875, 17.6435546875, 27.875) load_end=(8.1962890625, 12.02392578125, 14.87890625)
```

</details>

<details>
<summary>clang: --b-access --horizon-scale --loss-scale --generated 4096 --jobs 4 RIG_ARGS — exit 0</summary>

```console
B_ACCESS_PROGRESS fixtures=512
B_ACCESS_PROGRESS fixtures=1024
B_ACCESS_PROGRESS fixtures=1536
B_ACCESS_PROGRESS fixtures=2048
B_ACCESS_PROGRESS fixtures=2560
B_ACCESS_PROGRESS fixtures=3072
B_ACCESS_PROGRESS fixtures=3584
B_ACCESS_PROGRESS fixtures=4096
B_ACCESS_PROGRESS fixtures=4608
B_ACCESS_PROGRESS fixtures=5120
B_ACCESS_PROGRESS fixtures=5632
B_ACCESS_PROGRESS fixtures=6144
B_ACCESS_PROGRESS fixtures=6656
B_ACCESS_PROGRESS fixtures=7168
B_ACCESS_PROGRESS fixtures=7680
B_ACCESS_PROGRESS fixtures=8192
B_ACCESS_PROGRESS fixtures=8704
B_ACCESS_PROGRESS fixtures=9216
B_ACCESS_PROGRESS fixtures=9728
B_ACCESS_PROGRESS fixtures=10240
B_ACCESS_PROGRESS fixtures=10752
B_ACCESS_PROGRESS fixtures=11264
B_ACCESS_PROGRESS fixtures=11776
B_ACCESS_PROGRESS fixtures=12288
B_ACCESS_PROGRESS fixtures=12800
B_ACCESS_PROGRESS fixtures=13312
B_ACCESS_PROGRESS fixtures=13824
B_ACCESS_PROGRESS fixtures=14336
B_ACCESS_PROGRESS fixtures=14848
B_ACCESS_PROGRESS fixtures=15360
B_ACCESS_PROGRESS fixtures=15872
B_ACCESS_PROGRESS fixtures=16384
B_ACCESS_PROGRESS fixtures=16896
B_ACCESS_PROGRESS fixtures=17408
B_ACCESS_PROGRESS fixtures=17920
B_ACCESS_PROGRESS fixtures=18432
B_ACCESS_PROGRESS fixtures=18944
B_ACCESS_PROGRESS fixtures=19456
B_ACCESS_PROGRESS fixtures=19968
B_ACCESS_PROGRESS fixtures=20480
B_ACCESS_PROGRESS fixtures=20992
B_ACCESS_PROGRESS fixtures=21504
B_ACCESS_PROGRESS fixtures=22016
B_ACCESS_PROGRESS fixtures=22528
B_ACCESS_PROGRESS fixtures=23040
B_ACCESS_PROGRESS fixtures=23552
B_ACCESS_OBJECTS fixtures=23909 differences=0 bytes=canonical_complete_W_A query_window=full hash=6b3b7e10e893b6d50e56c8a9f11a3793ba802bacdccdd2c9c36ab0dd5c300138
APPEND_REGRESSIONS packets=11 kinds={"APPEND_WORK": 1, "B1": 6, "B2": 2, "B3": 1, "EXIT_CONFLICT": 1} differences=0
RANDOM_APPEND_PROGRESS histories=100 transitions=1200
RANDOM_APPEND_PROGRESS histories=200 transitions=2463
RANDOM_APPEND_PROGRESS histories=300 transitions=3679
RANDOM_APPEND_PROGRESS histories=400 transitions=4879
RANDOM_APPEND_PROGRESS histories=500 transitions=6116
RANDOM_APPEND_PROGRESS histories=600 transitions=7351
RANDOM_APPEND histories=600 seed=202612026 transitions=7351 differences=0 hash=69c8ea5f17b1e5c6e815f8fecfe7898b6d29a43f9ea4322c373375b4e7168aa5 corpus_hash=c0981950d000d9fda0b88f8e5afbeb41ef97d6c963caf0b0caddd4333936ba78 routes={"NEEDS_BATCH": 2194, "READY": 5157}
RANDOM_EPISODES {"call": 523, "call0": 403, "call22": 202, "callstore": 417, "cont": 183, "exit": 366, "exit_after_callstore": 58, "exit_after_hook4": 62, "exit_after_k61": 65, "exit_after_none": 122, "exit_after_store": 59, "hook1": 127, "hook4": 521, "k61": 253, "overlap": 73, "p32": 276, "raw62": 171, "raw63": 126, "retry": 197, "snap": 225, "store": 649, "store0": 267}
RANDOM_CONTEXT {"empty_moves": 3231, "jumps_ge_60s": 64, "lands_on_next_stamp": 1502, "max_chain": 4}
RANDOM_SKIPPED {}
RANDOM_RANGE_REFERENCE PASS transitions=7351 selection=independent_W_A_objects values=exact_fresh_B_bytes
RANDOM_LIVE_REFERENCE PASS transitions=7351 summaries_and_segments=cumulative_and_trailing after=EVERY_APPEND oracle=independent_F
RANDOM_APPEND_ROUTE PASS ordinary_B=0 mandatory_B=retained
RANDOM_APPEND_WORK_WORST {"bound": 2688, "d": 3, "departures": [], "family": "random", "label": "work_fragment_521:2", "n": 6, "reason": "incremental", "route": "READY", "rows": 26842464257, "t": 3, "work": [1866, 49, 0, 3, 13, 534, 0]}
RANDOM_APPEND_WORK PASS bound=128(d+t+1)ceil(log2(n+2))+8p
RANDOM_FULL_REPLAY_WORST {"I": [17, 18], "N": "random:202612026:22:18", "P": [15, 15], "R": [20, 21], "Z": [119, 120], "audit": [469, 70, 0, 20, 0, 159, 41], "bound": 544, "direct": {"C": true, "D": 0, "E": 0, "H": 1, "S": 23, "T": 2}, "generation": 1, "output": [119, 120], "replay": [[182, 86, 15, 10, 0, 133, 0], [185, 86, 15, 10, 0, 135, 0]], "work": 431}
RANDOM_FULL_AUDIT_WORST {"I": [2, 2], "N": "random:202612026:447:14", "P": [30, 30], "R": [24, 24], "Z": [130, 130], "audit": [641, 104, 60, 30, 0, 172, 48], "bound": 1536, "direct": {"C": true, "D": 0, "E": 0, "H": 1, "S": 25, "T": 0}, "output": [130, 130], "replay": [[171, 103, 30, 15, 0, 134, 0], [171, 103, 30, 15, 0, 134, 0]], "work": 1055}
RANDOM_FULL_REPLAY_AUDIT PASS replay_bound=3Z+8P+64 audit_bound=3Z+8P+3R+15I+4Q+64+J
B_ACCESS_APPEND transitions=7454 differences=0 independent_F_W_A=equal
B_ACCESS_SCALE N=100000 source=previous exit=0 elapsed_seconds=17.246 load_start=(9.978515625, 12.2744140625, 13.4794921875) load_end=(8.94189453125, 11.93310546875, 13.33642578125)
B_ACCESS_SCALE N=100000 source=sequential exit=0 elapsed_seconds=11.508 load_start=(8.94189453125, 11.93310546875, 13.33642578125) load_end=(9.0029296875, 11.8037109375, 13.265625)
B_ACCESS_BYTES N=100000 replacements=3 bytes=120979212 differences=0 complete_typed_representation_and_sources=equal
B_ACCESS_SCALE N=1000000 source=previous exit=0 elapsed_seconds=284.048 load_start=(9.0029296875, 11.8037109375, 13.265625) load_end=(12.43701171875, 12.36865234375, 13.1298828125)
B_ACCESS_SCALE N=1000000 source=sequential exit=0 elapsed_seconds=137.462 load_start=(12.43701171875, 12.36865234375, 13.1298828125) load_end=(10.95068359375, 11.76611328125, 12.7685546875)
B_ACCESS_BYTES N=1000000 replacements=3 bytes=1209754212 differences=0 complete_typed_representation_and_sources=equal
LOSS_B_SAMPLE {"I":[0,0],"N":100000,"P":[50000,50000],"R":[100000,100003],"Z":[425008,425023],"audit":[878311,349999,0,50000,1708,1498,200003],"audit_reached":false,"batch_rounds":3,"before":4900724,"comparison":[878311,349999,0,50000,1708,1498,200003],"output":[425008,425023],"peak":47669742,"project":[300,52,0,0,68,259,0],"range":[1256,48,4,2,260,889,2],"replacement":[144320082,6375300,900000,300000,1980986,2451577,750024],"replacement_metrics":[{"N":100001,"O":25000,"P":50000,"Z":425013,"calls":817159,"io_calls":659004,"reached":true,"work":[48103592,2125073,300000,100000,659004,817159,250004]},{"N":100002,"O":25000,"P":50000,"Z":425018,"calls":817187,"io_calls":663714,"reached":true,"work":[48110817,2125100,300000,100000,663714,817187,250008]},{"N":100003,"O":25000,"P":50000,"Z":425023,"calls":817231,"io_calls":658268,"reached":true,"work":[48105673,2125127,300000,100000,658268,817231,250012]}],"replay":[[229016,425008,50000,25000,2025,2025,0],[229022,425023,50000,25000,2025,2025,0]],"replay_hash":[8706805184734967516,16826492654238342168],"replay_reached":false,"retained":9801448,"sc_reached":false,"sc_work":[0,0,0,0,0,0,0],"used":0,"warm":[224,0,0,0,0,0,0],"work":[30,2,0,0,14,35,0]} route=kind61 rounds=3 elapsed_seconds=17.571 load_start=(10.67822265625, 11.6630859375, 12.7138671875) load_end=(10.53955078125, 11.5810546875, 12.66552734375)
REPLAY_AUDIT_BUDGET PASS N=100000 replay=[733074, 733095] bounds=[1675088, 1675133] audit=1481519 audit_bound=3951046
LOSS_B_SAMPLE {"I":[0,0],"N":1000000,"P":[500000,500000],"R":[1000000,1000003],"Z":[4250008,4250023],"audit":[8782655,3499999,0,500000,16771,14363,2000003],"audit_reached":false,"batch_rounds":3,"before":4900724,"comparison":[8782655,3499999,0,500000,16771,14363,2000003],"output":[4250008,4250023],"peak":389293233,"project":[360,52,0,0,139,311,0],"range":[1466,48,4,2,445,1078,2],"replacement":[1618910785,63750300,9000000,3000000,29920761,29097963,7500024],"replacement_metrics":[{"N":1000001,"O":250000,"P":500000,"Z":4250013,"calls":9699281,"io_calls":9974585,"reached":true,"work":[539640521,21250073,3000000,1000000,9974585,9699281,2500004]},{"N":1000002,"O":250000,"P":500000,"Z":4250018,"calls":9699320,"io_calls":9973038,"reached":true,"work":[539633331,21250100,3000000,1000000,9973038,9699320,2500008]},{"N":1000003,"O":250000,"P":500000,"Z":4250023,"calls":9699362,"io_calls":9973138,"reached":true,"work":[539636933,21250127,3000000,1000000,9973138,9699362,2500012]}],"replay":[[2289996,4250008,500000,250000,20267,20235,0],[2290002,4250023,500000,250000,20267,20235,0]],"replay_hash":[16243980239918030066,9198416370341544102],"replay_reached":false,"retained":9801448,"sc_reached":false,"sc_work":[0,0,0,0,0,0,0],"used":0,"warm":[224,0,0,0,0,0,0],"work":[36,2,0,0,20,41,0]} route=kind61 rounds=3 elapsed_seconds=242.091 load_start=(10.53955078125, 11.5810546875, 12.66552734375) load_end=(10.0126953125, 10.54541015625, 11.9033203125)
REPLAY_AUDIT_BUDGET PASS N=1000000 replay=[7330506, 7330527] bounds=[16750088, 16750133] audit=14813791 audit_bound=39508958
CONTROL-B-per-item-ordinal-lookups KILLED assertion=B_DESCRIPTORS
CONTROL-B-cost-per-item-ordinal-lookups KILLED assertion=B_DESCRIPTORS
CONTROL-B-repeated-key-sort KILLED assertion=B_WORK elapsed_seconds=29.064 load_start=(10.65087890625, 10.65966796875, 11.927734375) load_end=(10.09423828125, 10.51611328125, 11.83056640625)
CONTROL-B-cost-repeated-key-sort KILLED assertion=B_WORK
B_ACCESS PASS bound=unchanged prior_B_bytes=identical logical_and_physical_calls=bounded
HORIZON_GEOMETRY PASS counts=100,102 exact_B_dependency=O1_only_old_h complete_cumulative_and_trailing=independent_F
HORIZON_B_SAMPLE {"I":[0,0],"N":100000,"P":[0,0],"R":[100000,100001],"Z":[9,9],"audit":[100424,2,0,0,222,6,200001],"audit_reached":false,"batch_rounds":1,"before":4900724,"comparison":[100424,2,0,0,222,6,200001],"output":[9,9],"peak":42769018,"project":[59,24,0,0,0,7,0],"range":[172,16,0,0,0,20,0],"replacement":[5713957,52,0,0,635,86,200002],"replacement_metrics":[{"N":100001,"O":0,"P":0,"Z":9,"calls":86,"io_calls":635,"reached":false,"work":[5713957,52,0,0,635,86,200002]}],"replay":[[16,9,0,0,0,0,0],[16,9,0,0,0,0,0]],"replay_hash":[6605505989252998340,17508664565116999028],"replay_reached":false,"retained":9801448,"sc_reached":false,"sc_work":[0,0,0,0,0,0,0],"used":0,"warm":[184,0,0,0,0,0,0],"work":[2,1,0,0,0,4,0]} route=O1_only_old_h delta=1 elapsed_seconds=0.642 load_start=(10.09423828125, 10.51611328125, 11.83056640625) load_end=(10.09423828125, 10.51611328125, 11.83056640625)
REPLAY_AUDIT_BUDGET PASS N=100000 replay=[25, 25] bounds=[91, 91] audit=300655 audit_bound=601001
HORIZON_B_SAMPLE {"I":[0,0],"N":1000000,"P":[0,0],"R":[1000000,1000001],"Z":[9,9],"audit":[1004160,2,0,0,2200,6,2000001],"audit_reached":false,"batch_rounds":1,"before":4900724,"comparison":[1004160,2,0,0,2200,6,2000001],"output":[9,9],"peak":284990074,"project":[59,24,0,0,0,7,0],"range":[172,16,0,0,0,20,0],"replacement":[63701509,52,0,0,5690,86,2000002],"replacement_metrics":[{"N":1000001,"O":0,"P":0,"Z":9,"calls":86,"io_calls":5690,"reached":false,"work":[63701509,52,0,0,5690,86,2000002]}],"replay":[[16,9,0,0,0,0,0],[16,9,0,0,0,0,0]],"replay_hash":[14697989683167440368,9242138466068420776],"replay_reached":false,"retained":9801448,"sc_reached":false,"sc_work":[0,0,0,0,0,0,0],"used":0,"warm":[184,0,0,0,0,0,0],"work":[2,1,0,0,0,4,0]} route=O1_only_old_h delta=1 elapsed_seconds=6.220 load_start=(10.09423828125, 10.51611328125, 11.83056640625) load_end=(9.84619140625, 10.45751953125, 11.80224609375)
REPLAY_AUDIT_BUDGET PASS N=1000000 replay=[25, 25] bounds=[91, 91] audit=3006369 audit_bound=6008913
B_DESCRIPTOR_SAMPLE N=100000 calls=86 sum_per_B_bounds=10513 rounds=1 bound=0.1(N+P+Z)+512_per_B
B_DESCRIPTOR_SAMPLE N=1000000 calls=86 sum_per_B_bounds=100513 rounds=1 bound=0.1(N+P+Z)+512_per_B
B_WORK_SAMPLE N=100001 replacement=1 work=5914732 bound=435208848 R=0_stricter physical_calls=635 descriptor_bound=10513
B_WORK_SAMPLE N=1000001 replacement=1 work=65707339 bound=5120010384 R=0_stricter physical_calls=5690 descriptor_bound=100513
HORIZON_B_SCALE PASS N=100000,1000000 route=O1_only_old_h candidate_null_before_B=PASS complete_independent_summaries_and_B=equal replay_audit=bounded resident=flat B_peak=within_cap
LOSS_GEOMETRY PASS counts=100,104 exact_B_dependency=kind61 rounds=3 complete_cumulative_and_trailing=independent_F
LOSS_B_SAMPLE {"I":[0,0],"N":100000,"P":[50000,50000],"R":[100000,100003],"Z":[425008,425023],"audit":[878311,349999,0,50000,1708,1498,200003],"audit_reached":false,"batch_rounds":3,"before":4900724,"comparison":[878311,349999,0,50000,1708,1498,200003],"output":[425008,425023],"peak":47669742,"project":[300,52,0,0,68,259,0],"range":[1256,48,4,2,260,889,2],"replacement":[141550884,6375300,900000,300000,36214,101213,1200024],"replacement_metrics":[{"N":100001,"O":25000,"P":50000,"Z":425013,"calls":33737,"io_calls":12076,"reached":false,"work":[47182630,2125073,300000,100000,12076,33737,400004]},{"N":100002,"O":25000,"P":50000,"Z":425018,"calls":33739,"io_calls":12076,"reached":false,"work":[47183529,2125100,300000,100000,12076,33739,400008]},{"N":100003,"O":25000,"P":50000,"Z":425023,"calls":33737,"io_calls":12062,"reached":false,"work":[47184725,2125127,300000,100000,12062,33737,400012]}],"replay":[[229016,425008,50000,25000,2025,2025,0],[229022,425023,50000,25000,2025,2025,0]],"replay_hash":[8706805184734967516,16826492654238342168],"replay_reached":false,"retained":9801448,"sc_reached":false,"sc_work":[0,0,0,0,0,0,0],"used":0,"warm":[224,0,0,0,0,0,0],"work":[30,2,0,0,14,35,0]} route=kind61 rounds=3 elapsed_seconds=8.530 load_start=(9.84619140625, 10.45751953125, 11.80224609375) load_end=(9.5361328125, 10.375, 11.75732421875)
REPLAY_AUDIT_BUDGET PASS N=100000 replay=[733074, 733095] bounds=[1675088, 1675133] audit=1481519 audit_bound=3951046
LOSS_B_SAMPLE {"I":[0,0],"N":1000000,"P":[500000,500000],"R":[1000000,1000003],"Z":[4250008,4250023],"audit":[8782655,3499999,0,500000,16771,14363,2000003],"audit_reached":false,"batch_rounds":3,"before":4900724,"comparison":[8782655,3499999,0,500000,16771,14363,2000003],"output":[4250008,4250023],"peak":389293233,"project":[360,52,0,0,139,311,0],"range":[1466,48,4,2,445,1078,2],"replacement":[1581379845,63750300,9000000,3000000,355011,997539,12000024],"replacement_metrics":[{"N":1000001,"O":250000,"P":500000,"Z":4250013,"calls":332513,"io_calls":118339,"reached":false,"work":[527127919,21250073,3000000,1000000,118339,332513,4000004]},{"N":1000002,"O":250000,"P":500000,"Z":4250018,"calls":332510,"io_calls":118336,"reached":false,"work":[527124713,21250100,3000000,1000000,118336,332510,4000008]},{"N":1000003,"O":250000,"P":500000,"Z":4250023,"calls":332516,"io_calls":118336,"reached":false,"work":[527127213,21250127,3000000,1000000,118336,332516,4000012]}],"replay":[[2289996,4250008,500000,250000,20267,20235,0],[2290002,4250023,500000,250000,20267,20235,0]],"replay_hash":[16243980239918030066,9198416370341544102],"replay_reached":false,"retained":9801448,"sc_reached":false,"sc_work":[0,0,0,0,0,0,0],"used":0,"warm":[224,0,0,0,0,0,0],"work":[36,2,0,0,20,41,0]} route=kind61 rounds=3 elapsed_seconds=95.449 load_start=(9.5361328125, 10.375, 11.75732421875) load_end=(7.30712890625, 9.48291015625, 11.26904296875)
REPLAY_AUDIT_BUDGET PASS N=1000000 replay=[7330506, 7330527] bounds=[16750088, 16750133] audit=14813791 audit_bound=39508958
B_DESCRIPTOR_SAMPLE N=100000 calls=101213 sum_per_B_bounds=174041 rounds=3 bound=0.1(N+P+Z)+512_per_B
B_DESCRIPTOR_SAMPLE N=1000000 calls=997539 sum_per_B_bounds=1726541 rounds=3 bound=0.1(N+P+Z)+512_per_B
B_WORK_SAMPLE N=100001 replacement=1 work=50153520 bound=813209424 R=0_stricter physical_calls=12076 descriptor_bound=58013
B_WORK_SAMPLE N=100002 replacement=2 work=50154452 bound=813214112 R=0_stricter physical_calls=12076 descriptor_bound=58014
B_WORK_SAMPLE N=100003 replacement=3 work=50155663 bound=813218800 R=0_stricter physical_calls=12062 descriptor_bound=58014
B_WORK_SAMPLE N=1000001 replacement=1 work=556828848 bound=9476010960 R=0_stricter physical_calls=118339 descriptor_bound=575513
B_WORK_SAMPLE N=1000002 replacement=2 work=556825667 bound=9476016416 R=0_stricter physical_calls=118336 descriptor_bound=575514
B_WORK_SAMPLE N=1000003 replacement=3 work=556828204 bound=9476021872 R=0_stricter physical_calls=118336 descriptor_bound=575514
LOSS_B_SCALE PASS N=100000,1000000 route=kind61 rounds=3 candidate_null_before_B=PASS complete_independent_summaries_and_B=equal replay_audit=bounded resident=flat B_peak=within_cap
TIMING elapsed_seconds=2057.759 load_start=(7.498046875, 11.6162109375, 14.666015625) load_end=(7.30712890625, 9.48291015625, 11.26904296875)
RUN b-final-clang exit=0 elapsed_seconds=2058.088 load_start=(7.498046875, 11.6162109375, 14.666015625) load_end=(7.30712890625, 9.48291015625, 11.26904296875)
```

</details>

<details>
<summary>clang: --old-new-all --generated 4096 --jobs 4 (52 native states) RIG_ARGS — exit 0</summary>

```console
FRONTIER_SUPPLEMENT histories=44 transitions=155 complete_B_and_independent=equal route_and_work=PASS
APPEND_REGRESSIONS packets=11 kinds={"APPEND_WORK": 1, "B1": 6, "B2": 2, "B3": 1, "EXIT_CONFLICT": 1} differences=0
RANDOM_APPEND_PROGRESS histories=100 transitions=1200
RANDOM_APPEND_PROGRESS histories=200 transitions=2463
RANDOM_APPEND_PROGRESS histories=300 transitions=3679
RANDOM_APPEND_PROGRESS histories=400 transitions=4879
RANDOM_APPEND_PROGRESS histories=500 transitions=6116
RANDOM_APPEND_PROGRESS histories=600 transitions=7351
RANDOM_APPEND histories=600 seed=202612026 transitions=7351 differences=0 hash=69c8ea5f17b1e5c6e815f8fecfe7898b6d29a43f9ea4322c373375b4e7168aa5 corpus_hash=c0981950d000d9fda0b88f8e5afbeb41ef97d6c963caf0b0caddd4333936ba78 routes={"NEEDS_BATCH": 2194, "READY": 5157}
RANDOM_EPISODES {"call": 523, "call0": 403, "call22": 202, "callstore": 417, "cont": 183, "exit": 366, "exit_after_callstore": 58, "exit_after_hook4": 62, "exit_after_k61": 65, "exit_after_none": 122, "exit_after_store": 59, "hook1": 127, "hook4": 521, "k61": 253, "overlap": 73, "p32": 276, "raw62": 171, "raw63": 126, "retry": 197, "snap": 225, "store": 649, "store0": 267}
RANDOM_CONTEXT {"empty_moves": 3231, "jumps_ge_60s": 64, "lands_on_next_stamp": 1502, "max_chain": 4}
RANDOM_SKIPPED {}
RANDOM_RANGE_REFERENCE PASS transitions=7351 selection=independent_W_A_objects values=exact_fresh_B_bytes
RANDOM_LIVE_REFERENCE PASS transitions=7351 summaries_and_segments=cumulative_and_trailing after=EVERY_APPEND oracle=independent_F
RANDOM_APPEND_ROUTE PASS ordinary_B=0 mandatory_B=retained
RANDOM_APPEND_WORK_WORST {"bound": 2688, "d": 3, "departures": [], "family": "random", "label": "work_fragment_521:2", "n": 6, "reason": "incremental", "route": "READY", "rows": 26842464257, "t": 3, "work": [1866, 49, 0, 3, 13, 534, 0]}
RANDOM_APPEND_WORK PASS bound=128(d+t+1)ceil(log2(n+2))+8p
RANDOM_FULL_REPLAY_WORST {"I": [17, 18], "N": "random:202612026:22:18", "P": [15, 15], "R": [20, 21], "Z": [119, 120], "audit": [469, 70, 0, 20, 0, 159, 41], "bound": 544, "direct": {"C": true, "D": 0, "E": 0, "H": 1, "S": 23, "T": 2}, "generation": 1, "output": [119, 120], "replay": [[182, 86, 15, 10, 0, 133, 0], [185, 86, 15, 10, 0, 135, 0]], "work": 431}
RANDOM_FULL_AUDIT_WORST {"I": [2, 2], "N": "random:202612026:447:14", "P": [30, 30], "R": [24, 24], "Z": [130, 130], "audit": [641, 104, 60, 30, 0, 172, 48], "bound": 1536, "direct": {"C": true, "D": 0, "E": 0, "H": 1, "S": 25, "T": 0}, "output": [130, 130], "replay": [[171, 103, 30, 15, 0, 134, 0], [171, 103, 30, 15, 0, 134, 0]], "work": 1055}
RANDOM_FULL_REPLAY_AUDIT PASS replay_bound=3Z+8P+64 audit_bound=3Z+8P+3R+15I+4Q+64+J
HORIZON_INPUT_REMOVAL PASS horizon_driver=gone complete_independent_and_B=equal replay_and_audit_work=bounded
HORIZON_NUMERICS PASS records=102 complete_independent_W_A_F_B=equal
HORIZON_REPLAY_WORK PASS bound=3Z+8P+64
HORIZON_AUDIT_SAMPLE {"I": [0, 0], "N": "horizon-only-long-prefix:0", "P": [0, 0], "R": [101, 102], "Z": [9, 9], "audit": [112, 2, 0, 0, 0, 6, 203], "bound": 735, "direct": {"C": false, "D": 0, "E": 0, "H": 0, "S": 1, "T": 0}, "output": [9, 9], "replay": [[16, 9, 0, 0, 0, 0, 0], [25, 9, 0, 0, 0, 0, 0]], "work": 323}
HORIZON_AUDIT_SAMPLE {"I": [0, 0], "N": "horizon-only-long-prefix:1", "P": [0, 0], "R": [102, 102], "Z": [9, 9], "audit": [114, 2, 0, 0, 0, 6, 204], "bound": 738, "direct": {"C": false, "D": 0, "E": 0, "H": 0, "S": 1, "T": 0}, "output": [9, 9], "replay": [[25, 9, 0, 0, 0, 0, 0], [16, 9, 0, 0, 0, 0, 0]], "work": 326}
HORIZON_AUDIT_WORK PASS bound=3Z+8P+3R+15I+4Q+64+J raw_walk=retained
RAW_INDEX_INPUT_REMOVAL drivers=gone index_entries=0 complete_independent_W_A_F_B=equal
RAW_INDEX_AUDIT_SAMPLE {"I": [0, 6000], "N": "raw-only-shuffled-ordinals:0", "P": [0, 0], "R": [1, 6001], "Z": [9, 9], "audit": [19642, 1, 0, 0, 9639, 14496, 6002], "bound": 108132, "direct": {"C": false, "D": 0, "E": 0, "H": 1, "S": 1, "T": 0}, "output": [9, 9], "replay": [[16, 9, 0, 0, 0, 0, 0], [18, 8, 0, 0, 0, 8, 0]], "work": 49780}
RAW_INDEX_AUDIT_SAMPLE {"I": [6000, 0], "N": "raw-only-shuffled-ordinals:1", "P": [0, 0], "R": [6001, 6001], "Z": [9, 9], "audit": [19657, 1, 0, 0, 9642, 14497, 12002], "bound": 126156, "direct": {"C": true, "D": 0, "E": 0, "H": 1, "S": 1, "T": 0}, "output": [9, 9], "replay": [[18, 8, 0, 0, 0, 8, 0], [16, 9, 0, 0, 0, 0, 0]], "work": 55799}
RAW_INDEX_AUDIT PASS raw_records=6001 shuffled_ordinals=6000 page_fragment_and_descriptor_work=counted complete_independent_W_A_F_B=equal append_work=bounded
DENSE_PAIR_AUDIT_SAMPLE {"I": [0, 0], "N": "dense-B-removed:0", "P": [0, 0], "R": [128, 128], "Z": [267, 267], "audit": [152, 3, 0, 0, 0, 158, 256], "bound": 2442, "direct": {"C": false, "D": 0, "E": 0, "H": 128, "S": 128, "T": 0}, "lookup_bound": 0, "output": [267, 267], "replay": [[20, 267, 0, 0, 0, 1, 0], [287, 267, 0, 0, 0, 1, 0]], "work": 569}
DENSE_PAIR_AUDIT_SAMPLE {"I": [0, 0], "N": "dense-B-removed:1", "P": [0, 0], "R": [128, 128], "Z": [267, 267], "audit": [168, 3, 0, 0, 0, 31, 256], "bound": 2442, "direct": {"C": true, "D": 0, "E": 0, "H": 128, "S": 128, "T": 0}, "lookup_bound": 0, "output": [267, 267], "replay": [[287, 267, 0, 0, 0, 1, 0], [20, 267, 0, 0, 0, 1, 0]], "work": 458}
DENSE_PAIR_INPUT_REMOVAL dense-B-removed direct_lookup_drivers=gone independent_W_A_F_B=equal
DENSE_PAIR_AUDIT_SAMPLE {"I": [0, 0], "N": "dense-B:0", "P": [0, 0], "R": [128, 256], "Z": [267, 523], "audit": [1176, 899, 0, 0, 0, 31, 384], "bound": 13834, "direct": {"C": false, "D": 128, "E": 0, "H": 128, "S": 128, "T": 0}, "lookup_bound": 10240, "output": [267, 523], "replay": [[20, 267, 0, 0, 0, 1, 0], [545, 523, 0, 0, 0, 2, 0]], "work": 2490}
DENSE_PAIR_AUDIT_SAMPLE {"I": [0, 0], "N": "dense-B:1", "P": [0, 0], "R": [256, 256], "Z": [523, 523], "audit": [300, 3, 0, 0, 0, 35, 512], "bound": 4746, "direct": {"C": false, "D": 0, "E": 0, "H": 256, "S": 256, "T": 0}, "lookup_bound": 0, "output": [523, 523], "replay": [[545, 523, 0, 0, 0, 2, 0], [22, 523, 0, 0, 0, 2, 0]], "work": 850}
DENSE_PAIR_AUDIT_SAMPLE {"I": [0, 256], "N": "dense-COW-removed:0", "P": [0, 0], "R": [1, 257], "Z": [9, 526], "audit": [532, 1, 0, 0, 26, 276, 258], "bound": 6291, "direct": {"C": false, "D": 0, "E": 0, "H": 1, "S": 1, "T": 0}, "lookup_bound": 0, "output": [9, 526], "replay": [[16, 9, 0, 0, 0, 0, 0], [583, 269, 0, 0, 86, 570, 0]], "work": 1093}
DENSE_PAIR_AUDIT_SAMPLE {"I": [256, 256], "N": "dense-COW-removed:1", "P": [0, 0], "R": [257, 257], "Z": [526, 526], "audit": [821, 5, 0, 0, 44, 816, 514], "bound": 12450, "direct": {"C": true, "D": 0, "E": 0, "H": 256, "S": 257, "T": 0}, "lookup_bound": 0, "output": [526, 526], "replay": [[584, 269, 0, 0, 88, 571, 0], [583, 269, 0, 0, 86, 570, 0]], "work": 2200}
DENSE_PAIR_AUDIT_SAMPLE {"I": [256, 0], "N": "dense-COW-removed:2", "P": [0, 0], "R": [257, 257], "Z": [526, 526], "audit": [558, 5, 0, 0, 32, 295, 514], "bound": 8610, "direct": {"C": true, "D": 0, "E": 0, "H": 256, "S": 257, "T": 0}, "lookup_bound": 0, "output": [526, 526], "replay": [[584, 269, 0, 0, 88, 571, 0], [23, 526, 0, 0, 0, 2, 0]], "work": 1404}
DENSE_PAIR_INPUT_REMOVAL dense-COW-removed direct_lookup_drivers=gone independent_W_A_F_B=equal
DENSE_PAIR_AUDIT_SAMPLE {"I": [0, 256], "N": "dense-COW:0", "P": [0, 0], "R": [1, 257], "Z": [9, 526], "audit": [532, 1, 0, 0, 26, 276, 258], "bound": 6291, "direct": {"C": false, "D": 0, "E": 0, "H": 1, "S": 1, "T": 0}, "lookup_bound": 0, "output": [9, 526], "replay": [[16, 9, 0, 0, 0, 0, 0], [583, 269, 0, 0, 86, 570, 0]], "work": 1093}
DENSE_PAIR_AUDIT_SAMPLE {"I": [256, 0], "N": "dense-COW:1", "P": [0, 0], "R": [257, 513], "Z": [526, 1038], "audit": [19762, 5, 0, 0, 3620, 17193, 770], "bound": 407202, "direct": {"C": true, "D": 256, "E": 0, "H": 256, "S": 257, "T": 0}, "lookup_bound": 396288, "output": [526, 1038], "replay": [[584, 269, 0, 0, 88, 571, 0], [1065, 1038, 0, 0, 2, 4, 0]], "work": 41350}
DENSE_PAIR_AUDIT_SAMPLE {"I": [0, 0], "N": "dense-COW:2", "P": [0, 0], "R": [513, 513], "Z": [1038, 1038], "audit": [566, 5, 0, 0, 0, 39, 1026], "bound": 9378, "direct": {"C": false, "D": 0, "E": 0, "H": 512, "S": 513, "T": 0}, "lookup_bound": 0, "output": [1038, 1038], "replay": [[1065, 1038, 0, 0, 4, 4, 0], [27, 1038, 0, 0, 2, 4, 0]], "work": 1636}
DENSE_PAIR_AUDIT PASS B=128 COW=256 direct_lookup_term=input_derived replay_bound=unchanged no_ordinary_append_exemption=PASS
RANGE_EVIDENCE queries=16 ancient_supports=6 differences=0 hash=3def06da33b38effaec6c5aca68921df896eae74623852212bd31bee2885238c
LIFE anchors_W=95 anchors_A=212 differences=0
LIFE_REBUILD histories=4096 differences=0 hash=84f22e4b318b51e9c7d17f03c853a0c78ac625ae98a7e2e3485fdc42d72b8286
OLD_NEW union=STEP1 fixtures=4281 differences=0 hash=c426990b3fb7bb18f5af406a37fb3e6b12b1102bff1ec878258eefb38bcdba8f
RANGE_EQUIVALENCE anchors_and_generated=PASS
LOCAL_COMPARE fixtures_loaded=24 fixtures_reached=15 pairs=34 differences=0 hash=965265feae769316aff21c6f7166498f810ac97ed4050e8f9db0cc2683fd9d81
RIG_REBUILD classes=25 fixed_loaded=19 histories=3086 responses=22205 derived_responses=15812 classes_with_numerics=25 candidate=REAL_WA differences=0 hash=3cf6808375569d16482e2d32724610b13821445394feab9ee98a7527fd4c1e0e scope=rebuild
RIG_STREAM classes=25 fixed_loaded=19 responses=2290 candidate=REAL_WA differences=0 hash=d86d931702e51cb34df302700939c1a5bc84b75408156c83aaf480af8cda2e26 chunks=[1, 7, 64, 4096] scope=byte_protocol_and_rebuild
W_RESUME histories=244 transitions=1516 ready=1204 batch=312 differences=0 hash=a436dfbb8d92252bb53c32beab8b65148efdccefc0700ff29e3a1f15aaa83cc2 scope=partial_W
LIVE_INPUT logical_queries=170832 unique_inputs=170690 bytes=102542776
LIVE_NUMERICS fixtures_loaded=606 malformed_skipped=1 queries=170690 differences=0 hash=aaa0a96a4fc6bd679ab3baf3800d002e71bb881097380d89b8b7a3ac667f7c0f scope=rebuild_and_unchanged_resume windows=all
LIVE_REACHED {"cached": 3564, "cause:NO_RECORD_SINCE_H": 21239, "cause:OPEN_STORE_FRAGMENT": 2962, "cause:end_bounded": 9, "cause:end_unobserved": 2620, "cause:ownership_conflict": 4733, "cause:start_unknown": 1402, "class:named_wait": 7841, "class:outside_wait": 20193, "class:ownership_not_established": 8764, "class:pending": 24201, "class:unclassified_kernel_call": 2, "class:uncovered": 3269, "final": 40063, "reason:ASOF_HORIZON": 41210, "reason:ASOF_PENDING": 24201, "reason:ASOF_SPLIT_NOT_CHECKED": 23803, "reason:MISSING_SNAPSHOT": 31895, "reason:OFFCPU_EXCEEDS_SEGMENT": 2, "reason:OWNERSHIP_NOT_ESTABLISHED": 11726, "reason:SNAPSHOT_CONFLICT": 22, "reason:TOTAL_REGRESSION": 2, "reason:UNCOVERED": 3269, "reason:WINDOW_CUT": 43464, "segment": 64270, "split": 5379}
LIFE_CONTEXT_INPUT histories=3436
LIFE_CONTEXT histories=3436 transitions=20616 routes={'READY': 20616} differences=0 hash=ef53827a5390cdf155ed4603d1a4b7ce18a4199e48c7d5c304fc7432ecb9e76d scope=empty_delta_W_and_Sc_movement
APPEND_PROGRESS histories=256 transitions=768
APPEND_PROGRESS histories=512 transitions=1536
APPEND_PROGRESS histories=768 transitions=2390
APPEND_PROGRESS histories=1024 transitions=3158
APPEND_PROGRESS histories=1280 transitions=3925
APPEND_PROGRESS histories=1536 transitions=4693
APPEND_PROGRESS histories=1792 transitions=5973
APPEND_PROGRESS histories=2048 transitions=6997
APPEND_PROGRESS histories=2304 transitions=8107
APPEND_PROGRESS histories=2560 transitions=9387
APPEND_PROGRESS histories=2816 transitions=10411
APPEND_PROGRESS histories=3072 transitions=11179
APPEND_PROGRESS histories=3328 transitions=12203
APPEND_PROGRESS histories=3584 transitions=12971
APPEND_PROGRESS histories=3840 transitions=14251
APPEND_PROGRESS histories=4096 transitions=15532
APPEND_BATCH histories=4096 transitions=15532 differences=0 hash=033f91d58fe197488c2b18921e000a1fd1d859eaabe2c56804cf4d147a94e83d routes={'READY': 10667, 'NEEDS_BATCH': 4865} scope=private_generations_with_B
APPEND_CLASSES {"calls": 256, "continuation_triples": 256, "exit_reuse_extreme_stamps": 256, "failure_multiplicities": 256, "hook4_closures": 256, "latest_read_ties": 256, "masks_67": 256, "non_hook4_horizons": 256, "overlaps": 256, "points": 256, "raw_anchors": 256, "retries": 256, "same_word_provenance": 256, "silent_context_changes": 256, "snapshot_ambiguity": 256, "store_closure_at_h": 256}
APPEND_FULL_REPLAY_WORST {"I": [2, 3], "N": "overlaps:1:2", "P": [6, 7], "R": [4, 5], "Z": [39, 48], "audit": [136, 20, 0, 6, 0, 43, 9], "bound": 264, "direct": {"C": true, "D": 0, "E": 0, "H": 1, "S": 6, "T": 0}, "generation": 1, "output": [39, 48], "replay": [[68, 32, 6, 3, 0, 41, 0], [80, 38, 7, 4, 0, 51, 0]], "work": 180}
APPEND_FULL_AUDIT_WORST {"I": [2, 0], "N": "calls:4:2", "P": [3, 3], "R": [3, 3], "Z": [33, 33], "audit": [110, 20, 0, 6, 0, 24, 6], "bound": 366, "direct": {"C": true, "D": 0, "E": 0, "H": 1, "S": 6, "T": 0}, "output": [33, 33], "replay": [[58, 25, 3, 3, 0, 35, 0], [39, 33, 3, 3, 0, 1, 0]], "work": 166}
APPEND_FULL_REPLAY_AUDIT PASS transitions=15532 replay_bound=3Z+8P+64 audit_bound=3Z+8P+3R+15I+4Q+64+J
B_REPLACE_RESUME PASS transitions=384 complete_objects_and_live=equal
APPEND_CLASS family=calls incremental=512 B=256 ordinary_B=0 reasons={"actual_finish": 256}
APPEND_CLASS family=points incremental=512 B=256 ordinary_B=0 reasons={"actual_finish": 256}
APPEND_CLASS family=retries incremental=598 B=256 ordinary_B=0 reasons={"actual_finish": 256}
APPEND_CLASS family=continuation_triples incremental=512 B=256 ordinary_B=0 reasons={"actual_finish": 256}
APPEND_CLASS family=failure_multiplicities incremental=510 B=257 ordinary_B=0 reasons={"O1_only_old_h": 1, "actual_finish": 256}
APPEND_CLASS family=latest_read_ties incremental=512 B=256 ordinary_B=0 reasons={"actual_finish": 256}
APPEND_CLASS family=same_word_provenance incremental=1024 B=256 ordinary_B=0 reasons={"actual_finish": 256}
APPEND_CLASS family=store_closure_at_h incremental=512 B=512 ordinary_B=0 reasons={"actual_finish": 256, "kind61": 256}
APPEND_CLASS family=hook4_closures incremental=854 B=256 ordinary_B=0 reasons={"actual_finish": 256}
APPEND_CLASS family=non_hook4_horizons incremental=768 B=512 ordinary_B=0 reasons={"O1_only_old_h": 256, "actual_finish": 256}
APPEND_CLASS family=raw_anchors incremental=768 B=256 ordinary_B=0 reasons={"actual_finish": 256}
APPEND_CLASS family=overlaps incremental=256 B=512 ordinary_B=0 reasons={"actual_finish": 256, "strict_support_overlap": 256}
APPEND_CLASS family=masks_67 incremental=768 B=256 ordinary_B=0 reasons={"actual_finish": 256}
APPEND_CLASS family=snapshot_ambiguity incremental=512 B=256 ordinary_B=0 reasons={"actual_finish": 256}
APPEND_CLASS family=silent_context_changes incremental=1024 B=256 ordinary_B=0 reasons={"actual_finish": 256}
APPEND_CLASS family=exit_reuse_extreme_stamps incremental=1025 B=256 ordinary_B=0 reasons={"actual_finish": 256}
APPEND_ROW row="W R06" incremental=3550 B=0 reasons={}
APPEND_ROW row="W R07" incremental=665 B=0 reasons={}
APPEND_ROW row="W R08" incremental=202 B=0 reasons={}
APPEND_ROW row="W R09" incremental=304 B=0 reasons={}
APPEND_ROW row="W R10" incremental=0 B=4096 reasons={"actual_finish": 4096}
APPEND_ROW row="W R11" incremental=640 B=0 reasons={}
APPEND_ROW row="W R12" incremental=640 B=0 reasons={}
APPEND_ROW row="W R13" incremental=768 B=0 reasons={}
APPEND_ROW row="W R14" incremental=768 B=0 reasons={}
APPEND_ROW row="W R15" incremental=3498 B=0 reasons={}
APPEND_ROW row="W R16" incremental=1194 B=0 reasons={}
APPEND_ROW row="W R17" incremental=768 B=0 reasons={}
APPEND_ROW row="W R18" incremental=0 B=256 reasons={"kind61": 256}
APPEND_ROW row="W R19" incremental=0 B=256 reasons={"strict_support_overlap": 256}
APPEND_ROW row="W R20" incremental=0 B=256 reasons={"strict_support_overlap": 256}
APPEND_ROW row="W R21" incremental=10154 B=4865 reasons={"O1_only_old_h": 257, "actual_finish": 4096, "kind61": 256, "strict_support_overlap": 256}
APPEND_ROW row="W R22" incremental=10667 B=4608 reasons={"actual_finish": 4096, "kind61": 256, "strict_support_overlap": 256}
APPEND_ROW row="A R05" incremental=10154 B=4865 reasons={"O1_only_old_h": 257, "actual_finish": 4096, "kind61": 256, "strict_support_overlap": 256}
APPEND_ROW row="A R06" incremental=10667 B=4865 reasons={"O1_only_old_h": 257, "actual_finish": 4096, "kind61": 256, "strict_support_overlap": 256}
APPEND_ROW row="A R07" incremental=7762 B=4609 reasons={"O1_only_old_h": 257, "actual_finish": 3840, "kind61": 256, "strict_support_overlap": 256}
APPEND_ROW row="A R08" incremental=342 B=768 reasons={"actual_finish": 512, "kind61": 256}
APPEND_ROW row="A R09" incremental=9130 B=4609 reasons={"O1_only_old_h": 257, "actual_finish": 3840, "kind61": 256, "strict_support_overlap": 256}
APPEND_ROW row="A R10" incremental=9130 B=4609 reasons={"O1_only_old_h": 257, "actual_finish": 3840, "kind61": 256, "strict_support_overlap": 256}
APPEND_ROW row="A R11" incremental=8446 B=4609 reasons={"O1_only_old_h": 257, "actual_finish": 3840, "kind61": 256, "strict_support_overlap": 256}
APPEND_ROW row="A R12" incremental=10667 B=769 reasons={"O1_only_old_h": 257, "kind61": 256, "strict_support_overlap": 256}
APPEND_ROW row="A R13" incremental=8446 B=4865 reasons={"O1_only_old_h": 257, "actual_finish": 4096, "kind61": 256, "strict_support_overlap": 256}
APPEND_ROW row="A R14" incremental=9130 B=4609 reasons={"O1_only_old_h": 257, "actual_finish": 3840, "kind61": 256, "strict_support_overlap": 256}
APPEND_ROW row="A R15" incremental=10154 B=4865 reasons={"O1_only_old_h": 257, "actual_finish": 4096, "kind61": 256, "strict_support_overlap": 256}
APPEND_ROW row="A R16" incremental=10667 B=4865 reasons={"O1_only_old_h": 257, "actual_finish": 4096, "kind61": 256, "strict_support_overlap": 256}
APPEND_ROW row="A R17" incremental=3637 B=3225 reasons={"O1_only_old_h": 256, "actual_finish": 2713, "strict_support_overlap": 256}
APPEND_ROW row="A R18" incremental=512 B=341 reasons={"actual_finish": 341}
APPEND_ROW row="A R19" incremental=527 B=308 reasons={"O1_only_old_h": 1, "actual_finish": 307}
APPEND_ROW row="A R20" incremental=3120 B=1107 reasons={"actual_finish": 851, "kind61": 256}
APPEND_ROW row="A R21" incremental=10667 B=4353 reasons={"O1_only_old_h": 257, "actual_finish": 3584, "kind61": 256, "strict_support_overlap": 256}
APPEND_ROW row="A R22" incremental=10154 B=768 reasons={"actual_finish": 512, "strict_support_overlap": 256}
APPEND_WORK_WORST {"bound": 1024, "d": 1, "departures": [], "family": "exit_reuse_extreme_stamps", "label": "exit_reuse_extreme_stamps:0:0", "n": 2, "reason": "incremental", "route": "READY", "rows": 26842464257, "t": 2, "work": [549, 25, 0, 1, 11, 104, 0]}
APPEND_ROUTE PASS ordinary_B=0 mandatory_B=retained
APPEND_WORK PASS bound=128(d+t+1)ceil(log2(n+2))+8p r=0
FRONTIER_ROW W R06 normal=matrix-calls exception=matrix-zero-call removal=matrix-remove-calls reached_results=PASS complete_independent_W_A_F_B=equal
FRONTIER_ROW W R07 normal=matrix-unique-failure exception=matrix-second-outcome removal=matrix-remove-failure reached_results=PASS complete_independent_W_A_F_B=equal
FRONTIER_ROW W R08 normal=matrix-read-anchor exception=matrix-read-anchor-same-word removal=matrix-remove-raw-read reached_results=PASS complete_independent_W_A_F_B=equal
FRONTIER_ROW W R09 normal=matrix-bounded exception=matrix-bounded-unknown removal=matrix-remove-bounded reached_results=PASS complete_independent_W_A_F_B=equal
FRONTIER_ROW W R10 normal=matrix-actual-open-call exception=matrix-actual-open-unknown removal=matrix-remove-open-call reached_results=PASS complete_independent_W_A_F_B=equal
FRONTIER_ROW W R11 normal=matrix-retry exception=matrix-retry-different-word removal=matrix-remove-episode reached_results=PASS complete_independent_W_A_F_B=equal
FRONTIER_ROW W R12 normal=matrix-retry exception=matrix-retry-different-word removal=matrix-remove-retry-source reached_results=PASS complete_independent_W_A_F_B=equal
FRONTIER_ROW W R13 normal=matrix-transparent exception=matrix-nontransparent removal=matrix-remove-nearest-retry reached_results=PASS complete_independent_W_A_F_B=equal
FRONTIER_ROW W R14 normal=matrix-triple exception=matrix-triple-mismatch removal=matrix-remove-triple reached_results=PASS complete_independent_W_A_F_B=equal
FRONTIER_ROW W R15 normal=matrix-read-anchor exception=matrix-read-anchor-same-word removal=matrix-remove-first-store-anchor reached_results=PASS complete_independent_W_A_F_B=equal
FRONTIER_ROW W R16 normal=matrix-store-close exception=matrix-store-barrier removal=matrix-remove-close-source reached_results=PASS complete_independent_W_A_F_B=equal
FRONTIER_ROW W R17 normal=matrix-store-exit exception=matrix-store-stop removal=matrix-remove-exit reached_results=PASS complete_independent_W_A_F_B=equal
FRONTIER_ROW W R18 normal=matrix-loss-known exception=matrix-loss-unknown removal=matrix-remove-loss reached_results=PASS complete_independent_W_A_F_B=equal
FRONTIER_ROW W R19 normal=matrix-store-call-overlap exception=matrix-store-call-touch removal=matrix-remove-store-conflict reached_results=PASS complete_independent_W_A_F_B=equal
FRONTIER_ROW W R20 normal=matrix-call-overlap exception=matrix-call-touch removal=matrix-remove-call-conflict reached_results=PASS complete_independent_W_A_F_B=equal
FRONTIER_ROW W R21 normal=matrix-unmatched-exit exception=matrix-first-unmatched-exit removal=matrix-remove-accounting-only reached_results=PASS complete_independent_W_A_F_B=equal
FRONTIER_ROW W R22 normal=matrix-silent-movement exception=matrix-store-exit removal=matrix-silent-movement-no-empty-cut reached_results=PASS complete_independent_W_A_F_B=equal
FRONTIER_ROW A R05 normal=matrix-silent-movement exception=matrix-store-exit removal=matrix-silent-movement-no-empty-cut reached_results=PASS complete_independent_W_A_F_B=equal
FRONTIER_ROW A R06 normal=matrix-calls-exterior exception=matrix-calls-cut removal=matrix-calls-interior reached_results=PASS complete_independent_W_A_F_B=equal
FRONTIER_ROW A R07 normal=matrix-unmatched-exit exception=matrix-first-unmatched-exit removal=matrix-remove-67-support reached_results=PASS complete_independent_W_A_F_B=equal
FRONTIER_ROW A R08 normal=matrix-masked-completion exception=matrix-empty-masked-completion removal=matrix-remove-mask reached_results=PASS complete_independent_W_A_F_B=equal
FRONTIER_ROW A R09 normal=matrix-store-close exception=matrix-store-call-overlap removal=matrix-remove-store-support reached_results=PASS complete_independent_W_A_F_B=equal
FRONTIER_ROW A R10 normal=matrix-transient-h exception=matrix-genuine-h removal=matrix-remove-transient-h reached_results=PASS complete_independent_W_A_F_B=equal
FRONTIER_ROW A R11 normal=matrix-conflicting-pairs exception=matrix-conflicting-pairs-duplicate removal=matrix-remove-distinct-pair reached_results=PASS complete_independent_W_A_F_B=equal
FRONTIER_ROW A R12 normal=matrix-calls-positive-wake exception=matrix-calls-absent-wake removal=matrix-calls reached_results=PASS complete_independent_W_A_F_B=equal
FRONTIER_ROW A R13 normal=matrix-conflicting-pairs exception=matrix-conflicting-pairs-duplicate removal=matrix-remove-snapshot-adjacency reached_results=PASS complete_independent_W_A_F_B=equal
FRONTIER_ROW A R14 normal=matrix-calls-cut exception=matrix-calls-interior removal=matrix-calls-interior reached_results=PASS complete_independent_W_A_F_B=equal
FRONTIER_ROW A R15 normal=matrix-calls-mixed-split exception=matrix-calls-whole-split removal=matrix-remove-aggregate-cut-call reached_results=PASS complete_independent_W_A_F_B=equal
FRONTIER_ROW A R16 normal=matrix-calls-cut exception=matrix-calls-exterior removal=matrix-calls-interior reached_results=PASS complete_independent_W_A_F_B=equal
FRONTIER_ROW A R17 normal=matrix-masked-completion exception=matrix-empty-masked-completion removal=matrix-remove-completion-mask reached_results=PASS complete_independent_W_A_F_B=equal
FRONTIER_ROW A R18 normal=matrix-points exception=matrix-triple removal=matrix-remove-point-count reached_results=PASS complete_independent_W_A_F_B=equal
FRONTIER_ROW A R19 normal=matrix-unknown exception=matrix-bounded-unknown removal=matrix-remove-unclassified-count reached_results=PASS complete_independent_W_A_F_B=equal
FRONTIER_ROW A R20 normal=matrix-store-exit exception=matrix-store-stop removal=matrix-remove-interruption-count reached_results=PASS complete_independent_W_A_F_B=equal
FRONTIER_ROW A R21 normal=matrix-points exception=matrix-points removal=matrix-remove-count-finality reached_results=PASS complete_independent_W_A_F_B=equal
FRONTIER_ROW A R22 normal=matrix-conflicting-pairs-outside-query exception=matrix-conflicting-pairs-duplicate-outside-query removal=matrix-remove-qualification reached_results=PASS complete_independent_W_A_F_B=equal
FRONTIER rows=35 uncovered=0 normal=35 exception=35 input_removal=35 histories=76 differences=0 hash=4efa6b640049a9397405e2dc6704fa83a24aaf3c13dce8a4eb6b2c1d8d358a9d
AUDIT_INPUT_REMOVAL class=kind61-at-h-known feature=gone complete_B_and_independent=equal
AUDIT_INPUT_REMOVAL class=kind61-at-h-unknown feature=gone complete_B_and_independent=equal
AUDIT_INPUT_REMOVAL class=transient-h feature=gone complete_B_and_independent=equal
AUDIT_INPUT_REMOVAL class=ancient-anchor feature=gone complete_B_and_independent=equal
AUDIT_INPUT_REMOVAL class=overlap feature=gone complete_B_and_independent=equal
AUDIT_INPUT_REMOVAL class=failure-multiplicity feature=gone complete_B_and_independent=equal
AUDIT_INPUT_REMOVAL class=zero-support feature=gone complete_B_and_independent=equal
AUDIT_INPUT_REMOVAL class=open-mask feature=gone complete_B_and_independent=equal
AUDIT_INPUT_REMOVAL class=post-B-view-extension feature=gone complete_B_and_independent=equal
AUDIT_INPUT_REMOVAL class=distinct-snapshot-pair feature=gone complete_B_and_independent=equal
AUDIT_INPUT_REMOVAL class=point-count feature=gone complete_B_and_independent=equal
AUDIT_INPUT_REMOVAL class=exit-interruption feature=gone complete_B_and_independent=equal
AUDIT_INPUT_REMOVAL class=retry-episode-and-sources feature=gone complete_B_and_independent=equal
AUDIT_INPUT_REMOVAL class=exact-continuation-triple feature=gone complete_B_and_independent=equal
AUDIT_COVERAGE classes=12 input_removal_controls=14 complete_objects=equal append_and_replay_work=PASS
AUDIT_COVERAGE_SCOPE dependency_classes=12 full_row_matrix=--frontier-coverage
OLD_NEW_CAPTURE_INVENTORY {"--p6-append-history": 27895, "--p6-compare": 21, "--p6-life-history": 10158, "--p6-live": 1753, "--p6-range-evidence": 8, "--p6-w-resume": 729, "candidate": 23637, "generated": 4096, "original": 185}
OLD_NEW_CAPTURE_PROGRESS fixtures=512
OLD_NEW_CAPTURE_PROGRESS fixtures=1024
OLD_NEW_CAPTURE_PROGRESS fixtures=1536
OLD_NEW_CAPTURE_PROGRESS fixtures=2048
OLD_NEW_CAPTURE_PROGRESS fixtures=2560
OLD_NEW_CAPTURE_PROGRESS fixtures=3072
OLD_NEW_CAPTURE_PROGRESS fixtures=3584
OLD_NEW_CAPTURE_PROGRESS fixtures=4096
OLD_NEW_CAPTURE_PROGRESS fixtures=4608
OLD_NEW_CAPTURE_PROGRESS fixtures=5120
OLD_NEW_CAPTURE_PROGRESS fixtures=5632
OLD_NEW_CAPTURE_PROGRESS fixtures=6144
OLD_NEW_CAPTURE_PROGRESS fixtures=6656
OLD_NEW_CAPTURE_PROGRESS fixtures=7168
OLD_NEW_CAPTURE_PROGRESS fixtures=7680
OLD_NEW_CAPTURE_PROGRESS fixtures=8192
OLD_NEW_CAPTURE_PROGRESS fixtures=8704
OLD_NEW_CAPTURE_PROGRESS fixtures=9216
OLD_NEW_CAPTURE_PROGRESS fixtures=9728
OLD_NEW_CAPTURE_PROGRESS fixtures=10240
OLD_NEW_CAPTURE_PROGRESS fixtures=10752
OLD_NEW_CAPTURE_PROGRESS fixtures=11264
OLD_NEW_CAPTURE_PROGRESS fixtures=11776
OLD_NEW_CAPTURE_PROGRESS fixtures=12288
OLD_NEW_CAPTURE_PROGRESS fixtures=12800
OLD_NEW_CAPTURE_PROGRESS fixtures=13312
OLD_NEW_CAPTURE_PROGRESS fixtures=13824
OLD_NEW_CAPTURE_PROGRESS fixtures=14336
OLD_NEW_CAPTURE_PROGRESS fixtures=14848
OLD_NEW_CAPTURE_PROGRESS fixtures=15360
OLD_NEW_CAPTURE_PROGRESS fixtures=15872
OLD_NEW_CAPTURE_PROGRESS fixtures=16384
OLD_NEW_CAPTURE_PROGRESS fixtures=16896
OLD_NEW_CAPTURE_PROGRESS fixtures=17408
OLD_NEW_CAPTURE_PROGRESS fixtures=17920
OLD_NEW_CAPTURE_PROGRESS fixtures=18432
OLD_NEW_CAPTURE_PROGRESS fixtures=18944
OLD_NEW_CAPTURE_PROGRESS fixtures=19456
OLD_NEW_CAPTURE_PROGRESS fixtures=19968
OLD_NEW_CAPTURE_PROGRESS fixtures=20480
OLD_NEW_CAPTURE_PROGRESS fixtures=20992
OLD_NEW_CAPTURE_PROGRESS fixtures=21504
OLD_NEW_CAPTURE_PROGRESS fixtures=22016
OLD_NEW_CAPTURE_PROGRESS fixtures=22528
OLD_NEW_CAPTURE_PROGRESS fixtures=23040
OLD_NEW_CAPTURE_PROGRESS fixtures=23552
OLD_NEW_CAPTURE_PROGRESS fixtures=24064
OLD_NEW_CAPTURE_PROGRESS fixtures=24576
OLD_NEW_CAPTURE_PROGRESS fixtures=25088
OLD_NEW_CAPTURE_PROGRESS fixtures=25600
OLD_NEW_CAPTURE_PROGRESS fixtures=26112
OLD_NEW_CAPTURE_PROGRESS fixtures=26624
OLD_NEW_CAPTURE_PROGRESS fixtures=27136
OLD_NEW_CAPTURE_PROGRESS fixtures=27648
OLD_NEW_CAPTURE_PROGRESS fixtures=28160
OLD_NEW_CAPTURE_PROGRESS fixtures=28672
OLD_NEW_CAPTURE_PROGRESS fixtures=29184
OLD_NEW_CAPTURE_PROGRESS fixtures=29696
OLD_NEW_CAPTURE_PROGRESS fixtures=30208
OLD_NEW_CAPTURE_PROGRESS fixtures=30720
OLD_NEW_CAPTURE_PROGRESS fixtures=31232
OLD_NEW_CAPTURE_PROGRESS fixtures=31744
OLD_NEW_CAPTURE_PROGRESS fixtures=32256
OLD_NEW_CAPTURE_PROGRESS fixtures=32768
OLD_NEW_CAPTURE_PROGRESS fixtures=33280
OLD_NEW_CAPTURE_PROGRESS fixtures=33792
OLD_NEW_CAPTURE_PROGRESS fixtures=34304
OLD_NEW_CAPTURE_PROGRESS fixtures=34816
OLD_NEW_CAPTURE_PROGRESS fixtures=35328
OLD_NEW_CAPTURE_PROGRESS fixtures=35840
OLD_NEW_CAPTURE_PROGRESS fixtures=36352
OLD_NEW_CAPTURE_PROGRESS fixtures=36864
OLD_NEW_CAPTURE_PROGRESS fixtures=37376
OLD_NEW_CAPTURE_PROGRESS fixtures=37888
OLD_NEW_CAPTURE_PROGRESS fixtures=38400
OLD_NEW_CAPTURE_PROGRESS fixtures=38912
OLD_NEW_CAPTURE_PROGRESS fixtures=39424
OLD_NEW_CAPTURE_PROGRESS fixtures=39936
OLD_NEW_CAPTURE_PROGRESS fixtures=40448
OLD_NEW_CAPTURE_PROGRESS fixtures=40960
OLD_NEW_CAPTURE_PROGRESS fixtures=41472
OLD_NEW_CAPTURE_PROGRESS fixtures=41984
OLD_NEW_CAPTURE_PROGRESS fixtures=42496
OLD_NEW_CAPTURE_PROGRESS fixtures=43008
OLD_NEW_CAPTURE_PROGRESS fixtures=43520
OLD_NEW_CAPTURE_PROGRESS fixtures=44032
OLD_NEW_CAPTURE_PROGRESS fixtures=44544
OLD_NEW_CAPTURE_PROGRESS fixtures=45056
OLD_NEW_CAPTURE_PROGRESS fixtures=45568
OLD_NEW_CAPTURE_PROGRESS fixtures=46080
OLD_NEW_CAPTURE_PROGRESS fixtures=46592
OLD_NEW_CAPTURE_PROGRESS fixtures=47104
OLD_NEW_CAPTURE_PROGRESS fixtures=47616
OLD_NEW_CAPTURE_PROGRESS fixtures=48128
OLD_NEW_CAPTURE_PROGRESS fixtures=48640
OLD_NEW_CAPTURE_PROGRESS fixtures=49152
OLD_NEW_CAPTURE_PROGRESS fixtures=49664
OLD_NEW_CAPTURE_PROGRESS fixtures=50176
OLD_NEW_CAPTURE_PROGRESS fixtures=50688
OLD_NEW_CAPTURE_PROGRESS fixtures=51200
OLD_NEW_CAPTURE_PROGRESS fixtures=51712
OLD_NEW_CAPTURE_PROGRESS fixtures=52224
OLD_NEW_CAPTURE_PROGRESS fixtures=52736
OLD_NEW_CAPTURE_PROGRESS fixtures=53248
OLD_NEW_CAPTURE_PROGRESS fixtures=53760
OLD_NEW_CAPTURE_PROGRESS fixtures=54272
OLD_NEW_CAPTURE_PROGRESS fixtures=54784
OLD_NEW_CAPTURE_PROGRESS fixtures=55296
OLD_NEW_CAPTURE_PROGRESS fixtures=55808
OLD_NEW_CAPTURE_PROGRESS fixtures=56320
OLD_NEW_CAPTURE_PROGRESS fixtures=56832
OLD_NEW_CAPTURE_PROGRESS fixtures=57344
OLD_NEW_CAPTURE_PROGRESS fixtures=57856
OLD_NEW_CAPTURE_PROGRESS fixtures=58368
OLD_NEW_CAPTURE_PROGRESS fixtures=58880
OLD_NEW_CAPTURE_PROGRESS fixtures=59392
OLD_NEW_CAPTURE_PROGRESS fixtures=59904
OLD_NEW_CAPTURE_PROGRESS fixtures=60416
OLD_NEW_CAPTURE_PROGRESS fixtures=60928
OLD_NEW_CAPTURE_PROGRESS fixtures=61440
OLD_NEW_CAPTURE_PROGRESS fixtures=61952
OLD_NEW_CAPTURE_PROGRESS fixtures=62464
OLD_NEW_CAPTURE_PROGRESS fixtures=62976
OLD_NEW_CAPTURE_PROGRESS fixtures=63488
OLD_NEW_CAPTURE_PROGRESS fixtures=64000
OLD_NEW_CAPTURE_PROGRESS fixtures=64512
OLD_NEW_CAPTURE_PROGRESS fixtures=65024
OLD_NEW_CAPTURE_PROGRESS fixtures=65536
OLD_NEW_CAPTURE_PROGRESS fixtures=66048
OLD_NEW_CAPTURE_PROGRESS fixtures=66560
OLD_NEW_CAPTURE_PROGRESS fixtures=67072
OLD_NEW_CAPTURE_PROGRESS fixtures=67584
OLD_NEW_CAPTURE_PROGRESS fixtures=68096
OLD_NEW union=CAPTURED fixtures=68215 differences=0 input_hash=42580ccd937bdf63bf72de4ce611a2a4f77bccab9d305097dcd2c5764ac1e0a4 hash=8dd8dc75af157b60ae6ba77880245d62a992f0f9b1368c5e4fefd1d286573f32
OLD_NEW_NATIVE shape=calls N=100000 builds=2 complete_typed_W_A_sources_JSON=equal hash=0300ade90ad9ab8542776b6b56806ac8a3558426bd88cbdd8a0a0cb0034ae41e elapsed_seconds=23.064 load_start=(7.076171875, 6.970703125, 9.1748046875) load_end=(5.74267578125, 6.666015625, 9.00048828125)
OLD_NEW_NATIVE shape=calls N=1000000 builds=2 complete_typed_W_A_sources_JSON=equal hash=986cbc143776e85893fd6748f10a28c0e847826f60991ce96a771496a6cc898e elapsed_seconds=234.161 load_start=(5.74267578125, 6.666015625, 9.00048828125) load_end=(2.5927734375, 4.45458984375, 7.45703125)
OLD_NEW_NATIVE shape=touching N=100000 builds=2 complete_typed_W_A_sources_JSON=equal hash=e3928d3990ed504b8852a7a8df5f0d67c0a1cabbdc911af990dc9024961e3b06 elapsed_seconds=17.501 load_start=(2.5927734375, 4.45458984375, 7.45703125) load_end=(2.46044921875, 4.33349609375, 7.36083984375)
OLD_NEW_NATIVE shape=touching N=1000000 builds=2 complete_typed_W_A_sources_JSON=equal hash=0666f0627ebe937d5e504eda5ae7a94c514951579d5d83eba1408d60fbf8c5ba elapsed_seconds=191.418 load_start=(2.46044921875, 4.33349609375, 7.36083984375) load_end=(3.7421875, 4.15625, 6.67578125)
OLD_NEW_NATIVE shape=masks N=100000 builds=2 complete_typed_W_A_sources_JSON=equal hash=bd1c3df7d1ebb45fd173b3cf182a3d86ece57491bf6d51b1ae1ba694773ac795 elapsed_seconds=16.348 load_start=(3.7421875, 4.15625, 6.67578125) load_end=(3.4912109375, 4.08203125, 6.60498046875)
OLD_NEW_NATIVE shape=masks N=1000000 builds=2 complete_typed_W_A_sources_JSON=equal hash=bcf7d91e748cffa360683ef54ac99fce2ac2b2593855935582d55f6dad4b0858 elapsed_seconds=178.499 load_start=(3.4912109375, 4.08203125, 6.60498046875) load_end=(4.34814453125, 4.1455078125, 6.1337890625)
OLD_NEW_NATIVE shape=failures N=100000 builds=2 complete_typed_W_A_sources_JSON=equal hash=c247b8e0a561661a5983cf12d51a8041d9c3407fa3cf9eea995869e8d3510892 elapsed_seconds=11.361 load_start=(4.34814453125, 4.1455078125, 6.1337890625) load_end=(4.14013671875, 4.107421875, 6.0966796875)
OLD_NEW_NATIVE shape=failures N=1000000 builds=2 complete_typed_W_A_sources_JSON=equal hash=ffd3e7db37142f4473e6913cdd4b19ebae572d81897a6ec7734e34c698a65e14 elapsed_seconds=124.89 load_start=(4.14013671875, 4.107421875, 6.0966796875) load_end=(3.40087890625, 3.77197265625, 5.685546875)
OLD_NEW_NATIVE shape=closure N=100000 builds=2 complete_typed_W_A_sources_JSON=equal hash=a37b8d28092d44405cc98257ff17a6897a75218267706b1353ca2734d0da4354 elapsed_seconds=1.172 load_start=(3.40087890625, 3.77197265625, 5.685546875) load_end=(3.40087890625, 3.77197265625, 5.685546875)
OLD_NEW_NATIVE shape=closure N=1000000 builds=2 complete_typed_W_A_sources_JSON=equal hash=75537420dc4bff4437cd253bb266803949022c4573fa28eddf0aedcc2f9820cb elapsed_seconds=11.086 load_start=(3.40087890625, 3.77197265625, 5.685546875) load_end=(3.3115234375, 3.7333984375, 5.6376953125)
OLD_NEW_NATIVE shape=catalog N=100000 builds=2 complete_typed_W_A_sources_JSON=equal hash=099e97702d791d49007e5eb6111ccf15b1b8a3fadc2daa0b8a62109ba663a11b elapsed_seconds=25.267 load_start=(3.3115234375, 3.7333984375, 5.6376953125) load_end=(3.17041015625, 3.6591796875, 5.5546875)
OLD_NEW_NATIVE shape=catalog N=1000000 builds=2 complete_typed_W_A_sources_JSON=equal hash=9f0f14aae186427f8ab2d0293ac0f7e17b039fec5c582ef97693091a86106803 elapsed_seconds=285.492 load_start=(3.17041015625, 3.6591796875, 5.5546875) load_end=(2.93603515625, 3.3134765625, 4.8544921875)
OLD_NEW_NATIVE shape=horizon N=100000 builds=3 complete_typed_W_A_sources_JSON=equal hash=72b2473d45c6748c1c83bc44845dd5350780aab5ce897dff2d830875ade5a95b elapsed_seconds=1.244 load_start=(2.93603515625, 3.3134765625, 4.8544921875) load_end=(2.93603515625, 3.3134765625, 4.8544921875)
OLD_NEW_NATIVE shape=horizon N=1000000 builds=3 complete_typed_W_A_sources_JSON=equal hash=537a15529c46c3df9bafa7bd5524ebdf0885d1377f537f925750ac61fb502a12 elapsed_seconds=12.596 load_start=(2.93603515625, 3.3134765625, 4.8544921875) load_end=(3.09912109375, 3.33544921875, 4.84375)
OLD_NEW_NATIVE shape=loss N=100000 builds=5 complete_typed_W_A_sources_JSON=equal hash=2536bc3101e628d9de5fcef118e262b67a57624664dab095c2a7a837ff61b5a3 elapsed_seconds=27.104 load_start=(3.09912109375, 3.33544921875, 4.84375) load_end=(3.3115234375, 3.36474609375, 4.8017578125)
OLD_NEW_NATIVE shape=loss N=1000000 builds=5 complete_typed_W_A_sources_JSON=equal hash=b96d03883062d5e9fb7e098d68eced8780c29cb05e5ac36922d740e79e7dc828 elapsed_seconds=274.089 load_start=(3.3115234375, 3.36474609375, 4.8017578125) load_end=(3.4951171875, 3.42626953125, 4.42431640625)
OLD_NEW_NATIVE shape=exit N=100000 builds=2 complete_typed_W_A_sources_JSON=equal hash=1546cbb361be23ee770aa1cf32867e4c3063f2b67b0dac4caed1b0e8ca66b8fd elapsed_seconds=21.378 load_start=(3.4951171875, 3.42626953125, 4.42431640625) load_end=(3.2802734375, 3.38134765625, 4.384765625)
OLD_NEW_NATIVE shape=exit N=1000000 builds=2 complete_typed_W_A_sources_JSON=equal hash=be8f60b22d2b4d8c31032f9397a252f8de6941b7e9688849c4b87739955e0452 elapsed_seconds=255.157 load_start=(3.2802734375, 3.38134765625, 4.384765625) load_end=(4.2216796875, 3.7138671875, 4.2548828125)
OLD_NEW_NATIVE shape=context N=100000 builds=2 complete_typed_W_A_sources_JSON=equal hash=0300ade90ad9ab8542776b6b56806ac8a3558426bd88cbdd8a0a0cb0034ae41e elapsed_seconds=24.522 load_start=(4.2216796875, 3.7138671875, 4.2548828125) load_end=(4.150390625, 3.73583984375, 4.24658203125)
OLD_NEW_NATIVE shape=context N=1000000 builds=2 complete_typed_W_A_sources_JSON=equal hash=986cbc143776e85893fd6748f10a28c0e847826f60991ce96a771496a6cc898e elapsed_seconds=251.384 load_start=(4.150390625, 3.73583984375, 4.24658203125) load_end=(4.4931640625, 4.10498046875, 4.2646484375)
OLD_NEW_NATIVE shape=stores N=100000 builds=2 complete_typed_W_A_sources_JSON=equal hash=4193b872df3a9eef1d32f0098db6d34e5dadf5f95b309bceeb98429e6bc0962a elapsed_seconds=4.958 load_start=(4.4931640625, 4.10498046875, 4.2646484375) load_end=(4.45361328125, 4.10302734375, 4.2626953125)
OLD_NEW_NATIVE shape=stores N=1000000 builds=2 complete_typed_W_A_sources_JSON=equal hash=b0f640c6ffdfe7b887bedfec4121c7bfefde20ab23021bd674ac050148279861 elapsed_seconds=50.628 load_start=(4.45361328125, 4.10302734375, 4.2626953125) load_end=(4.1064453125, 4.080078125, 4.2431640625)
CONTROL-OLD-NEW-query-index KILLED assertion=OLD_NEW_JSON_INDEX original_API_execution=0,0 reached=true complete_byte_comparison=different baseline=equal cleanup=true elapsed_seconds=0.284 load_start=(3.86083984375, 4.0263671875, 4.22119140625) load_end=(3.86083984375, 4.0263671875, 4.22119140625)
OLD_NEW union=NATIVE_SCALE builds=52 differences=0 hash=0b8dd47e22bafcbe61193b7b85f69a4b006221f0607c86e8c0f08282e8c103b7
OLD_NEW union=ALL differences=0 captured=68215 native_states=52 hash=26674bc07a8991730ecbb6abd8d1863836670f6c2c64a428d1e4b23923beec59
TIMING elapsed_seconds=3461.513 load_start=(5.3251953125, 8.9462890625, 19.7333984375) load_end=(3.86083984375, 4.0263671875, 4.22119140625)
RUN old-new-union-complete-clang exit=0 elapsed_seconds=3461.806 load_start=(5.3251953125, 8.9462890625, 19.7333984375) load_end=(3.86083984375, 4.0263671875, 4.22119140625)
```

</details>

Pending/unqualified at this evidence checkpoint:

- `clang: --all --round 1 --seed 202612026 --generated 4096 --jobs 4`
- `gcc-16: --all --round 1 --seed 202612026 --generated 4096 --jobs 4`
- Complete `--all`/`--long` compiler/jobs 1/4 identity.

<!-- sixth-final-evidence-end -->

<!-- sixth-evidence-begin -->
## Sixth-continuation evidence before catalog bulk initialization

P6 commands use `PYENV_VERSION=3.11.7 CC=clang
CFLAGS='-std=c11 -Wall -Wextra -Werror -pedantic
-fsanitize=address,undefined -fno-omit-frame-pointer'
python3 -B tests/test_pipeline_p6.py <selection>`.
RIG_ARGS denotes the five runtime location arguments from the brief. The
external B_WORK control builds the same owned driver with those flags and
replaces the unique `cow_sort(nodes, count);` line with the repeated-sort edit
now retained in `--b-access`, then runs `--p6-loss-scale 100000` and the
production `batch_work_assertion`. Complete independent numerical objects and
replay fingerprints agree before the intended work rejection.

<details>
<summary>--io-resources --resource-foundation --limit-diagnostic RIG_ARGS</summary>

```console
LIMIT_DIAGNOSTIC PASS limit=9913510 used=9827719 requested=85792 exact_fit=PASS one_under=LIMIT cleanup=0
RESOURCE_INJECTIONS {"allocations":169,"callbacks":[9,0,0,54,296,1117],"tested":3290}
RESOURCE_INJECTIONS {"allocations":192,"callbacks":[8,0,0,61,331,1612],"tested":4408}
RESOURCE_INJECTIONS {"allocations":192,"callbacks":[9,0,0,55,301,1552],"tested":4218}
RESOURCE_INJECTIONS {"allocations":224,"callbacks":[138,0,0,942,4744,1287],"tested":14670}
RESOURCE_FOUNDATION witnesses=4 injections=26586 cleanup=PASS scope=rebuild_project_replay_allocations_and_adapter_callbacks
IO_PHASE phase=0 events=[18,36,40,486,268,434,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
IO_PHASE phase=1 events=[0,0,5,30,17,39,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
IO_PHASE phase=2 events=[0,0,6,141,0,66,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
IO_PHASE phase=3 events=[0,0,7,290,0,119,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
IO_PHASE phase=4 events=[0,0,0,0,0,18,18,18] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
IO_PHASE phase=5 events=[0,0,0,0,0,0,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
IO_PHASE phase=6 events=[0,0,2,1,24,14,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
IO_PHASE phase=7 events=[0,0,0,9,0,6,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
A_ALLOCATION_PHASE phase=8 allocations=20 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
A_CALLBACK_PHASE phase=8 callbacks=8 IO_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=8 events=[0,0,128,396,183,349,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
IO_PHASE phase=9 events=[0,0,0,0,0,0,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
A_ALLOCATION_PHASE phase=10 allocations=9 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
A_CALLBACK_PHASE phase=10 callbacks=556 IO_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=10 events=[0,0,66,279,0,165,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
IO_PHASE phase=11 events=[0,0,16,58,0,34,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
A_ALLOCATION_PHASE phase=12 allocations=25 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
A_CALLBACK_PHASE phase=12 callbacks=8 IO_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=12 events=[0,0,71,227,122,230,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
A_ALLOCATION_PHASE phase=13 allocations=4 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
A_CALLBACK_PHASE phase=13 callbacks=17 IO_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=13 events=[0,0,33,173,0,123,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
A_ALLOCATION_PHASE phase=14 allocations=14 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
A_CALLBACK_PHASE phase=14 callbacks=8 IO_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=14 events=[0,0,42,156,66,147,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
A_ALLOCATION_PHASE phase=15 allocations=0 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=15 events=[0,0,8,48,0,30,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
A_ALLOCATION_PHASE phase=16 allocations=9 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
A_CALLBACK_PHASE phase=16 callbacks=477 IO_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=16 events=[0,0,19,215,0,124,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
A_ALLOCATION_PHASE phase=17 allocations=4 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
A_CALLBACK_PHASE phase=17 callbacks=26 IO_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=17 events=[0,0,48,301,0,204,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
A_ALLOCATION_PHASE phase=18 allocations=22 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
A_CALLBACK_PHASE phase=18 callbacks=8 IO_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=18 events=[0,0,63,222,88,196,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
A_ALLOCATION_PHASE phase=19 allocations=0 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=19 events=[0,0,10,46,0,36,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
A_ALLOCATION_PHASE phase=20 allocations=9 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
A_CALLBACK_PHASE phase=20 callbacks=414 IO_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=20 events=[0,0,29,163,0,96,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
A_ALLOCATION_PHASE phase=21 allocations=4 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
A_CALLBACK_PHASE phase=21 callbacks=20 IO_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=21 events=[0,0,40,217,0,138,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
A_ALLOCATION_PHASE phase=22 allocations=20 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
A_CALLBACK_PHASE phase=22 callbacks=8 IO_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=22 events=[0,0,110,358,175,303,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
INDEX_IO_SHAPE shape=touching_calls operation=append all_reached_failures=PASS
A_ALLOCATION_PHASE phase=23 allocations=0 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=23 events=[0,0,8,47,0,25,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
INDEX_IO_SHAPE shape=touching_calls operation=compare all_reached_failures=PASS
A_ALLOCATION_PHASE phase=24 allocations=9 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
A_CALLBACK_PHASE phase=24 callbacks=514 IO_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=24 events=[0,0,66,258,0,156,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
INDEX_IO_SHAPE shape=touching_calls operation=live all_reached_failures=PASS
A_ALLOCATION_PHASE phase=25 allocations=6 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
A_CALLBACK_PHASE phase=25 callbacks=36 IO_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=25 events=[0,0,99,486,0,324,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
INDEX_IO_SHAPE shape=touching_calls operation=range all_reached_failures=PASS
A_ALLOCATION_PHASE phase=26 allocations=20 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
A_CALLBACK_PHASE phase=26 callbacks=8 IO_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=26 events=[0,0,119,372,171,327,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
INDEX_IO_SHAPE shape=masks_snapshots operation=append all_reached_failures=PASS
A_ALLOCATION_PHASE phase=27 allocations=0 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=27 events=[0,0,11,57,0,38,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
INDEX_IO_SHAPE shape=masks_snapshots operation=compare all_reached_failures=PASS
A_ALLOCATION_PHASE phase=28 allocations=9 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
A_CALLBACK_PHASE phase=28 callbacks=564 IO_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=28 events=[0,0,58,273,0,168,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
INDEX_IO_SHAPE shape=masks_snapshots operation=live all_reached_failures=PASS
A_ALLOCATION_PHASE phase=29 allocations=6 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
A_CALLBACK_PHASE phase=29 callbacks=31 IO_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=29 events=[0,0,87,418,0,290,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
INDEX_IO_SHAPE shape=masks_snapshots operation=range all_reached_failures=PASS
A_ALLOCATION_PHASE phase=30 allocations=22 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
A_CALLBACK_PHASE phase=30 callbacks=8 IO_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=30 events=[0,0,126,409,185,336,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
INDEX_IO_SHAPE shape=catalog_growth operation=append all_reached_failures=PASS
A_ALLOCATION_PHASE phase=31 allocations=0 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=31 events=[0,0,15,58,0,33,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
INDEX_IO_SHAPE shape=catalog_growth operation=compare all_reached_failures=PASS
A_ALLOCATION_PHASE phase=32 allocations=11 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
A_CALLBACK_PHASE phase=32 callbacks=757 IO_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=32 events=[0,0,66,315,0,177,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
INDEX_IO_SHAPE shape=catalog_growth operation=live all_reached_failures=PASS
A_ALLOCATION_PHASE phase=33 allocations=6 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
A_CALLBACK_PHASE phase=33 callbacks=37 IO_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=33 events=[0,0,101,478,0,314,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
INDEX_IO_SHAPE shape=catalog_growth operation=range all_reached_failures=PASS
A_ALLOCATION_PHASE phase=34 allocations=69 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
A_CALLBACK_PHASE phase=34 callbacks=6 IO_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=34 events=[18,36,24,130,114,152,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
INDEX_IO_SHAPE shape=O1_only_h_B operation=append all_reached_failures=PASS
A_ALLOCATION_PHASE phase=35 allocations=0 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=35 events=[0,0,1,17,0,8,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
INDEX_IO_SHAPE shape=O1_only_h_B operation=compare all_reached_failures=PASS
A_ALLOCATION_PHASE phase=36 allocations=9 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
A_CALLBACK_PHASE phase=36 callbacks=371 IO_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=36 events=[0,0,12,81,0,36,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
INDEX_IO_SHAPE shape=O1_only_h_B operation=live all_reached_failures=PASS
A_ALLOCATION_PHASE phase=37 allocations=2 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
A_CALLBACK_PHASE phase=37 callbacks=9 IO_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=37 events=[0,0,4,51,0,23,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
INDEX_IO_SHAPE shape=O1_only_h_B operation=range all_reached_failures=PASS
A_ALLOCATION_PHASE phase=38 allocations=96 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
A_CALLBACK_PHASE phase=38 callbacks=12 IO_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=38 events=[18,36,34,350,216,350,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
INDEX_IO_SHAPE shape=store_loss_B operation=append all_reached_failures=PASS
A_ALLOCATION_PHASE phase=39 allocations=0 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=39 events=[0,0,4,43,0,24,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
INDEX_IO_SHAPE shape=store_loss_B operation=compare all_reached_failures=PASS
A_ALLOCATION_PHASE phase=40 allocations=9 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
A_CALLBACK_PHASE phase=40 callbacks=559 IO_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=40 events=[0,0,6,132,0,66,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
INDEX_IO_SHAPE shape=store_loss_B operation=live all_reached_failures=PASS
A_ALLOCATION_PHASE phase=41 allocations=6 LIMIT_OOM_CANCELLED=PASS trusted=equal cleanup=PASS
A_CALLBACK_PHASE phase=41 callbacks=27 IO_CANCELLED=PASS trusted=equal cleanup=PASS
IO_PHASE phase=41 events=[0,0,8,206,0,90,0,0] cleanup=PASS trusted_complete_representation=equal trusted_live_summary=equal
INDEX_IO_SHAPE shape=store_loss_B operation=range all_reached_failures=PASS
IO_RESOURCE injections=44686 kinds=8 cleanup=PASS candidate_publication=none_on_failure
WIDE_OFFSETS metadata_index_sources=4295032832 ordinal_bits=41 sources=2 used=0 peak=80099
CANONICAL_WORD_PADDING PASS padded_bytes=3 padding_only=equal real_field_change=rejected native_byte_guard=retained cleanup=0
TIMING elapsed_seconds=548.050 load_start=(10.8056640625, 9.9638671875, 15.2275390625) load_end=(7.400390625, 8.84423828125, 12.333984375)
RUN b-io-clang exit=0 elapsed_seconds=548.258 load_start=(10.8056640625, 9.9638671875, 15.2275390625) load_end=(7.400390625, 8.84423828125, 12.333984375)
```

</details>

<details>
<summary>--contract-waits</summary>

```console
WAITS expected=95/95 reference=95/95
MUTANT_CORPUS_UNION frozen-corpus=97
M01 KILLED witness=01-empty assertion=lifetimes
M02 KILLED witness=02-epoll assertion=duration_ns
M03 KILLED witness=03-file assertion=syscall
M04 KILLED witness=04-zero-call assertion=kind
M05 KILLED witness=05-unequal-order assertion=id
M06 KILLED witness=06-equal-without-retry assertion=episode
M07.1 KILLED witness=07-retry-timeout assertion=id
M07.2 KILLED witness=07-retry-timeout assertion=end
M08 KILLED witness=08-retry-latch assertion=kind
M09 KILLED witness=09-latch-without-retry assertion=notes
M10 KILLED witness=10-point assertion=duration_ns
M11 KILLED witness=11-zero-point assertion=kind
M12 KILLED witness=12-orphan-markers assertion=kind
M13.1 KILLED witness=13-bounded-next-call assertion=end
M13.2 KILLED witness=13-bounded-next-call assertion=id
M14 KILLED witness=14-zero-bound-store assertion=duration_ns
M15.1 KILLED witness=15-terminated-call assertion=end
M15.2 KILLED witness=15-terminated-call assertion=syscall
M16.1 KILLED witness=16-first-stop-epoll assertion=end_upper
M16.2 KILLED witness=16-first-stop-epoll assertion=exit_stamp
M16.3 KILLED witness=16-first-stop-epoll assertion=word_status
M17.1 KILLED witness=17-first-stop-file assertion=duration_ns
M17.2 KILLED witness=17-first-stop-file assertion=word_status
M18 KILLED witness=18-bounded-continuation assertion=source_seqs
M19.1 KILLED witness=19-continuation-wrong-word assertion=source_seqs
M19.2 KILLED witness=19-continuation-wrong-word assertion=no_kernel_wait
M20 KILLED witness=20-continuation-wrong-bound assertion=source_seqs
M21.1 KILLED witness=21-continuation-ownership assertion=source_seqs
M21.2 KILLED witness=21-continuation-ownership assertion=no_kernel_wait
M22.1 KILLED witness=22-unknown-epoll assertion=word
M22.2 KILLED witness=22-unknown-epoll assertion=source_seqs
M23 KILLED witness=23-unknown-pread assertion=syscall
M24 KILLED witness=24-unknown-preadv assertion=syscall
M25 KILLED witness=25-unknown-pwrite assertion=syscall
M26 KILLED witness=26-unknown-pwritev assertion=syscall
M27 KILLED witness=27-unknown-uring assertion=syscall
M28 KILLED witness=28-exit-word-epoll assertion=source_seqs
M29 KILLED witness=29-exit-word-file assertion=word_status
M30 KILLED witness=30-exit-nonwait-epoll assertion=kind
M31 KILLED witness=31-exit-nonio-file assertion=kind
M32.1 KILLED witness=32-missing-entry-failure assertion=syscall
M32.2 KILLED witness=32-missing-entry-failure assertion=notes
M33.1 KILLED witness=33-ambiguous-entry-failure assertion=syscall
M33.2 KILLED witness=33-ambiguous-entry-failure assertion=source_seqs
M34.1 KILLED witness=34-intervening-ra-failure assertion=syscall
M34.2 KILLED witness=34-intervening-ra-failure assertion=source_seqs
M35 KILLED witness=35-wrong-failure-stamp assertion=source_seqs
M36 KILLED witness=36-noncall-failures assertion=kind
M37 KILLED witness=37-unknown-stop assertion=kind
M38.1 KILLED witness=38-unknown-bound assertion=kind
M38.2 KILLED witness=38-unknown-bound assertion=syscall
M39 KILLED witness=39-ownership-unknown assertion=ownership
M40 KILLED witness=40-word-and-ownership-unknown assertion=ownership
M41 KILLED witness=41-store-interval assertion=end
M42 KILLED witness=42-store-word-change assertion=word
M43 KILLED witness=43-redundant-store assertion=id
M44 KILLED witness=44-first-nonzero-store assertion=start
M45 KILLED witness=45-first-zero-store assertion=kind
M46 KILLED witness=46-on-store assertion=kind
M47.1 KILLED witness=47-trailing-store-exit assertion=end_upper
M47.2 KILLED witness=47-trailing-store-exit assertion=end
M47.3 KILLED witness=47-trailing-store-exit assertion=timing_source
M48 KILLED witness=48-trailing-store-stop assertion=duration_ns
M49.1 KILLED witness=49-store-contains-call assertion=ownership
M49.2 KILLED witness=49-store-contains-call assertion=duration_ns
M49.3 KILLED witness=49-store-contains-call assertion=source_seqs
M50.1 KILLED witness=50-missing-zero-before-call assertion=end
M50.2 KILLED witness=50-missing-zero-before-call assertion=ownership
M51.1 KILLED witness=51-store-loss-recovery assertion=end
M51.2 KILLED witness=51-store-loss-recovery assertion=source_seqs
M51.3 KILLED witness=51-store-loss-recovery assertion=source_seqs
M52 KILLED witness=52-address-loss assertion=id
M53 KILLED witness=53-loss-extents-only assertion=kind
M54.1 KILLED witness=54-test-diagnostics assertion=kind
M54.2 KILLED witness=54-test-diagnostics assertion=lifetimes
M55 KILLED witness=55-unmatched-exits assertion=kind
M56.1 KILLED witness=56-run-facts assertion=end
M56.2 KILLED witness=56-run-facts assertion=schema
M57 KILLED witness=57-optional-facts-absent assertion=end
M58 KILLED witness=58-pid-reuse assertion=lifetimes
M59.2 KILLED witness=59-equal-stamp-order assertion=id
M60 KILLED witness=60-thread-counters assertion=lifetimes
M62 KILLED witness=62-unfinished assertion=status
M63 KILLED witness=63-close-failed assertion=status
M64 KILLED witness=64-refusal assertion=status
M65 KILLED witness=65-program-skip assertion=status
M66 KILLED witness=66-invalid-priority assertion=reason
M67.1 KILLED witness=67-overlapping-calls assertion=ownership
M67.2 KILLED witness=67-overlapping-calls assertion=duration_ns
M68 KILLED witness=68-call-in-loss assertion=notes
M69 KILLED witness=69-orphan-entry-failure assertion=kind
M70.1 KILLED witness=70-retry-open-stop assertion=id
M70.2 KILLED witness=70-retry-open-stop assertion=episode
M71.1 KILLED witness=71-zero-loss-same-word assertion=id
M71.2 KILLED witness=71-zero-loss-same-word assertion=source_seqs
M72 KILLED witness=72-retry-word-change assertion=episode
M73 KILLED witness=73-exit-word-ownership assertion=ownership
M75.1 KILLED witness=75-stop-before-store assertion=ownership
M75.2 KILLED witness=75-stop-before-store assertion=end
M76.1 KILLED witness=76-retry-latch-at-lifetime-start assertion=no_kernel_wait
M76.2 KILLED witness=76-retry-latch-at-lifetime-start assertion=source_seqs
M76.3 KILLED witness=76-retry-latch-at-lifetime-start assertion=start
M77.1 KILLED witness=77-unknown-word-call-retry-latch assertion=kind
M77.2 KILLED witness=77-unknown-word-call-retry-latch assertion=word
M78 KILLED witness=78-nonjoining-call-then-latch assertion=kind
M79.1 KILLED witness=79-triple-inside-armed-episode assertion=episode
M79.2 KILLED witness=79-triple-inside-armed-episode assertion=source_seqs
M80 KILLED witness=80-on-store-inside-address-loss assertion=kind
M81 KILLED witness=81-call-bound-touches-store-start assertion=ownership
M82 KILLED witness=82-pid-reuse-store-state assertion=start
M83 KILLED witness=83-retry-latch-read-failure-next-call assertion=episode
M84 KILLED witness=84-retry-entry-failure-exit-word-next-call assertion=episode
M85 KILLED witness=85-retry-zero-store-next-call assertion=episode
M86.1 KILLED witness=86-retry-latch-unequal assertion=source_seqs
M86.2 KILLED witness=86-retry-latch-unequal assertion=word
M87 KILLED witness=87-retry-latch-zero assertion=source_seqs
M88.1 KILLED witness=88-loss-start-store assertion=source_seqs
M88.2 KILLED witness=barrier-tie assertion=source_seqs
M89.1 KILLED witness=89-first-store-read-anchors assertion=start
M89.2 KILLED witness=89-first-store-read-anchors assertion=start
M89.3 KILLED witness=exit-stamp assertion=start
M89.4 KILLED witness=89-first-store-read-anchors assertion=source_seqs
M90.1 KILLED witness=90-first-store-barriers assertion=start
M90.2 KILLED witness=90-first-store-barriers assertion=start
M90.4 KILLED witness=90-first-store-barriers assertion=start
M90.3 KILLED witness=90-first-store-barriers assertion=start
M91 KILLED witness=91-first-store-later-same-word assertion=start
M92.1 KILLED witness=92-call-family-evidence assertion=call_family
M92.2 KILLED witness=92-call-family-evidence assertion=call_family
M92.3 KILLED witness=92-call-family-evidence assertion=syscall
M93.1 KILLED witness=93-on-store-zero-in-address-loss assertion=start
M93.2 KILLED witness=93-on-store-zero-in-address-loss assertion=start
M94.1 KILLED witness=94-repeated-retry assertion=source_seqs
M94.2 KILLED witness=94-repeated-retry assertion=episode
M95.1 KILLED witness=95-failure-two-outcomes assertion=source_seqs
M95.2 KILLED witness=95-failure-two-outcomes assertion=source_seqs
M96.1 KILLED witness=54-test-diagnostics assertion=identity complete_object=unchanged
M96.2 KILLED witness=56-run-facts assertion=nonmutation complete_object=unchanged
M59.1 NOT_EXPRESSIBLE reason=Physical delivery order is erased by A1 before this cursor; canonical test ordinals cannot recover it.
M61 NOT_EXPRESSIBLE reason=Scenario id/description is absent from both the wire and the C evaluator interface; 02 and 61 are byte-identical.
M74 NOT_EXPRESSIBLE reason=Missing writer count has no wire representation; the reviewed logical adapter rejects it before C.
MUTANTS ids=96 variants=141 killed=138 survived=0 invalid=0 not_expressible=3
WM_RETAINED ids=96 variants=141 stored_rebuild_resume_project=PASS upstream_composition=separate elapsed_seconds=591.448 load_start=(21.1416015625, 16.361328125, 14.375) load_end=(31.5439453125, 30.77490234375, 24.17333984375)
TIMING elapsed_seconds=607.051 load_start=(19.8525390625, 15.869140625, 14.16943359375) load_end=(31.5439453125, 30.77490234375, 24.17333984375)
RUN wm-clang exit=0 elapsed_seconds=607.221 load_start=(19.8525390625, 15.869140625, 14.16943359375) load_end=(31.5439453125, 30.77490234375, 24.17333984375)
```

</details>

<details>
<summary>--self-test</summary>

```console
SELF_FRONTIER unrelated_fields_identity_and_refusal=rejected intended_kind=detected PASS
SELF_FULL_WORK name=replay-one-over rejected=PASS
SELF_FULL_WORK name=audit-one-over rejected=PASS
SELF_FULL_WORK name=missing-output-charge rejected=PASS
SELF_B_DESCRIPTORS per_replacement_one_over=rejected spare_later_budget=ignored PASS
SELF_B_PHYSICAL_DESCRIPTORS one_over=rejected spare_later_budget=ignored PASS
SELF_B_WORK one_over=rejected PASS
SELF_FOOTPRINT separate_raw_and_observation_identity unchanged_t=0 changed_t=1 PASS
SELF_SEMANTIC name=survivor classification=1 PASS
SELF_SEMANTIC name=crash classification=2 PASS
SELF_SEMANTIC name=unreached classification=2 PASS
SELF_SEMANTIC name=other-request classification=2 PASS
SELF_SEMANTIC name=wrong-baseline classification=2 PASS
SELF_SEMANTIC name=unrelated classification=2 PASS
SELF_CONTROL name=survivor classification=1 PASS
SELF_CONTROL name=crash classification=2 PASS
SELF_CONTROL name=upstream-rejection classification=2 PASS
SELF_CONTROL name=unreachable classification=2 PASS
SELF_CONTROL name=another-request-reach classification=2 PASS
SELF_CONTROL name=unrelated-numerical-difference classification=2 PASS
SELF_CONTROL name=unrelated-resource-assertion classification=2 PASS
SELF_COMPARATOR name=bool-int rejected=PASS
SELF_COMPARATOR name=float-int rejected=PASS
SELF_COMPARATOR name=missing-field rejected=PASS
SELF_COMPARATOR name=array-order rejected=PASS
SELF_TEST PASS scope=production_counter_decisions_and_typed_comparator
TIMING elapsed_seconds=0.046 load_start=(10.08349609375, 10.4697265625, 14.13720703125) load_end=(10.08349609375, 10.4697265625, 14.13720703125)
```

</details>

<details>
<summary>tests/test_pipeline_p2.py --self-test</summary>

```console
CONTROL crash exit=2 PASS
CONTROL unreachable exit=2 PASS
CONTROL source-token exit=1 PASS
CONTROL partial-output exit=1 PASS
SELF_TEST PASS
IDENTITY nonmutation=PASS refusal_nonleakage=PASS
ELAPSED seconds=29.305 load_average=10.62
RUN ['python3', '-B', 'tests/test_pipeline_p2.py', '--self-test'] exit=0 elapsed_seconds=29.429 load_start=(11.15673828125, 10.60205078125, 14.5390625) load_end=(10.6171875, 10.53955078125, 14.3798828125)
```

</details>

<details>
<summary>tests/test_pipeline_p3.py --self-test</summary>

```console
GENERATED_COVERAGE cause:end_bounded=3 cause:end_unobserved=1 cause:open_at_stop=0 cause:ownership_conflict=5 cause:start_unknown=3 class:named_wait=15 class:outside_wait=16 class:ownership_not_established=7 class:unclassified_kernel_call=0 class:uncovered=0 count:completed_waits=15 count:ends_not_observed=5 count:open_at_stop=0 count:point_events=0 count:unattributed_completions=6 count:unclassified_calls=3 points_without_occupation=0 qualification:AFTER_STORE_DURING_ADDRESS_LOSS=9 qualification:CALL_OVERLAP=42 qualification:EVIDENCE_AFTER_BOUNDARY=47 qualification:OFFCPU_EXCEEDS_SEGMENT=6 qualification:SNAPSHOT_CONFLICT=0 qualification:STORE_CALL_OVERLAP=49 qualification:TOTAL_REGRESSION=0 reason:MISSING_SNAPSHOT=13 reason:MISSING_WAKE=14 reason:MISSING_WAKE_COUNTER=0 reason:MULTIPLE_WAKE_COUNTERS=11 reason:OFFCPU_EXCEEDS_SEGMENT=4 reason:OWNERSHIP_NOT_ESTABLISHED=19 reason:SNAPSHOT_CONFLICT=0 reason:TOTAL_REGRESSION=0 reason:UNCOVERED=0 reason:WINDOW_CUT=6 retained_zero_rows=132 split:empty=400 split:full=9 split:none=35 split:partial=6 wake:absent=3 wake:multiple=9 wake:positive=3 wake:zero=24 zero_duration_completions=0
CONTROL_DIAGNOSTIC generated-class-removal status=1 missing generated result-derived coverage: ["class:unclassified_kernel_call","class:uncovered","cause:open_at_stop","reason:UNCOVERED","reason:SNAPSHOT_CONFLICT","reason:TOTAL_REGRESSION","reason:MISSING_WAKE_COUNTER","qualification:SNAPSHOT_CONFLICT","qualification:TOTAL_REGRESSION","count:point_events","count:open_at_stop","zero_duration_completions","points_without_occupation"]
CONTROL generated-class-removal exit=1 PASS
CONTROL_DIAGNOSTIC join-reset status=1 scale comparison/index bound shape=calls N=100000 SCALE_COUNTER_LIMIT comparisons=63220723 bound=63220722
CONTROL join-reset exit=1 PASS
SELF_TEST PASS
WALL_CLOCK seconds=11.479 load_average=10.52 10.52 14.33
RUN ['python3', '-B', 'tests/test_pipeline_p3.py', '--self-test'] exit=0 elapsed_seconds=11.550 load_start=(10.6171875, 10.53955078125, 14.3798828125) load_end=(10.521484375, 10.52099609375, 14.328125)
```

</details>

<details>
<summary>external clang B_WORK text-edit check</summary>

```console
RUN exit 0 seconds 32.34583262493834 load (11.47509765625, 10.611328125, 14.68505859375) (11.38427734375, 10.658203125, 14.53564453125)
WORK 987634852 bound 813209424
WORK 987654534 bound 813214112
WORK 987674495 bound 813218800
CONTROL-B-repeated-key-sort KILLED assertion=B_WORK
```

</details>
<!-- sixth-evidence-end -->

## Fifth continuation handoff (historical)

# P6 retained lifetimes — PARTIAL, fifth continuation of round 1

This continuation stops at a measured round-1 B descriptor failure. The first
100k-record repeated-loss replacement makes **867,201 descriptor calls against
58,013 allowed** by `0.1(N+P+Z)+512`. The completed history's final
numerical objects, replay, audit, memory and cleanup checks agree. The missing
per-replacement descriptor gate is now mandatory in `--loss-scale`; an earlier numerical scale PASS does
not qualify this requirement. No bound or tolerance is changed.

The live-summary fix, extended independent differential and raw/direct audit
accounting are implemented. The 35-row coverage matrix passes. Full round-1
qualification remains PARTIAL: repair the B descriptor overrun, finish the
interrupted final-source frontier/product and GCC accounting reruns, complete
remaining B work/descriptor qualification, implement OLD_NEW union=ALL, and
obtain full all/long compiler/jobs identity. Round 2 remains excluded.

The fifth continuation fixes live-summary pending contributions after closing or
replacing an open store fragment. `cow_resume` moves its refresh start back to
the trusted fragment's opening whenever the opening or fragment identity
changes. This applies even when the changed observation retains the same
support geometry. Unchanged open fragments keep their cached contributions.
`repros/exit_closes_pending_fragment.json` is the reviewer's exact six-record,
two-cut input and schedule, decoded from its binary packet; no expected output
is stored. Before the fix it fails the independent cumulative summary's labels.

The default randomized differential still uses seed 202612026 and at least 600
histories. It now includes the reviewer's heavier store/hook-4/kind-61 mix,
exits immediately after those records or call-store sequences, chains of 1–4
empty moves, jumps of at least 60 seconds and cuts exactly on the next stamp.
Every append checks complete cumulative and trailing summaries and segments
against independent F. B3 removes only the refresh-start fix and must produce
excess pending time plus a stale OPEN_STORE_FRAGMENT label, while complete
replay, fresh B and segment objects remain equal. B1/B2 keep their independent
category and segment assertions.

Changing the default distribution made the existing fragment-write control
survive its new generated corpus. The prior generator's separating input
(seed 202612026, attempt 521) is retained as `repros/work_fragment_521.json`.
It contains only input and checkpoint schedules. Its independent outputs are
recomputed on every run, and its control job uses the original APPEND_WORK
assertion and bound. It does not replace the 600 newly generated histories.

## Comparison-audit accounting

The inherited raw-comparison memo and selection tokens are removed. Explicit
audits retain the complete raw identity/direct-test walk. Replay keeps
`3Z+8P+64`. At the default 65,536-byte page size, full audit uses
`3Z+8P+3R+15I+4Q+64+J`, including the retained raw walk and direct
lookup work derived below.
Z and P sum both representations; R sums raw records in both selections;
I sums selected raw records beyond each generation's rebuilt base; Q sums
`ceil(72*(R_i-I_i)/B)` for those two sequential bases. B is the configured
buffer size, and raw records and ordinal nodes are 72 bytes. These sizes come
from inputs, routing and fixed layout, never an observed work counter.

| Counted raw-cursor operation | Upper contribution |
|---|---:|
| `raw_order_next` reads each raw record once (L_RAW) | R |
| `compare_raw` advances candidate/unmatched trusted records once (L_CONTROL) | R |
| Each raw record's logical `file_seek` (L_SEEK) | R |
| Each append-index node: iterator push, node visit and logical seek | 3I |
| Each append raw/node read: at most two copied page fragments (L_CONTROL) | 4I |
| Each such fragment: at most one descriptor seek and one read (L_IO) | 8I |
| Sequential base page copies and descriptor reads/seeks | 4Q |
| Original representation/provenance/direct-test work and fixed termination | 3Z+8P+64 |

For other buffer sizes the copied-fragment maximum is
`F=1+ceil(71/B)`, and the I term is `(3+6F)I`. The default has F=2.
The ordinary raw walk, logical seeks, fragmented copies, index visits and
underlying descriptor work all remain counted. The ordinary-call double-audit
control still exceeds this bound at 100k and 1M; replay keeps its original
bound and rescan control.

Direct tests may also search the old horizon's snapshot pairs and hook-4
stamps. Those indexed lookups remain counted. Define `L(n)=ceil(log2(n))`;
H is the old pair count at old h, S the old total snapshot count, D the number
of new raw endpoint roles at h (including both roles of a zero span), E the
new kind-61 records before old h, and T the old hook-4 record count. C is one
for a retained COW representation, zero for rebuilt B. It stays one through
unchanged refreshes and is conservatively one after READY. Inputs, independent
A snapshots and routing determine these sizes, never measured counters.
At the default buffer size:

```
J = D*L(H+1)*(10 + 18*C*L(S+2))
  + 9*E*(2*L(T+2)+L(T+1))
```

The pair term is zero when H=0; the hook term is zero when T=0. A pair binary
search step counts one outer control operation and one snapshot fetch. A B
snapshot fetch costs at most nine operations: one data visit, one logical
seek, at most two copied fragments and four descriptor operations, plus its
snapshot control operation. COW adds at most `2*L(S+2)` AVL nodes; each costs
one visit, two logical seeks, two fragment copies and four descriptor
operations. Hook lookup searches the persistent raw index, then the rebuilt
stamp file, with the corresponding AVL/binary heights above. For other B,
`direct_lookup_bound` uses fragment maxima `1+ceil(511/B)` for disk items,
`1+ceil(119/B)` for COW nodes, `1+ceil(71/B)` for raw nodes and
`1+ceil(7/B)` for hook stamps. Static assertions cover the layout upper bounds.

A dense old-h pair case exposed the missing direct term: complete independent
objects agreed, but audit measured 306,155 against the raw-only 162,214.
Permanent rebuilt/COW cases now test that dependency and its input removal.
The 256-pair COW case measures audit 41,350 against raw-only 10,914 and the
complete 407,202 bound. A zero-J control fails FULL_AUDIT; a numerically
identical linear horizon search also fails the derived bound. The ordinary
raw quadratic-walk and double-audit controls remain detecting.

The dense COW case separately exposed full replay 877/874 at 128 pairs.
Replay retains the unchanged `3Z+8P+64` rule. Snapshot values already exist
in the ordered index key, so actual index reads now decode that complete key
and avoid a redundant payload fetch. Node visits and I/O still count;
located range references have partial keys and keep the original payload
read. At 256 pairs full replay measures 1,515/1,642, with complete independent
W/A/F/B replay, range, windows and summaries equal.

The initial `2R+2I` raw term omitted seeks and cache-miss fragments. A new
6,000-record, physically shuffled kind-2 shape exposes that omission at
49,780/24,122 and 55,799/36,122, with Z=[9,9] and P=[0,0]. Complete independent
W/A/F/B output agrees. The derived bound is 108,132 and 126,156 respectively.
Removing the ignored raw drivers preserves every numerical object and removes
all appended ordinal-index entries. The route classifier uses the independent
S canonical lifetime order rather than physical ordinals when checking raw
start disorder; the production router and its guards are unchanged.

The 102-record horizon case measures 323/735 and 326/738, with R=[101,102]
and [102,102], I=[0,0], Z=[9,9], P=[0,0]. A quadratic raw-walk edit measures
32,351/735 and 32,660/738 and is killed after complete independent W/A/F/B
objects are checked equal. No raw walk is moved into B to hide audit work.

## Fifth-continuation qualification

The full frontier normal/exception/removal matrix passes under clang and gcc-16
with identical hashes: 35 rows,
76 distinct histories, zero differences, hash
`4efa6b640049a9397405e2dc6704fa83a24aaf3c13dce8a4eb6b2c1d8d358a9d`.
Every row inspects independently verified result fields; row reach bits and
upstream refusal do not count as coverage. The separate 12-class dependency
suite still describes only its own scope.

The final extended corpus passes under both compilers: 600 histories, 7,351
transitions, 5,157 READY and 2,194 B, no differences. Its corpus hash is
`c0981950d000d9fda0b88f8e5afbeb41ef97d6c963caf0b0caddd4333936ba78` and
its numerical hash is
`69c8ea5f17b1e5c6e815f8fecfe7898b6d29a43f9ea4322c373375b4e7168aa5`.
The schedule contains 3,231 empty moves, maximum chain 4, 64 jumps of at least
60 seconds and 1,502 cuts on the next stamp. B1, B2 and B3 are killed in the
newly generated histories. The retained fragment-write regression kills the
unchanged write control at 2,706/2,688 on the final source. Worst complete replay is 431/544 under final-source GCC;
the final audit worst case is 1,055/1,536, with R=[24,24], I=[2,2],
Z=[130,130] and P=[30,30]. Complete 100k/1M base/COW replay and audit,
ordinary exits, resident equality and their rescan/comparison controls pass
under clang with the revised audit bound.

`--contract-waits` now routes the unchanged P2 serializer through stored W
rebuild, empty-delta resume, predecessor close and projection. Both compilers qualify
all 141 variants: 138 semantic/interface kills and the same three documented
exceptions (M59.1 physical delivery, M61 absent labels and M74 absent logical
writer count). Invalid/no-lifetime composition remains explicitly upstream.
M54.1 preserves dense invented sequence/first-bit structure; M89.4 introduces
the prohibited zero source at the native projection boundary because zero is
the storage index's sentinel. No storage guard is removed to count a refusal
as a kill. The exact independent P2 mutation decision is reused.

`--contract-accounting` uses retained rebuild, two empty-delta generations,
predecessor close, full representation replay and the complete A query.
Its separate borrowed-input observer checks W callback objects before/after
consumption, including descriptors rebound from session files. Alternative
ports preserve valid catalog links and encoding while introducing their
specified numerical error. Query-only faults reach the final independent A
object assertion; the ordinary P6 rig retains its full/range/project checks.
`--contract-filter <exact-name>` is a debugging selection and prints PARTIAL;
it never prints a full inventory pass. Before the snapshot-key optimization both compilers qualified all 170 AM
alternatives: 169 semantic/interface kills, the documented M61 delivery-order
exception, and no survivors or invalid alternatives. Final-source clang repeats
all 170 with identical outcomes. The final GCC combined command finished all
141 WM variants before it was interrupted at the descriptor failure; its AM
rerun is incomplete and is not counted as current-source qualification.

Full round-1 qualification stops at the B descriptor failure above. Final-source
frontier/product commands were interrupted; neither interrupted command counts
as a full mutation inventory pass. OLD_NEW union=ALL and all/long compiler/jobs
identity remain unimplemented/unqualified. Earlier measurements are labelled
by source stage below.

## Additional scale and failure shapes

`--touching-scale` and `--mask-scale` run 100k and 1M histories with nonempty
project/range evidence, complete fresh-B replay, independent cumulative and
trailing answers, append/comparison/replay/audit bounds and flat retained/peak
charges. Their closed forms are separately checked against independent F at
100 and 102 records. Full-range scan controls preserve complete numerical
objects and fail WINDOW_VISITS. Mask shapes retain both masks and snapshots.

`--horizon-scale` has one zero store and hook-3 failures. Its one-record delta
moves old h with O1 only; resume must return a null candidate and the specified
O1_only_old_h departure before complete capped B. At 1M, audit is
3,006,369/6,008,913 and replay is 25/91. Retained charge remains 9,803,608
bytes; complete B peak is 284,991,850 bytes, within the configured 1 GiB cap.
Its closed form is independently checked at 100/102 records.

`--loss-scale` has repeated zero/word-store/loss/zero blocks followed by three
successive new kind-61 records. Each requests B with a null unpublished
candidate; each complete B becomes the next trusted generation. Original
large source ordinals remain stable across replacements. The 100k/1M runs
check full replay and range against B, independent complete live summaries,
replay/audit bounds, flat retained charge and capped B peak. These numerical
and memory checks pass, but descriptor qualification fails. Independent F at
100/104 records checks the closed form, including uncertain ownership,
uncovered time, unobserved ends and the trailing losses.

`--catalog-scale` gives every call a distinct word, then appends one new word.
The row count really grows: complete cumulative and trailing JSON objects are
streamed through a decoder and compared row-by-row, including their complete
head, to an independent closed form. Expected rows and temporary JSON files
are not retained in the repository. The W callback independently checks every
observation field and original source sequence. Both 100k and 1M complete
successfully under the 1 GiB cap; retained charge is approximately 107.8 MB
and 827.2 MB. This real row-cardinality growth is separate from the fixed-row
flat-memory requirements. A real linear retained-catalog lookup preserves
complete numerical objects and fails APPEND_WORK. A LIMIT path, if reached,
requires a loud stage/cap/request diagnostic, null candidate, intact trusted
replay and complete cleanup; it is not counted as numerical qualification.

`--io-resources` now enumerates 42 phases. Twenty new phases cover append,
comparison, live query and range replay for touching calls, masks/snapshots,
catalog growth, O1-only-h B and store-loss B. Each reached file operation is
failed with IO and cancellation; reached allocation/callback failures are
also enumerated. Complete trusted representation and live summaries must
remain equal, and private allocations/files must close. Explicit input-shape
assertions prevent a phase from accidentally reusing another shape's recipe.
The route observer resets per request so a preceding departure cannot satisfy
a later B assertion.

The owned adapter canonicalizes only C padding between `pgwt_a_word.known`
and `.value` before serializing session records. All real fields, original
source lists and complete byte equality checks remain intact. A control
changes three padding bytes and must serialize equally; changing the actual
word value must still fail equality. Borrowed W callback objects keep their
original identity and mutation observer. Imported P2/P3 adapters and contracts
remain unchanged. Final clang and GCC 42-phase runs pass. GCC enumerates 44,676 file injections;
the separate four-witness resource foundation retains 26,586 allocation/callback
injections. Commands, timings and loads appear below.

These large-shape results were first collected before the final snapshot-key
read optimization. Final-source reruns, where complete, are identified below;
no failed or unfinished rerun is counted as a pass. The repeated-loss B
descriptor failure supersedes all earlier unqualified LOSS_B_SCALE PASS lines.

## Measured B descriptor blocker

Each B now records its complete input N, replay output Z, original source count
P, and descriptor calls immediately around `pgwt_life_rebuild`. The subsequent
replay that obtains Z/P is outside the B counter interval. The test applies
`floor((N+P+Z)/10)+512` **to each replacement**, without pooling unused budget.
It also requires the per-B descriptor counts to sum to the separately captured
replacement counter. A checker control rejects one early excess call even when
later replacements leave spare budget. Existing numerical, full-byte range,
replay, audit, null-candidate and cleanup guards remain in place.

The exact first 100k replacement has N=100001, P=50000 and Z=425013:
`floor((100001+50000+425013)/10)+512 = 58013`, versus 867201 actual calls.
The next replacements have Z=425018/425023 and 867229/867273 calls. The final
complete independent live summaries and fresh-B representation agree; each
intermediate B is replayed to obtain its own Z/P without charging that output
traversal to B. The
1M repeated-loss case likewise preserves its numerical/replay/audit objects;
its first replacement makes 10,199,329 calls against 575,513. Aggregate
descriptor calls are 30,598,095 against the sum of exact per-B bounds 1,726,541.
Horizon-only B is a positive control: 107 calls at both scales against
10,513/100,513 respectively.

The already-running final frontier/product reruns, combined GCC contract run
and broad scale rerun were interrupted after this failure. Their completed
component lines are retained as such; no complete command PASS is inferred.
The next continuation must optimize the capped B descriptor path under the
unchanged round-1 bound, then rerun the blocked scales and remaining full gates.

<!-- am-fifth-outcomes -->
<details>
<summary>All 170 accounting alternatives through retained replay/query (clang)</summary>

```console
M01.fields KILLED witness=1 assertion=schema
M01.no-answer KILLED witness=1 assertion=schema
M02.right-inclusive KILLED witness=2 assertion=counts
M02.left-exclusive KILLED witness=2 assertion=counts
M02.apportion KILLED witness=2 assertion=scheduler
M03.closing-values KILLED witness=3 assertion=scheduler
M04.bridge-gap KILLED witness=4 assertion=classes
M04.omit-outside KILLED witness=4 assertion=classes
M05.earlier-zero KILLED witness=5 assertion=classes
M06.invent-start KILLED witness=6 assertion=classes
M06.drop-subrow-word KILLED witness=6 assertion=classes
M07.lexical KILLED witness=lexical assertion=classes
M07.merge-counts KILLED witness=7 assertion=counts
M08.redundant-completion KILLED witness=8 assertion=counts
M08.discard-boundary KILLED witness=8 assertion=scheduler
M09.exit-as-close KILLED witness=9 assertion=counts
M09.publish-bounded KILLED witness=9 assertion=scheduler
M10.complete-at-stop KILLED witness=10 assertion=counts
M11.bound-as-return KILLED witness=11 assertion=counts
M11.named-bound KILLED witness=11 assertion=classes
M12.double-disposition KILLED witness=12 assertion=counts
M13.require-predecessor KILLED witness=13 assertion=coverage
M13.erase-known-word KILLED witness=13 assertion=classes
M14.named-file-endpoints KILLED witness=14 assertion=classes
M15.ignore-ownership-occupation KILLED witness=15 assertion=classes
M15.ignore-ownership-count KILLED witness=15 assertion=counts
M16.word-zero KILLED witness=16 assertion=classes
M16.outside KILLED witness=16 assertion=classes
M17.exclude-uncertainty KILLED witness=17 assertion=classes
M17.drop-unclassified-count KILLED witness=17 assertion=counts
M18.unknown-exit-word KILLED witness=18 assertion=classes
M18.entry-stamp KILLED witness=exit-stamp assertion=counts
M19.raw62-count KILLED witness=19 assertion=counts
M19.ignore-endpoints KILLED witness=19 assertion=scheduler
M20.raw63-named KILLED witness=20 assertion=classes
M21.point-duration KILLED witness=21 assertion=classes
M21.point-at-exit KILLED witness=21 assertion=counts
M21.omit-row-point KILLED witness=21 assertion=counts
M22.every-raw32 KILLED witness=22 assertion=counts
M23.per-episode KILLED witness=23 assertion=counts
M24.attached-latch-point KILLED witness=24 assertion=counts
M24.substitute-latch-word KILLED witness=24 assertion=classes
M25.drop-orphan-point KILLED witness=25 assertion=counts
M26.complete-bound KILLED witness=26 assertion=counts
M26.consumed-marker KILLED witness=26 assertion=counts
M27.sum-supports KILLED witness=27 assertion=classes
M27.choose-conflicting-word KILLED witness=27 assertion=classes
M28.store-priority KILLED witness=28 assertion=classes
M28.call-priority KILLED witness=28 assertion=classes
M28.restore-remainders KILLED witness=28 assertion=classes
M29.exclude-raw-remainder KILLED witness=29 assertion=classes
M30.counter-snapshots KILLED witness=30 assertion=scheduler
M30.loss-overlay KILLED witness=30 assertion=classes
M31.also-at-start KILLED witness=31 assertion=scheduler
M32.reason3-snapshot KILLED witness=reason3-end assertion=scheduler
M33.sum-mask-lengths KILLED witness=33 assertion=classes
M34.restore-before-loss KILLED witness=34 assertion=classes
M35.keep-named KILLED witness=35 assertion=counts
M35.erase-completion KILLED witness=35 assertion=counts
M35.query-clipped-mask KILLED witness=35 assertion=counts
M36.reconstruct-in-loss KILLED witness=36 assertion=counts
M36.omit-qualification KILLED witness=36 assertion=qualifications
M37.discard-empty-before-W KILLED witness=37 assertion=counts
M37.positive-empty-mask KILLED witness=37 assertion=classes
M38.ignore-hook4-mask KILLED witness=38 assertion=classes
M39.errno-snapshot KILLED witness=39 assertion=scheduler
M39.syscall-snapshot KILLED witness=39 assertion=scheduler
M40.witness-envelope KILLED witness=40 assertion=coverage
M40.scheduler-envelope KILLED witness=40 assertion=coverage
M41.diagnostic-split KILLED witness=41 assertion=scheduler
M42.carry-forward KILLED witness=42 assertion=scheduler
M42.terminal-pre1 KILLED witness=42 assertion=scheduler
M43.omit-retry KILLED witness=43 assertion=scheduler
M43.omit-timeout KILLED witness=43 assertion=scheduler
M44.zero-is-null KILLED witness=44 assertion=scheduler
M44.force-asleep KILLED witness=44 assertion=scheduler
M45.wrap-negative-P KILLED witness=45 assertion=scheduler
M45.clamp-negative-P KILLED witness=45 assertion=scheduler
M45.remove-completion KILLED witness=45 assertion=counts
M46.only-P-monotone KILLED witness=46 assertion=scheduler
M47.clamp-CPU KILLED witness=47 assertion=scheduler
M48.first KILLED witness=48 assertion=scheduler
M48.last KILLED witness=48 assertion=scheduler
M48.minimum KILLED witness=48 assertion=scheduler
M48.maximum KILLED witness=48 assertion=scheduler
M49.agreement-is-conflict KILLED witness=49 assertion=scheduler
M50.outer-endpoints-only KILLED witness=50 assertion=qualifications
M51.absent-is-zero KILLED witness=51 assertion=scheduler
M51.empty-is-unavailable KILLED witness=51 assertion=scheduler
M52.one-pid KILLED witness=52 assertion=scheduler
M52.one-segment KILLED witness=wake-local assertion=scheduler
M52.one-window KILLED witness=52 assertion=scheduler
M53.sum-counters KILLED witness=53 assertion=missing_wake
M53.select-first KILLED witness=53 assertion=missing_wake
M53.select-last KILLED witness=53 assertion=missing_wake
M53.drop-second-reason KILLED witness=53 assertion=scheduler
M54.accept-no-flag16 KILLED witness=54 assertion=status
M54.query-before-refusal KILLED witness=54 assertion=status
M55.query-before-refusal KILLED witness=55 assertion=status
M55.salvage-no-terminal KILLED witness=55 assertion=status
M56.trust-terminal-close KILLED witness=56 assertion=status
M57.default-writer-errors KILLED witness=57 assertion=status
M58.boolean KILLED witness=58 assertion=status
M58.string KILLED witness=58 assertion=status
M58.fraction KILLED witness=58 assertion=status
M58.oversized KILLED witness=oversized-window assertion=status
M58.shape KILLED witness=58 assertion=status
M59.equal-edges KILLED witness=59 assertion=status
M60.swap-reversed KILLED witness=60 assertion=status
M61.combine-cumulative-lifetimes KILLED witness=61 assertion=scheduler
M62.carry-zero-store KILLED witness=62 assertion=counts
M62.allocate-reuse-gap KILLED witness=62 assertion=coverage
M63.binary64-totals KILLED witness=63 assertion=scheduler
M64.binary64-stamps KILLED witness=64 assertion=classes
M64.boundary-overflow KILLED witness=64 assertion=classes
M65.exit-from-zero KILLED witness=65 assertion=coverage
M66.extend-boundary KILLED witness=66 assertion=coverage
M66.post-boundary-count KILLED witness=post-boundary assertion=counts
M67.require-duration KILLED witness=67 assertion=counts
M67.require-envelope-occupation KILLED witness=67 assertion=counts
M68.drop-interior-snapshot KILLED witness=68 assertion=scheduler
M68.invent-query-snapshot KILLED witness=68 assertion=scheduler
M69.uncertainty-before-loss KILLED witness=69 assertion=classes
M69.discard-secondary-reasons KILLED witness=69 assertion=scheduler
M69.double-clipped-length KILLED witness=69 assertion=classes
M70.first67-from-zero KILLED witness=first67-earlier-span assertion=classes
M70.invent-completion KILLED witness=70 assertion=counts
M70.invent-unclassified KILLED witness=70 assertion=counts
M71.thread-hits-as-waits KILLED witness=71 assertion=counts
M71.fabricate-thread-lifetimes KILLED witness=71 assertion=lifetimes
M71.post-stop-diagnostic-evidence KILLED witness=71 assertion=qualifications
M72.label-infers-missing-call KILLED witness=72 assertion=counts
M72.unsupported-correction KILLED witness=72 assertion=scheduler
M73.barrier-end-for-support KILLED witness=73 assertion=counts
M73.barrier-end-for-disposition KILLED witness=73 assertion=counts
M74.closed-address-edge KILLED witness=74 assertion=qualifications
M75.skip-conflicted-adjacency KILLED witness=75 assertion=qualifications
M76.query-local-qualifications KILLED witness=76 assertion=qualifications
M76.lifetime-failure-poisons-local-split KILLED witness=76 assertion=scheduler
M77.omit-reason2-end KILLED witness=reason2-conflict assertion=qualifications
M77.also-at-start KILLED witness=77 assertion=scheduler
M78.masked-named-completion KILLED witness=78 assertion=counts
M78.erase-unattributed-completion KILLED witness=78 assertion=counts
M79.erase-open-word KILLED witness=79 assertion=classes
M79.open-is-named KILLED witness=79 assertion=classes
M79.publish-open-split KILLED witness=79 assertion=scheduler
M79.complete-open KILLED witness=79 assertion=counts
M80.publish-CPU-alone KILLED witness=80 assertion=scheduler
M81.omit-pre67-support KILLED witness=81 assertion=classes
M81.use-unsequenced-witness KILLED witness=81 assertion=classes
M82.store-before-barrier KILLED witness=82 assertion=counts
M82.discard-empty-hook4 KILLED witness=82 assertion=counts
M83.guess-flag256-word KILLED witness=83 assertion=classes
M83.open-over-conflict KILLED witness=83 assertion=classes
M84.open-over-start-unknown KILLED witness=84 assertion=classes
M84.omit-open-disposition KILLED witness=84 assertion=counts
M85.independent-lifetime-only KILLED witness=85 assertion=counts
M85.all-on-one-word KILLED witness=85 assertion=counts
M85.one-completion-per-word KILLED witness=85 assertion=counts
M86.zero-support-inside-mask KILLED witness=86 assertion=counts
M87.require-W-for-raw-conflict KILLED witness=87 assertion=classes
M88.preceding-span-start KILLED witness=88 assertion=classes
M89.bounded-over-conflict KILLED witness=89 assertion=classes
M89.erase-unanimous-word KILLED witness=89 assertion=classes
M89.sum-overlapping-supports KILLED witness=89 assertion=classes
M90.start-unknown-over-loss KILLED witness=90 assertion=classes
M90.loss-is-end-bound KILLED witness=90 assertion=classes
M91.mutate-stream-runtime KILLED witness=2 assertion=input_unchanged complete_JSON=identical
M91.mutate-waits-runtime KILLED witness=2 assertion=input_unchanged complete_JSON=identical
M61.delivery-order NOT_EXPRESSED: The adapter supplies S-resolved lifetime records and W observations. It has no physical delivery positions; its cursor ordinals are canonical within a lifetime. P3 does not assign raw records across lifetime groups. A delivery-order assignment mutant belongs to S; an upstream admission failure would not be an accounting kill. M61.combine-cumulative-lifetimes separately tests P3 isolation.
```

</details>

<!-- fifth-evidence-begin -->
## Fifth-continuation commands and result evidence

Each P6 row expands to `PYENV_VERSION=3.11.7 CC=<compiler>
CFLAGS='-std=c11 -Wall -Wextra -Werror -pedantic -fsanitize=address,undefined
-fno-omit-frame-pointer' python3 -B tests/test_pipeline_p6.py <selection>`.
RIG_ARGS is the five runtime locations defined below. P2/P3 rows replace the
script with their named runner. The external regression check compares the
review input to independent F and verifies that removing the fix restores
pending=40 rather than 0 and final occupation=42 rather than 82, while replay,
window objects and segments remain identical.
Gate-only rows exit 1 before any corpus with the explicit PARTIAL message.
They do not establish full qualification, a 65,536-history run or full jobs
identity. The original APIs have only STEP1/APPEND_PREFIXES old/new comparison;
union=ALL remains unimplemented. Earlier aborted/failed development runs are
not counted in this completed-command table.

| Source | Compiler | Selection | Exit | Process seconds | Load start → end |
|---|---|---|---:|---:|---|
| final source | clang | `--horizon-scale --loss-scale RIG_ARGS` | 1 | 162.472 | (8.1, 30.881, 36.369) → (5.085, 19.841, 30.812) |
| final source | /opt/homebrew/bin/gcc-16 | `100k native loss descriptor check (external; same owned adapter and gate)` | 1 | 32.020 | (5.633, 25.056, 33.69) → (5.632, 22.915, 32.561) |
| final source | clang | `--self-test` | 0 | 0.173 | (7.616, 30.029, 36.002) → (7.616, 30.029, 36.002) |
| before snapshot optimization | clang | `--frontier-edits --product-edits --controls --random-histories 600 --jobs 4 RIG_ARGS` | 0 | 1216.864 | (3.36, 6.016, 8.534) → (8.667, 6.651, 6.728) |
| final source | clang | `--contract-accounting` | 0 | 708.348 | (6.054, 5.916, 6.861) → (83.963, 60.353, 36.906) |
| final source | clang | `--contract-waits` | 0 | 535.087 | (36.316, 51.003, 35.345) → (45.341, 49.655, 42.873) |
| final source | /opt/homebrew/bin/gcc-16 | `--random-append --controls --horizon-work --frontier-coverage --random-histories 600 --jobs 4 RIG_ARGS` | 0 | 1040.048 | (6.054, 5.916, 6.861) → (62.88, 58.48, 42.781) |
| final source | clang | `--horizon-work --controls --frontier-coverage --audit-coverage RIG_ARGS` | 0 | 39.358 | (6.054, 5.916, 6.861) → (11.769, 7.209, 7.279) |
| final source | clang | `--io-resources` | 0 | 239.641 | (5.719, 6.119, 7.427) → (5.854, 6.338, 7.229) |
| final source | /opt/homebrew/bin/gcc-16 | `--io-resources --resource-foundation --limit-diagnostic` | 0 | 778.473 | (46.621, 22.202, 13.214) → (73.433, 58.617, 40.641) |
| final source | clang | `permanent fragment APPEND_WORK control (external check)` | 0 | 33.403 | (36.025, 22.548, 13.753) → (43.36, 25.565, 15.187) |
| before snapshot optimization | clang | `--step1 --append-diff --old-new-append --compare --w-resume --life-context --live --live-all-windows --range-evidence --rig-rebuild --rig-stream --generated 4096 --jobs 4 RIG_ARGS` | 0 | 1712.418 | (3.906, 5.314, 6.522) → (13.485, 13.469, 11.196) |
| before snapshot optimization | clang | `--catalog-scale --controls` | 0 | 224.439 | (3.305, 6.05, 8.561) → (4.791, 5.535, 7.755) |
| before snapshot optimization | /opt/homebrew/bin/gcc-16 | `--catalog-scale --controls` | 0 | 288.308 | (5.494, 5.261, 7.207) → (7.074, 6.196, 7.068) |
| before snapshot optimization | /opt/homebrew/bin/gcc-16 | `--loss-scale RIG_ARGS` | 0 | 152.561 | (4.952, 5.495, 7.675) → (5.494, 5.261, 7.207) |
| before snapshot optimization | /opt/homebrew/bin/gcc-16 | `--touching-scale --mask-scale --horizon-scale --controls RIG_ARGS` | 0 | 608.154 | (12.131, 11.382, 9.013) → (8.259, 12.311, 11.357) |
| before snapshot optimization | /opt/homebrew/bin/gcc-16 | `--replay-audit --exit-scale --failure-scale --sc-scale --closure-scale --step2 --w-scale --controls` | 0 | 1439.916 | (4.135, 4.391, 4.664) → (11.63, 14.553, 11.917) |
| before snapshot optimization | clang | `--contract-waits` | 0 | 234.235 | (3.459, 6.089, 6.456) → (6.981, 7.357, 7.016) |
| before snapshot optimization | /opt/homebrew/bin/gcc-16 | `--contract-waits` | 0 | 714.917 | (1.477, 3.153, 4.96) → (12.449, 9.906, 7.695) |
| before snapshot optimization | clang | `--contract-accounting` | 0 | 330.091 | (3.417, 3.475, 4.018) → (7.06, 6.362, 5.259) |
| before snapshot optimization | /opt/homebrew/bin/gcc-16 | `--contract-accounting` | 0 | 1474.609 | (2.945, 4.287, 4.646) → (13.003, 14.959, 12.011) |
| P2/P3 | clang | `tests/test_pipeline_p2.py --self-test` | 0 | 35.910 | (6.19, 5.399, 5.828) → (7.326, 5.778, 5.948) |
| P2/P3 | clang | `tests/test_pipeline_p3.py --self-test` | 0 | 24.395 | (6.415, 5.459, 5.847) → (7.276, 5.719, 5.93) |
| before snapshot optimization | clang | `exact six-record regression, planted B3 (external check)` | 0 | 15.497 | (7.84, 6.536, 5.958) → (7.647, 6.557, 5.975) |
| gate only | clang | `--all --round 1 --seed 202612026 --generated 4096 --jobs 1 RIG_ARGS` | 1 | 0.349 | (87.861, 58.167, 35.305) → (87.861, 58.167, 35.305) |
| gate only | clang | `--all --round 1 --seed 202612026 --generated 4096 --jobs 4 RIG_ARGS` | 1 | 0.316 | (87.861, 58.167, 35.305) → (89.793, 59.061, 35.754) |
| gate only | /opt/homebrew/bin/gcc-16 | `--all --round 1 --seed 202612026 --generated 4096 --jobs 1 RIG_ARGS` | 1 | 0.321 | (89.793, 59.061, 35.754) → (89.793, 59.061, 35.754) |
| gate only | /opt/homebrew/bin/gcc-16 | `--all --round 1 --seed 202612026 --generated 4096 --jobs 4 RIG_ARGS` | 1 | 0.426 | (89.793, 59.061, 35.754) → (89.793, 59.061, 35.754) |
| gate only | clang | `--long --round 1 --seed 202612026 --generated 65536 --jobs 4 RIG_ARGS` | 1 | 0.177 | (3.738, 11.834, 25.062) → (3.738, 11.834, 25.062) |
| gate only | /opt/homebrew/bin/gcc-16 | `--long --round 1 --seed 202612026 --generated 65536 --jobs 4 RIG_ARGS` | 1 | 0.137 | (3.738, 11.834, 25.062) → (3.738, 11.834, 25.062) |

The completed clang replay/audit C outputs were reevaluated against the final
Python bound without changing C or rerunning the large corpus. Audits cost
3,915,669/7,601,039 at 100k and 39,152,934/76,008,951 at 1M. Both the replay
rescan and double-audit controls still fail their intended counter gates;
their complete numerical/B equality was checked in the original run.

<details>
<summary>WM outcomes, identical under clang and gcc-16</summary>

```console
M01 KILLED witness=01-empty assertion=lifetimes
M02 KILLED witness=02-epoll assertion=duration_ns
M03 KILLED witness=03-file assertion=syscall
M04 KILLED witness=04-zero-call assertion=kind
M05 KILLED witness=05-unequal-order assertion=id
M06 KILLED witness=06-equal-without-retry assertion=episode
M07.1 KILLED witness=07-retry-timeout assertion=id
M07.2 KILLED witness=07-retry-timeout assertion=end
M08 KILLED witness=08-retry-latch assertion=kind
M09 KILLED witness=09-latch-without-retry assertion=notes
M10 KILLED witness=10-point assertion=duration_ns
M11 KILLED witness=11-zero-point assertion=kind
M12 KILLED witness=12-orphan-markers assertion=kind
M13.1 KILLED witness=13-bounded-next-call assertion=end
M13.2 KILLED witness=13-bounded-next-call assertion=id
M14 KILLED witness=14-zero-bound-store assertion=duration_ns
M15.1 KILLED witness=15-terminated-call assertion=end
M15.2 KILLED witness=15-terminated-call assertion=syscall
M16.1 KILLED witness=16-first-stop-epoll assertion=end_upper
M16.2 KILLED witness=16-first-stop-epoll assertion=exit_stamp
M16.3 KILLED witness=16-first-stop-epoll assertion=word_status
M17.1 KILLED witness=17-first-stop-file assertion=duration_ns
M17.2 KILLED witness=17-first-stop-file assertion=word_status
M18 KILLED witness=18-bounded-continuation assertion=source_seqs
M19.1 KILLED witness=19-continuation-wrong-word assertion=source_seqs
M19.2 KILLED witness=19-continuation-wrong-word assertion=no_kernel_wait
M20 KILLED witness=20-continuation-wrong-bound assertion=source_seqs
M21.1 KILLED witness=21-continuation-ownership assertion=source_seqs
M21.2 KILLED witness=21-continuation-ownership assertion=no_kernel_wait
M22.1 KILLED witness=22-unknown-epoll assertion=word
M22.2 KILLED witness=22-unknown-epoll assertion=source_seqs
M23 KILLED witness=23-unknown-pread assertion=syscall
M24 KILLED witness=24-unknown-preadv assertion=syscall
M25 KILLED witness=25-unknown-pwrite assertion=syscall
M26 KILLED witness=26-unknown-pwritev assertion=syscall
M27 KILLED witness=27-unknown-uring assertion=syscall
M28 KILLED witness=28-exit-word-epoll assertion=source_seqs
M29 KILLED witness=29-exit-word-file assertion=word_status
M30 KILLED witness=30-exit-nonwait-epoll assertion=kind
M31 KILLED witness=31-exit-nonio-file assertion=kind
M32.1 KILLED witness=32-missing-entry-failure assertion=syscall
M32.2 KILLED witness=32-missing-entry-failure assertion=notes
M33.1 KILLED witness=33-ambiguous-entry-failure assertion=syscall
M33.2 KILLED witness=33-ambiguous-entry-failure assertion=source_seqs
M34.1 KILLED witness=34-intervening-ra-failure assertion=syscall
M34.2 KILLED witness=34-intervening-ra-failure assertion=source_seqs
M35 KILLED witness=35-wrong-failure-stamp assertion=source_seqs
M36 KILLED witness=36-noncall-failures assertion=kind
M37 KILLED witness=37-unknown-stop assertion=kind
M38.1 KILLED witness=38-unknown-bound assertion=kind
M38.2 KILLED witness=38-unknown-bound assertion=syscall
M39 KILLED witness=39-ownership-unknown assertion=ownership
M40 KILLED witness=40-word-and-ownership-unknown assertion=ownership
M41 KILLED witness=41-store-interval assertion=end
M42 KILLED witness=42-store-word-change assertion=word
M43 KILLED witness=43-redundant-store assertion=id
M44 KILLED witness=44-first-nonzero-store assertion=start
M45 KILLED witness=45-first-zero-store assertion=kind
M46 KILLED witness=46-on-store assertion=kind
M47.1 KILLED witness=47-trailing-store-exit assertion=end_upper
M47.2 KILLED witness=47-trailing-store-exit assertion=end
M47.3 KILLED witness=47-trailing-store-exit assertion=timing_source
M48 KILLED witness=48-trailing-store-stop assertion=duration_ns
M49.1 KILLED witness=49-store-contains-call assertion=ownership
M49.2 KILLED witness=49-store-contains-call assertion=duration_ns
M49.3 KILLED witness=49-store-contains-call assertion=source_seqs
M50.1 KILLED witness=50-missing-zero-before-call assertion=end
M50.2 KILLED witness=50-missing-zero-before-call assertion=ownership
M51.1 KILLED witness=51-store-loss-recovery assertion=end
M51.2 KILLED witness=51-store-loss-recovery assertion=source_seqs
M51.3 KILLED witness=51-store-loss-recovery assertion=source_seqs
M52 KILLED witness=52-address-loss assertion=id
M53 KILLED witness=53-loss-extents-only assertion=kind
M54.1 KILLED witness=54-test-diagnostics assertion=kind
M54.2 KILLED witness=54-test-diagnostics assertion=lifetimes
M55 KILLED witness=55-unmatched-exits assertion=kind
M56.1 KILLED witness=56-run-facts assertion=end
M56.2 KILLED witness=56-run-facts assertion=schema
M57 KILLED witness=57-optional-facts-absent assertion=end
M58 KILLED witness=58-pid-reuse assertion=lifetimes
M59.2 KILLED witness=59-equal-stamp-order assertion=id
M60 KILLED witness=60-thread-counters assertion=lifetimes
M62 KILLED witness=62-unfinished assertion=status
M63 KILLED witness=63-close-failed assertion=status
M64 KILLED witness=64-refusal assertion=status
M65 KILLED witness=65-program-skip assertion=status
M66 KILLED witness=66-invalid-priority assertion=reason
M67.1 KILLED witness=67-overlapping-calls assertion=ownership
M67.2 KILLED witness=67-overlapping-calls assertion=duration_ns
M68 KILLED witness=68-call-in-loss assertion=notes
M69 KILLED witness=69-orphan-entry-failure assertion=kind
M70.1 KILLED witness=70-retry-open-stop assertion=id
M70.2 KILLED witness=70-retry-open-stop assertion=episode
M71.1 KILLED witness=71-zero-loss-same-word assertion=id
M71.2 KILLED witness=71-zero-loss-same-word assertion=source_seqs
M72 KILLED witness=72-retry-word-change assertion=episode
M73 KILLED witness=73-exit-word-ownership assertion=ownership
M75.1 KILLED witness=75-stop-before-store assertion=ownership
M75.2 KILLED witness=75-stop-before-store assertion=end
M76.1 KILLED witness=76-retry-latch-at-lifetime-start assertion=no_kernel_wait
M76.2 KILLED witness=76-retry-latch-at-lifetime-start assertion=source_seqs
M76.3 KILLED witness=76-retry-latch-at-lifetime-start assertion=start
M77.1 KILLED witness=77-unknown-word-call-retry-latch assertion=kind
M77.2 KILLED witness=77-unknown-word-call-retry-latch assertion=word
M78 KILLED witness=78-nonjoining-call-then-latch assertion=kind
M79.1 KILLED witness=79-triple-inside-armed-episode assertion=episode
M79.2 KILLED witness=79-triple-inside-armed-episode assertion=source_seqs
M80 KILLED witness=80-on-store-inside-address-loss assertion=kind
M81 KILLED witness=81-call-bound-touches-store-start assertion=ownership
M82 KILLED witness=82-pid-reuse-store-state assertion=start
M83 KILLED witness=83-retry-latch-read-failure-next-call assertion=episode
M84 KILLED witness=84-retry-entry-failure-exit-word-next-call assertion=episode
M85 KILLED witness=85-retry-zero-store-next-call assertion=episode
M86.1 KILLED witness=86-retry-latch-unequal assertion=source_seqs
M86.2 KILLED witness=86-retry-latch-unequal assertion=word
M87 KILLED witness=87-retry-latch-zero assertion=source_seqs
M88.1 KILLED witness=88-loss-start-store assertion=source_seqs
M88.2 KILLED witness=barrier-tie assertion=source_seqs
M89.1 KILLED witness=89-first-store-read-anchors assertion=start
M89.2 KILLED witness=89-first-store-read-anchors assertion=start
M89.3 KILLED witness=exit-stamp assertion=start
M89.4 KILLED witness=89-first-store-read-anchors assertion=source_seqs
M90.1 KILLED witness=90-first-store-barriers assertion=start
M90.2 KILLED witness=90-first-store-barriers assertion=start
M90.4 KILLED witness=90-first-store-barriers assertion=start
M90.3 KILLED witness=90-first-store-barriers assertion=start
M91 KILLED witness=91-first-store-later-same-word assertion=start
M92.1 KILLED witness=92-call-family-evidence assertion=call_family
M92.2 KILLED witness=92-call-family-evidence assertion=call_family
M92.3 KILLED witness=92-call-family-evidence assertion=syscall
M93.1 KILLED witness=93-on-store-zero-in-address-loss assertion=start
M93.2 KILLED witness=93-on-store-zero-in-address-loss assertion=start
M94.1 KILLED witness=94-repeated-retry assertion=source_seqs
M94.2 KILLED witness=94-repeated-retry assertion=episode
M95.1 KILLED witness=95-failure-two-outcomes assertion=source_seqs
M95.2 KILLED witness=95-failure-two-outcomes assertion=source_seqs
M96.1 KILLED witness=54-test-diagnostics assertion=identity complete_object=unchanged
M96.2 KILLED witness=56-run-facts assertion=nonmutation complete_object=unchanged
M59.1 NOT_EXPRESSIBLE reason=Physical delivery order is erased by A1 before this cursor; canonical test ordinals cannot recover it.
M61 NOT_EXPRESSIBLE reason=Scenario id/description is absent from both the wire and the C evaluator interface; 02 and 61 are byte-identical.
M74 NOT_EXPRESSIBLE reason=Missing writer count has no wire representation; the reviewed logical adapter rejects it before C.
MUTANTS ids=96 variants=141 killed=138 survived=0 invalid=0 not_expressible=3
```

</details>
<!-- fifth-summaries-begin -->

<details>
<summary>b-descriptors-native-clang (final source)</summary>

```console
HORIZON_GEOMETRY PASS counts=100,102 exact_B_dependency=O1_only_old_h complete_cumulative_and_trailing=independent_F
REPLAY_AUDIT_BUDGET PASS N=100000 replay=[25, 25] bounds=[91, 91] audit=300655 audit_bound=601001
REPLAY_AUDIT_BUDGET PASS N=1000000 replay=[25, 25] bounds=[91, 91] audit=3006369 audit_bound=6008913
B_DESCRIPTOR_SAMPLE N=100000 calls=107 sum_per_B_bounds=10513 rounds=1 bound=0.1(N+P+Z)+512_per_B
B_DESCRIPTOR_SAMPLE N=1000000 calls=107 sum_per_B_bounds=100513 rounds=1 bound=0.1(N+P+Z)+512_per_B
HORIZON_B_SCALE PASS N=100000,1000000 route=O1_only_old_h candidate_null_before_B=PASS complete_independent_summaries_and_B=equal replay_audit=bounded resident=flat B_peak=within_cap
LOSS_GEOMETRY PASS counts=100,104 exact_B_dependency=kind61 rounds=3 complete_cumulative_and_trailing=independent_F
REPLAY_AUDIT_BUDGET PASS N=100000 replay=[733074, 733095] bounds=[1675088, 1675133] audit=1481519 audit_bound=3951046
REPLAY_AUDIT_BUDGET PASS N=1000000 replay=[7330506, 7330527] bounds=[16750088, 16750133] audit=14813791 audit_bound=39508958
B_DESCRIPTOR_SAMPLE N=100000 calls=2601703 sum_per_B_bounds=174041 rounds=3 bound=0.1(N+P+Z)+512_per_B
B_DESCRIPTOR_SAMPLE N=1000000 calls=30598095 sum_per_B_bounds=1726541 rounds=3 bound=0.1(N+P+Z)+512_per_B
TIMING elapsed_seconds=162.286 load_start=(8.099609375, 30.88134765625, 36.369140625) load_end=(5.08544921875, 19.8408203125, 30.8115234375)
```

</details>

<details>
<summary>b-descriptors-native-gcc (final source)</summary>

```console
LOSS_DESCRIPTOR_NUMERICS PASS N=100000 complete_cumulative_trailing_and_B=equal replay_audit=bounded cleanup=0
B_DESCRIPTOR_SAMPLE replacement=1 {"N": 100001, "P": 50000, "Z": 425013, "calls": 867201} bound=58013
B_DESCRIPTOR_SAMPLE replacement=2 {"N": 100002, "P": 50000, "Z": 425018, "calls": 867229} bound=58014
B_DESCRIPTOR_SAMPLE replacement=3 {"N": 100003, "P": 50000, "Z": 425023, "calls": 867273} bound=58014
TIMING elapsed_seconds=31.83933916594833 load_start=(5.63330078125, 25.05615234375, 33.6904296875) load_end=(5.6318359375, 22.91455078125, 32.56103515625)
```

</details>

<details>
<summary>final-self-descriptors (final source)</summary>

```console
SELF_FRONTIER unrelated_fields_identity_and_refusal=rejected intended_kind=detected PASS
SELF_FULL_WORK name=replay-one-over rejected=PASS
SELF_FULL_WORK name=audit-one-over rejected=PASS
SELF_FULL_WORK name=missing-output-charge rejected=PASS
SELF_B_DESCRIPTORS per_replacement_one_over=rejected spare_later_budget=ignored PASS
SELF_FOOTPRINT separate_raw_and_observation_identity unchanged_t=0 changed_t=1 PASS
SELF_SEMANTIC name=survivor classification=1 PASS
SELF_SEMANTIC name=crash classification=2 PASS
SELF_SEMANTIC name=unreached classification=2 PASS
SELF_SEMANTIC name=other-request classification=2 PASS
SELF_SEMANTIC name=wrong-baseline classification=2 PASS
SELF_SEMANTIC name=unrelated classification=2 PASS
SELF_CONTROL name=survivor classification=1 PASS
SELF_CONTROL name=crash classification=2 PASS
SELF_CONTROL name=upstream-rejection classification=2 PASS
SELF_CONTROL name=unreachable classification=2 PASS
SELF_CONTROL name=another-request-reach classification=2 PASS
SELF_CONTROL name=unrelated-numerical-difference classification=2 PASS
SELF_CONTROL name=unrelated-resource-assertion classification=2 PASS
SELF_COMPARATOR name=bool-int rejected=PASS
SELF_COMPARATOR name=float-int rejected=PASS
SELF_COMPARATOR name=missing-field rejected=PASS
SELF_COMPARATOR name=array-order rejected=PASS
SELF_TEST PASS scope=production_counter_decisions_and_typed_comparator
TIMING elapsed_seconds=0.030 load_start=(7.6162109375, 30.02880859375, 36.001953125) load_end=(7.6162109375, 30.02880859375, 36.001953125)
```

</details>

<details>
<summary>final-random-gcc (final source)</summary>

```console
APPEND_REGRESSIONS packets=11 kinds={"APPEND_WORK": 1, "B1": 6, "B2": 2, "B3": 1, "EXIT_CONFLICT": 1} differences=0
RANDOM_APPEND histories=600 seed=202612026 transitions=7351 differences=0 hash=69c8ea5f17b1e5c6e815f8fecfe7898b6d29a43f9ea4322c373375b4e7168aa5 corpus_hash=c0981950d000d9fda0b88f8e5afbeb41ef97d6c963caf0b0caddd4333936ba78 routes={"NEEDS_BATCH": 2194, "READY": 5157}
RANDOM_EPISODES {"call": 523, "call0": 403, "call22": 202, "callstore": 417, "cont": 183, "exit": 366, "exit_after_callstore": 58, "exit_after_hook4": 62, "exit_after_k61": 65, "exit_after_none": 122, "exit_after_store": 59, "hook1": 127, "hook4": 521, "k61": 253, "overlap": 73, "p32": 276, "raw62": 171, "raw63": 126, "retry": 197, "snap": 225, "store": 649, "store0": 267}
RANDOM_CONTEXT {"empty_moves": 3231, "jumps_ge_60s": 64, "lands_on_next_stamp": 1502, "max_chain": 4}
RANDOM_SKIPPED {}
RANDOM_RANGE_REFERENCE PASS transitions=7351 selection=independent_W_A_objects values=exact_fresh_B_bytes
RANDOM_LIVE_REFERENCE PASS transitions=7351 summaries_and_segments=cumulative_and_trailing after=EVERY_APPEND oracle=independent_F
RANDOM_APPEND_ROUTE PASS ordinary_B=0 mandatory_B=retained
RANDOM_APPEND_WORK_WORST {"bound": 2688, "d": 3, "departures": [], "family": "random", "label": "work_fragment_521:2", "n": 6, "reason": "incremental", "route": "READY", "rows": 26842464257, "t": 3, "work": [1866, 49, 0, 3, 13, 534, 0]}
RANDOM_DEFECT_CONTROL B1 KILLED assertion=completed_waits_category witness=random:202612026:7:12 execution=OK source=random_composition fresh_B_and_independent=equal
RANDOM_DEFECT_CONTROL B2 KILLED assertion=extended_segment_end witness=random:202612026:1:6 execution=OK source=random_composition fresh_B_and_independent=equal
RANDOM_DEFECT_CONTROL B3 KILLED assertion=independent_F_live_summary_pending_and_labels witness=random:202612026:422:1 execution=OK source=random_composition fresh_B_and_independent=equal
CONTROL-append-write-fragments KILLED assertion=APPEND_WORK witness=work_fragment_521:2 work=2706 bound=2688 complete_objects=equal
RANDOM_RANGE_CONTROL KILLED assertion=independent_dependency_closure witness=random:202612026:20:7 execution=OK complete_W_A_and_figures=equal shared_B_omission=true
RANDOM_APPEND_WORK PASS bound=128(d+t+1)ceil(log2(n+2))+8p
RANDOM_FULL_REPLAY_WORST {"I": [17, 18], "N": "random:202612026:22:18", "P": [15, 15], "R": [20, 21], "Z": [119, 120], "audit": [469, 70, 0, 20, 0, 159, 41], "bound": 544, "direct": {"C": true, "D": 0, "E": 0, "H": 1, "S": 23, "T": 2}, "generation": 1, "output": [119, 120], "replay": [[182, 86, 15, 10, 0, 133, 0], [185, 86, 15, 10, 0, 135, 0]], "work": 431}
RANDOM_FULL_AUDIT_WORST {"I": [2, 2], "N": "random:202612026:447:14", "P": [30, 30], "R": [24, 24], "Z": [130, 130], "audit": [641, 104, 60, 30, 0, 172, 48], "bound": 1536, "direct": {"C": true, "D": 0, "E": 0, "H": 1, "S": 25, "T": 0}, "output": [130, 130], "replay": [[171, 103, 30, 15, 0, 134, 0], [171, 103, 30, 15, 0, 134, 0]], "work": 1055}
RANDOM_FULL_REPLAY_AUDIT PASS replay_bound=3Z+8P+64 audit_bound=3Z+8P+3R+15I+4Q+64+J
HORIZON_INPUT_REMOVAL PASS horizon_driver=gone complete_independent_and_B=equal replay_and_audit_work=bounded
HORIZON_NUMERICS PASS records=102 complete_independent_W_A_F_B=equal
HORIZON_REPLAY_WORK PASS bound=3Z+8P+64
HORIZON_AUDIT_WORK PASS bound=3Z+8P+3R+15I+4Q+64+J raw_walk=retained
CONTROL-horizon-quadratic-raw-audit KILLED assertion=FULL_AUDIT complete_independent_and_B=equal
RAW_INDEX_INPUT_REMOVAL drivers=gone index_entries=0 complete_independent_W_A_F_B=equal
RAW_INDEX_AUDIT PASS raw_records=6001 shuffled_ordinals=6000 page_fragment_and_descriptor_work=counted complete_independent_W_A_F_B=equal append_work=bounded
DENSE_PAIR_INPUT_REMOVAL dense-B-removed direct_lookup_drivers=gone independent_W_A_F_B=equal
CONTROL-linear-horizon-pair-lookup KILLED assertion=FULL_AUDIT complete_independent_W_A_F_B=equal
DENSE_PAIR_INPUT_REMOVAL dense-COW-removed direct_lookup_drivers=gone independent_W_A_F_B=equal
CONTROL-omitted-direct-lookup-term KILLED assertion=FULL_AUDIT
DENSE_PAIR_AUDIT PASS B=128 COW=256 direct_lookup_term=input_derived replay_bound=unchanged no_ordinary_append_exemption=PASS
FRONTIER rows=35 uncovered=0 normal=35 exception=35 input_removal=35 histories=76 differences=0 hash=4efa6b640049a9397405e2dc6704fa83a24aaf3c13dce8a4eb6b2c1d8d358a9d
TIMING elapsed_seconds=1039.846 load_start=(6.0537109375, 5.916015625, 6.861328125) load_end=(62.88037109375, 58.47998046875, 42.78125)
```

</details>

<details>
<summary>final-horizon-clang (final source)</summary>

```console
HORIZON_INPUT_REMOVAL PASS horizon_driver=gone complete_independent_and_B=equal replay_and_audit_work=bounded
HORIZON_NUMERICS PASS records=102 complete_independent_W_A_F_B=equal
HORIZON_REPLAY_WORK PASS bound=3Z+8P+64
HORIZON_AUDIT_WORK PASS bound=3Z+8P+3R+15I+4Q+64+J raw_walk=retained
CONTROL-horizon-quadratic-raw-audit KILLED assertion=FULL_AUDIT complete_independent_and_B=equal
RAW_INDEX_INPUT_REMOVAL drivers=gone index_entries=0 complete_independent_W_A_F_B=equal
RAW_INDEX_AUDIT PASS raw_records=6001 shuffled_ordinals=6000 page_fragment_and_descriptor_work=counted complete_independent_W_A_F_B=equal append_work=bounded
DENSE_PAIR_INPUT_REMOVAL dense-B-removed direct_lookup_drivers=gone independent_W_A_F_B=equal
CONTROL-linear-horizon-pair-lookup KILLED assertion=FULL_AUDIT complete_independent_W_A_F_B=equal
DENSE_PAIR_INPUT_REMOVAL dense-COW-removed direct_lookup_drivers=gone independent_W_A_F_B=equal
CONTROL-omitted-direct-lookup-term KILLED assertion=FULL_AUDIT
DENSE_PAIR_AUDIT PASS B=128 COW=256 direct_lookup_term=input_derived replay_bound=unchanged no_ordinary_append_exemption=PASS
FRONTIER rows=35 uncovered=0 normal=35 exception=35 input_removal=35 histories=76 differences=0 hash=4efa6b640049a9397405e2dc6704fa83a24aaf3c13dce8a4eb6b2c1d8d358a9d
AUDIT_COVERAGE classes=12 input_removal_controls=14 complete_objects=equal append_and_replay_work=PASS
AUDIT_COVERAGE_SCOPE dependency_classes=12 full_row_matrix=--frontier-coverage
TIMING elapsed_seconds=39.176 load_start=(6.0537109375, 5.916015625, 6.861328125) load_end=(11.76904296875, 7.20947265625, 7.27880859375)
```

</details>

<details>
<summary>final-io42-r5-clang (final source)</summary>

```console
INDEX_IO_SHAPE shape=touching_calls operation=append all_reached_failures=PASS
INDEX_IO_SHAPE shape=touching_calls operation=compare all_reached_failures=PASS
INDEX_IO_SHAPE shape=touching_calls operation=live all_reached_failures=PASS
INDEX_IO_SHAPE shape=touching_calls operation=range all_reached_failures=PASS
INDEX_IO_SHAPE shape=masks_snapshots operation=append all_reached_failures=PASS
INDEX_IO_SHAPE shape=masks_snapshots operation=compare all_reached_failures=PASS
INDEX_IO_SHAPE shape=masks_snapshots operation=live all_reached_failures=PASS
INDEX_IO_SHAPE shape=masks_snapshots operation=range all_reached_failures=PASS
INDEX_IO_SHAPE shape=catalog_growth operation=append all_reached_failures=PASS
INDEX_IO_SHAPE shape=catalog_growth operation=compare all_reached_failures=PASS
INDEX_IO_SHAPE shape=catalog_growth operation=live all_reached_failures=PASS
INDEX_IO_SHAPE shape=catalog_growth operation=range all_reached_failures=PASS
INDEX_IO_SHAPE shape=O1_only_h_B operation=append all_reached_failures=PASS
INDEX_IO_SHAPE shape=O1_only_h_B operation=compare all_reached_failures=PASS
INDEX_IO_SHAPE shape=O1_only_h_B operation=live all_reached_failures=PASS
INDEX_IO_SHAPE shape=O1_only_h_B operation=range all_reached_failures=PASS
INDEX_IO_SHAPE shape=store_loss_B operation=append all_reached_failures=PASS
INDEX_IO_SHAPE shape=store_loss_B operation=compare all_reached_failures=PASS
INDEX_IO_SHAPE shape=store_loss_B operation=live all_reached_failures=PASS
INDEX_IO_SHAPE shape=store_loss_B operation=range all_reached_failures=PASS
IO_RESOURCE injections=44676 kinds=8 cleanup=PASS candidate_publication=none_on_failure
WIDE_OFFSETS metadata_index_sources=4295032832 ordinal_bits=41 sources=2 used=0 peak=80099
CANONICAL_WORD_PADDING PASS padded_bytes=3 padding_only=equal real_field_change=rejected native_byte_guard=retained cleanup=0
TIMING elapsed_seconds=239.424 load_start=(5.71923828125, 6.11865234375, 7.4267578125) load_end=(5.853515625, 6.337890625, 7.2294921875)
```

</details>

<details>
<summary>final-io42-gcc (final source)</summary>

```console
LIMIT_DIAGNOSTIC PASS limit=9915598 used=9829783 requested=85816 exact_fit=PASS one_under=LIMIT cleanup=0
RESOURCE_FOUNDATION witnesses=4 injections=26586 cleanup=PASS scope=rebuild_project_replay_allocations_and_adapter_callbacks
INDEX_IO_SHAPE shape=touching_calls operation=append all_reached_failures=PASS
INDEX_IO_SHAPE shape=touching_calls operation=compare all_reached_failures=PASS
INDEX_IO_SHAPE shape=touching_calls operation=live all_reached_failures=PASS
INDEX_IO_SHAPE shape=touching_calls operation=range all_reached_failures=PASS
INDEX_IO_SHAPE shape=masks_snapshots operation=append all_reached_failures=PASS
INDEX_IO_SHAPE shape=masks_snapshots operation=compare all_reached_failures=PASS
INDEX_IO_SHAPE shape=masks_snapshots operation=live all_reached_failures=PASS
INDEX_IO_SHAPE shape=masks_snapshots operation=range all_reached_failures=PASS
INDEX_IO_SHAPE shape=catalog_growth operation=append all_reached_failures=PASS
INDEX_IO_SHAPE shape=catalog_growth operation=compare all_reached_failures=PASS
INDEX_IO_SHAPE shape=catalog_growth operation=live all_reached_failures=PASS
INDEX_IO_SHAPE shape=catalog_growth operation=range all_reached_failures=PASS
INDEX_IO_SHAPE shape=O1_only_h_B operation=append all_reached_failures=PASS
INDEX_IO_SHAPE shape=O1_only_h_B operation=compare all_reached_failures=PASS
INDEX_IO_SHAPE shape=O1_only_h_B operation=live all_reached_failures=PASS
INDEX_IO_SHAPE shape=O1_only_h_B operation=range all_reached_failures=PASS
INDEX_IO_SHAPE shape=store_loss_B operation=append all_reached_failures=PASS
INDEX_IO_SHAPE shape=store_loss_B operation=compare all_reached_failures=PASS
INDEX_IO_SHAPE shape=store_loss_B operation=live all_reached_failures=PASS
INDEX_IO_SHAPE shape=store_loss_B operation=range all_reached_failures=PASS
IO_RESOURCE injections=44676 kinds=8 cleanup=PASS candidate_publication=none_on_failure
WIDE_OFFSETS metadata_index_sources=4295032832 ordinal_bits=41 sources=2 used=0 peak=80291
CANONICAL_WORD_PADDING PASS padded_bytes=3 padding_only=equal real_field_change=rejected native_byte_guard=retained cleanup=0
TIMING elapsed_seconds=778.022 load_start=(46.62060546875, 22.2021484375, 13.21435546875) load_end=(73.4326171875, 58.61669921875, 40.64111328125)
```

</details>

<details>
<summary>final-self (final source)</summary>

```console
SELF_FRONTIER unrelated_fields_identity_and_refusal=rejected intended_kind=detected PASS
SELF_FULL_WORK name=replay-one-over rejected=PASS
SELF_FULL_WORK name=audit-one-over rejected=PASS
SELF_FULL_WORK name=missing-output-charge rejected=PASS
SELF_FOOTPRINT separate_raw_and_observation_identity unchanged_t=0 changed_t=1 PASS
SELF_SEMANTIC name=survivor classification=1 PASS
SELF_SEMANTIC name=crash classification=2 PASS
SELF_SEMANTIC name=unreached classification=2 PASS
SELF_SEMANTIC name=other-request classification=2 PASS
SELF_SEMANTIC name=wrong-baseline classification=2 PASS
SELF_SEMANTIC name=unrelated classification=2 PASS
SELF_CONTROL name=survivor classification=1 PASS
SELF_CONTROL name=crash classification=2 PASS
SELF_CONTROL name=upstream-rejection classification=2 PASS
SELF_CONTROL name=unreachable classification=2 PASS
SELF_CONTROL name=another-request-reach classification=2 PASS
SELF_CONTROL name=unrelated-numerical-difference classification=2 PASS
SELF_CONTROL name=unrelated-resource-assertion classification=2 PASS
SELF_COMPARATOR name=bool-int rejected=PASS
SELF_COMPARATOR name=float-int rejected=PASS
SELF_COMPARATOR name=missing-field rejected=PASS
SELF_COMPARATOR name=array-order rejected=PASS
SELF_TEST PASS scope=production_counter_decisions_and_typed_comparator
TIMING elapsed_seconds=0.056 load_start=(37.6865234375, 50.982421875, 41.5205078125) load_end=(37.6865234375, 50.982421875, 41.5205078125)
```

</details>

<details>
<summary>final-wm-clang (final source)</summary>

```console
MUTANTS ids=96 variants=141 killed=138 survived=0 invalid=0 not_expressible=3
WM_RETAINED ids=96 variants=141 stored_rebuild_resume_project=PASS upstream_composition=separate elapsed_seconds=520.716 load_start=(36.232421875, 50.494140625, 35.34619140625) load_end=(45.3408203125, 49.6552734375, 42.873046875)
TIMING elapsed_seconds=534.578 load_start=(36.31640625, 51.00341796875, 35.3447265625) load_end=(45.3408203125, 49.6552734375, 42.873046875)
```

</details>

<details>
<summary>final-am-clang (final source)</summary>

```console
AM_RETAINED ids=91 alternatives=170 semantic_kills=169 not_expressed=1 survived=0 invalid=0 stored_rebuild_resume_replay_query=PASS elapsed_seconds=701.505 load_start=(6.20947265625, 5.9501953125, 6.86767578125) load_end=(83.96337890625, 60.35302734375, 36.90625)
TIMING elapsed_seconds=708.161 load_start=(6.0537109375, 5.916015625, 6.861328125) load_end=(83.96337890625, 60.35302734375, 36.90625)
```

</details>

<details>
<summary>broad-final-clang (before snapshot-key optimization)</summary>

```console
RANGE_EVIDENCE queries=16 ancient_supports=6 differences=0 hash=3def06da33b38effaec6c5aca68921df896eae74623852212bd31bee2885238c
LIFE anchors_W=95 anchors_A=212 differences=0
LIFE_REBUILD histories=4096 differences=0 hash=84f22e4b318b51e9c7d17f03c853a0c78ac625ae98a7e2e3485fdc42d72b8286
OLD_NEW union=STEP1 fixtures=4281 differences=0 hash=c426990b3fb7bb18f5af406a37fb3e6b12b1102bff1ec878258eefb38bcdba8f
RANGE_EQUIVALENCE anchors_and_generated=PASS
LOCAL_COMPARE fixtures_loaded=24 fixtures_reached=15 pairs=34 differences=0 hash=965265feae769316aff21c6f7166498f810ac97ed4050e8f9db0cc2683fd9d81
RIG_REBUILD classes=25 fixed_loaded=19 histories=3086 responses=22205 derived_responses=15812 classes_with_numerics=25 candidate=REAL_WA differences=0 hash=3cf6808375569d16482e2d32724610b13821445394feab9ee98a7527fd4c1e0e scope=rebuild
RIG_STREAM classes=25 fixed_loaded=19 responses=2290 candidate=REAL_WA differences=0 hash=d86d931702e51cb34df302700939c1a5bc84b75408156c83aaf480af8cda2e26 chunks=[1, 7, 64, 4096] scope=byte_protocol_and_rebuild
W_RESUME histories=244 transitions=1516 ready=1204 batch=312 differences=0 hash=a436dfbb8d92252bb53c32beab8b65148efdccefc0700ff29e3a1f15aaa83cc2 scope=partial_W
LIVE_INPUT logical_queries=170832 unique_inputs=170690 bytes=102542776
LIVE_NUMERICS fixtures_loaded=606 malformed_skipped=1 queries=170690 differences=0 hash=aaa0a96a4fc6bd679ab3baf3800d002e71bb881097380d89b8b7a3ac667f7c0f scope=rebuild_and_unchanged_resume windows=all
LIVE_REACHED {"cached": 3564, "cause:NO_RECORD_SINCE_H": 21239, "cause:OPEN_STORE_FRAGMENT": 2962, "cause:end_bounded": 9, "cause:end_unobserved": 2620, "cause:ownership_conflict": 4733, "cause:start_unknown": 1402, "class:named_wait": 7841, "class:outside_wait": 20193, "class:ownership_not_established": 8764, "class:pending": 24201, "class:unclassified_kernel_call": 2, "class:uncovered": 3269, "final": 40063, "reason:ASOF_HORIZON": 41210, "reason:ASOF_PENDING": 24201, "reason:ASOF_SPLIT_NOT_CHECKED": 23803, "reason:MISSING_SNAPSHOT": 31895, "reason:OFFCPU_EXCEEDS_SEGMENT": 2, "reason:OWNERSHIP_NOT_ESTABLISHED": 11726, "reason:SNAPSHOT_CONFLICT": 22, "reason:TOTAL_REGRESSION": 2, "reason:UNCOVERED": 3269, "reason:WINDOW_CUT": 43464, "segment": 64270, "split": 5379}
LIFE_CONTEXT_INPUT histories=3436
LIFE_CONTEXT histories=3436 transitions=20616 routes={'READY': 20616} differences=0 hash=ef53827a5390cdf155ed4603d1a4b7ce18a4199e48c7d5c304fc7432ecb9e76d scope=empty_delta_W_and_Sc_movement
OLD_NEW union=APPEND_PREFIXES histories=4096 fixtures=19628 differences=0 hash=f650e9324decda56c0f93c10a2896fd409e06b6bb1d6a8186b1d6d062e41031d
APPEND_BATCH histories=4096 transitions=15532 differences=0 hash=033f91d58fe197488c2b18921e000a1fd1d859eaabe2c56804cf4d147a94e83d routes={'READY': 10667, 'NEEDS_BATCH': 4865} scope=private_generations_with_B
APPEND_CLASSES {"calls": 256, "continuation_triples": 256, "exit_reuse_extreme_stamps": 256, "failure_multiplicities": 256, "hook4_closures": 256, "latest_read_ties": 256, "masks_67": 256, "non_hook4_horizons": 256, "overlaps": 256, "points": 256, "raw_anchors": 256, "retries": 256, "same_word_provenance": 256, "silent_context_changes": 256, "snapshot_ambiguity": 256, "store_closure_at_h": 256}
APPEND_FULL_REPLAY_WORST {"I": [2, 3], "N": "overlaps:1:2", "P": [6, 7], "R": [4, 5], "Z": [39, 48], "audit": [136, 20, 0, 6, 0, 43, 9], "bound": 264, "generation": 1, "output": [39, 48], "replay": [[71, 38, 6, 3, 0, 41, 0], [83, 46, 7, 4, 0, 51, 0]], "work": 191}
APPEND_FULL_AUDIT_WORST {"I": [2, 0], "N": "calls:4:2", "P": [3, 3], "R": [3, 3], "Z": [33, 33], "audit": [110, 20, 0, 6, 0, 24, 6], "bound": 366, "output": [33, 33], "replay": [[58, 31, 3, 3, 0, 35, 0], [39, 33, 3, 3, 0, 1, 0]], "work": 166}
APPEND_FULL_REPLAY_AUDIT PASS transitions=15532 replay_bound=3Z+8P+64 audit_bound=3Z+8P+3R+15I+4Q+64
B_REPLACE_RESUME PASS transitions=384 complete_objects_and_live=equal
APPEND_CLASS family=calls incremental=512 B=256 ordinary_B=0 reasons={"actual_finish": 256}
APPEND_CLASS family=points incremental=512 B=256 ordinary_B=0 reasons={"actual_finish": 256}
APPEND_CLASS family=retries incremental=598 B=256 ordinary_B=0 reasons={"actual_finish": 256}
APPEND_CLASS family=continuation_triples incremental=512 B=256 ordinary_B=0 reasons={"actual_finish": 256}
APPEND_CLASS family=failure_multiplicities incremental=510 B=257 ordinary_B=0 reasons={"O1_only_old_h": 1, "actual_finish": 256}
APPEND_CLASS family=latest_read_ties incremental=512 B=256 ordinary_B=0 reasons={"actual_finish": 256}
APPEND_CLASS family=same_word_provenance incremental=1024 B=256 ordinary_B=0 reasons={"actual_finish": 256}
APPEND_CLASS family=store_closure_at_h incremental=512 B=512 ordinary_B=0 reasons={"actual_finish": 256, "kind61": 256}
APPEND_CLASS family=hook4_closures incremental=854 B=256 ordinary_B=0 reasons={"actual_finish": 256}
APPEND_CLASS family=non_hook4_horizons incremental=768 B=512 ordinary_B=0 reasons={"O1_only_old_h": 256, "actual_finish": 256}
APPEND_CLASS family=raw_anchors incremental=768 B=256 ordinary_B=0 reasons={"actual_finish": 256}
APPEND_CLASS family=overlaps incremental=256 B=512 ordinary_B=0 reasons={"actual_finish": 256, "strict_support_overlap": 256}
APPEND_CLASS family=masks_67 incremental=768 B=256 ordinary_B=0 reasons={"actual_finish": 256}
APPEND_CLASS family=snapshot_ambiguity incremental=512 B=256 ordinary_B=0 reasons={"actual_finish": 256}
APPEND_CLASS family=silent_context_changes incremental=1024 B=256 ordinary_B=0 reasons={"actual_finish": 256}
APPEND_CLASS family=exit_reuse_extreme_stamps incremental=1025 B=256 ordinary_B=0 reasons={"actual_finish": 256}
APPEND_ROW row="W R06" incremental=3550 B=0 reasons={}
APPEND_ROW row="W R07" incremental=665 B=0 reasons={}
APPEND_ROW row="W R08" incremental=202 B=0 reasons={}
APPEND_ROW row="W R09" incremental=304 B=0 reasons={}
APPEND_ROW row="W R10" incremental=0 B=4096 reasons={"actual_finish": 4096}
APPEND_ROW row="W R11" incremental=640 B=0 reasons={}
APPEND_ROW row="W R12" incremental=640 B=0 reasons={}
APPEND_ROW row="W R13" incremental=768 B=0 reasons={}
APPEND_ROW row="W R14" incremental=768 B=0 reasons={}
APPEND_ROW row="W R15" incremental=3498 B=0 reasons={}
APPEND_ROW row="W R16" incremental=1194 B=0 reasons={}
APPEND_ROW row="W R17" incremental=768 B=0 reasons={}
APPEND_ROW row="W R18" incremental=0 B=256 reasons={"kind61": 256}
APPEND_ROW row="W R19" incremental=0 B=256 reasons={"strict_support_overlap": 256}
APPEND_ROW row="W R20" incremental=0 B=256 reasons={"strict_support_overlap": 256}
APPEND_ROW row="W R21" incremental=10154 B=4865 reasons={"O1_only_old_h": 257, "actual_finish": 4096, "kind61": 256, "strict_support_overlap": 256}
APPEND_ROW row="W R22" incremental=10667 B=4608 reasons={"actual_finish": 4096, "kind61": 256, "strict_support_overlap": 256}
APPEND_ROW row="A R05" incremental=10154 B=4865 reasons={"O1_only_old_h": 257, "actual_finish": 4096, "kind61": 256, "strict_support_overlap": 256}
APPEND_ROW row="A R06" incremental=10667 B=4865 reasons={"O1_only_old_h": 257, "actual_finish": 4096, "kind61": 256, "strict_support_overlap": 256}
APPEND_ROW row="A R07" incremental=7762 B=4609 reasons={"O1_only_old_h": 257, "actual_finish": 3840, "kind61": 256, "strict_support_overlap": 256}
APPEND_ROW row="A R08" incremental=342 B=768 reasons={"actual_finish": 512, "kind61": 256}
APPEND_ROW row="A R09" incremental=9130 B=4609 reasons={"O1_only_old_h": 257, "actual_finish": 3840, "kind61": 256, "strict_support_overlap": 256}
APPEND_ROW row="A R10" incremental=9130 B=4609 reasons={"O1_only_old_h": 257, "actual_finish": 3840, "kind61": 256, "strict_support_overlap": 256}
APPEND_ROW row="A R11" incremental=8446 B=4609 reasons={"O1_only_old_h": 257, "actual_finish": 3840, "kind61": 256, "strict_support_overlap": 256}
APPEND_ROW row="A R12" incremental=10667 B=769 reasons={"O1_only_old_h": 257, "kind61": 256, "strict_support_overlap": 256}
APPEND_ROW row="A R13" incremental=8446 B=4865 reasons={"O1_only_old_h": 257, "actual_finish": 4096, "kind61": 256, "strict_support_overlap": 256}
APPEND_ROW row="A R14" incremental=9130 B=4609 reasons={"O1_only_old_h": 257, "actual_finish": 3840, "kind61": 256, "strict_support_overlap": 256}
APPEND_ROW row="A R15" incremental=10154 B=4865 reasons={"O1_only_old_h": 257, "actual_finish": 4096, "kind61": 256, "strict_support_overlap": 256}
APPEND_ROW row="A R16" incremental=10667 B=4865 reasons={"O1_only_old_h": 257, "actual_finish": 4096, "kind61": 256, "strict_support_overlap": 256}
APPEND_ROW row="A R17" incremental=3637 B=3225 reasons={"O1_only_old_h": 256, "actual_finish": 2713, "strict_support_overlap": 256}
APPEND_ROW row="A R18" incremental=512 B=341 reasons={"actual_finish": 341}
APPEND_ROW row="A R19" incremental=527 B=308 reasons={"O1_only_old_h": 1, "actual_finish": 307}
APPEND_ROW row="A R20" incremental=3120 B=1107 reasons={"actual_finish": 851, "kind61": 256}
APPEND_ROW row="A R21" incremental=10667 B=4353 reasons={"O1_only_old_h": 257, "actual_finish": 3584, "kind61": 256, "strict_support_overlap": 256}
APPEND_ROW row="A R22" incremental=10154 B=768 reasons={"actual_finish": 512, "strict_support_overlap": 256}
APPEND_WORK_WORST {"bound": 1024, "d": 1, "departures": [], "family": "exit_reuse_extreme_stamps", "label": "exit_reuse_extreme_stamps:0:0", "n": 2, "reason": "incremental", "route": "READY", "rows": 26842464257, "t": 2, "work": [549, 28, 0, 1, 11, 104, 0]}
APPEND_ROUTE PASS ordinary_B=0 mandatory_B=retained
APPEND_WORK PASS bound=128(d+t+1)ceil(log2(n+2))+8p r=0
TIMING elapsed_seconds=1712.243 load_start=(3.90625, 5.314453125, 6.52197265625) load_end=(13.4853515625, 13.46875, 11.1962890625)
```

</details>

<!-- fifth-summaries-end -->

<!-- fifth-interrupted-components -->
<details>
<summary>Completed GCC W component of an interrupted combined command</summary>

The strict GCC command was `python3 -B tests/test_pipeline_p6.py
--contract-waits --contract-accounting`. All 141 W outcome lines are identical
to the final clang inventory above. It completed W, then was interrupted at
the measured descriptor blocker before qualifying A. No complete combined
command exit-0 result is claimed.

```console
MUTANTS ids=96 variants=141 killed=138 survived=0 invalid=0 not_expressible=3
WM_RETAINED ids=96 variants=141 stored_rebuild_resume_project=PASS upstream_composition=separate elapsed_seconds=1399.271 load_start=(6.59765625, 6.05029296875, 6.88134765625) load_end=(20.287109375, 39.55322265625, 39.70947265625)
```

</details>

## Fifth-continuation final tree checks

The branch remains `agent/1007-pipeline-p6` at supplied
`26c8232c0a559070acadad26c95290646a2b0e62` before the wrapper commit.
`git diff --check` exits 0. The exact home-path grep command from the brief
prints 0. The pasted header diff against `7b2b4983` has only additions:
23/0 in `pure_accounting.h`, 24/0 in `pure_waits.h`. Neither header changed
in this continuation. Original W/A implementations, contracts, independent
answers, P0–P5 tests and every other excluded path have an empty current diff.
The owned-test artifact search finds no `.pyc`, `.o`, `.bin` or `.jsonl` files.

```console
$ git status --short
 M src/core/pure_life.c
 M tests/pipeline_p6/README.md
 M tests/pipeline_p6/adapter.c
 M tests/pipeline_p6/audited_coverage.py
 M tests/pipeline_p6/cases.py
 M tests/pipeline_p6/driver.c
 M tests/pipeline_p6/frontier.py
 M tests/pipeline_p6/mutants.py
 M tests/pipeline_p6/product_edits.py
 M tests/pipeline_p6/qualification_shapes.py
 M tests/pipeline_p6/random_append.py
 M tests/pipeline_p6/rig.py
 M tests/test_pipeline_p6.py
?? tests/pipeline_p6/catalog_scale.py
?? tests/pipeline_p6/contract_mutants.py
?? tests/pipeline_p6/contract_waits.c
?? tests/pipeline_p6/repros/exit_closes_pending_fragment.json
?? tests/pipeline_p6/repros/work_fragment_521.json

```

P2/P3 self-tests exit 0 as recorded above. The final P6 self-test also passes,
including per-replacement descriptor accounting. The required all/long
commands exit 1 before a corpus; no full jobs identity or long run is claimed.
The session started at 21:44:32 UTC on 2026-12-03 and stops at the measured
B descriptor failure within the 300-minute limit. The prescribed subject and
short PARTIAL body are in `.codex-commit-msg`; the wrapper performs the commit.
External scratch/build/log files are removed after copying this evidence.
No PR or push was opened or attempted.

<!-- fifth-evidence-end -->

## Fourth continuation record (historical)


The fourth continuation repairs the reduced O1-only-h comparison-audit overrun.
The exact raw merge previously cost O(raw records), although hook-3 failures can
produce neither public representation items Z nor provenance P. B now computes
and retains that exact pair's raw identity/direct diagnostics while already
consuming the complete input. Generation tokens cannot alias reused addresses;
no predecessor handle chain is retained. Empty-delta views preserve the raw
selection token and memo; any actual raw append invalidates it. The memo is
keyed by both the trusted raw selection and old h. Full numerical preservation
still walks the complete representations. Unrelated generation pairs retain
the exact raw-merge fallback. No preservation witness or numerical comparison
result is cached.

The 102-record shape has Z=9 and P=0 per generation. Its audit now costs 11/118,
including all seven representation-work counters. The text edit that restores
the raw merge costs 324/118 and 327/118 with identical complete independent W/A/F/B
objects; the detecting gate kills it. The two B traversals explicitly include
the raw comparison: 4,880/184,720 and 4,652/184,720 work, with 407 and 408 raw
visits. This is measured under clang with the strict sanitizer flags below.

Current command: `--horizon-work --controls RIG_ARGS`, clang, exit 0,
17.156 seconds, load 8.0625/7.5532/7.1831 → 7.8384/7.5264/7.1787.
All five live issue comments plus the two newer scope comments were fetched and
pasted in this execution transcript. The controlling scope remains Refs #1007,
comment 7245366437: "Unseen PostgreSQL builds: ship pre-verified build-id tables".

The full row coverage matrix, remaining qualification and `--all`/`--long`
remain unfinished. The following third-continuation account and measurements
are historical; they do not qualify the current tree.


## Third continuation implementation and evidence (historical)

B1 is fixed in the intersection rule: an empty half-open support intersects no
mask. B2 materializes equal base-backed view replacements before retiring the
virtual extension, so an empty-delta move after B survives the next overlay.
Eight input/schedule-only reviewer regressions are permanent JSON cases; a
ninth captures the dependent-source closure of an exit from a conflicted store.
Expected objects are calculated afresh by the independent references and B.

`--random-append` defaults to 600 histories with seed 202612026 and also runs
before `--append-diff`. Episodes are composed randomly, including zero calls,
retries, exact continuations, points, stores, hook-1/4 failures, raw 62/63,
snapshots, kind 61, overlaps, calls inside stores, exits, lagging Sc, empty
moves and gaps beyond 60 seconds. Every append compares complete replay,
window objects, live summaries/segments and preservation with fresh B and
the independent W/A/F references. Range replay compares exact typed bytes
against B, while a separate set closure over independently verified W/A
objects checks every selected original ID, endpoint and source dependency. Planted B1/B2
controls must produce their intended category/segment differences in generated
histories; merely replaying the pinned regressions does not qualify them.

The default corpus contains 5,438 transitions: 3,739 incremental and 1,699 B,
with zero numerical differences and zero ordinary B. Its corpus hash is
`b5bfa24c348fbee769ba51f09d0ac11e0224b79851b17b6dcdc7df4785399b74`;
its numerical hash is
`d955e8b9facc15b8bc41f2f4b39cdcbe882dbc51cb46b5129b1fc853e52c4123`.
The changed-object footprint keeps observation IDs and physical raw ordinals
in separate namespaces. Genuine unchanged supports contribute zero to t.

The blanket exit departure is removed. Ordinary exits resume W's retained
interruption state; W R19 still sends an active conflicted store and dependent
call sources to B. The changed-generation comparison permits a monotone new
exit and skips shared subtrees. Exit scale checks include a freshly calculated
four-object footprint and independent numerical geometry.

Append work is reduced by reusing already loaded AVL children and metadata,
ordered segment readers, durable same-row replacements, and the changed W
observation's immutable locator. Four charged cache pages per session file
avoid repeated descriptor reads; cached immutable reads leave the append
cursor alone. Index node inspections remain explicitly counted. The workspace
has fixed size independent of lifetime history.

Replay and comparison work retain the specified `3Z+8P+64` limit. The reduced
O1-only-h audit below fails that limit; the following passes have scoped corpus
and shape coverage. Mandatory
output iterations have a separate visible counter, checked to equal Z. No
index, provenance, filtered-item or descriptor work is excluded from the
seven representation-work counters. The 600-history corpus passes both gates:
worst replay 604/719, worst audit 545/696. At 100k/1M calls, base and COW replay
and full comparison also pass under both compilers. Numerically unchanged
replay-rescan and double-audit controls exceed the original limits and are
killed. The table below records their complete commands.

The expanded `--io-resources --limit-diagnostic` command exits 0 under both
compilers: 18,611 injections across all eight I/O kinds and 22 phases, including
ordinary-call and open-store exits at resume, compare, live and range.
Allocation/callback cancellation preserves the trusted complete representation
and live summary, with no candidate publication on failure. Exact fit/one byte
under and wide offsets pass. Clang takes 164.025 seconds, load
7.700/6.875/5.728 → 10.538/8.311/6.511; GCC takes 200.714 seconds, load
10.538/8.311/6.511 → 10.955/9.357/7.305. The clang allowance/used/request witness
is 9,913,510/9,827,719/85,792; GCC is 9,915,598/9,829,783/85,816. Cleanup is zero.

CONTROLLING SCOPE DECISION: Refs #1007, comment 7245366437:
"Unseen PostgreSQL builds: ship pre-verified build-id tables".
All five live issue comments were pasted in the execution transcript. Comment
7357412213 authorizes Decision 4 and Decisions 5–7. Checkpoint publication,
selection, framing and the checkpoint-wide witness remain outside P6.

## Retained implementation (including inherited foundation)

`pure_life.c` owns private, native session files. Immutable base tapes retain
original raw records and uint64 ordinals, complete W observations/provenance,
whole A supports/masks, genuine boundaries, distinct snapshot pairs, stamped
counts, segments, row catalogs and qualifications. Fixed-width AVL nodes and
metadata replacements are appended on disk; generations retain roots, not
resident history indexes or predecessor-handle chains. Generation manifests
include raw/ordinal/observation/change/eligibility/interruption roots and all
scalar control. The layout is not a restart format. Every file has a bounded,
charged page cache; automatic bounded traversal workspace is reserved explicitly.

Accounting append walks new records and W's changed-observation set. It uses the
original W-to-support/count reducer and original partition sweep/arithmetic.
COW primary/spatial/count indexes retain canonical ordering, original extents,
source links, genuine zero endpoints and dense public replay IDs. Persistent row
reference counts and snapshot adjacency multiplicities update catalogs and
whole-lifetime qualifications. An unchanged support/count is shared even when
its W provenance changes. A long fragment closure can revisit its changed
support; its interruption stamp has a retained lookup, so unchanged provenance
need not be scanned merely to find the closing barrier.

W retains both degrees of the complete same-start failure/outcome relation.
Only the maximal raw-start group can receive another ordered outcome; two hook
summaries retain the first failure, exact failure/user multiplicities and the
old uniquely matched call. A new user removes the old association and rewrites
its descriptor through the shared batch call reducer. Raw 62/63 remain original
A supports and first-store anchors. Raw-start disorder still takes B. Retry
identity, unknown-word restrictions, continuation triples, first raw-store
identity and latest-read agreement/barriers are retained. Store barriers are
processed before equal-stamp stores while episode effects keep sequence order.

Live accumulators share an immutable base catalog and persistent row overlays.
They retain exact occupation, final occupation, scheduler components, reason
multiplicities and observed/final counts. Trailing-window updates reclip leaving
pieces and replace changed evidence. Sc eligibility uses the crossed band,
separately from partition changes, including after an accounting append.
Unchanged refreshes retain cached state with zero evidence/provenance visits.
Numerical checkpoints append only new rows/nodes into the root's numerical file.

Public range replay fetches original intersecting supports/masks, endpoint groups
and referenced observations/raw anchors by indexed links. Consecutive tree walks
and retained metadata locators avoid repeated rank searches. Anchor-only source
membership remains meaningful: an ancient raw 62/63 anchor can participate in a
store conflict without geometrically overlapping that fragment.

Comparison skips exact shared immutable subtrees, checks changed partition cells
on the union of both segmentations, and checks changed counts/endpoints and
new raw records with original direct ordinals. Shared contexts must not retract
old finality. Other contexts and independent B roots use the full audit, which
walks sorted ordinal and metadata indexes. No preservation-witness heuristic is
implemented. Twenty-five branch/ancestor/reverse comparisons, including twelve
unpreserved pairs, agree with the explicit audit.

B remains complete, capped replacement using unchanged batch semantics. Actual
finish, every new kind 61, strict ownership overlap, raw-start disorder,
O1-only old-h movement/removal and dependencies outside the retained footprint
request B before candidate publication. LIMIT/OOM/IO/cancellation close private
candidates and preserve the trusted generation. Large external B, large finished
evaluation, 256 MiB replay and the replay tool remain excluded round-2 work.

## Commands and scoped qualification

Use Python 3.11 (`PYENV_VERSION=3.11.7`), `CC=clang` or the brief's gcc-16
executable, and:

```sh
CFLAGS='-std=c11 -Wall -Wextra -Werror -pedantic -fsanitize=address,undefined -fno-omit-frame-pointer'
```

Oracle commands receive the five values from the brief at runtime, never in
tracked files. In the command table, `RIG_ARGS` means these five arguments:

```sh
RIG_ARGS=(--checkpoint-reference "$CHECKPOINT_REFERENCE"
          --checkpoint-scenarios "$CHECKPOINT_SCENARIOS"
          --asof-reference "$ASOF_REFERENCE"
          --asof-answers "$ASOF_ANSWERS"
          --asof-scenarios "$ASOF_SCENARIOS")
```

Every selection prints elapsed time and load; elapsed time is never asserted.
Builds and session files use external temporary directories. No tolerance, retry,
expected-answer edit or baseline-image edit is used.

| Selection | Actual scope |
|---|---|
| `--random-append --controls` | Default 600 randomly composed histories plus permanent input/schedule regressions. Every append checks complete independent W/A/F/B replay, all window objects, live summaries/segments, range closure, routing, append work and replay/audit work. B1/B2/B3 must be found in generated histories; a slower record-write control must fail append work without changing numerical objects. |
| `--audit-coverage` | Twelve result-derived dependency classes and fourteen input-removal controls; complete independent/B objects and unchanged route/work gates. The separate full row matrix is selected with `--frontier-coverage`. |
| `--frontier-coverage` | All 35 corrected rows, each with normal/exception results and an input-removal control; 76 distinct histories and complete independent W/A/F/B objects. |
| `--frontier-edits` | The default random corpus plus independent supplemental histories; 35 distinct retained-rule text edits, complete typed target differences or mandatory routing failures, scoped per-request reach, successful execution and cleanup. This does not claim normal/exception/input-removal coverage for every row. |
| `--product-edits --controls` | The separate nineteen-product inventory, including full scale/resource controls. New native-field, window-subtraction and publication/heap-charge faults run through the same C driver and independent baseline. A complete inventory line prints only after all nineteen controls finish. |
| `--replay-audit --controls` | 100k/1M base/COW complete replay and full comparison audit; replay bound 3Z+8P+64 and audit bound 3Z+8P+3R+15I+4Q+64+J, visible output counter equal Z, numerical/B equality and two detecting rescan controls. |
| `--horizon-work --controls` | O1-only-h, 6,000 shuffled ignored raw records, and dense rebuilt/COW old-h pairs. Complete independent/B objects, raw/direct audit and replay bounds; quadratic raw walk, linear pair search and omitted-J controls fail their intended gates. Input removal preserves the specified objects. |
| `--exit-scale --controls` | Ordinary exits at 100k/1M, independent four-object footprint, complete B and live geometry, flat resident/candidate peak, logarithmic append/comparison and a full-comparison control. |
| `--step1 --generated 4096 --jobs 1` or `4` | All 95 W / 212 A anchors, complete prepared objects, range/repeated queries, generated histories and old/new original-API comparison. |
| `--append-diff --generated 4096 --jobs 1` or `4` | Sixteen classes, each 256 histories; complete retained/B/independent W/A, all boundary ±1/exterior windows, live summaries/segments, refresh, preservation/direct diagnostics, routing/work gates, finish and continuation after B. |
| `--append-diff --controls` | First runs the composed differential and planted B1/B2/work controls. Ordinary appends and ordinary exits forced to B must fail APPEND_ROUTE; nearest-failure matching must lose the intended old association after a second user; wrong F-count finality must alter only point-event F counts at t=h, with a feature-removal control. Successful complete objects and the intended difference are required before classifying a kill. |
| `--touching-scale --mask-scale --controls` | 100k/1M touching calls and alternating calls/masks, each with snapshots, independent complete live geometry, nonempty range/full replay equality against B, fixed-window visit/resource gates and detecting full-scan controls. |
| `--horizon-scale --loss-scale` | 100k/1M O1-only-h B and three successive store-loss Bs, null candidate before replacement, independent live geometry, complete B/range/replay, audit work and capped memory. |
| `--catalog-scale --controls` | 100k/1M distinct real rows, complete cumulative/trailing streamed JSON equality to an independent formula, complete W observations/provenance, cap/cleanup diagnostics and a detecting linear lookup control. |
| `--a-scale --controls` | 100k/1M calls, one append, complete batch and independent live answers, fixed-window project/range equality and visit bounds, flat resident/candidate peak, cached refresh, changed-block comparison and full-scan/repeated-work controls. Full replay/audit work is checked against its separate bound, with mandatory output counted separately. |
| `--sc-scale --controls` | After a real accounting append, Sc moves from 100 to 102 across only ancient `[99,101)`; complete fresh-B and independent geometry, d=0/t=1 work gate, whole-prefix control and lost-Sc-advance semantic control with input removal. |
| `--failure-scale --controls` | 100k/1M records in distinct failure groups with fixed live matching degree; exact changed-old-object footprint checked independently at 100 records; complete W, fresh-B windows and independent live geometry; d=1/t=5 and flat-memory gates, whole-prefix control. |
| `--old-new-append --generated 4096 --jobs 1` or `4` | Every canonical append prefix and its full boundary-window set through the four original APIs at the original baseline and current source; 19,628 byte-preserving fixtures. This is APPEND_PREFIXES, not union=ALL. |
| `--closure-scale --controls` | 100k/1M same-stamp same-word sources, one hook-4 closure; complete representation, original ordered provenance and both live windows equal B; independent complete live geometry; d=1/t=6 work and flat-memory gates, whole-prefix control. |
| `--step2 --controls` | 100k/1M base project/range and unchanged/W-advanced caches; full-scan and full-history-summary edits must execute numerically unchanged and fail resource gates. |
| `--w-scale --controls` | 100k/1M same-word W provenance, bounded append, complete replay and flat memory; repeated prefix, resident-index and null-waits-sink traversal controls. Both base and incremental null-sink calls require zero observation/provenance work. Independent batch-oracle loops in the replay sink are excluded from candidate work. |
| `--io-resources --limit-diagnostic` | Every reached file operation in 42 B/resume/project/range/close/compare phases: original 22 plus touching calls, masks/snapshots, catalog growth, O1-only-h B and store-loss B in append/compare/live/range operations. All reached allocation/callback/IO/cancellation failures preserve complete trusted replay and live summaries and clean private state. Exact fit/one-under and wide offsets remain. |
| `--resource-foundation` | Existing four rebuilding/querying allocation/callback witnesses with exact fit and cleanup. |
| `--range-evidence --controls` | Complete range items and ancient raw-anchor evidence at ordinary and 41-bit ordinals; lost-anchor link control. |
| `--compare --w-resume --life-context` | Pinned local diagnostics, W/store schedules and empty-delta W/Sc movement, with complete independent/B equality. |
| `--rig-rebuild --rig-stream` | All 25 P0 classes / 19 pinned witnesses through real C W/A; actual 1/7/64/4096 byte chunks. Candidate transport retains source bytes and rebuilds numerical roots; it is not incremental coordinator qualification. |
| `--live --live-all-windows` | All available external windows, complete independent live summaries/segments and warm-cache checks. |
| `--self-test` | Shared production kill-decision and exact typed-comparator controls reject survivors, crashes, refusals, unreached/wrong-request and unrelated differences. |

<!-- current-evidence-begin -->
## Third continuation command evidence

Each row expands to `PYENV_VERSION=3.11.7 CC=<compiler> CFLAGS=<strict
sanitizer flags above> python3 -B tests/test_pipeline_p6.py <selection>`.
`RIG_ARGS` means the five runtime locations above. These completed commands
exit 0; loads are rounded here, with original values in the execution transcript.
The two frontier commands used 43/44 supplemental histories respectively;
the later GCC product command also verifies all 44 supplemental histories.

| Compiler | Selection | Seconds | Load start → end | Exit |
|---|---|---:|---|---:|
| clang | `--append-diff --controls --generated 4096 --jobs 4 RIG_ARGS` | 364.153 | 3.854/4.374/5.537 → 7.883/6.271/6.024 | 0 |
| gcc-16 | `--step1 --append-diff --controls --generated 4096 --jobs 1 RIG_ARGS` | 1469.859 | 5.500/5.859/5.879 → 8.680/7.797/7.154 | 0 |
| clang | `--frontier-edits RIG_ARGS` | 659.261 | 6.623/8.531/8.708 → 5.873/6.503/7.572 | 0 |
| gcc-16 | `--frontier-edits RIG_ARGS` | 1636.327 | 7.102/7.572/7.254 → 8.322/9.346/8.991 | 0 |
| clang | `--product-edits --controls RIG_ARGS` | 1052.173 | 9.620/9.479/8.751 → 6.983/7.727/8.270 | 0 |
| gcc-16 | `--product-edits --controls --io-resources --limit-diagnostic RIG_ARGS` | 1194.792 | 7.613/8.705/8.769 → 4.908/4.560/5.961 | 0 |
| clang | `--replay-audit --exit-scale --controls` | 395.228 | 6.169/5.756/7.102 → 7.283/6.587/6.945 | 0 |
| gcc-16 | `--replay-audit --exit-scale --controls` | 340.022 | 4.816/5.953/6.676 → 5.064/4.683/5.754 | 0 |
| clang | `--io-resources --limit-diagnostic` | 88.474 | 4.812/5.018/7.073 → 7.475/5.892/7.205 | 0 |
| clang | `--failure-scale --closure-scale --io-resources --limit-diagnostic --resource-foundation --controls` | 287.563 | 3.499/4.288/5.919 → 3.640/4.318/5.510 | 0 |
| gcc-16 | `--failure-scale --closure-scale --io-resources --limit-diagnostic --resource-foundation --controls RIG_ARGS` | 438.170 | 4.165/3.897/4.521 → 9.138/7.455/6.029 | 0 |

```console
APPEND_REGRESSIONS packets=9 kinds={"B1":6,"B2":2,"EXIT_CONFLICT":1} differences=0
RANDOM_APPEND histories=600 seed=202612026 transitions=5438 differences=0 READY=3739 NEEDS_BATCH=1699
RANDOM_DEFECT_CONTROL B1 KILLED assertion=completed_waits_category witness=random:202612026:94:10 execution=OK
RANDOM_DEFECT_CONTROL B2 KILLED assertion=extended_segment_end witness=random:202612026:33:5 execution=OK
CONTROL-append-write-fragments KILLED assertion=APPEND_WORK witness=random:202612026:521:2 work=2713 bound=2688 complete_objects=equal
RANDOM_APPEND_WORK PASS bound=128(d+t+1)ceil(log2(n+2))+8p
RANDOM_FULL_REPLAY_AUDIT PASS bound=3Z+8P+64
APPEND_BATCH histories=4096 transitions=15532 differences=0 READY=10667 NEEDS_BATCH=4865
APPEND_WORK PASS bound=128(d+t+1)ceil(log2(n+2))+8p r=0
FRONTIER_MUTANTS killed=35 survived=0 invalid=0
PRODUCT_MUTANTS killed=18 survived=0 invalid=0
FULL_REPLAY PASS generations=base,COW bound=3Z+8P+64
FULL_AUDIT PASS bound=3Z+8P+64 comparison=equal
CONTROL-full-replay-rescan KILLED assertion=FULL_REPLAY complete_representation_fingerprints_and_numerics=equal
CONTROL-full-audit-rescan KILLED assertion=FULL_AUDIT complete_representation_fingerprints_and_numerics=equal
EXIT_INCREMENTAL PASS records=100k,1M append_and_comparison=bounded fresh_B_and_independent_geometry=equal footprint=4 resident=flat
CONTROL-exit-full-comparison KILLED assertion=CHANGED_BLOCKS
CLOSURE_FULL_REPLAY_AUDIT PASS bound=3Z+8P+64
FAILURE_GROUPS_APPEND PASS 100k_and_1M_records complete_W_and_batch_windows=equal independent_geometry=equal d=1 t=5
RESOURCE_FOUNDATION witnesses=4 injections=26586 cleanup=PASS
```

The 4,096-history append hash is
`033f91d58fe197488c2b18921e000a1fd1d859eaabe2c56804cf4d147a94e83d`;
384 complete incremental continuations after B are checked. Ordinary exits
account for the changed route totals relative to the historical table.
At 100k/1M calls, replay work is 1,617,069/16,170,438 for B and
2,524,155/25,236,086 for COW (bounds 3,500,120/35,000,120 for COW).
Audit work is 3,915,669/39,152,934 (bounds 7,000,141/70,000,141).
The replay-rescan edit reaches 5,848,302/58,472,054 and the audit-rescan
edit reaches 7,831,338/78,305,867 without changing numerical answers.
Output counters equal Z in every measured generation.

The eighteen product controls have separately checked intended assertions:
full-scan range, resident index, subtraction of published answers, stale
accumulator, WINDOW_CUT, F-count finality, null waits sink, full-history summary,
whole-prefix replay, lost Sc movement, nearest failure matching, ancient anchor,
stale closed fragment, retained old h, stale count/cause after B, query-limited
comparison, partial publication and uncharged buffer. The last two run through
1,096 publication-failure probes and two independent live heap observations.
Normal charged workspace equals 1,057/262,177 bytes; its faulty heap edit
charges only 33 bytes while allocating the missing buffer. Cleanup is zero.
No crash, refusal, missing marker or unrelated difference counts as a kill.

The unmodified P2/P3 `--mutants-only` commands also exit 0 under clang's
default strict flags (without the extra sanitizers): 41.233/37.841 seconds,
loads 10.669/9.771/8.353 → 13.158/10.598/8.731 and
13.158/10.598/8.731 → 11.327/10.407/8.736. P2 kills 138/141 alternatives
with three documented not-expressible alternatives; P3 kills 169/170 with one
not expressed. Their existing batch entry points do not qualify all retained
contract alternatives.
<!-- current-evidence-end -->

<!-- latest-evidence-begin -->
## Final additional scoped checks

These commands use the same strict sanitizer environment and runtime rig
arguments. Process times include Python startup; the transcript also has the
CLI timing and unrounded loads. Only completed exit-0 commands appear here.

| Compiler | Selection | Seconds | Load start → end | Exit |
|---|---|---:|---|---:|
| clang | `--random-append --controls --audit-coverage RIG_ARGS` | 388.191 | 9.623/7.752/6.193 → 7.996/8.684/7.299 | 0 |
| gcc-16 | `--random-append --controls RIG_ARGS` | 486.537 | 7.724/6.894/5.741 → 7.916/8.655/7.297 | 0 |
| clang | `--audit-coverage RIG_ARGS` | 11.105 | 6.944/8.249/7.221 → 6.959/8.208/7.218 | 0 |
| gcc-16 | `--audit-coverage RIG_ARGS` | 27.284 | 6.959/8.208/7.218 → 6.504/7.997/7.170 | 0 |
| clang | `--io-resources --limit-diagnostic RIG_ARGS` | 164.159 | 7.700/6.875/5.728 → 10.538/8.311/6.511 | 0 |
| gcc-16 | `--io-resources --limit-diagnostic RIG_ARGS` | 200.844 | 10.538/8.311/6.511 → 10.955/9.357/7.305 | 0 |
| clang | `--step1 --append-diff --generated 4096 --jobs 1 RIG_ARGS` | 1328.794 | 6.138/4.574/4.705 → 7.947/7.921/7.478 | 0 |
| gcc-16 | `--step1 --append-diff --generated 4096 --jobs 4 RIG_ARGS` | 686.539 | 7.947/7.921/7.478 → 10.097/9.900/8.760 | 0 |
| clang | `--compare --w-resume --life-context --live --live-all-windows --range-evidence --controls --rig-rebuild --rig-stream RIG_ARGS` | 710.670 | 6.548/8.031/7.177 → 6.855/7.695/7.504 | 0 |
| gcc-16 | `--compare --w-resume --life-context --live --live-all-windows --range-evidence --controls --rig-rebuild --rig-stream RIG_ARGS` | 737.214 | 6.855/7.695/7.504 → 5.743/7.300/7.874 | 0 |

```console
RANDOM_RANGE_REFERENCE PASS transitions=5438 selection=independent_W_A_objects values=exact_fresh_B_bytes
RANDOM_RANGE_CONTROL KILLED assertion=independent_dependency_closure witness=random:202612026:10:0 execution=OK complete_W_A_and_figures=equal shared_B_omission=true
AUDIT_COVERAGE classes=12 input_removal_controls=14 complete_objects=equal append_and_replay_work=PASS
FRONTIER_COVERAGE PARTIAL all_35_normal_exception_and_removal_rows=not_complete
IO_RESOURCE injections=18611 kinds=8 cleanup=PASS candidate_publication=none_on_failure
```

The range check also reconstructs support and mask provenance independently
from reference W observations and original physical raw records, including
41-bit origins. Its control removes an anchor from both incremental and B
range replay: exact candidate/B range bytes remain equal, but the independent
selection fails. Full W/A and all numerical objects stay unchanged.

The audited classes test these concrete dependencies; they do not establish
all rows' complete normal/exception/removal matrix:

| Class | Result evidence and exception / removal |
|---|---|
| Kind 61 at h | Known-start protected class changes; unknown-start disposition remains preserved; remove kind 61 in each case. |
| O1-only old h | Transient split disappears from a merged evidence segment; remove the horizon-driving hook. |
| Ancient anchor | Raw 62/63 changes a disjoint old support through source membership; same-word exception; remove the anchor. |
| Overlap | Same-batch uncertainty can preserve old final results; cross-cut overlap retracts a final class; remove the second call. |
| Failure multiplicity | Second at-h outcome invalidates the old unique association without an unrelated direct refusal; remove that outcome. |
| Zero support / mask | Empty completion counts inside an open mask; positive support is unattributed; remove completion and mask separately. |
| B view extension | Empty W move after kind-61 B survives the next overlay; removing that move leaves the same complete segment. |
| Snapshot pairs | New unequal endpoint at old h adds a conflict and its exact direct ordinal, while preservation stays true; duplicate pair preserves both; remove the conflicting record. |
| Point finality | Real point at h is observed but not final, then becomes final after h moves; empty call remains a completion; remove the point. |
| Exit disposition | Open-store exit is incremental and retains its interruption stamp after silent W movement; observed closure completes; remove exit. |
| Retry episode | Multiple appends retain the first episode and exact retry sources; removing retry signals yields distinct episodes. |
| Bounded continuation | Exact triple annotates the original bounded call without inventing a return; different word creates a separate point; remove retry. |

A development-only snapshot assertion initially expected preservation to be
false. The independent F reference also returned true: no scheduler split
ending exactly at h had been published. The corrected test checks the actual
R06 endpoint-pair diagnostic separately from preservation, and passes under
both compilers. No independent expected answer or tolerance changed.

Production syntax checks without test instrumentation exit 0 under clang/GCC
with `-std=c11 -Wall -Wextra -Werror -pedantic -fsyntax-only` on the three owned
core C translation units: 0.148/0.216 seconds, load 9.623/7.752/6.193.
The P6/P2/P3 `--self-test` selections also exit 0, taking
0.184/29.165/14.986 seconds with loads
9.623/7.752/6.193 → 9.623/7.752/6.193,
9.623/7.752/6.193 → 9.728/7.951/6.317, and
9.728/7.951/6.317 → 9.794/8.050/6.381 respectively.
<!-- latest-evidence-end -->

<!-- scoped-identity-begin -->
## Scoped rebuild and append identity

The final strict clang jobs-1 command and GCC jobs-4 command both select
`--step1 --append-diff --generated 4096 RIG_ARGS`; their times/loads are in
the additional-check table. They agree with the earlier completed GCC jobs-1
and clang jobs-4 append commands on these actual summary lines:

```console
LIFE anchors_W=95 anchors_A=212 differences=0
LIFE_REBUILD histories=4096 differences=0 hash=84f22e4b318b51e9c7d17f03c853a0c78ac625ae98a7e2e3485fdc42d72b8286
OLD_NEW union=STEP1 fixtures=4281 differences=0 hash=c426990b3fb7bb18f5af406a37fb3e6b12b1102bff1ec878258eefb38bcdba8f
APPEND_BATCH histories=4096 transitions=15532 differences=0 hash=033f91d58fe197488c2b18921e000a1fd1d859eaabe2c56804cf4d147a94e83d READY=10667 NEEDS_BATCH=4865
APPEND_FULL_REPLAY_AUDIT PASS transitions=15532 bound=3Z+8P+64
B_REPLACE_RESUME PASS transitions=384 complete_objects_and_live=equal
APPEND_ROUTE PASS ordinary_B=0 mandatory_B=retained
APPEND_WORK PASS bound=128(d+t+1)ceil(log2(n+2))+8p r=0
```

This is scoped append/rebuild identity, not `OLD_NEW union=ALL` or full
`--all`/`--long` identity. Clang jobs-4's earlier append command did not select
step 1, so that row establishes append identity only.
<!-- scoped-identity-end -->

<!-- broad-evidence-begin -->
## Final rig and live-window checks

The completed combined selections in the additional-check table pass under
both compilers. All eight summary lines below are identical across compilers;
`RIG_STREAM` retains rebuilding scope and is not P7 coordinator qualification.

```console
RANGE_EVIDENCE queries=16 ancient_supports=6 differences=0 hash=3def06da33b38effaec6c5aca68921df896eae74623852212bd31bee2885238c
LOCAL_COMPARE fixtures_loaded=24 fixtures_reached=15 pairs=34 differences=0 hash=965265feae769316aff21c6f7166498f810ac97ed4050e8f9db0cc2683fd9d81
RIG_REBUILD classes=25 fixed_loaded=19 histories=3086 responses=22205 derived_responses=15812 classes_with_numerics=25 candidate=REAL_WA differences=0 hash=3cf6808375569d16482e2d32724610b13821445394feab9ee98a7527fd4c1e0e scope=rebuild
RIG_STREAM classes=25 fixed_loaded=19 responses=2290 candidate=REAL_WA differences=0 hash=d86d931702e51cb34df302700939c1a5bc84b75408156c83aaf480af8cda2e26 chunks=[1, 7, 64, 4096] scope=byte_protocol_and_rebuild
W_RESUME histories=244 transitions=1516 ready=1204 batch=312 differences=0 hash=a436dfbb8d92252bb53c32beab8b65148efdccefc0700ff29e3a1f15aaa83cc2 scope=partial_W
LIVE_NUMERICS fixtures_loaded=606 malformed_skipped=1 queries=170690 differences=0 hash=aaa0a96a4fc6bd679ab3baf3800d002e71bb881097380d89b8b7a3ac667f7c0f scope=rebuild_and_unchanged_resume windows=all
LIVE_REACHED {"cached": 3564, "cause:NO_RECORD_SINCE_H": 21239, "cause:OPEN_STORE_FRAGMENT": 2962, "cause:end_bounded": 9, "cause:end_unobserved": 2620, "cause:ownership_conflict": 4733, "cause:start_unknown": 1402, "class:named_wait": 7841, "class:outside_wait": 20193, "class:ownership_not_established": 8764, "class:pending": 24201, "class:unclassified_kernel_call": 2, "class:uncovered": 3269, "final": 40063, "reason:ASOF_HORIZON": 41210, "reason:ASOF_PENDING": 24201, "reason:ASOF_SPLIT_NOT_CHECKED": 23803, "reason:MISSING_SNAPSHOT": 31895, "reason:OFFCPU_EXCEEDS_SEGMENT": 2, "reason:OWNERSHIP_NOT_ESTABLISHED": 11726, "reason:SNAPSHOT_CONFLICT": 22, "reason:TOTAL_REGRESSION": 2, "reason:UNCOVERED": 3269, "reason:WINDOW_CUT": 43464, "segment": 64270, "split": 5379}
LIFE_CONTEXT histories=3436 transitions=20616 routes={'READY': 20616} differences=0 hash=ef53827a5390cdf155ed4603d1a4b7ce18a4199e48c7d5c304fc7432ecb9e76d scope=empty_delta_W_and_Sc_movement
```
<!-- broad-evidence-end -->

## Historical continuation results before this session

The execution transcript contains the exact commands, unrounded loads and exits.
The following command selections use `python3 -B tests/test_pipeline_p6.py` with
the strict flags above and `RIG_ARGS` where applicable. Each completed scoped
command below exits 0; unmet full gates are listed separately.

- `LIFE anchors_W=95 anchors_A=212 differences=0`.
- `LIFE_REBUILD histories=4096 differences=0 hash=84f22e4b318b51e9c7d17f03c853a0c78ac625ae98a7e2e3485fdc42d72b8286`.
- `OLD_NEW union=STEP1 fixtures=4281 differences=0 hash=c426990b3fb7bb18f5af406a37fb3e6b12b1102bff1ec878258eefb38bcdba8f`; this does not establish union=ALL.
- `APPEND_BATCH histories=4096 transitions=15532 differences=0 hash=033f91d58fe197488c2b18921e000a1fd1d859eaabe2c56804cf4d147a94e83d routes={'READY': 10155, 'NEEDS_BATCH': 5377}`.
- `OLD_NEW union=APPEND_PREFIXES histories=4096 fixtures=19628 differences=0 hash=f650e9324decda56c0f93c10a2896fd409e06b6bb1d6a8186b1d6d062e41031d`.
- `B_REPLACE_RESUME PASS transitions=555 complete_objects_and_live=equal`.
- `APPEND_ROUTE PASS ordinary_B=0 mandatory_B=retained`.
- `APPEND_WORK PASS bound=128(d+t+1)ceil(log2(n+2))+8p r=0`.
- Worst append: work 1,011 against 1,024; d=1, t=2, n=2, p=0 (extreme-stamp exit/reuse class).
- Forced-B control: `CONTROL_FAIL: APPEND_ROUTE ordinary append took B: calls:0:0 reason=CONTROL_forced_ordinary_B`.
- `PRODUCT-nearest-failure-match KILLED assertion=MATCH_MULTIPLICITY complete_batch_and_numeric=equal old_call_sources=[2]->[1,2]`.
- `LOCAL_COMPARE fixtures_loaded=24 fixtures_reached=15 pairs=34 differences=0 hash=965265feae769316aff21c6f7166498f810ac97ed4050e8f9db0cc2683fd9d81`.
- `RIG_REBUILD classes=25 fixed_loaded=19 histories=3086 responses=22205 derived_responses=15812 classes_with_numerics=25 candidate=REAL_WA differences=0 hash=3cf6808375569d16482e2d32724610b13821445394feab9ee98a7527fd4c1e0e`.
- `RIG_STREAM classes=25 fixed_loaded=19 responses=2290 candidate=REAL_WA differences=0 hash=d86d931702e51cb34df302700939c1a5bc84b75408156c83aaf480af8cda2e26`.
- `LIVE_NUMERICS fixtures_loaded=606 malformed_skipped=1 queries=170690 differences=0 hash=aaa0a96a4fc6bd679ab3baf3800d002e71bb881097380d89b8b7a3ac667f7c0f`.
- `LIFE_CONTEXT histories=3436 transitions=20616 routes={'READY': 20616} differences=0 hash=ef53827a5390cdf155ed4603d1a4b7ce18a4199e48c7d5c304fc7432ecb9e76d`.
- `IO_RESOURCE injections=14190 kinds=8 cleanup=PASS candidate_publication=none_on_failure` under both compilers. All fourteen phases check complete trusted representation and live summary after each failure. Wide-offset replay uses offset 4,295,032,832 and 41-bit physical ordinals.
- `RESOURCE_FOUNDATION witnesses=4 injections=26586 cleanup=PASS scope=rebuild_project_replay_allocations_and_adapter_callbacks` under clang.
- `LIMIT_DIAGNOSTIC PASS`: clang limit=2,984,166, used=2,904,831, requested=79,336; gcc limit=2,986,254, used=2,906,895, requested=79,360; exact fit succeeds, one-under refuses and cleanup is zero.
- P2 self-test and P3 self-test both print `SELF_TEST PASS`. P6 prints `SELF_TEST PASS scope=production_counter_decisions_and_typed_comparator`.
- Requalified unchanged batch-path mutants: W 96 IDs / 141 variants, 138 semantic kills and 3 documented not-expressible cases; A 91 IDs / 170 alternatives, 169 semantic kills and 1 documented not-expressed case, plus its existing 11 product edits. These runs use the legacy drivers' default strict flags, without the additional sanitizer flags above. They are batch-path requalifications, not completion of the 35 retained-frontier edits.

Nine of the specified eighteen product edits have scoped detecting controls:
whole-prefix replay, lost anchor link, nearest failure match, lost Sc advance,
full-scan range cursor, resident index, full-history cumulative summary, null
waits-sink observation traversal and wrong F-count finality. The F-count edit
changes only cumulative/trailing global and named-row final point-event counts;
all observed counts, complete prepared/B objects, direct query answers and
segments remain equal. Removing the point-count feature makes its marker false
and restores complete equality. Sc has a separate input-removal control.
The remaining nine are stale closed fragment, retained old h, stale count/cause
after B, query-limited comparison, partial-generation publication, uncharged
buffer, subtraction of published answers, stale-generation accumulator and
omitted WINDOW_CUT. Additional routing/comparison/prefix controls are not counted
as new entries in that eighteen-edit inventory.

The first brief's steps have this scope: step 1's rebuild objects/anchors and
original-API STEP1 union pass; step 2's indexed project/range and detecting
full-scan control pass; steps 3–4 now have retained accounting append, complete
prefix equality and numerical/flat-memory witnesses. Their exhaustive frontier
and resource qualification is incomplete, and explicit full replay/audit cost
is red. Step 5's real W/A rig rebuild/stream paths pass, while its exhaustive
FRONTIER coverage is pending. Step 6 remains partial as itemized below.

Representative clang counters (all seven components are summed for work):

| Quantity | 100k | 1M | Bound / property |
|---|---:|---:|---|
| A append work | 8,809 | 10,362 | 13,056 / 15,360; d=1,t=4,p=0 |
| Changed-block comparison work | 3,423 | 4,533 | 13,056 / 15,360; two metadata and two raw visits at both sizes |
| A fixed-window project data visits | 64 | 64 | Equal; includes reused query work |
| A public range data visits | 102 | 102 | Equal; seek-growth and production range bounds pass |
| Warm cumulative+trailing work | 230 | 230 | Zero evidence, sources, observations, raw and I/O visits |
| Ancient Sc-band work | 977 | 1,133 | 4,352 / 5,120; d=0,t=1 |
| Long closure work | 1,757 | 1,843 | 17,408 / 20,480; d=1,t=6,p=0 |
| Long closure retained / candidate peak bytes | 1,515,244 / 1,528,324 | same | Source cardinality increases tenfold; charges stay flat |
| Distinct failure-group append work | 7,904 | 9,440 | 15,232 / 17,920; d=1,t=5,p=0 |
| Distinct failure-group retained / candidate peak bytes | 1,514,796 / 1,519,156 | same | Historical groups grow; live matching degree and rows stay fixed |
| Null waits sink | all seven counters zero | same | Both base and incrementally retained generations |

Historical measurement before the third continuation: full replay/audit did not meet its separate budget, even after replacing
repeated searches with ordered walks:

| Cost | 100k measured / bound | 1M measured / bound |
|---|---:|---:|
| Base full A replay | 6,211,162 / 3,500,085 | 62,111,082 / 35,000,085 |
| COW full A replay | 10,127,466 / 3,500,120 | 101,300,702 / 35,000,120 |
| Full comparison audit | 11,832,565 / 7,000,141 | 118,317,939 / 70,000,141 |

These historical failing measurements are superseded by the third-continuation work above. The budget is unchanged; the full round qualification remains incomplete.
The large append, range, cached-refresh, Sc and closure gates have their own
specified footprints and detecting controls.

## Historical incremental versus B evidence

The following tables are generated from the 4,096-history append differential.
B reasons are first reported preflight reasons; every such reason must also be
present in the independently derived departure set. Every history's actual
finish uses B. Class histories therefore include B even when every live append
is incremental. Historical overlap alone does not force future disjoint updates
to B after replacement.

| Class | Incremental | B | Ordinary B | Reasons |
|---|---:|---:|---:|---|
| calls | 512 | 256 | 0 | actual_finish=256 |
| points | 512 | 256 | 0 | actual_finish=256 |
| retries | 598 | 256 | 0 | actual_finish=256 |
| continuation_triples | 512 | 256 | 0 | actual_finish=256 |
| failure_multiplicities | 510 | 257 | 0 | O1_only_old_h=1, actual_finish=256 |
| latest_read_ties | 512 | 256 | 0 | actual_finish=256 |
| same_word_provenance | 1024 | 256 | 0 | actual_finish=256 |
| store_closure_at_h | 512 | 512 | 0 | actual_finish=256, kind61=256 |
| hook4_closures | 854 | 256 | 0 | actual_finish=256 |
| non_hook4_horizons | 768 | 512 | 0 | O1_only_old_h=256, actual_finish=256 |
| raw_anchors | 768 | 256 | 0 | actual_finish=256 |
| overlaps | 256 | 512 | 0 | actual_finish=256, strict_support_overlap=256 |
| masks_67 | 512 | 512 | 0 | actual_finish=256, exit_dependency=256 |
| snapshot_ambiguity | 512 | 256 | 0 | actual_finish=256 |
| silent_context_changes | 1024 | 256 | 0 | actual_finish=256 |
| exit_reuse_extreme_stamps | 769 | 512 | 0 | actual_finish=256, exit_dependency=256 |

Markers below show reached append paths and B replacements. They do not replace
normal/exception witnesses, feature-removal controls or frontier mutant kills.

| Corrected row | Incremental | B | Reasons |
|---|---:|---:|---|
| W R06 | 3550 | 0 | — |
| W R07 | 665 | 0 | — |
| W R08 | 202 | 0 | — |
| W R09 | 304 | 0 | — |
| W R10 | 0 | 4096 | actual_finish=4096 |
| W R11 | 640 | 0 | — |
| W R12 | 640 | 0 | — |
| W R13 | 768 | 0 | — |
| W R14 | 768 | 0 | — |
| W R15 | 3498 | 0 | — |
| W R16 | 1194 | 0 | — |
| W R17 | 256 | 0 | — |
| W R18 | 0 | 256 | kind61=256 |
| W R19 | 0 | 256 | strict_support_overlap=256 |
| W R20 | 0 | 256 | strict_support_overlap=256 |
| W R21 | 9642 | 5377 | O1_only_old_h=257, actual_finish=4096, exit_dependency=512, kind61=256, strict_support_overlap=256 |
| W R22 | 10155 | 4608 | actual_finish=4096, kind61=256, strict_support_overlap=256 |
| A R05 | 9642 | 5377 | O1_only_old_h=257, actual_finish=4096, exit_dependency=512, kind61=256, strict_support_overlap=256 |
| A R06 | 10155 | 5377 | O1_only_old_h=257, actual_finish=4096, exit_dependency=512, kind61=256, strict_support_overlap=256 |
| A R07 | 7762 | 5121 | O1_only_old_h=257, actual_finish=3840, exit_dependency=512, kind61=256, strict_support_overlap=256 |
| A R08 | 342 | 768 | actual_finish=512, kind61=256 |
| A R09 | 8618 | 5121 | O1_only_old_h=257, actual_finish=3840, exit_dependency=512, kind61=256, strict_support_overlap=256 |
| A R10 | 8618 | 5121 | O1_only_old_h=257, actual_finish=3840, exit_dependency=512, kind61=256, strict_support_overlap=256 |
| A R11 | 7934 | 5121 | O1_only_old_h=257, actual_finish=3840, exit_dependency=512, kind61=256, strict_support_overlap=256 |
| A R12 | 10155 | 1281 | O1_only_old_h=257, exit_dependency=512, kind61=256, strict_support_overlap=256 |
| A R13 | 7934 | 5377 | O1_only_old_h=257, actual_finish=4096, exit_dependency=512, kind61=256, strict_support_overlap=256 |
| A R14 | 8618 | 5121 | O1_only_old_h=257, actual_finish=3840, exit_dependency=512, kind61=256, strict_support_overlap=256 |
| A R15 | 9642 | 5377 | O1_only_old_h=257, actual_finish=4096, exit_dependency=512, kind61=256, strict_support_overlap=256 |
| A R16 | 10155 | 5377 | O1_only_old_h=257, actual_finish=4096, exit_dependency=512, kind61=256, strict_support_overlap=256 |
| A R17 | 3637 | 3481 | O1_only_old_h=256, actual_finish=2713, exit_dependency=256, strict_support_overlap=256 |
| A R18 | 512 | 426 | actual_finish=341, exit_dependency=85 |
| A R19 | 527 | 308 | O1_only_old_h=1, actual_finish=307 |
| A R20 | 3120 | 1107 | actual_finish=851, kind61=256 |
| A R21 | 10155 | 4865 | O1_only_old_h=257, actual_finish=3584, exit_dependency=512, kind61=256, strict_support_overlap=256 |
| A R22 | 9642 | 768 | actual_finish=512, strict_support_overlap=256 |

## Corrected frontier implementation map

All paths below are in `src/core/pure_life.c`, with the shared W/A reducers
in `pure_waits.c` and `pure_accounting.c`. The table maps the corrected rules;
its edit inventory is separate from the passing result-derived normal,
exception and input-removal matrix reported above. Source-membership includes original
raw 62/63 anchors even without geometric overlap. K/S admission precedes P6.

| Row | Serving state or exact B dependency | Text edit |
|---|---|---|
| [W R06](../../src/core/pure_life.c#L5224) | resume_record; shared W retained call descriptor | `zero-call-is-point` |
| [W R07](../../src/core/pure_life.c#L5185) | retain_failures and invalidate_failure_call; full multiplicities and old users | `retain-unique-failure-after-second-user` |
| [W R08](../../src/core/pure_life.c#L1811) | retain_reads and raw 62/63 supports; original first-store anchors | `discard-raw-read-anchor` |
| [W R09](../../src/core/pure_life.c#L5039) | resume_record and narrow_continuation; bounded ends stay unobserved | `tighten-bounded-end-to-entry` |
| [W R10](../../src/core/pure_life.c#L1720) | actual_finish B and waits_emit; actual stop never supplies an observed return | `stop-is-observed-return` |
| [W R11](../../src/core/pure_life.c#L1764) | retain_sequence and retained pending_episode identity | `forget-retained-episode-identity` |
| [W R12](../../src/core/pure_life.c#L5029) | annotate_observation; retained pending id, armed state and source tree | `discard-retry-source` |
| [W R13](../../src/core/pure_life.c#L1759) | record_transparent and nearest nontransparent predecessor/retry_target | `ignore-transparent-predecessor` |
| [W R14](../../src/core/pure_life.c#L5039) | narrow_continuation and deferred last_two positive-sequence records | `approximate-continuation-word` |
| [W R15](../../src/core/pure_life.c#L5109) | resume_store; latest eligible read agreement/barriers and unbounded-age anchor sources | `discard-first-store-anchor` |
| [W R16](../../src/core/pure_life.c#L5086) | close_store; complete pending support; every new kind 61 still requires B | `discard-closing-store-source` |
| [W R17](../../src/core/pure_life.c#L5048) | interrupt_fragment and interruption_root; ordinary exits resume, conflicted-store dependencies use W R19 B | `ignore-exit-interruption` |
| [W R18](../../src/core/pure_life.c#L5371) | kind61 B; includes the whole fragment closed by a store at old h and cells below h | `skip-kind61-batch-dependency` |
| [W R19](../../src/core/pure_life.c#L5371) | preflight original support/active-store conflicts B; includes raw 62/63 first-store anchor membership | `ignore-open-store-overlap` |
| [W R20](../../src/core/pure_life.c#L5371) | preflight overlap/loss B; symmetric qualification comes from the complete B output | `omit-symmetric-overlap-qualification` |
| [W R21](../../src/core/pure_life.c#L5224) | resume_record and cow_resume kind effects; kind 67 reaches A without a W observation | `ignore-accounting-only-67` |
| [W R22](../../src/core/pure_life.c#L2150) | pgwt_life_resume stop/context movement; actual finish B | `freeze-silent-stop-view` |
| [A R05](../../src/core/pure_life.c#L3340) | cow_item LIFE metadata and native envelope/view extension | `freeze-envelope-end` |
| [A R06](../../src/core/pure_life.c#L2638) | pgwt_life_project/live_project and shared A envelope/window geometry | `discard-exterior-query-duration` |
| [A R07](../../src/core/pure_life.c#L5602) | cow_resume support/count replacement and original kind-67 predecessor | `forget-67-predecessor-support` |
| [A R08](../../src/core/pure_life.c#L5602) | pending mask tree, original extents and eligible-store closure; kind61 B | `keep-hook4-mask-open-after-store` |
| [A R09](../../src/core/pure_life.c#L5602) | cow_resume lowers start to the complete changed support; shared retained region sweep | `repartition-only-suffix-of-changed-support` |
| [A R10](../../src/core/pure_life.c#L2150) | O1_only_old_h B, transient live_next h split, no retained evidence boundary at an O1-only old h | `retain-old-h-evidence-boundary` |
| [A R11](../../src/core/pure_life.c#L4863) | cow_snapshot and direct_record; all distinct pairs retained, including conflicts at h | `deduplicate-snapshot-by-stamp` |
| [A R12](../../src/core/pure_life.c#L2606) | query wake/cursor context and original endpoint arithmetic; actual finish B | `lose-wake-context` |
| [A R13](../../src/core/pure_life.c#L4856) | previous_pair/last_pair, cow_pair_bits and lifetime qualification counts | `forget-conflicted-adjacency` |
| [A R14](../../src/core/pure_life.c#L2520) | whole segments, live_next O1/O2/O4 and life_advance_split crossed-Sc band | `lose-Sc-band-update` |
| [A R15](../../src/core/pure_life.c#L5556) | cow_advance_live and paired original-evidence contribution adjustments; nullable aggregate rendering | `omit-new-aggregate-contributions` |
| [A R16](../../src/core/pure_life.c#L2294) | range_rewind/range_next and replay_range dependency closure; crossing segments fetched whole | `omit-crossing-query-segment` |
| [A R17](../../src/core/pure_life.c#L4915) | cow_count_masks; strict half-open mask intersections, including empty support | `ignore-original-mask-for-completion` |
| [A R18](../../src/core/pure_life.c#L5224) | retained W point/triple recognition and shared retained-observation count reducer | `discard-point_events` |
| [A R19](../../src/core/pure_life.c#L5224) | shared retained-observation unclassified completion reducer | `discard-unclassified_calls` |
| [A R20](../../src/core/pure_life.c#L5529) | cow_interruption plus exit/barrier disposition; synthetic open counts remain excluded from live figures | `move-interruption-disposition-to-current-stop` |
| [A R21](../../src/core/pure_life.c#L2606) | half-open selection, t<=b, strict t<h finality and closed-lifetime exemption | `include-count-at-h-in-final` |
| [A R22](../../src/core/pure_life.c#L4816) | cow_publish_quals, original snapshots/adjacency and full replacement after B | `retain-stale-qualification-catalog` |


## Historical command evidence before the third continuation

Each row expands to `PYENV_VERSION=3.11.7 CC=<compiler> CFLAGS=<strict sanitizer flags above> python3 -B tests/test_pipeline_p6.py <selection>`. `gcc-16` is the executable specified in the brief, and `RIG_ARGS` expands to the five runtime locations defined above. All rows exit 0. Loads are the 1/5/15-minute averages at start and end; their unrounded forms were pasted in the execution transcript.

| Compiler | Selection | Seconds | Load start → end | Exit |
|---|---|---:|---|---:|
| clang | `--step1 --compare --w-resume --life-context --live --live-all-windows --range-evidence --controls --rig-rebuild --rig-stream --generated 4096 --jobs 4 RIG_ARGS` | 1302.319 | 9.509/12.594/11.161 → 10.172/17.404/17.328 | 0 |
| clang | `--step1 --generated 4096 --jobs 1` | 891.848 | 3.807/6.847/10.130 → 24.046/47.433/31.455 | 0 |
| gcc-16 | `--step1 --step2 --w-scale --a-scale --io-resources --resource-foundation --append-diff --compare --w-resume --life-context --range-evidence --controls --generated 4096 --jobs 1 RIG_ARGS` | 2339.733 | 7.673/13.309/15.650 → 55.159/57.062/33.336 | 0 |
| gcc-16 | `--step1 --generated 4096 --jobs 4` | 339.544 | 11.156/11.631/14.257 → 21.932/18.271/16.439 | 0 |
| clang | `--sc-scale --io-resources --append-diff --controls --generated 4096 --jobs 1 RIG_ARGS` | 768.618 | 7.046/8.605/12.195 → 6.666/10.081/12.057 | 0 |
| gcc-16 | `--sc-scale --closure-scale --failure-scale --io-resources --append-diff --controls --generated 4096 --jobs 4 RIG_ARGS` | 977.093 | 4.029/9.485/17.311 → 13.135/16.463/15.875 | 0 |
| clang | `--closure-scale --controls` | 31.253 | 8.793/12.670/13.204 → 7.585/12.000/12.942 | 0 |
| clang | `--failure-scale --controls` | 184.035 | 15.994/12.059/11.513 → 110.307/64.873/34.333 | 0 |
| clang | `--sc-scale --io-resources --limit-diagnostic --controls` | 579.645 | 12.605/10.245/14.336 → 10.340/15.540/15.558 | 0 |
| gcc-16 | `--io-resources --limit-diagnostic` | 106.581 | 3.251/6.123/10.375 → 6.594/6.203/9.875 | 0 |
| clang | `--step2 --w-scale --resource-foundation --controls` | 319.168 | 6.542/12.590/14.396 → 5.520/7.583/11.398 | 0 |
| clang | `--a-scale --controls` | 310.183 | 6.013/5.791/8.959 → 5.553/6.915/8.661 | 0 |
| clang | `--w-scale --controls` | 35.609 | 4.748/5.867/9.825 → 6.233/6.142/9.766 | 0 |
| gcc-16 | `--w-scale --controls` | 149.349 | 6.332/5.861/8.965 → 9.296/7.619/9.202 | 0 |
| clang | `--append-diff --controls --generated 32 --jobs 4 RIG_ARGS` | 57.687 | 9.506/7.434/9.206 → 9.173/7.693/9.190 | 0 |
| gcc-16 | `--append-diff --controls --generated 32 --jobs 4 RIG_ARGS` | 159.934 | 10.030/7.123/9.196 → 7.281/7.412/8.980 | 0 |
| clang | `--old-new-append --generated 4096 --jobs 4 RIG_ARGS` | 305.331 | 4.473/7.212/14.599 → 17.100/12.438/14.729 | 0 |
| clang | `--old-new-append --compare --generated 4096 --jobs 1 RIG_ARGS` | 542.030 | 3.311/6.087/10.338 → 6.775/7.293/8.910 | 0 |
| clang | `--append-diff --generated 4096 --jobs 4 RIG_ARGS` | 116.724 | 3.856/6.097/8.211 → 6.817/6.436/8.061 | 0 |
| clang | `--append-diff --generated 4096 --jobs 1 RIG_ARGS` | 237.060 | 6.817/6.436/8.061 → 4.525/5.568/7.293 | 0 |
| gcc-16 | `--append-diff --generated 4096 --jobs 1 --controls RIG_ARGS` | 358.316 | 3.788/6.045/8.181 → 4.483/5.542/7.274 | 0 |

The early broad rows were completed before the final Sc/interruption lookup changes; the later Sc/closure/failure/append checks qualify those changes explicitly. The broad gcc and first gcc jobs-4 I/O selections cover the original twelve phases; the separate final I/O runs cover all fourteen.

Original-API anchors/generated hashes agree across clang/gcc and jobs 1/4: LIFE_REBUILD `84f22e4b…b8286`, OLD_NEW STEP1 `c426990b…cba8f`. Final-source append jobs 1/4 under both compilers agree at `033f91d5…94e83d`, including identical incremental/B class/row totals and a 1,011/1,024 worst work ratio. APPEND_PREFIXES jobs 1/4 agree at `f650e932…1031d`. These identities do not qualify the missing union=ALL.

Legacy commands were `PYENV_VERSION=3.11.7 python3 -B tests/test_pipeline_p2.py --self-test` (exit 0, 42.801 s, load 11.49) and the analogous P3 command (exit 0, 33.469 s, load 16.35/13.87/11.84). Their `--mutants-only` selections exit 0: P2 43.118 s, load 36.90; P3 37.977 s, load 13.11/20.12/18.18. They use default strict builds, without the additional sanitizer flags.

Production translation units also pass `clang` and gcc-16 with `-std=c11 -Wall -Wextra -Werror -pedantic -fsyntax-only src/core/pure_life.c src/core/pure_accounting.c src/core/pure_waits.c`, without test instrumentation: exit 0, 0.153/0.185 s, load 8.396/7.593/9.127.

## Third-continuation remaining work (historical)

1. Fix the explicit audit's raw-history traversal for the reduced O1-only-h
   shape below, then qualify O1-only replacement at 100k/1M. The call, failure,
   closure and 600-history budget passes do not establish this missing gate.
2. Complete every corrected frontier row's normal/exception result evidence and
   input-removal controls. Twelve dependency classes and fourteen removal
   controls are qualified; the 35 killed text edits are a separate obligation.
3. Requalify all contract alternatives on retained paths. Legacy P2/P3 batch
   mutant commands pass but do not replace that retained-path obligation.
4. Finish the remaining scale/resource/descriptor gates: nonempty prunable
   intervals, masks/snapshots, catalog growth, repeated store-loss B, and each
   required shape's complete failure matrix. The completed ordinary-call, exit,
   Sc, failure-group and long-provenance shapes cover their stated footprints.
   Round 2 remains excluded.
5. Implement and run `OLD_NEW union=ALL`, full compiler/jobs identity and the
   complete 65,536-history long corpus. The real-engine P0 transport still has
   explicit rebuilding scope.
6. Obtain passing `--all --round 1 --seed 202612026 --generated 4096 --jobs 4`
   and jobs 1 for both compilers, and `--long --round 1 --seed 202612026
   --generated 65536`. These currently exit 1 before a corpus; scoped passing
   selections do not qualify the full gate.

## Third-continuation measured audit failure (historical)

`--horizon-work RIG_ARGS` is a real runner selection with fixed input and an
independent input-removal control. One zero store and 101 hook-3 failures move
h without adding W observations, A supports, masks or provenance. The first
append correctly takes `O1_only_old_h` B; the next is actual finish B.
Complete W/A/F/B replay, all windows, live figures, range dependency closure
and direct diagnostics agree. Removing the hook-3 drivers passes both work
gates and changes the first route to an empty incremental move.

```console
HORIZON_INPUT_REMOVAL PASS horizon_driver=gone complete_independent_and_B=equal replay_and_audit_work=bounded
HORIZON_NUMERICS PASS records=102 complete_independent_W_A_F_B=equal
HORIZON_REPLAY_WORK PASS bound=3Z+8P+64
HORIZON_AUDIT_SAMPLE transition=0 Z=[9,9] P=[0,0] work=[112,2,0,0,0,6,203] total=323 bound=118
HORIZON_AUDIT_SAMPLE transition=1 Z=[9,9] P=[0,0] work=[114,2,0,0,0,6,204] total=326 bound=118
FAIL: FULL_AUDIT N=horizon-only-long-prefix:0 work=323 bound=118
```

Both compilers exit 1 with the same counters. Clang takes 9.867 seconds,
load 7.750/7.884/7.458 → 7.769/7.886/7.463; GCC takes 28.575 seconds,
load 7.769/7.886/7.463 → 7.764/7.878/7.475. `compare_raw` scans every old/new
raw ordinal even though this shape has constant public representation size.
The bound and its Z/P measurement are unchanged. No general full-audit PASS
is claimed. Implementation stops at this failed qualification; already-started
checks and final tree/report preparation are completed separately.


<!-- full-attempts-begin -->
## Third-continuation full command attempts (historical)

These actual invocations use the strict sanitizer environment and all five
runtime rig locations. Each exits 1 **before a corpus** with the existing
explicit PARTIAL message. No 65,536-history run or full jobs identity passed.
The reduced horizon audit failure above was an additional measured gate failure
in that continuation; its revised accounting is qualified at the top of this file.

| Compiler | Selection following `python3 -B tests/test_pipeline_p6.py` | Process seconds | Load start → end | Exit |
|---|---|---:|---|---:|
| clang | `--all --round 1 --seed 202612026 --generated 4096 --jobs 1 RIG_ARGS` | 0.137 | 9.641/8.250/7.629 → 9.641/8.250/7.629 | 1 |
| clang | `--all --round 1 --seed 202612026 --generated 4096 --jobs 4 RIG_ARGS` | 0.119 | 9.641/8.250/7.629 → 9.641/8.250/7.629 | 1 |
| clang | `--long --round 1 --seed 202612026 --generated 65536 --jobs 1 RIG_ARGS` | 0.116 | 9.641/8.250/7.629 → 9.641/8.250/7.629 | 1 |
| clang | `--long --round 1 --seed 202612026 --generated 65536 --jobs 4 RIG_ARGS` | 0.121 | 9.641/8.250/7.629 → 9.641/8.250/7.629 | 1 |
| gcc-16 | `--all --round 1 --seed 202612026 --generated 4096 --jobs 1 RIG_ARGS` | 0.123 | 9.641/8.250/7.629 → 9.669/8.279/7.643 | 1 |
| gcc-16 | `--all --round 1 --seed 202612026 --generated 4096 --jobs 4 RIG_ARGS` | 0.116 | 9.669/8.279/7.643 → 9.669/8.279/7.643 | 1 |
| gcc-16 | `--long --round 1 --seed 202612026 --generated 65536 --jobs 1 RIG_ARGS` | 0.113 | 9.669/8.279/7.643 → 9.669/8.279/7.643 | 1 |
| gcc-16 | `--long --round 1 --seed 202612026 --generated 65536 --jobs 4 RIG_ARGS` | 0.113 | 9.669/8.279/7.643 → 9.669/8.279/7.643 | 1 |

```console
PARTIAL: full round-1 qualification is not implemented; select the documented scoped checks.
```
<!-- full-attempts-end -->

## Historical full attempts and tree checks

The four full commands and the long command were actually attempted with the
strict sanitizer environment and all five runtime rig arguments. Each prints
`PARTIAL: full round-1 qualification is not implemented; select the documented scoped checks.`
and exits **1 before a corpus**. This is a failed full qualification, not a PASS
or evidence that 65,536 long histories ran.

| Compiler | Selection following `python3 -B tests/test_pipeline_p6.py` | Process seconds | Load start/end | Exit |
|---|---|---:|---|---:|
| clang | `--all --round 1 --seed 202612026 --generated 4096 --jobs 4 RIG_ARGS` | 0.130 | 3.318/5.132/7.054 → 3.318/5.132/7.054 | 1 |
| clang | `--all --round 1 --seed 202612026 --generated 4096 --jobs 1 RIG_ARGS` | 0.129 | 3.318/5.132/7.054 → 3.318/5.132/7.054 | 1 |
| gcc-16 | `--all --round 1 --seed 202612026 --generated 4096 --jobs 4 RIG_ARGS` | 0.128 | 3.318/5.132/7.054 → 3.318/5.132/7.054 | 1 |
| gcc-16 | `--all --round 1 --seed 202612026 --generated 4096 --jobs 1 RIG_ARGS` | 0.129 | 3.318/5.132/7.054 → 3.318/5.132/7.054 | 1 |
| clang | `--long --round 1 --seed 202612026 --generated 65536 RIG_ARGS` | 0.142 | 3.318/5.132/7.054 → 3.318/5.132/7.054 | 1 |

Each CLI reports 0.000 seconds, with the same load shown above. The process
column includes Python startup. P6's final `--self-test` exits 0 and prints
`SELF_TEST PASS scope=production_counter_decisions_and_typed_comparator`
(0.000 s, load 5.929/6.220/7.838). P2/P3 self-tests also pass as recorded above.

`git diff 7b2b4983 -- src/core/pure_waits.h src/core/pure_accounting.h` was
pasted: additions only, with all four original entry points unchanged.
`git diff --check` passes. The brief's home-path grep prints `0`.
That historical short status contained only the ten then-owned files: the three core C
files; this README, adapter, cases, driver, mutants and rig; and
`tests/test_pipeline_p6.py`. No excluded file or expected answer was modified in that continuation.
Its generated repository bytecode cache was removed. The prescribed commit
message is in `.codex-commit-msg`; the wrapper performs the commit.


## Third continuation final tree checks

The branch remains `agent/1007-pipeline-p6` at the supplied
`c31f48eeac63d71f0b1474a96c5d342c9670720f` before the wrapper commit.
`git diff --check` passes. The brief's exact home-path grep prints `0`.
The header diff against `7b2b4983` was pasted: 23 additions / 0 removals in
`pure_accounting.h`, 24 additions / 0 removals in `pure_waits.h`; the four
original API declarations are unchanged. Neither header changed in this
continuation. Current changes to the excluded paths, the P0–P5 tests and the
four original implementation entry points are empty.

The short status contains eight modified owned files and fourteen new owned
files: five P6 test modules and nine input/schedule-only regression cases.
The final P6 self-test exits 0 (0.032 seconds, load 5.326/7.507/7.979).
The prescribed subject and short PARTIAL body are in `.codex-commit-msg`.
The wrapper performs the commit; no PR or push was opened or attempted.
Scratch/build/log files were kept outside the repository and removed after
copying the evidence above. No results directory, contract, expected answer,
tolerance, retry policy or snapshot baseline changed.

The run started at 16:57:12 UTC on 2026-12-03. It stops at the measured
O1-only-h audit qualification failure, after approximately 267 minutes.
