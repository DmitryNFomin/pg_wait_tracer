# P8: checkpoint writer, loader adaptation and qualification

Refs #1007. Contract `pure-checkpoint-v1` r4. Corrected loader qualification is
**UNRUN ON LINUX**; attempt 2 remains PARTIAL on all three kernels.
The portable gate builds real C, compares independently encoded bytes and complete
reader objects, and checks operations. Synthetic checks do not qualify a kernel.

## Round 6: loader quiescence and validator work bound

Current correction starts at `b3be083f`. Qualification attempt 2 remains on
record: EL8, Ubuntu and UEK all ended PARTIAL; none qualified. The corrected
loader is **UNRUN ON LINUX**. Offline receipt checks below concern the retained
attempt-2 bytes only and cannot qualify the corrected loader. Earlier measured
blocks in this README are historical evidence for their named rounds.

The decisive EL8 microtest on `4.18.0-553.190.1.el8_10` measured one
`synchronize_rcu` per ARRAY_OF_MAPS lookup, about 6 ms, with stack
`synchronize_rcu <- bpf_map_copy_value <- __sys_bpf`. The same-ring update also
synchronizes. Ring `get_info`, ordinary arrays and per-CPU array lookups do not.
Ubuntu 6.8 outer lookup took about 4 us without a grace period. Attempt 2's EL8
negative arm therefore still synchronized once inside its barrier callback and
eight more times in inventory. It recorded 0 late records in 757 attempts; that
intervention could not test the failure it was supposed to expose. Its evidence
phase median was 47,737,461 ns, approximately eight grace periods.

The loader exclusively owns/writes the outer map. `p8_installed_ring` snapshots
its bindings at attach; held inner FDs keep the IDs live. Inventory compares the
held ring's ID/type/capacity and outer capacity to that state, preserving
unavailable versus changed status and the possible-CPU/program guards. No outer
lookup runs while recording. A final-stop snapshot checks the actual bindings
again. The audited barrier checks held identities **before** its first audit
read, then performs exactly `audit read -> one outer update -> audit read`.
The successful same-FD update records the verified installed ID. Timing uses
the writer's existing interval-1/2 clocks outside the audit reads, with no
extra clock syscall inside them. `barrier_ns` now covers that whole existing
interval, including the pre-audit identity checks.

The qualification-only negative callbacks omit all post-W quiescence syscalls,
including identity and audit reads, and return the deliberately non-rising
`0 -> 0` test tuple. This is a negative intervention, never a successful audit
measurement or a publishable receipt. Inventory still runs afterwards using
non-synchronizing calls. Neither the writer procedure nor its single file sync
changes. On EL8 the corrected evidence cost should lose the eight-grace-period
component; `evidence_median_ns`/`evidence_max_ns` must be measured and reported
alongside barrier, drain, encode/write and sync costs. There is no new elapsed
time acceptance threshold or assumed numerical latency.

`loader_checks.py` compiles the actual loader identity, sample, update, operation
and inventory functions with traced libbpf stubs. The stubs record every executed outer lookup/update, audit read, map/program
info call and clock call in those callback paths, including attach/final-stop
lookups. The EL8 stub makes an outer lookup itself increment the audit counter.
`trace_check` enforces the narrow update window, the recording lookup ban and
an empty negative quiescence interval. Four compiled loader product edits must
execute successfully and fail exactly these assertions:

```text
MUTANT outer-lookup-barrier KILLED assertion=audit-update-only execution=SUCCESS
MUTANT outer-lookup-inventory KILLED assertion=no-outer-lookup-recording execution=SUCCESS
MUTANT negative-still-quiesces KILLED assertion=negative-omits-quiescence execution=SUCCESS
MUTANT final-stop-binding-omitted KILLED assertion=final-stop-binding execution=SUCCESS
PRODUCT_MUTANTS killed=16 survived=0 invalid=0
```

The original 14 writer trace IDs and 12 product mutants remain required. The
loader checks also exercise ten identity/unavailability guards, including a
changed held ring that the final-stop snapshot must reject. Three additional
modes change the actual outer binding after attach: an untouched nonzero CPU
slot, CPU 0 before a later barrier, and CPU 0 after the last barrier. Inventory
stays OK; final stop refuses unless a later barrier rewrote the changed slot.
Both barrier arms run each mode. All stub execution
is ordinary Mac C code; native libbpf behavior still requires Linux qualification.

### Size-derived validator bound

Before reading any bytes, the validator obtains `B` from the byte input length
or file extent, validates ordered receipt prefix offsets within `[0,B]`, and
chooses conservative `N=B//64`, since every DATA record occupies 64 bytes. `Q`
is the number of requested prefix answers, including duplicates. It uses

```text
L = 2*B + 256*N + 128*Q + 2**20 + 1024
```

This bounds the existing **counted** operations rather than fitting a larger
constant to attempt 2. Derivation by counter:

- Byte visits: forward header/frame reads charge each accepted byte once. A
  malformed short header can request up to `2**20` bytes; that fixed allowance
  covers it even for empty input. Torn-frame head/tail requests stay within the
  validated input extent. The byte term is at most `B + 2**20`.
- Record visits: one DATA visit and at most one trusted suffix-minimum visit,
  at most `2*N`.
- State visits per record: radix insertion plus at most 64 redistributions
  (`65*N`), at most 65 bucket-minimum probes per removed record (`65*N`),
  selection (`N`), batch grouping (`N`), fixed-width exit sorting (at most
  `32*N`, or eight passes for larger groups), and bucket/lifetime visits
  (at most `3*N`). These use at most `167*N`, leaving room within `256*N`
  including the two record visits. Future pending records are never rescanned
  by an ordinary CLEAN.
- Per-checkpoint state visits: an unsuccessful queue probe scans at most 65
  cached minima. Descriptor-component visits and one amortized candidate-stack
  pop are charged to that checkpoint's encoded bytes. The minimum valid
  checkpoint and its inventory encoding cover these charges within the second
  `B` term. Each candidate is pushed once and popped at most once.
- Each query receives one counted answer visit; `128*Q` conservatively covers
  prefix bookkeeping. Range/order checking uses a linear adjacent-pair walk.
  The remaining `1024` covers fixed initialization. No record count measured by
  this validator can enlarge its allowance; an explicit test limit can only
  tighten `L`.

Monotonic deadlines are still checked on every visit; worker supervision keeps
its 120-second cleanup reserve and the independent memory caps. Work-bound,
deadline and memory exhaustion have distinct messages and all remain
INCOMPLETE/PARTIAL. Worker results now include `work_bound`, validator peak RSS
and whole-worker peak RSS in bytes, alongside all three visit counts and timings.
The superlinear product edit actually walks every pending record at each CLEAN.
On the approximately 1 MB fixture (8,192 records, 1,200 CLEANs), baseline visits
are 1,051,168 against `L=7,050,620`; the edit reaches 756 CLEANs and fails at
visit 7,050,621. This is a work-bound kill, never a timeout or crash. The ordinary
adversarial queue/exit, sparse-checkpoint, many-query, malformed-input and frozen
reader equivalence corpus remains required.

### Third Linux attempt: pre-registered full qualification

Run a **fresh full matrix on all three kernels** with the corrected loader,
new artifact hashes and new evidence directories. No attempt-2 cell is carried
forward to qualify this changed capture behavior. Retain attempt 2 and its
PARTIAL results, including the two offline validations, without overwriting it.
The order is fixed by `plan()`: ten widened/no-barrier runs first; ten widened
barrier runs; ten unmodified/no-barrier runs; ten unmodified barrier runs; twelve
small streams; the 30-second audit; then three 1-Hz cost repetitions per load.
Each matrix cell lasts 120 seconds, has 32 sessions and requires at least 500
checkpoints. Unmodified cells retain twice-vCPU hogs. Loads are SELECT 1 and
TPC-B-like, five repetitions per object/barrier/load cell; no retries/tolerances.

```sh
python3 -B tests/pipeline_p8/qualify.py --matrix checkpoint-v1 --kernel el8-4.18 --machine-config CFG_EL8 --evidence-dir EVID_ATTEMPT3_EL8 --budget-seconds 28800
python3 -B tests/pipeline_p8/qualify.py --matrix checkpoint-v1 --kernel ubuntu-6.8 --machine-config CFG_UBUNTU --evidence-dir EVID_ATTEMPT3_UBUNTU --budget-seconds 28800
python3 -B tests/pipeline_p8/qualify.py --matrix checkpoint-v1 --kernel uek-6.12 --machine-config CFG_UEK --evidence-dir EVID_ATTEMPT3_UEK --budget-seconds 28800
```

For **each** kernel K, require the following exact lines/patterns (N/L/n are
measured integers, with constraints stated here):

```text
NEGATIVE_CONTROL run=widened-0-... scoring=RED late_records=L
RECEIPTS kernel=K run=<barrier-run> receipts=N validator=N reference=4
RECEIPTS kernel=K run=<no-barrier-run> receipts=0 validator=0 reference=0
SMALL_STREAM_ATTEMPTS run=small-... attempts=n stop_target=8 max=12
SMALL_STREAM_COST ... max_attempts=12 ... decision=START
RECEIPTS kernel=K run=small-... receipts=n validator=n reference=n
RECEIPTS kernel=K run=ALL ... runs=59
TEST_A runs=20 passed=20 late_records=0 audit_min>=1
TEST_B widened_runs=10 late_runs=10
SMALL_STREAMS valid=12/12
CHECKPOINT_COST kernel=K load=select1 ... evidence_median_ns=... evidence_max_ns=...
DIRECTORY_COST kernel=K load=select1 ...
CHECKPOINT_COST kernel=K load=tpcb-like ... evidence_median_ns=... evidence_max_ns=...
DIRECTORY_COST kernel=K load=tpcb-like ...
POSTFLIGHT_UNIT_CLEAN
BOX_CHECK_REQUIRED
```

All ten widened negative runs require `L>0`; unmodified negatives report their
late counts without a race floor. All twenty barrier runs require zero strict
lateness, rising attributed audit on every attempt, no failed/omitted attempt,
and `receipts=validator=checkpoints`, with reference=4. Every one of all 59 runs
prints its own RECEIPTS line plus `RECEIPT_WORK` containing the computed work
bound and actual visits. The twelve small streams target eight attempts, accept
1..12 (report 9..12), and reference-check every receipt plus FINAL. Their one
cost preflight uses actual sizes after all captures and before any small-stream
reference call; above one quarter of remaining time is PARTIAL. The 30-second
audit must rise on every barrier. All existing identity, persistence, lifecycle,
signal, kernel-health and postflight guards stay mandatory. `PERSISTENCE_MODEL
PASS` is the Mac self-test line; Linux `BOX_CHECK_REQUIRED` hands off to the
lead's separately authorised box checks and is not their result.

### Round-6 measured Mac evidence (2026-12-03)

The exact dispatched brief hash was
`f78e214b7ec4909d55193a245f222d76fa7adad45b2123fe61a038bc1181998f`;
the dispatch pass record matches it. The live comments command above was run
again and returned the same five IDs/prefixes. HEAD matched
`b3be083ffb9c6be325a8a030b712d99b98ea6afc`, and gcc-16 printed 16.2.0.

Commands run from the repository root (the existing pyenv installation selects
Python 3.11.7 explicitly):

```sh
env CC=clang PYENV_VERSION=3.11.7 CFLAGS='-fsanitize=address,undefined -fno-omit-frame-pointer' pyenv exec python3 -B tests/test_pipeline_p8.py --all --seed 202612028 --generated 1024 --jobs 4 --reader-command auto
env CC=/opt/homebrew/bin/gcc-16 PYENV_VERSION=3.11.7 CFLAGS='-fsanitize=address,undefined -fno-omit-frame-pointer' pyenv exec python3 -B tests/test_pipeline_p8.py --all --seed 202612028 --generated 1024 --jobs 4 --reader-command auto
```

Both exited 0 and printed these identical deterministic summaries, including
the counted scale values and bounds:

```text
REFERENCE scenarios=137 matched=137
WRITER histories=1024 differences=0 corpus_sha256=f93b92913cdd6b82dfa3c3a5215f5ffbeed205be9f25b49ca93598ad36305feb jobs=1/4
CONTAINER reference=PASS
COVERAGE required_zero=0 counters={"BUSY":2,"CLEAN":38,"NOT_COMPLETED":12,"PERSISTENT":31,"actual-close-failure":1,"copied-batch":1,"hotplug":1,"identity-0":1,"identity-1":1,"identity-2":1,"identity-3":1,"incomplete-recovery":10,"missing-cancellation":1,"operation-failure-5":1,"operation-failure-6":1,"persistent-nonrecovery":20,"raw":1,"reason-1":3,"reason-10":1,"reason-11":1,"reason-12":1,"reason-13":1,"reason-14":2,"reason-15":1,"reason-16":1,"reason-17":1,"reason-18":1,"reason-19":4,"reason-20":6,"reason-21":1,"reason-25":16,"reason-26":6,"reason-27":1,"reason-3":7,"reason-4":1,"reason-5":5,"reason-6":3,"reason-7":9,"reason-8":3,"reason-9":1,"receipt":34,"split-stopped":2,"sync-concurrent-drain":1}
FAULTS PASS allocation clock counter setting inventory barrier drain short partial flush sync directory close reopen FINAL maxima
LOADER_OPERATIONS PASS positive=update-only negative=no-syscalls inventory_guards=10 outer_calls=ALL
TRACE ids=14 killed=14 survived=0 invalid=0
PRODUCT_MUTANTS killed=15 survived=0 invalid=0
SCALE DATA-100000 total_work=25722711<=416386688 crc=12805534<=12812116 descriptor_calls=252<=912 bytes=6406026 write_calls=125 short_writes=0
SCALE DATA-1000000 total_work=257167779<=4163481472 crc=128049494<=128108828 descriptor_calls=2450<=7952 bytes=64054382 write_calls=1224 short_writes=0
SCALE idle-1000 total_work=1797608<=25835136 crc=392654<=793380 descriptor_calls=47009<=224184 bytes=396658 write_calls=1003 short_writes=0
SCALE idle-10000 total_work=17916608<=257963136 crc=3920654<=7921380 descriptor_calls=470009<=2240616 bytes=3960658 write_calls=10003 short_writes=0
SCALE inventory-1-1 total_work=12304<=125888 crc=1915<=3934 descriptor_calls=157<=648 bytes=1935 write_calls=7 short_writes=0
SCALE inventory-256-4096 total_work=2688896<=26221568 crc=391240<=782584 descriptor_calls=25717<=590128 bytes=391260 write_calls=7 short_writes=0
SCALE slow-drain-queue total_work=25721847<=416344896 crc=12804966<=12810796 descriptor_calls=380<=1136 bytes=6405366 write_calls=102 short_writes=0
SCALE short-fragmentation total_work=75048<=1142720 crc=33944<=35216 descriptor_calls=327<=360 bytes=17576 write_calls=137 short_writes=131
SCALE_COUNTERS PASS repeated-descriptor=CAUGHT buffer-shrink=CAUGHT CRC-repeat=CAUGHT
SELF_TEST PASS survivor crash unrelated wrong-request controls=4
LOADER_SYNTAX compiler=clang std=c11 PASS stubs=syntax-and-warnings-only behavior=UNRUN
LOADER_SYNTAX compiler=clang std=gnu11 PASS stubs=syntax-and-warnings-only behavior=UNRUN
LOADER_SYNTAX compiler=/opt/homebrew/bin/gcc-16 std=c11 PASS stubs=syntax-and-warnings-only behavior=UNRUN
LOADER_SYNTAX compiler=/opt/homebrew/bin/gcc-16 std=gnu11 PASS stubs=syntax-and-warnings-only behavior=UNRUN
C_READER prefixes=ALL differences=0 checked=319369 occurrences=1552480 unique_containers=228 schedules=1/7/64/4096/frames
CLEAN_TRACE DATA -> W -> AUDIT_BEFORE -> BARRIER -> AUDIT_AFTER -> DRAIN_LOCK -> WAIT_WRITES -> PRODUCER(1) -> PRODUCER(2) -> DRAIN_TARGETS -> DRAIN_UNLOCK -> CHECKPOINT_CLEAN -> FLUSH -> SYNC_CHECKPOINT -> SYNC_CHECKPOINT.return=0 -> SYNC_DIRECTORY -> SYNC_DIRECTORY.return=0 -> SYNC_RECEIPT
```

The C-reader command was the runner's automatically compiled, unchanged P5
`<temporary>/c-reader/driver <external-scratch>`, using schedules
`1/7/64/4096/frames` for every writer-produced prefix. Timings (in command order):

```text
clang: TIMING elapsed_seconds=82.320 load_average=(5.09130859375, 4.67333984375, 5.763671875)
gcc-16: TIMING elapsed_seconds=119.655 load_average=(7.1259765625, 5.4931640625, 5.8076171875)
```

The actual loader mutant assertion lines, observed under both compilers:

```text
CONTROL added-file-sync FAIL one-sync: file sync before checkpoint or wrong count
MUTANT_TRACE outer-lookup-barrier FAIL audit-update-only: syscall other than the one outer update
MUTANT_TRACE outer-lookup-inventory FAIL no-outer-lookup-recording: outer lookup between attach and final stop
MUTANT_TRACE outer-lookup-inventory FAIL no-outer-lookup-recording: outer lookup between attach and final stop
MUTANT_TRACE negative-still-quiesces FAIL negative-omits-quiescence: post-W syscall in negative arm
```

`bash -n tests/pipeline_p8/build.sh` exited 0. The full runs also syntax-compiled
the whole loader with both compilers in c11 and gnu11, as the four lines above
state. Native loader execution is UNRUN ON LINUX.

```sh
PYENV_VERSION=3.11.7 pyenv exec python3 -B tests/pipeline_p8/qualify.py --self-test
```

Exit 0; selected final self-test lines:

```text
VALIDATOR_M1 PASS exact_open_lifetime reference=(1,830,1226,20)
VALIDATOR_DEADLINE INCOMPLETE exhausted=CAUGHT
VALIDATOR_WORK_BOUND INCOMPLETE exhausted=CAUGHT
VALIDATOR_SUPERLINEAR KILLED records=8192 checkpoints=1200 bytes=1000190 baseline_visits=1051168 L=7050620 reaches=756 INCOMPLETE receipt validation work-bound exhausted visits=7050621 limit=7050620
VALIDATOR_MEMORY INCOMPLETE exhausted=CAUGHT
VALIDATOR_SIZE_BOUND PASS B=1000190 N=15627 Q=1 visits=1051168 L=7050620 prefix_ranges=4
VALIDATOR_RULE_MUTANTS killed=27 survived=0 redundant=6
VALIDATOR_EQUIVALENCE frozen=137 malformed_no_bytes=1 small_streams=12 byte_prefixes=14380 adversarial_histories=710 reviewer_witnesses=20 malformed_reviewer=1 rule_witnesses=9 witness_byte_prefixes=40235 differences=0 reference_k=4
SMALL_STREAM_COST_REFUSAL PARTIAL reference_calls=0 exhausted=CAUGHT
SMALL_STREAM_CAP PARTIAL attempts=13 max=12 exhausted=CAUGHT
SIGNAL_REGRESSION PASS launcher=setsid(2) nohup portable ignored=INT,QUIT blocked=INT,QUIT signal=SIGTERM stop=graceful cleanup=verified children=1
SIGNAL_REGRESSION PASS launcher=setsid(2) nohup portable ignored=INT,QUIT blocked=INT,QUIT signal=SIGINT stop=graceful cleanup=verified children=1
SMALL_STREAM_PHASE_REFUSAL PARTIAL reference_workers=0 reference_calls=0 exhausted=CAUGHT
SMALL_STREAM_PHASE PASS streams=12 receipts=96 validator=96 reference=96 final_validations=12
SMALL_STREAM_LATE_STOP PASS attempts=9 validator=9 reference=9 final_validations=1
SMALL_STREAM_LATE_STOP PASS attempts=12 validator=12 reference=12 final_validations=1
SMALL_STREAM_PHASE_CAP PARTIAL attempts=13 max=12 reference_workers=0 reference_calls=0 exhausted=CAUGHT
PERSISTENCE_MODEL PASS missing-file-sync=CAUGHT missing-directory-sync=CAUGHT
SELF_TEST PASS strict/equal stamps matrix audit controls validation omission identity cost persistence empty-capture receipt-confirmation
TIMING elapsed_seconds=57.402 load_average=(6.51416015625, 5.08056640625, 5.69921875)
```

An initial development offline worker completed its Ubuntu scan but failed in
the new RSS reporting code (`UnboundLocalError` from an inner `resource`
import). That scoping defect was corrected before the final self-test and the
offline results below. No kernel qualification was run or retried on this Mac.

### Round-6 offline retained-container evidence

The existing `zstd` decompressor wrote each retained container into its own
`TemporaryDirectory(dir='/private/tmp')`. Sources were attempt 2's
`ubuntu-6.8/evidence/unmodified-1-select1-2/capture.container.zst` and
`uek-6.12/evidence/unmodified-1-select1-0/capture.container.zst`; receipt tuples
came directly from each adjacent `recorder.log`. Both workers exited 0.
Commands and worker protocol, with the supplied retained root represented by
`P8_RETAINED` and the per-run scratch path by `P8_TEMP`:

```sh
zstd -q -d "$P8_RETAINED/ubuntu-6.8/evidence/unmodified-1-select1-2/capture.container.zst" -o "$P8_TEMP/capture.container"
# Repeat for uek-6.12/evidence/unmodified-1-select1-0 in a fresh temporary directory.
PYENV_VERSION=3.11.7 pyenv exec python3 -B tests/pipeline_p8/receipt_checks.py < "$P8_TEMP/request.json"
```

The temporary request used `path=<decompressed container>`, all tuples parsed by
`^CP_SYNCED checkpoint=(\d+) B=(\d+) E=(\d+) W=(\d+)$`,
`deadline=time.monotonic()+3600`, and `small=false`. Thus the production worker
validated every receipt in a single pass and invoked the unchanged frozen
reference on exactly the first four prefixes. It used the full file extent for
`B`, even though the last requested receipt precedes FINAL. The original source
files were never edited. Selected exact output:

```text
RECEIPTS kernel=ubuntu-6.8 run=unmodified-1-select1-2 receipts=1100 validator=1100 reference=4
OFFLINE elapsed_seconds=272.535 validator_seconds=229.041 reference_seconds=42.069 visits=2009392022 L=8364053450 validator_memory_bytes=54558720 peak_memory_bytes=309297152 load=(6.4912109375, 5.65869140625, 5.8037109375)
OFFLINE_CLEANUP decompressed_exists=False
RECEIPTS kernel=uek-6.12 run=unmodified-1-select1-0 receipts=1067 validator=1067 reference=4
OFFLINE elapsed_seconds=275.965 validator_seconds=233.897 reference_seconds=39.614 visits=2406095722 L=10029391960 validator_memory_bytes=61669376 peak_memory_bytes=294518784 load=(7.25390625, 6.18115234375, 5.98974609375)
OFFLINE_CLEANUP decompressed_exists=False
```

The individual counted visits (byte / record / state) were:

```text
ubuntu-6.8: 1393766797 / 43493286 / 572131939
uek-6.12: 1670867808 / 52146710 / 683081204
```

Reference prefix 1/2/3/4 call times and their measured load averages:

```text
ubuntu-6.8 [{"ordinal":1,"bytes":1159594,"seconds":1.7971092080697417,"load_average":[6.013671875,5.46826171875,5.74853515625]},{"ordinal":2,"bytes":2383995,"seconds":6.179542125202715,"load_average":[6.33251953125,5.54345703125,5.7734375]},{"ordinal":3,"bytes":3622496,"seconds":12.60102454200387,"load_average":[6.197265625,5.54931640625,5.7705078125]},{"ordinal":4,"bytes":4878213,"seconds":21.49104291666299,"load_average":[6.4912109375,5.65869140625,5.8037109375]}]
uek-6.12 [{"ordinal":1,"bytes":1282740,"seconds":1.6371906669810414,"load_average":[5.67333984375,5.82421875,5.8642578125]},{"ordinal":2,"bytes":2654888,"seconds":5.759588500019163,"load_average":[5.6494140625,5.81298828125,5.859375]},{"ordinal":3,"bytes":4026224,"seconds":11.72485962510109,"load_average":[6.66357421875,6.01806640625,5.9306640625]},{"ordinal":4,"bytes":5381924,"seconds":20.491826083045453,"load_average":[7.25390625,6.18115234375,5.98974609375]}]
```

Elapsed includes decompression; validator/reference times exclude it. Memory is
peak RSS in bytes, reported separately at validator completion and after the
reference calls. Both total visit counts exceed the removed fixed 2-billion
ceiling and remain below their independently chosen input-size bounds. Both
decompressed copies were deleted, as the two `decompressed_exists=False` lines
show. These are receipt checks of historical containers, not a Linux rerun.

## Authorization and boundary

Live comments fetched again for the correction round on #1007:

```console
gh api repos/DmitryNFomin/pg_wait_tracer/issues/1007/comments --paginate --jq '.[] | (.id|tostring)+" "+(.body|split("\n")[0]|.[0:80])'
7245366437 **Owner scope decision** (posted by the lead session on the owner's instruction;
7292048943 ## Owner decisions A–E for the pure-tracing MVP
7357412213 **Owner decisions of 2026-12-02 on the pure-tracing MVP** (given in the lead ses
7374098306 Owner decisions of 2026-12-03 (given in session after review with Neon; recorded
7377008483 Owner decisions of 2026-12-03, second set (given in session; recorded verbatim b
```

Owner comment 7357412213: “Decision 4 (Pipeline r2 plan): GO — start P0, P1,
P2 now.” and “Keep a Test A/B regression check in P8 qualification on all 3 kernels”.
Comment 7374098306: “Second fsync in checkpoint writer: No — keep contract r4
as written (one post-checkpoint fsync covering data + checkpoint before advancing
‘checked through’, avoiding the errseq trap and avoiding an r5 revision). Remove
the two-fsync override from P8's spec.”

> CONTROLLING SCOPE DECISION: #1007 comment 7245366437 “Unseen PostgreSQL builds: ship pre-verified build-id tables”

The binding P8 specification's old two-sync override is replaced by that supplied
correction. `PGWT_CP_SYNC_DATA` does not exist. One file sync follows each complete
checkpoint and its flush. Directory persistence is separate. A failed checkpoint
sync is represented by the next attempt's receipt and cumulative errors.

The first implementation started at `980fe3250a82a7a75789840beece1deccf84fd71`. Required files existed.
The exact precondition command was:

```sh
PYENV_VERSION=3.11.7 python3 -I contracts/pure-checkpoint-v1/reference/run_all.py
```

Exit 0; last line: `PASS: scenarios=137 matched=137 properties=20 violations=0`.
The mandated `scripts/lead/check-brief.sh` passed for the exact supplied brief;
the dispatch wrapper owns the commit. Other brief/report gates, Git staging/commits,
pushing, PRs, global checks, kernel execution and registration are excluded from
this implementation. Contracts and independent answers are read only.

Frozen source hashes, also checked in the Linux build recipe:

```text
9593516deda457403b3feec5ab8c732056252da884225ddf91a268e36bce4d10  src/bpf/pure_recorder.bpf.c
d658fd4721c1eef0ad983cc25245336028a27c5df4978018a3789061d5ae7ac6  src/bpf/stretch.h
4e460d39196e77f549255d4a805dfb2fe0b845937266574ca10529286952d782  tests/pure_recorder/k22.c
```

## Interface and protocol

`src/pure_capture_checkpoint.h` is the sole new public header. It depends only on
standard C11 and the existing allocator/optional types. Its eight sample kinds,
eleven operations, seven callbacks and five functions match the corrected brief.
Every callback is required. Callback context and the allocator remain borrowed;
the validated descriptor is copied before any header byte is emitted.

The writer owns CRCs, framing, sequence/physical checkpoint ordinals, predecessor
links, offsets, DATA count/CRC, immutable baselines, last-known available samples,
persistent failure and the prior-sync receipt. Six loss sums use two u64 limbs;
no compiler u128 extension, wrap, saturation or aggregate program-skip comparison
is used. Ordinary pointer assignments are excluded. Missing wake is serialized
individually and never becomes a writer delivery-failure reason.

The memory accountant receives one checked allocation containing state, copied
descriptor, descriptor arrays, DATA frame storage and checkpoint workspace. Default
frame storage is 65,536 bytes; a maximum-sized checkpoint can raise its minimum.
No whole recording is retained. The append serializer protects complete frames
and checkpoint flushing, and is released before sync. Only one attempt/finish may
run at once. `drain` may call `writer_data`; ordinary DATA may append during sync.
The caller stops and joins workers before finish/close.

CLOCK components 0–7 are W and the seven R06 interval endpoints; 8/9 time the file
sync. An unavailable observation and a failed callback remain distinct in the
mock trace; both produce unavailable check evidence where R07 requires it. They
do not increment the reader data-path error counter. Clock failure stops
scheduling. A failure after W leaves an incomplete recording and forbids FINAL;
if the checkpoint frame already exists, its sole sync is still attempted without
publishing a receipt. Unrecoverable zero-progress/partial writes stop the append chain.
Every observed short/error write is counted even when progress permits completion.

Known initial writer errors are retained. Checkpoint flush/sync failures cannot
publish a receipt for that attempt. FINAL follows stream flush and actual close,
then same-file reopen/identity/length/chain verification, append, flush, sync and
close. Errors storing FINAL are operational failures; its body describes only
the already closed stream handle. `writer_close` releases memory and never
fabricates successful close or FINAL evidence.

`synced` supplies an operational persistence receipt, not a byte-reader verdict
or numerical publication. R17 still requires the live publisher to find that
checkpoint usable in a reader snapshot. P7/publication of figures is outside P8.

## Portable qualification

Run from the repository root with Python 3.11. Both compiler choices use C11,
`-Wall -Wextra -Werror -pedantic`; sanitizer flags are preserved in all mutant,
helper and P5 reader builds. Build/crash/transport errors are INVALID, never kills.
There is no elapsed-time assertion. Each run prints elapsed seconds and load.

```sh
env CC=clang PYENV_VERSION=3.11.7 CFLAGS='-fsanitize=address,undefined -fno-omit-frame-pointer' python3 -B tests/test_pipeline_p8.py --all --seed 202612028 --generated 1024 --jobs 4
env CC=/opt/homebrew/bin/gcc-16 PYENV_VERSION=3.11.7 CFLAGS='-fsanitize=address,undefined -fno-omit-frame-pointer' python3 -B tests/test_pipeline_p8.py --all --seed 202612028 --generated 1024 --jobs 4
```

The default reader command is `auto`: build the unchanged reviewed
`tests/pipeline_p5/driver.c` and its adapter with `pure_checkpoint.c`,
`pure_normalize.c`, `pure_sort.c` and `pure_stream.c`, all copied outside the tree.
The executable command is `<temporary>/c-reader/driver <external-scratch>` and
uses its documented sixteen-u64 transport. An existing P5 driver binary can be
selected explicitly. The exact explicit-reader commands are:

```sh
env CC=clang PYENV_VERSION=3.11.7 CFLAGS='-fsanitize=address,undefined -fno-omit-frame-pointer' python3 -B tests/test_pipeline_p8.py --all --seed 202612028 --generated 1024 --jobs 4 --reader-command auto
env CC=/opt/homebrew/bin/gcc-16 PYENV_VERSION=3.11.7 CFLAGS='-fsanitize=address,undefined -fno-omit-frame-pointer' python3 -B tests/test_pipeline_p8.py --all --seed 202612028 --generated 1024 --jobs 4 --reader-command auto
bash -n tests/pipeline_p8/build.sh
python3 -B tests/pipeline_p8/qualify.py --self-test
```

All 137 frozen answers qualify the pinned reference before generated expectations
are used. Reader SHA-256 is
`a711f3a4272c6143622574783bd1800dce3369bf0381634fd7c108b2b0e2f06e`;
stream validator SHA-256 is
`02229107c22a310ac04591457aa507c8038ec9882bc93ed1595a527b1c04470e`.
No numerical candidate output is computed by importing a reference: candidate
container bytes and decisions come from C; the frozen reference supplies expected
encoding/predicates and independent reader answers.

The seed generates 1,024 histories, in addition to fixed witnesses. The actual C
writer executes the generated corpus serially and in four disjoint shards; bytes,
complete typed objects and corpus/result hashes must agree. Independent encoding
checks every header, DATA/CLEAN/FAILED/FINAL field, checksum and physical reference.
The P01–P20 runner then transforms losslessly represented input-model encodings,
including corrupt/truncated copies, without editing contracts or expected files.

C-reader checks cover **every byte prefix of every operational-history container**,
including empty input and complete EOF, and chunk schedules 1/7/64/4096 plus original
frame boundaries. The 128-record fixtures exceed 4 KiB, so the 4096 schedule really
splits input. Callback batches 1/7/64/remainder retain complete independent objects
and equal R18 rebatch projections. Counter-only large DATA/idle/inventory streams
are separately checked for complete frame CRCs, actual record/attempt counts and
production work bounds; descriptor maxima additionally receive full independent
encoding/reader checks in fault qualification.

Only identical immutable byte inputs are grouped for C-reader execution; every
history's writer still executes. Prefix expectations cache the exact bytes and
pinned reference identity. Driver processes persist across independent fresh
reader requests; no reader state, candidate result or previous-prefix answer is
reused as expected truth. Jobs 1/4 preserve corpus and result identities.

### Trace and mutation obligations

Every source edit is unique, builds normally, executes successfully, and must
produce its intended complete-byte/object or callback-trace difference with a
reach marker carrying the same request identity. Invalid execution, crash,
missing reach or an unrelated difference cannot count as a kill.

| Contract ID | Intended observation and alternatives |
| --- | --- |
| M13 | Delayed copied sequence-one batch is written before the checkpoint |
| M14 | Writer does not parse a stream sequence gap; reader owns invalidation |
| M16 | Each ordinary pointer-assignment family independently leaves delivery clean |
| M27 | Possible CPU set, ring binding, ring capacity and program identity changes |
| M41 | W acquisition precedes the barrier, independently of workload timing |
| M42 | Actual barrier callback is invoked |
| M43 | BUSY reservation retry and copied-but-unwritten consumer advance, separately |
| M44 | Drain exclusion released through a slow sync; DATA append can progress |
| M45 | No receipt before the checkpoint file sync returns successfully |
| M46 | Actual failed stream close reaches FINAL, with the operation return observed |
| M47 | Directory persistence precedes the first successful receipt |
| M52 | Transient before/after/non-rising audit failures cannot be retried away |
| M54 | Counter, setting, call and drain failures each produce an attempt frame |
| M58 | CPU online/offline state does not replace possible-CPU identity |

These are 14 IDs and 24 executable alternatives. No byte-reader rejection
substitutes for an owed operation-trace kill. Twelve separate product edits cover
identity, DATA alteration, append beyond a torn frame, baseline rebasing, u64
summation, omitted reasons, self-sync receipt, forbidden pre-checkpoint file sync,
ignored checkpoint-sync failure and predicted successful close, plus P11 (publishing
FAILED) and P12 (publishing after a checkpoint flush error or short checkpoint
write). Both P12 alternatives must fail `publication-no-errors`; P11 must fail
`publication-clean-frame`. The receipt trace also checks the same attempt's
ordinal, W, B and E, its own successful sync, and prior directory persistence.
Short writes count as errors even if later writes complete the frame. M42 and
M43 now fail the actual `barrier missing` and `BUSY target drain missing` trace
assertions before the resulting frame/class differences are compared.

Required coverage comes from resulting classes/reasons, recovered or latched
histories, sync/creation/close results, actual receipt calls, BUSY/copy/concurrent
write progress, split loss/cancellation, hotplug and identity-change observations.
Removing all input histories reaching any required feature must fail its gate.
Reason 2 is unreachable because raw mode makes no attempts; 22–24 are never writer
reasons; 28 is unreachable because this writer owns an available atomic error
counter. They are not falsely listed as covered writer reasons.

The production comparator/kill decision self-test rejects survivor-as-kill,
crash-as-kill, unrelated-difference-as-kill and a same-ID marker from another
request. Four executable text corruptions of that decision must make self-test
fail. A portable extraction of the loader's SHA-256 implementation is compared
with hashlib at nine lengths, including padding boundaries; this is not a Linux
loader build. Portable loader helpers also test 18 possible-CPU-list cases,
nine identity comparisons (including equal counts with different IDs), eight UUID
parses, and a reader error count of 17 independent of the legacy stopping flag.
The adapter binds rings and per-CPU samples by actual possible-CPU IDs and rank;
online/offline changes remain outside inventory identity. A known missing ring
binding is CHANGED, while a failed check-only lookup is unavailable. The adapter
reads the actual outer-map bindings at attach and final stop; while recording it
checks the held ring FDs against the loader's retained identities without outer
lookups. A final-stop mismatch refuses the run (`FINAL_RING_IDENTITY REFUSED`).
Contract pure-checkpoint-v1 r5's declared limitation, approved in
[owner comment 7390593166](https://github.com/DmitryNFomin/pg_wait_tracer/issues/1007#issuecomment-7390593166), is:
"Ring binding is established by the writer's exclusive control of its private map; a privileged external rebinding during capture is not observed at checkpoints, is observed at stop unless a later barrier rewrote that slot, and receipts issued before then stand."
A CPU 0 rebind is silently undone by the next barrier, so stop sees it only if it
happened after the last barrier. Output creation is exclusive
and refuses symlinks or existing files. UUID parsing and the effective interval/
barrier policy are checked directly, and the Linux harness verifies the actual
reader threads' priority and scheduler policy.

The persistence model enumerates surviving byte prefixes at callback boundaries
under successful file/directory sync assumptions and requires retention of the
last published reader-usable W. Missing-sync and missing-directory controls fail.
Deliberate late-record histories fail qualification as controls; they are not
silently treated as storage failures. Actual power-loss/device behavior and Linux
attachment remain unrun here.

### Counters and scale

Work counts owned byte/index/loop visits, CRC visits and callback/descriptor calls,
including mock descriptor searches and instrumented file writes. Total work is
the sum of the three counters; CRC and calls also have their own bounds. For B
actual emitted bytes, N records, A attempts and D=CPUs+rings+programs:

```text
total_work <= 64*(B+N+A*(D+1))+1024
CRC byte visits <= 2*B+64
callback/descriptor calls <= 32*A*(D+1)+8*ceil(B/65536)+128
```

Shapes include DATA at 100k/1M, empty attempts at 1k/10k, inventories at 1/256
CPUs/rings and 1/4096 programs, a 100k-record BUSY drain queue, and short-write
fragmentation. Output counts/CRCs must be correct before a cost gate is considered.
Retries and observed short writes are printed. Counted repeated-descriptor scan,
shrinking-buffer and repeated-CRC text edits each fail the appropriate unchanged
production bound. No elapsed time determines a pass.

## Linux build and execution: UNRUN

Build only on the identified Linux machine. Supply a qualified header and its
manifest hash; the external output directory must be absent. No software is
installed, no frozen source changes, and no new Makefile target is introduced.
The inner-template capacity guard refuses a mismatch before load.

```sh
flock /tmp/pgwt-box-check.lock bash tests/pipeline_p8/build.sh "$P8_BUILD_DIR" "$P8_VMLINUX_H" "$P8_VMLINUX_SHA256"
```

Build output records actual header, BPF and loader SHA-256s. The approved dossier
must identify the resulting loader and both exact BPF artifacts. The unmodified
arm must equal this frozen-source build; the widened artifact must be different
and come from the already approved race-control work, not a source modification
in this unit. Full kernel release, qualified header, table/build-id, boot UUID,
recorder/loader/PG/table/kernel-manifest/dossier hashes and program IDs/digests are
recorded. The loader retains artifact FDs, constructs actual identities, samples
individual counters, and checks the actual loader PID against the BSS audit owner.

Compilation/linking/attachment on the three kernels are unrun.

Before each kernel's matrix, run the portable gate there too:

```sh
python3 -B tests/pipeline_p8/qualify.py --self-test
```

It must exit 0 and print these lines, including the literal Linux launcher:

```text
VALIDATOR_BYPASS CAUGHT validator-equivalence selected-prefix
VALIDATOR_BUDGET INCOMPLETE exhausted=CAUGHT
VALIDATOR_WORK_BOUND INCOMPLETE exhausted=CAUGHT
VALIDATOR_M1 PASS exact_open_lifetime reference=(1,830,1226,20)
VALIDATOR_RULE_MUTANTS killed=27 survived=0 redundant=6
VALIDATOR_EQUIVALENCE frozen=137 malformed_no_bytes=1 small_streams=12 byte_prefixes=14380 adversarial_histories=710 reviewer_witnesses=20 malformed_reviewer=1 rule_witnesses=9 witness_byte_prefixes=40235 differences=0 reference_k=4
SMALL_STREAM_COST ... streams=12 max_attempts=12 ... share=0.25 ... decision=START ... load_average=...
SMALL_STREAM_COST_REFUSAL PARTIAL reference_calls=0 exhausted=CAUGHT
SMALL_STREAM_PHASE_REFUSAL PARTIAL reference_workers=0 reference_calls=0 exhausted=CAUGHT
SMALL_STREAM_PHASE PASS streams=12 receipts=96 validator=96 reference=96 final_validations=12
SMALL_STREAM_LATE_STOP PASS attempts=9 validator=9 reference=9 final_validations=1
SMALL_STREAM_LATE_STOP PASS attempts=12 validator=12 reference=12 final_validations=1
SMALL_STREAM_PHASE_CAP PARTIAL attempts=13 max=12 reference_workers=0 reference_calls=0 exhausted=CAUGHT
SIGNAL_REGRESSION PASS launcher=setsid nohup ignored=INT,QUIT blocked=INT,QUIT signal=SIGTERM stop=graceful cleanup=verified children=1
SIGNAL_REGRESSION PASS launcher=setsid nohup ignored=INT,QUIT blocked=INT,QUIT signal=SIGINT stop=graceful cleanup=verified children=1
RECEIPT_WORKER INCOMPLETE exhausted=CAUGHT mode=reserve
RECEIPT_WORKER INCOMPLETE exhausted=CAUGHT mode=supervised
SELF_TEST_CONTROL count-A CAUGHT fewer than 500 checkpoints/run
SELF_TEST_CONTROL count-B CAUGHT fewer than 500 checkpoints/run
SELF_TEST PASS strict/equal stamps matrix audit controls validation omission identity cost persistence empty-capture receipt-confirmation
```

The adapter imports the existing L lifecycle from an external staged copy, not a
new remote runner. It reuses L's ordinary machine lock, identified source/table
checks, owned-cluster setup/stop, process birth registry, kernel-fault checks,
BPF-ID cleanup and postflight. All capture processes are local and explicitly
owned. Failed evidence is retained and never retried into PASS. Before any lock,
evidence directory or child exists, P8 installs INT/QUIT/TERM cancellation
handlers and clears its signal mask, refusing if it cannot establish ownership.
SIGINT/SIGQUIT/SIGTERM/SIGHUP run cleanup. Every direct P8 child, including
all four imported L modules' subprocess calls and nice-0 hogs, goes through
`child_launch.py`: default INT/QUIT/TERM dispositions and an empty mask before
target exec. A ready/go handshake records `/proc/<pid>/status` SigIgn/SigBlk,
nice, RLIMIT_MEMLOCK, affinity, cgroup, umask and process birth in
`processes.jsonl` before even a short command can disappear. Observed process
records retain L's birth identity and add the same state; capture readiness
records the effective recorder/hog state after target configuration. Existing L disk guards remain in effect. There is no SSH,
provisioning, VM creation, installation or machine setting change.

Supply the common L machine configuration plus these P8 fields (all real paths
external to the checkout; replace the placeholders):

```json
{
  "source_dir": "/absolute/staged-j25",
  "build_dir": "/absolute/new-p8-build",
  "lifecycle_dir": "/absolute/staged-L-modules",
  "lifecycle_sha256": {
    "run.py": "14baa5deacefa499ddbcc78b00d96b562622524926de7b60f848aa88292e588b",
    "scan.py": "86fd9d60758213b01e8fff4ca5624158aefd8dceb601bf75d3746992edca75a5",
    "controls.py": "4d2bcf24f18da19e3cd2b80d9ae420a4aa403d6eda645b278f1c8d9ec6bb676a",
    "workloads.py": "b641b11658a6cf745afe9cc702528388e01a1cc0a8880fc20d9e5e4de356be1b"
  },
  "kernel_release": "EXACT_UNAME_RELEASE",
  "kernel_manifest": "/absolute/approved-kernel-manifest.json",
  "barrier_dossier": "/absolute/approved-p8-dossier.json",
  "loader_sha256": "ACTUAL_BUILT_LOADER_SHA256",
  "tracing_applicable": 1,
  "objects": {
    "widened": {"path": "/absolute/approved-widened.bpf.o", "sha256": "APPROVED_SHA256", "historical_label": "A"},
    "unmodified": {"path": "/absolute/new-p8-build/k22.bpf.o", "sha256": "ACTUAL_BUILT_OBJECT_SHA256", "historical_label": "B"}
  },
  "pg_bin_dir": "/absolute/pgsql/bin",
  "data_dir": "/absolute/absent-owned-data",
  "socket_dir": "/absolute/absent-owned-socket",
  "lock_file": "/tmp/pgwt-box-check.lock",
  "frozen_dir": "/absolute/qualified-j15",
  "qualification_file": "/absolute/approved-pg-table-qualification.json",
  "kernel_image": "/absolute/kernel-image",
  "disk_device": "/dev/EVIDENCE_DEVICE",
  "pg_user": "postgres",
  "port": 5607,
  "database": "postgres",
  "vcpu_class": "RECORDED_CLASS",
  "ram_gib": 64,
  "ssd_bytes": 1000000000000
}
```

The four L module hashes above identify commit `c264a0d9`; an independently accepted
later L version can be supplied with its exact four hashes. **UEK/OL9 requires
that separately accepted new L version admitting its build-id/table pair.** P8
does not change L's files, derive a new allowlist or patch its identity guards. J25 remains the
existing staged source/object-ID helper bundle required by L, and its own guards
are preserved. The PG table qualification has `postgres_sha256`, `build_id`,
`table_path`, `table_sha256`. The kernel manifest has actual `release` and
`vmlinux_sha256`. The P8 approval dossier has `kernel_manifest_sha256`,
`loader_sha256`, `tracing_applicable`, and `objects` mapping `widened` and
`unmodified` to their approved hashes. A qualified flag/dossier is an assertion,
not authentication or a substitute for the live matrix.

Run sequentially on each corresponding existing gate/throwaway machine, with
separate external configurations and absent evidence directories:

```sh
python3 -B tests/pipeline_p8/qualify.py --matrix checkpoint-v1 --kernel el8-4.18 --machine-config "$P8_EL8_CONFIG" --evidence-dir "$P8_EL8_EVIDENCE" --budget-seconds 28800
python3 -B tests/pipeline_p8/qualify.py --matrix checkpoint-v1 --kernel ubuntu-6.8 --machine-config "$P8_UBUNTU_CONFIG" --evidence-dir "$P8_UBUNTU_EVIDENCE" --budget-seconds 28800
python3 -B tests/pipeline_p8/qualify.py --matrix checkpoint-v1 --kernel uek-6.12 --machine-config "$P8_UEK_CONFIG" --evidence-dir "$P8_UEK_EVIDENCE" --budget-seconds 28800
```

The 2×2 matrix is widened/unmodified object × barrier on/off. Each arm uses
SELECT 1 and TPC-B-like, 32 sessions, **120 seconds on every kernel**, five repetitions and 100-ms
attempts. Unmodified arms also run twice-vCPU nice-0 hogs. Historical object
labels and barrier state are printed separately from regression Test A/Test B.
The widened no-barrier arms run first: each must print `NEGATIVE_CONTROL ...
scoring=RED late_records=L` with L > 0 before any barrier/zero-lateness arm.
Test A needs 20/20 barrier runs, at least 500 checkpoints each, zero strict late
records and audit rise for every successful barrier. Every Test A and Test B run
also requires process records >= checkpoints; total records including terminal
or other run records cannot satisfy this floor. Test B needs all ten widened
no-barrier runs to have at least 500 checkpoints and contain real strict late records; synthetic moved bytes never
substitute. Unmodified no-barrier counts are reported without requiring a race.
Equality is scored separately from `<W`; span observation stamps use end.
The >=500 floor is unchanged and independent of the measured rate (also retained
for unmodified no-barrier arms). Attempts retain the writer's existing 100-ms
delay **after completion**. The first 60-second EL8 capture exercised only 369;
120 seconds projects about 740 at that rate but is never a substitute for the
floor. Fewer than 500 kills qualification; no adaptive threshold or retry.

Twelve additional eight-session streams retain the prescribed SELECT 1/TPC-B-like
workloads and 100-ms delay. The stop target is **eight checkpoint attempts plus
FINAL**. Once six `CP_COST` lines are flushed, the harness skips monitor rounds
and polls every 5 ms, requesting graceful stop at eight. Ten seconds is a
watchdog. A scheduling delay may still yield nine through twelve attempts;
these remain eligible, with every receipt confirmed. The harness prints each
actual count and refuses recordings outside 1..12 as PARTIAL before reference
work. The writer and its scheduling are unchanged.

After all 12 captures, the harness fits `t = c * ordinal * prefix_bytes`
to all actual matrix reference-call timings. `c` is the largest observed ratio,
an upper-envelope fit rather than a mean. There is no planning-time refusal
based on matrix container sizes. The post-capture projection uses the small
streams' **actual** attempt counts, receipt offsets and FINAL sizes, before
starting any small-stream reference call. It includes every receipt call and
the additional full-file validation, prints the model and costs, and must fit
**one quarter of remaining time after the 120-s cleanup reserve**. Refusal is
INCOMPLETE/PARTIAL. Each small reference call is also checked against its
projected cost and the remaining worker deadline. The supervised timeout remains
authoritative if a cost projection underestimates a later call. There are no
retries or reduced oracle counts. Every small receipt uses both validators;
FINAL receives separate complete container/S validation.

The 30-second/100-ms audit is repeated. At 1 Hz,
three 60-second repetitions for each load report the single file-sync cost,
barrier, whole-attempt and separate creation-directory costs. Each attempt's
`CP_COST` additionally reports `drain_wait_ns`,
`target_drain_ns`, `evidence_ns`, `encode_write_ns`. Drain wait is acquisition of
the existing exclusion mutex, which also waits for workers' copied batches;
the separate copied-write callback is a no-op and has no timing field.
`copied_wait_ns` was removed because it did not measure the actual wait.
Target drain includes its allocation, retries, DATA encoding
and writes; evidence spans existing clock components 6..7; checkpoint frame
encode/write (including its flush and append-lock wait) spans 7..8. These are
disjoint measured intervals, not a subtraction of medians. Main-thread timing
variables add no operation, second sync or scheduling change to the writer.
The cost summaries print median/max for all four phase fields. Required result
lines on **each** kernel are:

```text
TEST_A runs=20 passed=20 late_records=0 audit_min>=1
TEST_B widened_runs=10 late_runs=10
SMALL_STREAMS valid=12/12
SMALL_STREAM_ATTEMPTS run=small-... attempts=N stop_target=8 max=12
SMALL_STREAM_COST ... streams=12 max_attempts=12 ... share=0.25 ... decision=START ... load_average=...
REFERENCE_PROJECTION {"run":"small-...",..."projected_seconds":...,"load_average":[...]}
NEGATIVE_CONTROL run=widened-0-... scoring=RED late_records=L
RECEIPTS kernel=K run=RUN receipts=N validator=N reference=R
RECEIPT_WORK {"run":"RUN",..."byte_visits":...,"record_visits":...,"state_visits":...,"validator_elapsed_seconds":...,"reference_elapsed_seconds":...,"elapsed_seconds":...,"load_average":[...]}
RECEIPTS kernel=K run=ALL receipts=N validator=N reference=R runs=59
CHECKPOINT_COST kernel=... load=... n=... barrier_median_ns=... barrier_max_ns=... fsync_median_ns=... fsync_max_ns=... whole_median_ns=... whole_max_ns=... drain_wait_median_ns=... drain_wait_max_ns=... target_drain_median_ns=... target_drain_max_ns=... evidence_median_ns=... evidence_max_ns=... encode_write_median_ns=... encode_write_max_ns=...
DIRECTORY_COST kernel=... load=... n=... median_ns=... max_ns=...
POSTFLIGHT_UNIT_CLEAN
```

There are 40 `ARM` lines for the matrix and 19 `CAPTURE` lines for small,
audit and cost runs. Each prints actual checkpoints, total records,
`process_records`, strict late/equal records and audit minimum. Every run also
prints `RECEIPTS` with its kernel label and run name; N is the actual receipt
count (zero for negative arms without receipts). The ALL line sums 59 real runs
and must have N > 0. `validator=N` checks every receipt at its own E against the
incremental certificate validator. `reference=R` separately counts frozen-reader
calls: **all receipts of every small stream, first k=4 receipts of every other
run** (or all if fewer). k is fixed in advance: retained measurements cost
14–16 seconds at receipt 4 versus 62–64 at receipt 8 and 249–259 at receipt 16.
No `confirmed=` count combines the two authorities. Each required call must
return precisely (ordinal,B,E,W) as `last_clean` on actual bytes `[:E]`.

`receipt_validator.py` imports neither writer nor C reader. Hash-checked frozen
primitives supply framing schema, checkpoint decoding/evidence predicates and
the local S grammar. It compiles just that grammar's first record loop once,
without S's whole-stream passes or trace hooks. Incremental text, terminal and
selected-lifetime summaries supply the remaining prefix validity. A valid
candidate compacts sequences; a later record able to alter a compacted lifetime
has a stamp below that candidate's W and invalidates it through the independent
late-record rule. A fixed-width radix queue activates excluded future stamps
once (at most 64 moves per record); fixed-width exit sorting and sequence maps
avoid rewalking old lifetimes. One backward suffix-minimum pass per DATA frame
checks trusted observation stamps against earlier candidates; address-gap minima
also apply to future candidates. Surviving candidates form a monotone stack:
each is pushed once and popped at most once, and each receipt query is O(1).
Semantic/evidence failures and first-invalid
certificate ordinals persist. Queries use their own accepted-frame prefix,
so a later suffix never changes an earlier receipt answer.

Byte, record and logical state visits are counted with monotonic deadline
checks inside processing. The combined visit limit is the pre-scan size-derived
`L` documented in round 6 above. Other limits are 1,000,000 pending
observations/lifetime summaries, 200,000 candidates and 1 MiB per metadata
message. Exceeding any bound returns INCOMPLETE. The whole worker, including
frozen-reader calls and full small-stream validation, is supervised until the
remaining harness deadline **minus 120 seconds for cleanup/reporting**; timeout
kills/reaps the worker and returns INCOMPLETE/PARTIAL. Missing requested oracle
calls can never pass. Failed containers/logs and process records remain.
Linux workers also cap address space at 4 GiB (or a stricter inherited limit),
bounding the frozen reader's caches; memory exhaustion returns INCOMPLETE.
The final matrix artifact receives PASS only after verified postflight; cleanup
failure or exhaustion writes PARTIAL and exits unsuccessfully.

The portable `--self-test` compares all frozen scenarios, every byte prefix of
12 short frozen streams, fixed/seeded/adversarial histories, and a deliberately
bypassed selected-prefix validator (must turn red on the gap-prefix receipt).
It also compares all 20 encodable reviewer witnesses (including the M1 open
lifetime), every byte prefix of nine added rule witnesses, and preserves the
reviewer's malformed counter fixture refusal. That fixture gives CLEAN a
forbidden `reasons` field; the added `counter_history` case supplies real valid
FAILED frames with increasing/decreasing skips. The M1 summary retains the first
exact end and a mixed flag, deciding their agreement only when a lifetime closes.
The gate compiles one deletion per each of the reviewer's 33 rules in memory,
without modifying the implementation. Crashes, unexecuted edits or unrelated
assertions cannot count as kills; an unexplained survivor fails the self-test.
It prints each intended prefix mismatch and six checked redundancy arguments:

- Span end <= exit follows from exit being the largest sequence and observation
  stamps not regressing.
- Mixed exact ends on close follow from first exact end = exit and sequence
  order: a different later end regresses or exceeds the final exit stamp.
- Duplicate sequences violate the contiguous domain of `len(batch)` positions;
  a missing map key also refuses cleanly rather than raising an exception.
- Equal exits either duplicate a sequence or put one exit before the largest
  sequence in the same bucket.
- Two terminal positions mean the first cannot be the last selected record.
- A changed available loss/skip value is below baseline (reason 7) or above it
  (reasons 8..14). These reasons latch persistent failure; missing samples do not
  update history. Before failure, every available sample equals baseline.

For the first five arguments, removing both the redundant rule and the named
deciding rule must expose a reference mismatch on a concrete witness. The counter
argument tests below/equal/above/unavailable categories for every counter family
and nonzero skip baselines, plus equivalence of the entire corpus with the single
history-update deletion. `exact_mixed_closed` replaces the erroneous
`exact_open_extra` rule in the original list of 33; it does not retain that rule.

The self-test exercises the actual 12-stream phase: eight receipts per stream
checked by both authorities, complete FINAL validation, and an exhausted phase
that demonstrably launches zero reference workers. It also confirms every receipt
and FINAL after late stops at nine and twelve attempts, and refuses thirteen
before launching a reference worker. It tests both in-loop
exhaustion and supervised-worker exhaustion. Its hostile
launch fixture reproduces `setsid nohup ... &` with ignored/blocked INT/QUIT on
Linux; macOS uses the identical setsid(2)/nohup/exec operations because its CLI
has no `setsid`. Both SIGTERM and SIGINT are delivered to fresh harnesses; both
require graceful cancellation, the recorded actual signal and verified child cleanup.

No synthetic `PERSISTENCE_MODEL` line is emitted by the Linux matrix. The
portable crash model remains a Mac/self-test check; hardware power-loss
durability is unmeasured. Wrong identities, missing/failed evidence, failed
validation, fewer than 500 matrix checkpoints, a barrier late record, unexercised
widened control, incomplete validator/reference work, unsafe cleanup,
kernel fault or missing required arm prevents qualification.

P8 is matrix-qualified on three exact kernel builds on throwaway 8-vCPU VMs; the
live box test is lead-run on those builds; the gate boxes print EXCLUDED. The
builds are listed in `tests/pipeline_p8/qualified_builds.json`:
`4.18.0-553.190.1.el8_10.x86_64` (el8-4.18), `6.8.0-151-generic` (ubuntu-6.8) and
`6.12.0-208.112.5.4.el9uek.x86_64` (uek-6.12). Per build it records the kernel
release, the qualified header, kernel manifest, dossier, loader and object SHA-256
values, the lifecycle identities, the qualified manifest and dossier documents,
and one SHA-256 per product source (`src/bpf/pure_recorder.bpf.c`, `src/bpf/stretch.h`,
`src/pure_capture_loader.c`, `src/pure_capture_checkpoint.c` and
`src/pure_capture_checkpoint.h`). Each value cites the P8-qualification-3 evidence
file and line it was copied from. The table is not an approval of any other build.

On each qualified build the lead boots a throwaway VM into the listed release,
provisions it (`tests/provision-runner.sh ubuntu|el8|el9`), and stages the machine
configuration as root from a checkout whose product sources equal the table:

```sh
python3 tests/pipeline_p8/stage_live.py --stage-dir STAGE --pg-bin-dir PGBIN --vcpu-class CLASS
```

`STAGE` holds qualification attempt 3's staged inputs (`L/`, `j25/`, `j15/`,
`headers/`, `tables/`); `PGBIN` is the PostgreSQL 17 binary directory. The script
repeats qualification's build steps at qualification's paths (tree copy in
`/srv/p8/tree`; L's postflight helper built by
`cd /srv/p8/j25 && gcc -O2 -Wall -Wextra -o object-ids object-ids.c`, as
`p8-prepare3.sh:22` built it; `build.sh` into `/srv/p8/build`; the widened object
rebuilt at its original path), writes `/srv/p8/machine.json` and refuses unless every
loader, object, header, manifest and dossier SHA-256 equals the table entry for the
running release, and unless every file the live test reads exists
(`qualify.require_live_stage`). An unlisted release refuses with exit 77. The live
test repeats that file check before its capture starts, so a stage without
`/srv/p8/j25/object-ids` FAILS by name instead of ending `POSTFLIGHT_PARTIAL`
(live run 1 at 31c1f7bb).

### Staging toolchain

The loader's SHA-256 depends on the compiler and system headers it was built
with. Live run 1 on UEK: with OL9's then-current gcc 11.5.0-17.0.1 (the lead's
record; the retained excerpt shows only the replaced 11.5.0-17.0.1 libstdc++-devel,
`P8-live-1/uek-toolchain-downgrade.txt:4`), `stage_live.py` refused the
loader (`P8-live-1/stage-uek.txt:20-21`); it matched only after downgrading
gcc/cpp to 11.5.0-15.0.1 and kernel-headers to 5.14.0-741.29.1.el9_9
(`P8-live-1/uek-toolchain-downgrade.txt:7-10,16-20`). The identity rule is unchanged;
a loader refusal now prints the observed gcc, clang and kernel-headers versions next
to the expected SHA-256. Qualified toolchains, from the package-manager lines of each
qualification VM (paths under `tests/results/pure-mvp/impl/P8-qualification-3/`):

| Build | gcc | clang | kernel headers | glibc headers | libbpf headers |
|---|---|---|---|---|---|
| el8-4.18 (qualified from `el8-4.18-b`) | gcc/cpp 8.5.0-31.el8_10 (`el8-4.18-b/out/provision.log:250,253`) | 22.1.8-2.module+el8.10.0+40421+351ab829 (`:246`) | kernel-headers 4.18.0-553.191.1.el8_10 (`:264`) | glibc-devel 2.28-251.el8_10.53 (`:261`) | libbpf-devel 0.5.0-1.el8 (`:266`) |
| ubuntu-6.8 | gcc-13 13.3.0-6ubuntu2~24.04.1 (`ubuntu-6.8/out/provision.log:606`) | clang-18 1:18.1.3-1ubuntu1 (`:612`) | linux-libc-dev 6.8.0-151.151 (`:528`) | libc6-dev 2.39-0ubuntu8.12 (`:591`) | libbpf-dev 1:1.3.0-2build2 (`:617`) |
| uek-6.12 | gcc/cpp 11.5.0-15.0.1.el9 (`uek-6.12/out/provision.log:336,339`) | 22.1.8-1.el9 (`:332`) | kernel-headers 5.14.0-741.29.1.el9_9 (`:349`) | glibc-devel 2.34-285.0.1.el9_9 (`:347`) | libbpf-devel 2:1.5.0-3.el9 (`:351`) |

The compilers' own version lines at build time agree: `el8-4.18-b/vm/prepare-el8.out:69-70`,
`ubuntu-6.8/out/prepare.log:68-69`, `uek-6.12/out/prepare.log:68-69`. The headers are the
provisioning installs; no qualification log records the header packages again at build time
(UNRECORDED at build time).

Then, with `PGWT_BOX` (or `PGWT_BOX_EL8` / `PGWT_BOX_EL9`) naming that VM, the lead runs:

```sh
make box-check OS=el8 PG=17
make box-check OS=ubuntu PG=17
make box-check OS=el9 PG=17
```

On the listed 4.18, 6.8 and UEK 6.12 builds respectively they must show
`PASS: test_pipeline_p8_live`, not an exclusion. The live entry uses
`qualify.py --box-live --pid POSTMASTER_PID --machine-config /srv/p8/machine.json`.
It proves it runs under box-check's machine-wide lock without an inherited
descriptor: `sudo` closes descriptors from 3 upwards, so fd 9 never arrives.
Instead an ancestor process (box-check's or CI's shell, which ran
`exec 9>/tmp/pgwt-box-check.lock; flock 9`) must own the exclusive flock on the
lock file's inode, as `/proc/PID/fdinfo` lists it for that open file description,
and a fresh non-blocking exclusive flock on the file must be refused. Outside
box-check no ancestor owns the lock, so the test fails there, and it checks the
lock again before printing PASS. It then requires the running release to be in
the table, the checkout's product sources to equal the table, and the staged
configuration, manifest, dossier and build artifacts to equal the table entry.
It uses B1's
existing server/connection checks, performs a real short P8 capture and independent
validation, and uses L's process registry/kernel/BPF postflight. It retains a
**50-checkpoint floor**, a **10-second capture**, and a **600-second total budget**:
the measured EL8 rate projects about 61 checkpoints in ten seconds, while the
independent floor still detects a stalled recorder. Only the first four receipts
go to the reference, so cost does not grow with all 50+ receipts; every receipt
goes to the validator. The budget admits 120 seconds for attachment, ten for
capture, about 350 for validation/setup and 120 reserved for cleanup. Exhaustion
is PARTIAL, never PASS. It does not own
or stop box-check's server. Evidence is retained outside the checkout.

## Registration

`tests/run_all.sh` registers two entries:

- `test_pipeline_p8_loader_build` (Step 2.6) runs `tests/pipeline_p8/loader_build.sh`:
  it compiles and links `src/pure_capture_loader.c` and
  `src/pure_capture_checkpoint.c` against the box's own system libbpf with the
  command `build.sh` uses (one shared source), then requires `ldd -r` to resolve
  every symbol. It runs on every box and PostgreSQL version, with no kernel pin and
  no exclusion; a non-Linux host fails.
- `test_pipeline_p8_live|python3|pipeline_p8/qualify.py|17|--box-live --machine-config /srv/p8/machine.json`
  gets `--pid` from the runner. A PostgreSQL other than 17 is EXCLUDED explicitly.
  The runner then calls `qualify.py --box-live-preflight`: a release missing from
  the table is EXCLUDED with the release named (the gate boxes' outcome). A listed
  release with a missing or different staged configuration FAILS; it is never
  excluded. A staged configuration missing any file the run or L's postflight
  reads (`object-ids` included) FAILS by name before the capture starts;
  `qualify.live_stage_controls()` (in `--self-test` and `test_pipeline_p8.py`)
  drives `box_live` on a hand-written stage to prove it.

`test_pipeline_p8.py` joins `tests/unit_tests.list` after P6 lands. No frozen
target or original live test is changed by P8.

## Round 5 evidence (d1d733a1)

The exact round-5 brief SHA-256 is
`37a38b9642caf04e86dd05dc6d7eace3cfc055514a7cb7fe3e7f9360dc5bd916`;
it matches the dispatch wrapper's existing brief-gate pass record. The inherited
brief excludes running brief/report gates here. Live issue comments were fetched
with `gh api repos/DmitryNFomin/pg_wait_tracer/issues/1007/comments --paginate`;
the controlling scope remains comment 7245366437: "Unseen PostgreSQL builds:
ship pre-verified build-id tables". HEAD and `git rev-parse d1d733a1` both gave
`d1d733a1607aaf9784c6fe94d2453e256aae6f1a`; gcc-16 reported version 16.2.0.

```sh
PYENV_VERSION=3.11.7 python3 -B tests/pipeline_p8/qualify.py --self-test
env CC=clang PYENV_VERSION=3.11.7 CFLAGS='-fsanitize=address,undefined -fno-omit-frame-pointer' python3 -B tests/test_pipeline_p8.py --all --seed 202612028 --generated 1024 --jobs 4 --reader-command auto
```

Both exited 0. The qualification self-test preserves the 96-receipt baseline,
accepts nine and twelve through the actual small-stream reference phase and the
final matrix verdict, refuses thirteen before any reference worker, and retains
both cost-refusal controls. Selected new lines:

```text
SMALL_STREAM_COST_REFUSAL PARTIAL reference_calls=0 exhausted=CAUGHT
SMALL_STREAM_PHASE_REFUSAL PARTIAL reference_workers=0 reference_calls=0 exhausted=CAUGHT
SMALL_STREAM_PHASE PASS streams=12 receipts=96 validator=96 reference=96 final_validations=12
SMALL_STREAM_LATE_STOP PASS attempts=9 validator=9 reference=9 final_validations=1
SMALL_STREAM_LATE_STOP PASS attempts=12 validator=12 reference=12 final_validations=1
SMALL_STREAM_PHASE_CAP PARTIAL attempts=13 max=12 reference_workers=0 reference_calls=0 exhausted=CAUGHT
```

The final qualification self-test took 54.923 seconds at load average
(6.73291015625, 8.90283203125, 16.29248046875).

The clang Done run printed `WRITER histories=1024 differences=0`,
`CONTAINER reference=PASS`, `TRACE ids=14 killed=14 survived=0 invalid=0`,
`PRODUCT_MUTANTS killed=12 survived=0 invalid=0`, `COVERAGE required_zero=0`,
`FAULTS PASS`, `SCALE_COUNTERS PASS`, `SELF_TEST PASS`, four `LOADER_SYNTAX`
passes, and `C_READER prefixes=ALL differences=0 checked=319369`.
Its elapsed time was 70.678 seconds at load average
(4.529296875, 10.4072265625, 18.04296875). Linux execution remains UNRUN.
The recomputed budget and actual-byte quarter rule are described below.
`bash -n tests/pipeline_p8/build.sh`, `git diff --check`, and the protected-path
diff against d1d733a1 exited 0. The final home-path search printed 0:

```sh
rg -l '/User[s]/' src/pure_capture_checkpoint.c src/pure_capture_checkpoint.h src/pure_capture_loader.c tests/pipeline_p8 tests/test_pipeline_p8.py | wc -l
```

SEARCHED: the source files and test paths named in that command.
NOT SEARCHED: unrelated repository directories and external evidence.

## Fresh implementer evidence (42759f81)

The exact brief gate printed `CHECK BRIEF: covered #1007`. HEAD and
`git rev-parse 42759f81` both returned
`42759f8115293c7fce30c7ffa38b44c1fce93d44`; GCC 16.2.0 ran. This is one
implementation round. The Linux commands and required lines above remain owed;
all results below run on the Mac, including reads of retained Linux bytes.

These full commands each exited 0, with identical summaries below after replacing
only the external temporary C-reader executable directory:

```sh
env CC=clang PYENV_VERSION=3.11.7 CFLAGS='-fsanitize=address,undefined -fno-omit-frame-pointer' python3 -B tests/test_pipeline_p8.py --all --seed 202612028 --generated 1024 --jobs 4 --reader-command auto
env CC=/opt/homebrew/bin/gcc-16 PYENV_VERSION=3.11.7 CFLAGS='-fsanitize=address,undefined -fno-omit-frame-pointer' python3 -B tests/test_pipeline_p8.py --all --seed 202612028 --generated 1024 --jobs 4 --reader-command auto
```

Clang: `TIMING elapsed_seconds=143.860 load_average=(22.10498046875, 13.0361328125, 13.33935546875)`. GCC: `TIMING elapsed_seconds=240.729 load_average=(20.3154296875, 15.14697265625, 13.9990234375)`.

```text
REFERENCE scenarios=137 matched=137
BATCHING records=128 independent_full_objects=PASS semantic_projection=IDENTICAL
WRITER histories=1024 differences=0 corpus_sha256=f93b92913cdd6b82dfa3c3a5215f5ffbeed205be9f25b49ca93598ad36305feb jobs=1/4
CONTAINER reference=PASS
COVERAGE required_zero=0 counters={"BUSY":2,"CLEAN":38,"NOT_COMPLETED":12,"PERSISTENT":31,"actual-close-failure":1,"copied-batch":1,"hotplug":1,"identity-0":1,"identity-1":1,"identity-2":1,"identity-3":1,"incomplete-recovery":10,"missing-cancellation":1,"operation-failure-5":1,"operation-failure-6":1,"persistent-nonrecovery":20,"raw":1,"reason-1":3,"reason-10":1,"reason-11":1,"reason-12":1,"reason-13":1,"reason-14":2,"reason-15":1,"reason-16":1,"reason-17":1,"reason-18":1,"reason-19":4,"reason-20":6,"reason-21":1,"reason-25":16,"reason-26":6,"reason-27":1,"reason-3":7,"reason-4":1,"reason-5":5,"reason-6":3,"reason-7":9,"reason-8":3,"reason-9":1,"receipt":34,"split-stopped":2,"sync-concurrent-drain":1}
PROPERTIES writer_bytes/corrupt/truncate P01-P20 violations=0
FAULTS PASS allocation clock counter setting inventory barrier drain short partial flush sync directory close reopen FINAL maxima
TRACE ids=14 killed=14 survived=0 invalid=0
PRODUCT_MUTANTS killed=12 survived=0 invalid=0
SCALE DATA-100000 total_work=25722711<=416386688 crc=12805534<=12812116 descriptor_calls=252<=912 bytes=6406026 write_calls=125 short_writes=0
SCALE DATA-1000000 total_work=257167779<=4163481472 crc=128049494<=128108828 descriptor_calls=2450<=7952 bytes=64054382 write_calls=1224 short_writes=0
SCALE idle-1000 total_work=1797608<=25835136 crc=392654<=793380 descriptor_calls=47009<=224184 bytes=396658 write_calls=1003 short_writes=0
SCALE idle-10000 total_work=17916608<=257963136 crc=3920654<=7921380 descriptor_calls=470009<=2240616 bytes=3960658 write_calls=10003 short_writes=0
SCALE inventory-1-1 total_work=12304<=125888 crc=1915<=3934 descriptor_calls=157<=648 bytes=1935 write_calls=7 short_writes=0
SCALE inventory-256-4096 total_work=2688896<=26221568 crc=391240<=782584 descriptor_calls=25717<=590128 bytes=391260 write_calls=7 short_writes=0
SCALE slow-drain-queue total_work=25721847<=416344896 crc=12804966<=12810796 descriptor_calls=380<=1136 bytes=6405366 write_calls=102 short_writes=0
SCALE short-fragmentation total_work=75048<=1142720 crc=33944<=35216 descriptor_calls=327<=360 bytes=17576 write_calls=137 short_writes=131
SCALE_COUNTERS PASS repeated-descriptor=CAUGHT buffer-shrink=CAUGHT CRC-repeat=CAUGHT
SELF_TEST PASS survivor crash unrelated wrong-request controls=4
HARNESS_CONTROLS corruptions=4 rejected=4
LOADER_SYNTAX compiler=clang std=c11 PASS stubs=syntax-and-warnings-only behavior=UNRUN
LOADER_SYNTAX compiler=clang std=gnu11 PASS stubs=syntax-and-warnings-only behavior=UNRUN
LOADER_SYNTAX compiler=/opt/homebrew/bin/gcc-16 std=c11 PASS stubs=syntax-and-warnings-only behavior=UNRUN
LOADER_SYNTAX compiler=/opt/homebrew/bin/gcc-16 std=gnu11 PASS stubs=syntax-and-warnings-only behavior=UNRUN
LOADER_HASH_HELPER SHA256 vectors=9 differences=0 Linux-build=UNRUN
LOADER_UUID cases=8 PASS
LOADER_CPU_INVENTORY parser_cases=18 identity_cases=9 reader_errors=17 PASS Linux-build=UNRUN
PERSISTENCE_MODEL PASS crash_prefixes=51438 late_delivery_controls=2
C_READER command=<temporary>/c-reader/driver '<external-scratch>'
C_READER prefixes=ALL differences=0 checked=319369 occurrences=1552480 unique_containers=228 schedules=1/7/64/4096/frames
CLEAN_TRACE DATA -> W -> AUDIT_BEFORE -> BARRIER -> AUDIT_AFTER -> DRAIN_LOCK -> WAIT_WRITES -> PRODUCER(1) -> PRODUCER(2) -> DRAIN_TARGETS -> DRAIN_UNLOCK -> CHECKPOINT_CLEAN -> FLUSH -> SYNC_CHECKPOINT -> SYNC_CHECKPOINT.return=0 -> SYNC_DIRECTORY -> SYNC_DIRECTORY.return=0 -> SYNC_RECEIPT
```

The full commands also syntax-compile the loader under both compilers and
both c11/gnu11 modes (the four `LOADER_SYNTAX` lines). They establish syntax and
warnings only; native libbpf execution remains UNRUN. The loader delta removes
only the misleading copied-wait instrumentation. The WAIT_WRITES callback and
all writer operations remain in place and in their existing order.

```sh
PYENV_VERSION=3.11.7 python3 -B -u tests/pipeline_p8/qualify.py --self-test
```

Exit 0. Selected complete summary/control lines (each rule's mismatch or checked
redundancy is also printed by the command):

```text
VALIDATOR_REVIEWER_FIXTURE counter_discontinuity_vs_last MALFORMED expected=CAUGHT replacement=counter_history
VALIDATOR_M1 PASS exact_open_lifetime reference=(1,830,1226,20)
VALIDATOR_BYPASS CAUGHT validator-equivalence selected-prefix
VALIDATOR_BUDGET INCOMPLETE exhausted=CAUGHT
VALIDATOR_WORK_BOUND INCOMPLETE exhausted=CAUGHT
VALIDATOR_RULE_MUTANTS killed=27 survived=0 redundant=6
VALIDATOR_EQUIVALENCE frozen=137 malformed_no_bytes=1 small_streams=12 byte_prefixes=14380 adversarial_histories=710 reviewer_witnesses=20 malformed_reviewer=1 rule_witnesses=9 witness_byte_prefixes=40235 differences=0 reference_k=4
SMALL_STREAM_COST model=upper-envelope-checkpoints-times-bytes samples=2 coefficient=0.02 streams=12 max_attempts=8 projected_seconds=6624.000000 remaining_seconds=100000.000000 share=0.25 allowed_seconds=25000.000000 decision=START load_average=(7.1875, 9.9912109375, 11.97900390625)
SMALL_STREAM_COST model=upper-envelope-checkpoints-times-bytes samples=2 coefficient=0.02 streams=12 max_attempts=8 projected_seconds=6624.000000 remaining_seconds=100.000000 share=0.25 allowed_seconds=25.000000 decision=PARTIAL load_average=(7.1875, 9.9912109375, 11.97900390625)
SMALL_STREAM_COST_REFUSAL PARTIAL reference_calls=0 exhausted=CAUGHT
SMALL_STREAM_CAP PARTIAL attempts=9 max=8 exhausted=CAUGHT
SIGNAL_REGRESSION PASS launcher=setsid(2) nohup portable ignored=INT,QUIT blocked=INT,QUIT signal=SIGTERM stop=graceful cleanup=verified children=1
SIGNAL_REGRESSION PASS launcher=setsid(2) nohup portable ignored=INT,QUIT blocked=INT,QUIT signal=SIGINT stop=graceful cleanup=verified children=1
SMALL_STREAM_COST model=upper-envelope-checkpoints-times-bytes samples=1 coefficient=1.0699910559e-07 streams=12 max_attempts=8 projected_seconds=0.181597 remaining_seconds=-0.000408 share=0.25 allowed_seconds=0.000000 decision=PARTIAL load_average=(7.1875, 9.9912109375, 11.97900390625)
SMALL_STREAM_PHASE_REFUSAL PARTIAL reference_workers=0 reference_calls=0 exhausted=CAUGHT
SMALL_STREAM_COST model=upper-envelope-checkpoints-times-bytes samples=1 coefficient=1.0699910559e-07 streams=12 max_attempts=8 projected_seconds=0.181597 remaining_seconds=3599.999636 share=0.25 allowed_seconds=899.999909 decision=START load_average=(7.1875, 9.9912109375, 11.97900390625)
SMALL_STREAM_PHASE PASS streams=12 receipts=96 validator=96 reference=96 final_validations=12
RECEIPT_WORKER INCOMPLETE exhausted=CAUGHT mode=reserve
RECEIPT_WORKER INCOMPLETE exhausted=CAUGHT mode=supervised
SELF_TEST_CONTROL unconfirmed-receipt CAUGHT receipt-reader-confirmation
SELF_TEST_CONTROL empty-A CAUGHT Test A: empty/insufficient process capture
SELF_TEST_CONTROL empty-B CAUGHT Test B: empty/insufficient process capture
SELF_TEST_CONTROL count-A CAUGHT fewer than 500 checkpoints/run
SELF_TEST_CONTROL count-B CAUGHT fewer than 500 checkpoints/run
SELF_TEST_CONTROL small-count CAUGHT small streams exceed eight attempts
PERSISTENCE_MODEL PASS missing-file-sync=CAUGHT missing-directory-sync=CAUGHT
SELF_TEST PASS strict/equal stamps matrix audit controls validation omission identity cost persistence empty-capture receipt-confirmation
TIMING elapsed_seconds=52.695 load_average=(7.01220703125, 9.908203125, 11.93798828125)
```

The retained-container repeat command above, with the supplied external retained
root and a 1,800-second worker deadline, exited 0. Receipt counts below come from
actual CP_SYNCED log rows, separately from both validation result counts:

```text
RECEIPTS kernel=el8-4.18 run=retained-attempt1 receipts=369 validator=369 reference=4
RECEIPT_WORK {"kernel": "el8-4.18", "receipts": 369, "validator": 369, "reference": 4, "reference_k": 4, "reference_samples": [{"ordinal": 1, "bytes": 808714, "seconds": 1.853387292008847, "load_average": [14.36181640625, 13.23681640625, 13.30029296875]}, {"ordinal": 2, "bytes": 1543121, "seconds": 5.359608166851103, "load_average": [14.4912109375, 13.29541015625, 13.31982421875]}, {"ordinal": 3, "bytes": 2322948, "seconds": 16.623699249699712, "load_average": [14.4423828125, 13.3447265625, 13.3369140625]}, {"ordinal": 4, "bytes": 3159651, "seconds": 27.662099999841303, "load_average": [14.02734375, 13.33203125, 13.3310546875]}], "byte_visits": 288521610, "record_visits": 8999330, "state_visits": 123896331, "validator_elapsed_seconds": 101.10377083299682, "reference_elapsed_seconds": 51.49905900005251, "elapsed_seconds": 152.60283008310944, "load_average": [14.02734375, 13.33203125, 13.3310546875]}
TIMING elapsed_seconds=152.86490370798856 load_average=(14.02734375, 13.33203125, 13.3310546875)
RECEIPTS kernel=ubuntu-6.8 run=retained-attempt1 receipts=550 validator=550 reference=4
RECEIPT_WORK {"kernel": "ubuntu-6.8", "receipts": 550, "validator": 550, "reference": 4, "reference_k": 4, "reference_samples": [{"ordinal": 1, "bytes": 368918, "seconds": 0.9077684171497822, "load_average": [16.904296875, 14.7001953125, 13.86474609375]}, {"ordinal": 2, "bytes": 768083, "seconds": 1.3943339162506163, "load_average": [16.75146484375, 14.705078125, 13.87109375]}, {"ordinal": 3, "bytes": 1171920, "seconds": 7.034577958285809, "load_average": [16.45068359375, 14.6767578125, 13.86572265625]}, {"ordinal": 4, "bytes": 1591781, "seconds": 12.969069959130138, "load_average": [17.20166015625, 14.9482421875, 13.9775390625]}], "byte_visits": 221959991, "record_visits": 6914760, "state_visits": 93821887, "validator_elapsed_seconds": 74.2960381670855, "reference_elapsed_seconds": 22.30596112506464, "elapsed_seconds": 96.60199954221025, "load_average": [17.20166015625, 14.9482421875, 13.9775390625]}
TIMING elapsed_seconds=96.80288150021806 load_average=(17.20166015625, 14.9482421875, 13.9775390625)
```

### Planning the Linux budget (round 5 recomputation)

INFERRED, not Linux qualification: use the round-4 review's measured per-run
setup of 34/38 seconds (EL8/Ubuntu), Mac validator times of 56.2/36.2 seconds
per retained 60-second container, and Linux score scans of 1.6/1.0 seconds.
Linux validator performance remains unmeasured. The retained byte-visit counts
are 288,521,610/221,959,991; validator and score costs scale with container bytes.

The reviewer's `budget.py` uses Linux reference samples at receipts 1/2/4:
EL8 `(808714,1.25)`, `(1543121,3.29)`, `(3159651,16.07)` and Ubuntu
`(368918,1.08)`, `(768083,1.87)`, `(1591781,14.10)` (bytes, seconds).
Fitting the unchanged upper envelope gives `c=1.54566385644e-6` and
`c=2.92747981936e-6` seconds/(candidate × byte). For this planning table only,
let `b` be the largest prefix bytes/ordinal: 808,714 and 397,945.25. Price the
first four reference calls as `R = c*b*(1²+2²+3²+4²)`, or 37.5/34.949301 seconds.
This bounds the measured calls and includes the unmeasured third receipt.

The following arithmetic retains the 32-session byte rate for small streams,
without a discount for their eight sessions. It assumes eight attempts per
stream and FINAL at `9*b` bytes. Every receipt and FINAL contribute:
`12*c*b*(1²+...+8²+8*9)` = 4,140/3,858.402793 reference seconds.
The matrix includes 40 captures of 120 seconds, setup and score scans for all
40, and doubled retained validator costs plus R for the 20 barrier runs.
Small streams include all 12 setup costs, ten-second watchdogs, validator and
score work on `9*b` bytes, and those reference calls. Audit includes setup,
30-second capture, half a retained validator/score scan, and R. Each of six
cost runs includes setup, 60-second capture, one retained validator/score scan,
and `10*R` for its 1-Hz reference prefixes. Add 120 seconds for cleanup and an
explicit, unmeasured 300-second preflight/reporting allowance. UEK has no
retained capture; its row uses the maximum per phase and remains UNRUN.

All durations are seconds; recomputation load average was
(3.8779296875, 10.81103515625, 18.4091796875).

| kernel | matrix | small streams | audit | cost runs | cleanup/reporting | total / 28,800 | headroom |
|---|---:|---:|---:|---:|---:|---:|---:|
| el8-4.18 | 9,286.000 | 4,685.497 | 130.400 | 3,160.800 | 420 | 17,682.697 / 28,800 | 11,117.303 |
| ubuntu-6.8 | 8,546.986 | 4,441.606 | 121.549 | 2,908.158 | 420 | 16,438.299 / 28,800 | 12,361.701 |
| uek-6.12 | 9,286.000 | 4,685.497 | 130.400 | 3,160.800 | 420 | 17,682.697 / 28,800 | 11,117.303 |

The same scenario passes the retained post-capture quarter rule. Subtract the
matrix, 12 small setup/watchdog costs and the 120-second cleanup reserve from
28,800: remaining time is 18,866/19,557.014 seconds. Calling the production
`reference_budget.preflight` with the above eight-attempt offsets and FINAL
sizes prints `decision=START`: 4,140 <= 4,716.5 seconds allowed on EL8 and
3,858.403 <= 4,889.253 on Ubuntu. The UEK proxy uses EL8's values. Any elapsed
preflight/reporting work also reduces the live allowance; the full 300-second
allowance would still leave both scenarios within their quarter limits.

These are planning scenarios, not approval of actual Linux captures. In the
live run, the sole phase projection is made after all small captures and before
any small reference call, using their actual counts/bytes and remaining time.
Nine through twelve attempts are eligible, but larger captures can still exceed
the quarter rule and stop as PARTIAL; more than twelve always stops as PARTIAL.
A slower model, deadline exhaustion or cleanup failure also retains evidence and
exits PARTIAL. The fixed reference counts, cleanup reserve and deadline checks
remain authoritative.

These checks exited 0; the home-path search printed 0:

```sh
bash -n tests/pipeline_p8/build.sh
git diff --check
git diff --exit-code 42759f81 -- src/pure_capture_checkpoint.c src/pure_capture_checkpoint.h contracts src/core src/bpf tests/pure_recorder tests/test_pure_recorder_live.py Makefile scripts/check.sh tests/unit_tests.list tests/run_all.sh
rg -l '/User[s]/' src/pure_capture_checkpoint.c src/pure_capture_checkpoint.h src/pure_capture_loader.c tests/pipeline_p8 tests/test_pipeline_p8.py | wc -l
```

SHA-256 plus byte equality against `git show 42759f81:PATH` was asserted for the
writer/header and all four frozen recorder/live files; hashes equal the listed
round-3 hashes below. SEARCHED: the scope paths in the exact diff command and
the listed home-path search inputs. NOT SEARCHED: unrelated files and directories.
The final diff stat/status are printed at hand-back. No registration change,
local staging/commit, push, PR, kernel execution or software installation is owed
by this implementation; the wrapper receives `.codex-commit-msg`.

## Round 3: qualification harness evidence (787f63ac)

Preconditions passed: HEAD and `git rev-parse 787f63ac` both printed
`787f63ac4ac0412d51b3dd6692dd5a0458746736`; `gcc-16 --version` printed
`gcc-16 (Homebrew GCC 16.2.0) 16.2.0`. Work stayed on
`agent/1007-pipeline-p8`. The supplied brief excludes running brief/report gates;
the dispatch wrapper's exact-brief validation remains its responsibility.

The five changes are the bounded incremental receipt authority and qualified
oracle sampling, harness/child signal ownership with process-state records,
120-second matrix arms with the independent >=500 floor, five loader phase
costs, and real widened no-barrier controls first. All frozen files, writer
C/header, contracts, core, registration and L lifecycle files are unchanged.
Linux compilation, attachment, new phase measurements and the actual three-kernel
matrix remain UNRUN. Validation below reads retained Linux bytes on the Mac.

### Portable Done commands (both exit 0)

```sh
env CC=clang PYENV_VERSION=3.11.7 CFLAGS='-fsanitize=address,undefined -fno-omit-frame-pointer' python3 -B tests/test_pipeline_p8.py --all --seed 202612028 --generated 1024 --jobs 4 --reader-command auto
env CC=/opt/homebrew/bin/gcc-16 PYENV_VERSION=3.11.7 CFLAGS='-fsanitize=address,undefined -fno-omit-frame-pointer' python3 -B tests/test_pipeline_p8.py --all --seed 202612028 --generated 1024 --jobs 4 --reader-command auto
```

All output lines below are common to both commands, after normalizing only the
temporary C-reader executable path. The unchanged P5 reader command is shown.
Compiler runtimes and load averages were:

| compiler | elapsed seconds | load average (1/5/15 min) | exit |
|---|---:|---|---:|
| clang | 145.984 | 8.34228515625 / 8.123046875 / 7.91748046875 | 0 |
| gcc-16 | 196.973 | 8.2783203125 / 8.451171875 / 8.13525390625 | 0 |

```text
REFERENCE scenarios=137 matched=137
BATCHING records=128 independent_full_objects=PASS semantic_projection=IDENTICAL
WRITER histories=1024 differences=0 corpus_sha256=f93b92913cdd6b82dfa3c3a5215f5ffbeed205be9f25b49ca93598ad36305feb jobs=1/4
CONTAINER reference=PASS
COVERAGE required_zero=0 counters={"BUSY":2,"CLEAN":38,"NOT_COMPLETED":12,"PERSISTENT":31,"actual-close-failure":1,"copied-batch":1,"hotplug":1,"identity-0":1,"identity-1":1,"identity-2":1,"identity-3":1,"incomplete-recovery":10,"missing-cancellation":1,"operation-failure-5":1,"operation-failure-6":1,"persistent-nonrecovery":20,"raw":1,"reason-1":3,"reason-10":1,"reason-11":1,"reason-12":1,"reason-13":1,"reason-14":2,"reason-15":1,"reason-16":1,"reason-17":1,"reason-18":1,"reason-19":4,"reason-20":6,"reason-21":1,"reason-25":16,"reason-26":6,"reason-27":1,"reason-3":7,"reason-4":1,"reason-5":5,"reason-6":3,"reason-7":9,"reason-8":3,"reason-9":1,"receipt":34,"split-stopped":2,"sync-concurrent-drain":1}
P01 containers=71 prefixes=115487 violations=0
P02 containers=71 prefixes=114648 violations=0
P03 containers=43 prefixes=60 violations=0
P04 containers=3 prefixes=3 violations=0
P05 containers=71 prefixes=115487 violations=0
P06 containers=1 prefixes=489 violations=0
P07 containers=1 prefixes=1 violations=0
P08 containers=71 prefixes=71 violations=0
P09 containers=67 prefixes=67 violations=0
P10 containers=4 prefixes=4 violations=0
P11 containers=2 prefixes=2 violations=0
P12 containers=5 prefixes=5 violations=0
P13 containers=67 prefixes=67 violations=0
P14 containers=70 prefixes=600 violations=0
P15 containers=71 prefixes=115487 violations=0
P16 containers=1 prefixes=1 violations=0
P17 containers=2 prefixes=2 violations=0
P18 containers=66 prefixes=105 violations=0
P19 containers=71 prefixes=71 violations=0
P20 containers=1 prefixes=1 violations=0
PROPERTIES writer_bytes/corrupt/truncate P01-P20 violations=0
FAULTS PASS allocation clock counter setting inventory barrier drain short partial flush sync directory close reopen FINAL maxima
MUTANT M13/0 KILLED assertion=dependencies request=pending
MUTANT M14/0 KILLED assertion=writer-does-not-parse request=prefix-gap
MUTANT M16/0 KILLED assertion=assignment-ignored request=assignment-5
MUTANT M16/1 KILLED assertion=assignment-ignored request=assignment-6
MUTANT M27/0 KILLED assertion=inventory request=identity-change-0
MUTANT M27/1 KILLED assertion=inventory request=identity-change-1
MUTANT M27/2 KILLED assertion=inventory request=identity-change-2
MUTANT M27/3 KILLED assertion=inventory request=identity-change-3
MUTANT M41/0 KILLED assertion=W-before-barrier request=clean
MUTANT_TRACE M42/0 FAIL barrier missing
MUTANT M42/0 KILLED assertion=barrier request=clean
MUTANT_TRACE M43/0 FAIL BUSY target drain missing
MUTANT M43/0 KILLED assertion=BUSY request=busy
MUTANT_TRACE M43/1 FAIL dependencies: copied writes not waited
MUTANT M43/1 KILLED assertion=dependencies request=pending
MUTANT M44/0 KILLED assertion=release-before-sync request=slow-sync
MUTANT M45/0 KILLED assertion=publish-after-sync request=clean
MUTANT M46/0 KILLED assertion=actual-close request=close-error
MUTANT M47/0 KILLED assertion=directory-before-publish request=clean
MUTANT M52/0 KILLED assertion=audit-retry request=audit-transient-after
MUTANT M52/1 KILLED assertion=audit-retry request=audit-transient-before
MUTANT M52/2 KILLED assertion=audit-retry request=audit-transient-rise
MUTANT M54/0 KILLED assertion=attempt-represented request=counter-recovery
MUTANT M54/1 KILLED assertion=attempt-represented request=setting-recovery
MUTANT M54/2 KILLED assertion=attempt-represented request=call-recovery
MUTANT M54/3 KILLED assertion=attempt-represented request=drain-recovery
MUTANT M58/0 KILLED assertion=hotplug request=hotplug
MUTANT identity/0 KILLED assertion=descriptor request=clean
MUTANT data/0 KILLED assertion=data request=clean
MUTANT torn-continuation/0 KILLED assertion=torn-chain request=torn-write
MUTANT rebase/0 KILLED assertion=baseline request=loss-0
MUTANT u64/0 KILLED assertion=wide-sum request=wide
MUTANT reason/0 KILLED assertion=all-reasons request=unsafe
MUTANT self-receipt/0 KILLED assertion=prior-receipt request=empty
CONTROL added-file-sync FAIL one-sync: file sync before checkpoint or wrong count
MUTANT extra-sync/0 KILLED assertion=one-sync request=clean
MUTANT ignore-sync/0 KILLED assertion=failed-sync request=sync-error
MUTANT predicted-close/0 KILLED assertion=actual-close request=close-error
MUTANT_TRACE P11/0 FAIL publication-clean-frame: receipt must name CLEAN in this attempt
MUTANT P11/0 KILLED assertion=publication-clean-frame request=counter-recovery
MUTANT_TRACE P12/0 FAIL publication-no-errors: write/flush/operation error since checkpoint frame
MUTANT P12/0 KILLED assertion=publication-no-errors request=flush-error
MUTANT_TRACE P12/1 FAIL publication-no-errors: write/flush/operation error since checkpoint frame
MUTANT P12/1 KILLED assertion=publication-no-errors request=checkpoint-short-write
TRACE ids=14 killed=14 survived=0 invalid=0
PRODUCT_MUTANTS killed=12 survived=0 invalid=0
SCALE DATA-100000 total_work=25722711<=416386688 crc=12805534<=12812116 descriptor_calls=252<=912 bytes=6406026 write_calls=125 short_writes=0
SCALE DATA-1000000 total_work=257167779<=4163481472 crc=128049494<=128108828 descriptor_calls=2450<=7952 bytes=64054382 write_calls=1224 short_writes=0
SCALE idle-1000 total_work=1797608<=25835136 crc=392654<=793380 descriptor_calls=47009<=224184 bytes=396658 write_calls=1003 short_writes=0
SCALE idle-10000 total_work=17916608<=257963136 crc=3920654<=7921380 descriptor_calls=470009<=2240616 bytes=3960658 write_calls=10003 short_writes=0
SCALE inventory-1-1 total_work=12304<=125888 crc=1915<=3934 descriptor_calls=157<=648 bytes=1935 write_calls=7 short_writes=0
SCALE inventory-256-4096 total_work=2688896<=26221568 crc=391240<=782584 descriptor_calls=25717<=590128 bytes=391260 write_calls=7 short_writes=0
SCALE slow-drain-queue total_work=25721847<=416344896 crc=12804966<=12810796 descriptor_calls=380<=1136 bytes=6405366 write_calls=102 short_writes=0
SCALE short-fragmentation total_work=75048<=1142720 crc=33944<=35216 descriptor_calls=327<=360 bytes=17576 write_calls=137 short_writes=131
SCALE_COUNTERS PASS repeated-descriptor=CAUGHT buffer-shrink=CAUGHT CRC-repeat=CAUGHT
SELF_TEST PASS survivor crash unrelated wrong-request controls=4
HARNESS_CONTROLS corruptions=4 rejected=4
LOADER_SYNTAX compiler=clang std=c11 PASS stubs=syntax-and-warnings-only behavior=UNRUN
LOADER_SYNTAX compiler=clang std=gnu11 PASS stubs=syntax-and-warnings-only behavior=UNRUN
LOADER_SYNTAX compiler=/opt/homebrew/bin/gcc-16 std=c11 PASS stubs=syntax-and-warnings-only behavior=UNRUN
LOADER_SYNTAX compiler=/opt/homebrew/bin/gcc-16 std=gnu11 PASS stubs=syntax-and-warnings-only behavior=UNRUN
LOADER_HASH_HELPER SHA256 vectors=9 differences=0 Linux-build=UNRUN
LOADER_UUID cases=8 PASS
LOADER_CPU_INVENTORY parser_cases=18 identity_cases=9 reader_errors=17 PASS Linux-build=UNRUN
PERSISTENCE_MODEL PASS crash_prefixes=51438 late_delivery_controls=2
C_READER command=<temporary>/c-reader/driver '<external-scratch>'
C_READER prefixes=ALL differences=0 checked=319369 occurrences=1552480 unique_containers=228 schedules=1/7/64/4096/frames
CLEAN_TRACE DATA -> W -> AUDIT_BEFORE -> BARRIER -> AUDIT_AFTER -> DRAIN_LOCK -> WAIT_WRITES -> PRODUCER(1) -> PRODUCER(2) -> DRAIN_TARGETS -> DRAIN_UNLOCK -> CHECKPOINT_CLEAN -> FLUSH -> SYNC_CHECKPOINT -> SYNC_CHECKPOINT.return=0 -> SYNC_DIRECTORY -> SYNC_DIRECTORY.return=0 -> SYNC_RECEIPT
```

```sh
python3 -B tests/pipeline_p8/qualify.py --self-test
```

Exit 0; the signal regression is portable-process evidence, with the exact
Linux launcher still owed on each kernel:

```text
VALIDATOR_BYPASS CAUGHT validator-equivalence selected-prefix
VALIDATOR_BUDGET INCOMPLETE exhausted=CAUGHT
VALIDATOR_WORK_BOUND INCOMPLETE exhausted=CAUGHT
VALIDATOR_EQUIVALENCE frozen=137 malformed_no_bytes=1 small_streams=12 byte_prefixes=14380 adversarial_histories=710 differences=0 reference_k=4
SIGNAL_REGRESSION PASS launcher=setsid(2) nohup portable ignored=INT,QUIT blocked=INT,QUIT stop=graceful cleanup=verified children=1
RECEIPT_WORKER INCOMPLETE exhausted=CAUGHT mode=reserve
RECEIPT_WORKER INCOMPLETE exhausted=CAUGHT mode=supervised
SELF_TEST_CONTROL unconfirmed-receipt CAUGHT receipt-reader-confirmation
SELF_TEST_CONTROL empty-A CAUGHT Test A: empty/insufficient process capture
SELF_TEST_CONTROL empty-B CAUGHT Test B: empty/insufficient process capture
SELF_TEST_CONTROL count-A CAUGHT fewer than 500 checkpoints/run
SELF_TEST_CONTROL count-B CAUGHT fewer than 500 checkpoints/run
PERSISTENCE_MODEL PASS missing-file-sync=CAUGHT missing-directory-sync=CAUGHT
SELF_TEST PASS strict/equal stamps matrix audit controls validation omission identity cost persistence empty-capture receipt-confirmation
TIMING elapsed_seconds=21.623 load_average=(14.462890625, 14.17041015625, 11.4296875)
```

`bash -n tests/pipeline_p8/build.sh` and `git diff --check` exited 0.
A separate invocation of `loader_syntax()` also exited 0 for clang and gcc-16,
with both c11 and gnu11 and the same warning/stub flags as the full commands.
Stubs still establish syntax/warnings only; native libbpf behavior is UNRUN.

### Retained first-run receipts

k=4 was fixed before these measurements. The complete independent validator
and the frozen reference prefix calls run in the same supervised worker, with
separate counts and timings. Byte visits count requested source reads, record
visits count local checks and suffix-minimum visits, and state visits count
radix-queue moves/searches, exit sorting and selected/evidence history visits.
They are logical work counters, not a CPU-instruction count.

```text
RECEIPTS kernel=el8-4.18 run=retained-attempt1 receipts=369 validator=369 reference=4
RECEIPT_WORK {"kernel": "el8-4.18", "validator": 369, "reference": 4, "reference_k": 4, "byte_visits": 288521610, "record_visits": 8999330, "state_visits": 123896331, "validator_elapsed_seconds": 112.45779095916077, "reference_elapsed_seconds": 98.07458337489516, "elapsed_seconds": 210.53237583395094, "load_average": [16.095703125, 14.10302734375, 11.1298828125]}
TIMING elapsed_seconds= 210.83549325028434 load_average= (16.095703125, 14.10302734375, 11.1298828125)
RECEIPTS kernel=ubuntu-6.8 run=retained-attempt1 receipts=550 validator=550 reference=4
RECEIPT_WORK {"kernel": "ubuntu-6.8", "validator": 550, "reference": 4, "reference_k": 4, "byte_visits": 221959991, "record_visits": 6914760, "state_visits": 93821887, "validator_elapsed_seconds": 97.55337008321658, "reference_elapsed_seconds": 37.852278833743185, "elapsed_seconds": 135.40565033303574, "load_average": [12.3427734375, 13.59619140625, 11.38427734375]}
TIMING elapsed_seconds= 135.73374620825052 load_average= (12.3427734375, 13.59619140625, 11.38427734375)
```

To repeat, set `P8_RETAINED_ROOT` to the external retained qualification root:

```sh
python3 -B -u - <<'PYCODE'
import json, os, sys, time
from pathlib import Path
sys.path.insert(0, 'tests/pipeline_p8')
import qualify
for kernel in ('el8-4.18', 'ubuntu-6.8'):
    folder = Path(os.environ['P8_RETAINED_ROOT']) / kernel / 'evidence-attempt1-launcher-sigign/widened-1-select1-0'
    log = (folder/'recorder.log').read_text()
    receipts = len(qualify.RECEIPT.findall(log))
    result = qualify.confirm_receipts(folder/'capture.container', log, None, deadline=time.monotonic()+1200)
    assert result['receipts'] == receipts
    print(qualify.receipt_line(kernel, 'retained-attempt1', receipts, result['validator'], result['reference']), flush=True)
    print('RECEIPT_WORK '+json.dumps(dict(kernel=kernel, **result)), flush=True)
PYCODE
```

A manual staged-L check used the
unchanged four modules from `c264a0d9`: its actual `Harness.command()` and
`Harness.output()` both launched ordinary Python targets through the facade.
Both targets checked unblocked/default termination state, and both process
records were present: `LIFECYCLE_LAUNCH commands=2 four_module_facades=PASS
state_records=2 defaults=PASS`, 0.157 seconds at load
5.2998046875 / 8.783203125 / 8.888671875, exit 0. No cluster or BPF was started.

### Writer compatibility and scope

The old/new byte check built `git show 787f63ac:src/pure_capture_checkpoint.c`
and the working-tree writer with the current mock driver, then gave both the
same `cases.generated(ref, 202612028, 1024)` requests and compared each output
file byte for byte: `OLD_NEW histories=1024 bytes_differences=0`, exit 0,
2.191 seconds at load 7.6474609375 / 7.85009765625 / 7.79150390625. The writer
source and header also hash identically to that commit:

```text
src/pure_capture_checkpoint.c 5e07c51a5af1b8151745f2a33bb1f81bf880a80141bcbe7732a921df4fcc90b9
src/pure_capture_checkpoint.h 1c358669258e2b6df2af36059023e333bfb91355bd5308643813bd7151edd9e9
src/bpf/pure_recorder.bpf.c 9593516deda457403b3feec5ab8c732056252da884225ddf91a268e36bce4d10
src/bpf/stretch.h d658fd4721c1eef0ad983cc25245336028a27c5df4978018a3789061d5ae7ac6
tests/pure_recorder/k22.c 4e460d39196e77f549255d4a805dfb2fe0b845937266574ca10529286952d782
tests/test_pure_recorder_live.py 8ae2cf29cc20a0a071deabf96abd9db1caf6e3f205def22312de2e3d7fc4d694
```

Each hash was computed with SHA-256 on current bytes and compared to
`git show 787f63ac:PATH`, with equality asserted. These scope checks exited 0:

```sh
git diff --exit-code 787f63ac -- contracts src/core src/bpf tests/pure_recorder tests/test_pure_recorder_live.py Makefile tests/run_all.sh scripts/check.sh tests/unit_tests.list
rg -l '/User[s]/' src/pure_capture_checkpoint.c src/pure_capture_checkpoint.h src/pure_capture_loader.c tests/pipeline_p8 tests/test_pipeline_p8.py | wc -l
```

The first command printed nothing; the second printed 0. The final stat/status
are reported at hand-back; new files appear in status rather than unstaged diff
statistics. No local commit, push or PR was made. Registration remains the
separate lead-owned work described above. The existing loader adaptation diff
below is historical; the round-3 loader delta is instrumentation only.

## Correction round (e7be4520)

The correction precondition HEAD and `git rev-parse e7be4520` both returned
`e7be4520b0a9ad3f3c6666381dd8db80ba40d656`; `gcc-16 --version` returned
`gcc-16 (Homebrew GCC 16.2.0) 16.2.0`. The lead's exact correction-brief
SHA-256 is `4cec4e6151f71494395acf1a70747309d5aae7f82b0f64e16cd44c46a5b976ff`,
matching its recorded wrapper gate pass. No brief/report gate was rerun here.
This is the one correction round; kernel builds and execution remain UNRUN.

The full adapter now compiles with both clang and GCC 16 under the host flags
from `build.sh`: `-std=c11 -O2 -g -Wall -Wextra -Werror -pedantic -pthread`.
The default portable runner checks both compilers on macOS, with both `c11`
and `gnu11`, using `-fsyntax-only`. No warnings are disabled. The complete
translation unit is checked, including code not reached by portable helpers.
The signed default thread count is converted to unsigned long before the
conditional expression; existing count guards remain. The fixed `%4095s`
scan now has a 4096-byte destination on macOS too (Linux's size is unchanged).
The quiesce key's existing x86 CPU-0 premise is documented without changing it.

The new minimal headers are `stubs/bpf/{libbpf.h,bpf.h}`,
`stubs/linux/bpf.h`, `stubs/sys/epoll.h` and `stubs/gelf.h`.
`stubs/platform.h` supplies `environ` and the Linux syscall declaration/number
while avoiding Darwin's deprecated syscall interface. Other standard/POSIX
headers come from the host SDK. These declarations prove **syntax and warnings
only**, not ABI compatibility, libbpf behavior, Linux linkage, attachment or
runtime behavior; the stubs are never used by the Linux build.

Direct commands (exit 0 after the correction):

```sh
/opt/homebrew/bin/gcc-16 -fsyntax-only -std=gnu11 -O2 -g -Wall -Wextra -Werror -pedantic -pthread -Itests/pipeline_p8/stubs -include tests/pipeline_p8/stubs/platform.h -Isrc src/pure_capture_loader.c
clang -fsyntax-only -std=gnu11 -O2 -g -Wall -Wextra -Werror -pedantic -pthread -Itests/pipeline_p8/stubs -include tests/pipeline_p8/stubs/platform.h -Isrc src/pure_capture_loader.c
```

The same GCC command against the old loader failed with exit 1, before the fix:

```text
src/pure_capture_loader.c:1983:85: error: operand of '?:' changes signedness from 'int' to 'long unsigned int' due to unsignedness of other operand [-Werror=sign-compare]
1983 | reader_threads=getenv("K16_THREADS") ? strtoul(getenv("K16_THREADS"),0,0) : (ncpu+7)/8;
```

The whole loader was checked, rather than only the reported expression.
Native GCC 8.5/13 and the real Linux headers/libraries are still lead-run
obligations; the Mac GCC 16 compile cannot substitute for them.

The directory-sync model now retries only while no successful directory sync
has happened, matching the unchanged writer. Fixed witnesses cover a first-call
failure and an injected second-call failure that must never be reached after
first-call success. Writer C and its public header remain byte-identical to
`e7be4520`; no second file sync or other writer procedure change was made.

### Measured correction evidence

Both complete runs exited 0, sequentially, with ASan and UBSan enabled.
The machine was shared; no idle-machine or wall-clock pass is claimed.
The default C reader is `auto`; the actual command uses the temporary P5
driver and an external scratch directory, normalized below.

```sh
env CC=clang PYENV_VERSION=3.11.7 CFLAGS='-fsanitize=address,undefined -fno-omit-frame-pointer' python3 -B tests/test_pipeline_p8.py --all --seed 202612028 --generated 1024 --jobs 4 --reader-command auto
```

```text
REFERENCE scenarios=137 matched=137
BATCHING records=128 independent_full_objects=PASS semantic_projection=IDENTICAL
WRITER histories=1024 differences=0 corpus_sha256=f93b92913cdd6b82dfa3c3a5215f5ffbeed205be9f25b49ca93598ad36305feb jobs=1/4
CONTAINER reference=PASS
COVERAGE required_zero=0 counters={"BUSY":2,"CLEAN":38,"NOT_COMPLETED":12,"PERSISTENT":31,"actual-close-failure":1,"copied-batch":1,"hotplug":1,"identity-0":1,"identity-1":1,"identity-2":1,"identity-3":1,"incomplete-recovery":10,"missing-cancellation":1,"operation-failure-5":1,"operation-failure-6":1,"persistent-nonrecovery":20,"raw":1,"reason-1":3,"reason-10":1,"reason-11":1,"reason-12":1,"reason-13":1,"reason-14":2,"reason-15":1,"reason-16":1,"reason-17":1,"reason-18":1,"reason-19":4,"reason-20":6,"reason-21":1,"reason-25":16,"reason-26":6,"reason-27":1,"reason-3":7,"reason-4":1,"reason-5":5,"reason-6":3,"reason-7":9,"reason-8":3,"reason-9":1,"receipt":34,"split-stopped":2,"sync-concurrent-drain":1}
P01 containers=71 prefixes=115487 violations=0
P02 containers=71 prefixes=114648 violations=0
P03 containers=43 prefixes=60 violations=0
P04 containers=3 prefixes=3 violations=0
P05 containers=71 prefixes=115487 violations=0
P06 containers=1 prefixes=489 violations=0
P07 containers=1 prefixes=1 violations=0
P08 containers=71 prefixes=71 violations=0
P09 containers=67 prefixes=67 violations=0
P10 containers=4 prefixes=4 violations=0
P11 containers=2 prefixes=2 violations=0
P12 containers=5 prefixes=5 violations=0
P13 containers=67 prefixes=67 violations=0
P14 containers=70 prefixes=600 violations=0
P15 containers=71 prefixes=115487 violations=0
P16 containers=1 prefixes=1 violations=0
P17 containers=2 prefixes=2 violations=0
P18 containers=66 prefixes=105 violations=0
P19 containers=71 prefixes=71 violations=0
P20 containers=1 prefixes=1 violations=0
PROPERTIES writer_bytes/corrupt/truncate P01-P20 violations=0
FAULTS PASS allocation clock counter setting inventory barrier drain short partial flush sync directory close reopen FINAL maxima
MUTANT M13/0 KILLED assertion=dependencies request=pending
MUTANT M14/0 KILLED assertion=writer-does-not-parse request=prefix-gap
MUTANT M16/0 KILLED assertion=assignment-ignored request=assignment-5
MUTANT M16/1 KILLED assertion=assignment-ignored request=assignment-6
MUTANT M27/0 KILLED assertion=inventory request=identity-change-0
MUTANT M27/1 KILLED assertion=inventory request=identity-change-1
MUTANT M27/2 KILLED assertion=inventory request=identity-change-2
MUTANT M27/3 KILLED assertion=inventory request=identity-change-3
MUTANT M41/0 KILLED assertion=W-before-barrier request=clean
MUTANT_TRACE M42/0 FAIL barrier missing
MUTANT M42/0 KILLED assertion=barrier request=clean
MUTANT_TRACE M43/0 FAIL BUSY target drain missing
MUTANT M43/0 KILLED assertion=BUSY request=busy
MUTANT_TRACE M43/1 FAIL dependencies: copied writes not waited
MUTANT M43/1 KILLED assertion=dependencies request=pending
MUTANT M44/0 KILLED assertion=release-before-sync request=slow-sync
MUTANT M45/0 KILLED assertion=publish-after-sync request=clean
MUTANT M46/0 KILLED assertion=actual-close request=close-error
MUTANT M47/0 KILLED assertion=directory-before-publish request=clean
MUTANT M52/0 KILLED assertion=audit-retry request=audit-transient-after
MUTANT M52/1 KILLED assertion=audit-retry request=audit-transient-before
MUTANT M52/2 KILLED assertion=audit-retry request=audit-transient-rise
MUTANT M54/0 KILLED assertion=attempt-represented request=counter-recovery
MUTANT M54/1 KILLED assertion=attempt-represented request=setting-recovery
MUTANT M54/2 KILLED assertion=attempt-represented request=call-recovery
MUTANT M54/3 KILLED assertion=attempt-represented request=drain-recovery
MUTANT M58/0 KILLED assertion=hotplug request=hotplug
MUTANT identity/0 KILLED assertion=descriptor request=clean
MUTANT data/0 KILLED assertion=data request=clean
MUTANT torn-continuation/0 KILLED assertion=torn-chain request=torn-write
MUTANT rebase/0 KILLED assertion=baseline request=loss-0
MUTANT u64/0 KILLED assertion=wide-sum request=wide
MUTANT reason/0 KILLED assertion=all-reasons request=unsafe
MUTANT self-receipt/0 KILLED assertion=prior-receipt request=empty
CONTROL added-file-sync FAIL one-sync: file sync before checkpoint or wrong count
MUTANT extra-sync/0 KILLED assertion=one-sync request=clean
MUTANT ignore-sync/0 KILLED assertion=failed-sync request=sync-error
MUTANT predicted-close/0 KILLED assertion=actual-close request=close-error
MUTANT_TRACE P11/0 FAIL publication-clean-frame: receipt must name CLEAN in this attempt
MUTANT P11/0 KILLED assertion=publication-clean-frame request=counter-recovery
MUTANT_TRACE P12/0 FAIL publication-no-errors: write/flush/operation error since checkpoint frame
MUTANT P12/0 KILLED assertion=publication-no-errors request=flush-error
MUTANT_TRACE P12/1 FAIL publication-no-errors: write/flush/operation error since checkpoint frame
MUTANT P12/1 KILLED assertion=publication-no-errors request=checkpoint-short-write
TRACE ids=14 killed=14 survived=0 invalid=0
PRODUCT_MUTANTS killed=12 survived=0 invalid=0
SCALE DATA-100000 total_work=25722711<=416386688 crc=12805534<=12812116 descriptor_calls=252<=912 bytes=6406026 write_calls=125 short_writes=0
SCALE DATA-1000000 total_work=257167779<=4163481472 crc=128049494<=128108828 descriptor_calls=2450<=7952 bytes=64054382 write_calls=1224 short_writes=0
SCALE idle-1000 total_work=1797608<=25835136 crc=392654<=793380 descriptor_calls=47009<=224184 bytes=396658 write_calls=1003 short_writes=0
SCALE idle-10000 total_work=17916608<=257963136 crc=3920654<=7921380 descriptor_calls=470009<=2240616 bytes=3960658 write_calls=10003 short_writes=0
SCALE inventory-1-1 total_work=12304<=125888 crc=1915<=3934 descriptor_calls=157<=648 bytes=1935 write_calls=7 short_writes=0
SCALE inventory-256-4096 total_work=2688896<=26221568 crc=391240<=782584 descriptor_calls=25717<=590128 bytes=391260 write_calls=7 short_writes=0
SCALE slow-drain-queue total_work=25721847<=416344896 crc=12804966<=12810796 descriptor_calls=380<=1136 bytes=6405366 write_calls=102 short_writes=0
SCALE short-fragmentation total_work=75048<=1142720 crc=33944<=35216 descriptor_calls=327<=360 bytes=17576 write_calls=137 short_writes=131
SCALE_COUNTERS PASS repeated-descriptor=CAUGHT buffer-shrink=CAUGHT CRC-repeat=CAUGHT
SELF_TEST PASS survivor crash unrelated wrong-request controls=4
HARNESS_CONTROLS corruptions=4 rejected=4
LOADER_SYNTAX compiler=clang std=c11 PASS stubs=syntax-and-warnings-only behavior=UNRUN
LOADER_SYNTAX compiler=clang std=gnu11 PASS stubs=syntax-and-warnings-only behavior=UNRUN
LOADER_SYNTAX compiler=/opt/homebrew/bin/gcc-16 std=c11 PASS stubs=syntax-and-warnings-only behavior=UNRUN
LOADER_SYNTAX compiler=/opt/homebrew/bin/gcc-16 std=gnu11 PASS stubs=syntax-and-warnings-only behavior=UNRUN
LOADER_HASH_HELPER SHA256 vectors=9 differences=0 Linux-build=UNRUN
LOADER_UUID cases=8 PASS
LOADER_CPU_INVENTORY parser_cases=18 identity_cases=9 reader_errors=17 PASS Linux-build=UNRUN
PERSISTENCE_MODEL PASS crash_prefixes=51438 late_delivery_controls=2
C_READER command=<temporary>/c-reader/driver '<external-scratch>'
C_READER prefixes=ALL differences=0 checked=319369 occurrences=1552480 unique_containers=228 schedules=1/7/64/4096/frames
CLEAN_TRACE DATA -> W -> AUDIT_BEFORE -> BARRIER -> AUDIT_AFTER -> DRAIN_LOCK -> WAIT_WRITES -> PRODUCER(1) -> PRODUCER(2) -> DRAIN_TARGETS -> DRAIN_UNLOCK -> CHECKPOINT_CLEAN -> FLUSH -> SYNC_CHECKPOINT -> SYNC_CHECKPOINT.return=0 -> SYNC_DIRECTORY -> SYNC_DIRECTORY.return=0 -> SYNC_RECEIPT
TIMING elapsed_seconds=205.125 load_average=(68.16357421875, 52.49267578125, 31.29052734375)
exit_status=0
```

```sh
env CC=/opt/homebrew/bin/gcc-16 PYENV_VERSION=3.11.7 CFLAGS='-fsanitize=address,undefined -fno-omit-frame-pointer' python3 -B tests/test_pipeline_p8.py --all --seed 202612028 --generated 1024 --jobs 4 --reader-command auto
```

```text
REFERENCE scenarios=137 matched=137
BATCHING records=128 independent_full_objects=PASS semantic_projection=IDENTICAL
WRITER histories=1024 differences=0 corpus_sha256=f93b92913cdd6b82dfa3c3a5215f5ffbeed205be9f25b49ca93598ad36305feb jobs=1/4
CONTAINER reference=PASS
COVERAGE required_zero=0 counters={"BUSY":2,"CLEAN":38,"NOT_COMPLETED":12,"PERSISTENT":31,"actual-close-failure":1,"copied-batch":1,"hotplug":1,"identity-0":1,"identity-1":1,"identity-2":1,"identity-3":1,"incomplete-recovery":10,"missing-cancellation":1,"operation-failure-5":1,"operation-failure-6":1,"persistent-nonrecovery":20,"raw":1,"reason-1":3,"reason-10":1,"reason-11":1,"reason-12":1,"reason-13":1,"reason-14":2,"reason-15":1,"reason-16":1,"reason-17":1,"reason-18":1,"reason-19":4,"reason-20":6,"reason-21":1,"reason-25":16,"reason-26":6,"reason-27":1,"reason-3":7,"reason-4":1,"reason-5":5,"reason-6":3,"reason-7":9,"reason-8":3,"reason-9":1,"receipt":34,"split-stopped":2,"sync-concurrent-drain":1}
P01 containers=71 prefixes=115487 violations=0
P02 containers=71 prefixes=114648 violations=0
P03 containers=43 prefixes=60 violations=0
P04 containers=3 prefixes=3 violations=0
P05 containers=71 prefixes=115487 violations=0
P06 containers=1 prefixes=489 violations=0
P07 containers=1 prefixes=1 violations=0
P08 containers=71 prefixes=71 violations=0
P09 containers=67 prefixes=67 violations=0
P10 containers=4 prefixes=4 violations=0
P11 containers=2 prefixes=2 violations=0
P12 containers=5 prefixes=5 violations=0
P13 containers=67 prefixes=67 violations=0
P14 containers=70 prefixes=600 violations=0
P15 containers=71 prefixes=115487 violations=0
P16 containers=1 prefixes=1 violations=0
P17 containers=2 prefixes=2 violations=0
P18 containers=66 prefixes=105 violations=0
P19 containers=71 prefixes=71 violations=0
P20 containers=1 prefixes=1 violations=0
PROPERTIES writer_bytes/corrupt/truncate P01-P20 violations=0
FAULTS PASS allocation clock counter setting inventory barrier drain short partial flush sync directory close reopen FINAL maxima
MUTANT M13/0 KILLED assertion=dependencies request=pending
MUTANT M14/0 KILLED assertion=writer-does-not-parse request=prefix-gap
MUTANT M16/0 KILLED assertion=assignment-ignored request=assignment-5
MUTANT M16/1 KILLED assertion=assignment-ignored request=assignment-6
MUTANT M27/0 KILLED assertion=inventory request=identity-change-0
MUTANT M27/1 KILLED assertion=inventory request=identity-change-1
MUTANT M27/2 KILLED assertion=inventory request=identity-change-2
MUTANT M27/3 KILLED assertion=inventory request=identity-change-3
MUTANT M41/0 KILLED assertion=W-before-barrier request=clean
MUTANT_TRACE M42/0 FAIL barrier missing
MUTANT M42/0 KILLED assertion=barrier request=clean
MUTANT_TRACE M43/0 FAIL BUSY target drain missing
MUTANT M43/0 KILLED assertion=BUSY request=busy
MUTANT_TRACE M43/1 FAIL dependencies: copied writes not waited
MUTANT M43/1 KILLED assertion=dependencies request=pending
MUTANT M44/0 KILLED assertion=release-before-sync request=slow-sync
MUTANT M45/0 KILLED assertion=publish-after-sync request=clean
MUTANT M46/0 KILLED assertion=actual-close request=close-error
MUTANT M47/0 KILLED assertion=directory-before-publish request=clean
MUTANT M52/0 KILLED assertion=audit-retry request=audit-transient-after
MUTANT M52/1 KILLED assertion=audit-retry request=audit-transient-before
MUTANT M52/2 KILLED assertion=audit-retry request=audit-transient-rise
MUTANT M54/0 KILLED assertion=attempt-represented request=counter-recovery
MUTANT M54/1 KILLED assertion=attempt-represented request=setting-recovery
MUTANT M54/2 KILLED assertion=attempt-represented request=call-recovery
MUTANT M54/3 KILLED assertion=attempt-represented request=drain-recovery
MUTANT M58/0 KILLED assertion=hotplug request=hotplug
MUTANT identity/0 KILLED assertion=descriptor request=clean
MUTANT data/0 KILLED assertion=data request=clean
MUTANT torn-continuation/0 KILLED assertion=torn-chain request=torn-write
MUTANT rebase/0 KILLED assertion=baseline request=loss-0
MUTANT u64/0 KILLED assertion=wide-sum request=wide
MUTANT reason/0 KILLED assertion=all-reasons request=unsafe
MUTANT self-receipt/0 KILLED assertion=prior-receipt request=empty
CONTROL added-file-sync FAIL one-sync: file sync before checkpoint or wrong count
MUTANT extra-sync/0 KILLED assertion=one-sync request=clean
MUTANT ignore-sync/0 KILLED assertion=failed-sync request=sync-error
MUTANT predicted-close/0 KILLED assertion=actual-close request=close-error
MUTANT_TRACE P11/0 FAIL publication-clean-frame: receipt must name CLEAN in this attempt
MUTANT P11/0 KILLED assertion=publication-clean-frame request=counter-recovery
MUTANT_TRACE P12/0 FAIL publication-no-errors: write/flush/operation error since checkpoint frame
MUTANT P12/0 KILLED assertion=publication-no-errors request=flush-error
MUTANT_TRACE P12/1 FAIL publication-no-errors: write/flush/operation error since checkpoint frame
MUTANT P12/1 KILLED assertion=publication-no-errors request=checkpoint-short-write
TRACE ids=14 killed=14 survived=0 invalid=0
PRODUCT_MUTANTS killed=12 survived=0 invalid=0
SCALE DATA-100000 total_work=25722711<=416386688 crc=12805534<=12812116 descriptor_calls=252<=912 bytes=6406026 write_calls=125 short_writes=0
SCALE DATA-1000000 total_work=257167779<=4163481472 crc=128049494<=128108828 descriptor_calls=2450<=7952 bytes=64054382 write_calls=1224 short_writes=0
SCALE idle-1000 total_work=1797608<=25835136 crc=392654<=793380 descriptor_calls=47009<=224184 bytes=396658 write_calls=1003 short_writes=0
SCALE idle-10000 total_work=17916608<=257963136 crc=3920654<=7921380 descriptor_calls=470009<=2240616 bytes=3960658 write_calls=10003 short_writes=0
SCALE inventory-1-1 total_work=12304<=125888 crc=1915<=3934 descriptor_calls=157<=648 bytes=1935 write_calls=7 short_writes=0
SCALE inventory-256-4096 total_work=2688896<=26221568 crc=391240<=782584 descriptor_calls=25717<=590128 bytes=391260 write_calls=7 short_writes=0
SCALE slow-drain-queue total_work=25721847<=416344896 crc=12804966<=12810796 descriptor_calls=380<=1136 bytes=6405366 write_calls=102 short_writes=0
SCALE short-fragmentation total_work=75048<=1142720 crc=33944<=35216 descriptor_calls=327<=360 bytes=17576 write_calls=137 short_writes=131
SCALE_COUNTERS PASS repeated-descriptor=CAUGHT buffer-shrink=CAUGHT CRC-repeat=CAUGHT
SELF_TEST PASS survivor crash unrelated wrong-request controls=4
HARNESS_CONTROLS corruptions=4 rejected=4
LOADER_SYNTAX compiler=clang std=c11 PASS stubs=syntax-and-warnings-only behavior=UNRUN
LOADER_SYNTAX compiler=clang std=gnu11 PASS stubs=syntax-and-warnings-only behavior=UNRUN
LOADER_SYNTAX compiler=/opt/homebrew/bin/gcc-16 std=c11 PASS stubs=syntax-and-warnings-only behavior=UNRUN
LOADER_SYNTAX compiler=/opt/homebrew/bin/gcc-16 std=gnu11 PASS stubs=syntax-and-warnings-only behavior=UNRUN
LOADER_HASH_HELPER SHA256 vectors=9 differences=0 Linux-build=UNRUN
LOADER_UUID cases=8 PASS
LOADER_CPU_INVENTORY parser_cases=18 identity_cases=9 reader_errors=17 PASS Linux-build=UNRUN
PERSISTENCE_MODEL PASS crash_prefixes=51438 late_delivery_controls=2
C_READER command=<temporary>/c-reader/driver '<external-scratch>'
C_READER prefixes=ALL differences=0 checked=319369 occurrences=1552480 unique_containers=228 schedules=1/7/64/4096/frames
CLEAN_TRACE DATA -> W -> AUDIT_BEFORE -> BARRIER -> AUDIT_AFTER -> DRAIN_LOCK -> WAIT_WRITES -> PRODUCER(1) -> PRODUCER(2) -> DRAIN_TARGETS -> DRAIN_UNLOCK -> CHECKPOINT_CLEAN -> FLUSH -> SYNC_CHECKPOINT -> SYNC_CHECKPOINT.return=0 -> SYNC_DIRECTORY -> SYNC_DIRECTORY.return=0 -> SYNC_RECEIPT
TIMING elapsed_seconds=143.230 load_average=(16.68701171875, 39.54736328125, 29.66357421875)
exit_status=0
```

Qualification harness self-test (exit 0):

```sh
python3 -B tests/pipeline_p8/qualify.py --self-test
```

```text
SELF_TEST_CONTROL unconfirmed-receipt CAUGHT receipt-reader-confirmation
SELF_TEST_CONTROL empty-A CAUGHT Test A: empty/insufficient process capture
SELF_TEST_CONTROL empty-B CAUGHT Test B: empty/insufficient process capture
PERSISTENCE_MODEL PASS missing-file-sync=CAUGHT missing-directory-sync=CAUGHT
SELF_TEST PASS strict/equal stamps matrix audit controls validation omission identity cost persistence empty-capture receipt-confirmation
TIMING elapsed_seconds=0.135 load_average=(59.3994140625, 51.90185546875, 31.92041015625)
exit_status=0
```

This also checks that a process plus a terminal record counts as one process
record, and that successful real-byte receipt confirmation is reached before
the unconfirmed-receipt control is exercised.



### Old/new and scope evidence

The writer C is unchanged. For the requested one migration run, both the old
and current writer were nevertheless built and executed on the union of the
old/new 1,024 seeded histories and both fixed corpora. Every byte, callback trace
and execution outcome (except scratch filenames) agreed. This is a migration
check; the independent reference remains the authority in the full gates above.
The external script was run once, then removed during cleanup:

```sh
env CC=clang PYENV_VERSION=3.11.7 CFLAGS='-fsanitize=address,undefined -fno-omit-frame-pointer' python3 -B /private/tmp/p8-correction-old-new.py
```

```python
import importlib.util
import os
from pathlib import Path
import subprocess
import tempfile
import time
import types

started=time.monotonic()
root=Path.cwd()
spec=importlib.util.spec_from_file_location('p8_migration',root/'tests/test_pipeline_p8.py')
p8=importlib.util.module_from_spec(spec)
spec.loader.exec_module(p8)
ref=p8.cases.oracle()
old_source=subprocess.check_output(['git','show','e7be4520:src/pure_capture_checkpoint.c'],text=True)
assert old_source==(root/'src/pure_capture_checkpoint.c').read_text()
old_cases=types.ModuleType('old_p8_cases')
old_cases.__file__=str(root/'tests/pipeline_p8/cases.py')
exec(compile(subprocess.check_output(['git','show','e7be4520:tests/pipeline_p8/cases.py'],text=True),old_cases.__file__,'exec'),old_cases.__dict__)
old_rows=list(old_cases.generated(ref,202612028,1024))
new_rows=list(p8.cases.generated(ref,202612028,1024))
fixed=old_cases.fixed(ref)+p8.cases.fixed(ref)
rows=old_rows+new_rows+fixed
with tempfile.TemporaryDirectory(prefix='p8-old-new-') as scratch:
    work=Path(scratch)
    old=p8.build(work/'old',old_source)
    new=p8.build(work/'new')
    before=p8.run(old,rows,ref,work/'before')
    after=p8.run(new,rows,ref,work/'after')
    for c,a,b in zip(rows,before,after):
        assert a['raw']==b['raw'],c['name']+' byte migration'
        assert {k:v for k,v in a.items() if k!='file'}=={k:v for k,v in b.items() if k!='file'},c['name']+' execution/trace migration'
print(f'OLD_NEW writer_source=IDENTICAL old_histories=1024 new_histories=1024 fixed={len(fixed)} comparisons={len(rows)} bytes_differences=0 execution_trace_differences=0')
print(f'TIMING elapsed_seconds={time.monotonic()-started:.3f} load_average={os.getloadavg()}')
```

```text
OLD_NEW writer_source=IDENTICAL old_histories=1024 new_histories=1024 fixed=134 comparisons=2182 bytes_differences=0 execution_trace_differences=0
TIMING elapsed_seconds=3.284 load_average=(11.9521484375, 35.05029296875, 28.5126953125)
exit_status=0
```

Final scope/check commands:

```sh
bash -n tests/pipeline_p8/build.sh
git diff --check
git diff e7be4520 -- src/pure_capture_checkpoint.c src/pure_capture_checkpoint.h src/bpf tests/pure_recorder tests/test_pure_recorder_live.py src/core contracts Makefile tests/run_all.sh tests/unit_tests.list scripts
shasum -a 256 src/bpf/pure_recorder.bpf.c src/bpf/stretch.h tests/pure_recorder/k22.c
```

The first three each exited 0 with zero output bytes. Frozen-file hashes:

```text
9593516deda457403b3feec5ab8c732056252da884225ddf91a268e36bce4d10  src/bpf/pure_recorder.bpf.c
d658fd4721c1eef0ad983cc25245336028a27c5df4978018a3789061d5ae7ac6  src/bpf/stretch.h
4e460d39196e77f549255d4a805dfb2fe0b845937266574ca10529286952d782  tests/pure_recorder/k22.c
```

`ast.parse(..., feature_version=(3,11))` passed for the P8 runner and every P8
Python module. The final literal home-prefix grep returned 0; this equivalent
regex keeps the forbidden literal out of the report itself:

```sh
grep -rl '[/]Users/' src/pure_capture_checkpoint.c src/pure_capture_checkpoint.h src/pure_capture_loader.c tests/pipeline_p8 tests/test_pipeline_p8.py | wc -l
```

```text
0
```

The final handoff also ran `git diff e7be4520 --stat` and `git status --short`.
The changed paths are the adapter, P8 cases/mutants/qualification/runner/README
and the new syntax stub headers. No registration, core, contract, frozen file
or writer change is included. The wrapper's message is `.codex-commit-msg`.

The following small correction diff supplements the original adaptation
artifact below (which remains the reviewed snapshot at e7be4520):

```diff
diff --git a/src/pure_capture_loader.c b/src/pure_capture_loader.c
index 6c8cf4b1..a4c332f2 100644
--- a/src/pure_capture_loader.c
+++ b/src/pure_capture_loader.c
@@ -95,6 +95,8 @@ static int ring_create(unsigned size) {
 static int sync_audit_fd=-1;
 static int audit_observable=1;
 static int quiesce(int outer,int inner) {
+    /* x86 possible CPUs include 0: the first ring key also addresses the
+     * single-entry sync_calls audit map at key 0. */
     unsigned key=p8_cpu_ids[0];
     unsigned long before=0,after=0;
     if(sync_audit_fd>=0 && bpf_map_lookup_elem(sync_audit_fd,&key,&before)) return -1;
@@ -559,7 +561,7 @@ static int same_binary(unsigned pm,const char *bin,unsigned long *bias) {
     snprintf(proc,sizeof proc,"/proc/%u/maps",pm);
     FILE *f=fopen(proc,"r");
     if(!f) return -1;
-    char line[PATH_MAX+256],mapped[PATH_MAX],perms[8];
+    char line[PATH_MAX+256],mapped[4096],perms[8];
     unsigned long start,end,off;
     unsigned maj,min;
     unsigned long ino;
@@ -1980,7 +1982,7 @@ static int capture_main(int argc, char **argv) {
     signal(SIGINT, on_int);
     signal(SIGTERM, on_int);
     if(r1) {
-        reader_threads=getenv("K16_THREADS") ? strtoul(getenv("K16_THREADS"),0,0) : (ncpu+7)/8;
+        reader_threads=getenv("K16_THREADS") ? strtoul(getenv("K16_THREADS"),0,0) : ((unsigned long)ncpu+7)/8;
         if(!reader_threads || reader_threads>(unsigned)ncpu || reader_threads>256 || start_readers(rings)) {
             fprintf(stderr,"F7 reader start failed\n");
             return 1;
```

## Loader adaptation diff for review

The original e7be4520 adaptation diff below normalizes C statement layout and removes blank lines
on both sides, so frozen formatting does not hide the adaptation. The actual
frozen file remains byte-identical. The new source retains its F8 attribution.
This is a review artifact; independent Linux review/build/attachment is UNRUN.

The changes route unchanged record bytes into the container; retain stable
artifact FDs and actual identities; collect only attached program identities;
add a cumulative reader error counter while preserving legacy stopping guards;
exclude copied writes while noting/draining targets; release exclusion before
persistence; schedule empty-interval attempts; preserve close/terminal ordering;
and append verified FINAL. The self-describing container does not create the
legacy raw-stream format sidecar. Actual possible-CPU IDs, packed per-CPU ranks,
pre-barrier binding checks, exclusive output creation and strict UUID parsing
preserve the descriptor and file identities throughout the recording.

```diff
--- tests/pure_recorder/k22.c (layout normalized)
+++ src/pure_capture_loader.c (layout normalized)
@@ -1,5 +1,5 @@
 // F8 PR0-J3 test candidate. Fixed hash state, 64-byte records and tracked addresses.
-// K16_READER=0: K15_POLL_US polling; =1: R1 with K16_THREADS workers.
+// P8 adaptation uses R1 with K16_THREADS workers (K16_READER=1).
 // Mutants, injection, capacity overrides and diagnostic modes require K16G_TEST=1.
 #define _GNU_SOURCE
 #include <bpf/libbpf.h>
@@ -25,6 +25,56 @@
 #include <gelf.h>
 #include <sys/utsname.h>
 #include <stddef.h>
+/* P8 integration derived from frozen F8 PR0-J3 k22.c, whose attribution and
+ * capture/attachment/terminal logic are retained below. Container operations
+ * implement pure-checkpoint-v1 r4; the original loader remains frozen. */
+#include "pure_capture_checkpoint.h"
+#include <zlib.h>
+static pgwt_cp_writer *p8_writer;
+static pthread_mutex_t p8_drain_mutex=PTHREAD_MUTEX_INITIALIZER;
+static unsigned char p8_pending[65536];
+static size_t p8_pending_bytes;
+static int p8_emit(const void *,size_t);
+static int p8_open(struct bpf_object *,int,unsigned,const char *,const char *);
+static int p8_tick(void);
+static void p8_destroy(void);
+static int p8_barrier_outer=-1;
+static int p8_object_fd=-1,p8_table_fd=-1;
+static unsigned p8_ncpu,p8_nprograms;
+static unsigned p8_cpu_ids[256],p8_cpu_rank[256];
+static unsigned p8_identity_status,p8_identity_checked,p8_barrier_inventory_status;
+static unsigned long p8_interval_ms=1000;
+static unsigned p8_no_barrier;
+static const char *p8_path;
+static int p8_dir=-1;
+static struct stat p8_identity;
+static uint64_t p8_written;
+static uLong p8_written_crc;
+static unsigned long p8_barrier_ns,p8_fsync_ns,p8_directory_ns;
+static struct bpf_program *p8_attached[4096];
+static unsigned p8_nattached;
+static void p8_note_program(struct bpf_program *bp,struct bpf_link *link)
+{
+    if (!link || libbpf_get_error(link)) return;
+    for (unsigned i=0;i<p8_nattached;++i) {
+        if (p8_attached[i]==bp) return;
+    }
+    if (p8_nattached<4096) p8_attached[p8_nattached++]=bp;
+}
+static struct bpf_link *p8_attach(struct bpf_program *bp)
+{
+    struct bpf_link *link=bpf_program__attach(bp);
+    p8_note_program(bp,link);
+    return link;
+}
+static struct bpf_link *p8_uprobe(struct bpf_program *bp,bool ret,pid_t pid,const char *path,size_t offset)
+{
+    struct bpf_link *link=bpf_program__attach_uprobe(bp,ret,pid,path,offset);
+    p8_note_program(bp,link);
+    return link;
+}
+#define bpf_program__attach p8_attach
+#define bpf_program__attach_uprobe p8_uprobe
 /* mirror of struct bst in k15.bpf.c (state of one backend) */
 struct bst {
     unsigned long wptr, l_start, k_start, pre0, slp0, pre_cum, slp_cum, t_out, mut, t_wake;
@@ -45,7 +95,7 @@
 static int sync_audit_fd=-1;
 static int audit_observable=1;
 static int quiesce(int outer,int inner) {
-    unsigned key=0;
+    unsigned key=p8_cpu_ids[0];
     unsigned long before=0,after=0;
     if(sync_audit_fd>=0 && bpf_map_lookup_elem(sync_audit_fd,&key,&before)) return -1;
     // BPF_MAP_UPDATE_ELEM on a map-in-map waits in synchronize_rcu (EL8
@@ -69,6 +119,7 @@
 }
 static volatile int stop;
 static void on_int(int s) {
+    (void)s;
     stop = 1;
 }
 static int gate_fd = -1;
@@ -113,7 +164,8 @@
 }
 static unsigned drop_failure;
 static FILE *o;
-static unsigned long cnt[64], werr;
+static unsigned long cnt[64];
+static _Atomic unsigned long werr;
 static pthread_mutex_t output_lock=PTHREAD_MUTEX_INITIALIZER;
 static int output_opened,stop_evidence_written;
 static unsigned test_enabled,nstarted_readers;
@@ -128,12 +180,13 @@
 };
 _Static_assert(sizeof(struct rec)==64,"F7 record ABI");
 static int on_ev(void *c, void *d, size_t sz) {
+    (void)c;
     unsigned short kind;
     memcpy(&kind,(char *)d+sz-4,2);
     if(kind==60 && drop_failure) return 0;
     pthread_mutex_lock(&output_lock);
     if (kind < 64) cnt[kind]++;
-    if (o && fwrite(d, sz, 1, o) != 1) werr++;
+    if (p8_emit(d,sz)) werr++;
     pthread_mutex_unlock(&output_lock);
     return 0;
 }
@@ -227,7 +280,7 @@
         run_invalid=1;
     }
     pthread_mutex_lock(&output_lock);
-    if(o && fflush(o)) werr++;
+    /* The container writer owns all stream flush/error accounting. */
     pthread_mutex_unlock(&output_lock);
 }
 struct program_counter {
@@ -300,6 +353,14 @@
 };
 static struct mapped_ring mr[256];
 static _Atomic int reader_stop, reader_error;
+static _Atomic uint64_t p8_reader_errors;
+static void p8_reader_failed(void)
+{
+    /* The stopping flag bounds observations to the active/final drain passes;
+     * this cumulative count is never reset or substituted by that boolean. */
+    p8_reader_errors++;
+    reader_error=1;
+}
 static unsigned record_bytes=64, reader_threads, mutant_every;
 struct worker {
     pthread_t thread;
@@ -311,11 +372,11 @@
     if (!n) return;
     pthread_mutex_lock(&output_lock);
     for(unsigned i=0;i<64;i++) cnt[i]+=counts[i];
-    if (o && fwrite(buf,1,n,o)!=n) werr++;
+    if (p8_emit(buf,n)) werr++;
     pthread_mutex_unlock(&output_lock);
     memset(counts,0,64*sizeof(*counts));
 }
-static void drain_bulk(struct worker *w,unsigned char *buf) {
+static void drain_bulk_unlocked(struct worker *w,unsigned char *buf) {
     size_t n=0;
     unsigned long counts[64]={
         0
@@ -330,12 +391,12 @@
             if(len&(1u<<31)) break;
             unsigned payload=len&((1u<<30)-1), step=(payload+8+7)&~7u;
             if(step>r->size || prod-pos<step || !step) {
-                reader_error=1;
+                p8_reader_failed();
                 break;
             }
             if(!(len&(1u<<30))) {
                 if(payload!=record_bytes) {
-                    reader_error=1;
+                    p8_reader_failed();
                     break;
                 }
                 r->visited++;
@@ -363,6 +424,11 @@
     }
     batch_write(buf,n,counts);
 }
+static void drain_bulk(struct worker *w,unsigned char *buf) {
+    pthread_mutex_lock(&p8_drain_mutex);
+    drain_bulk_unlocked(w,buf);
+    pthread_mutex_unlock(&p8_drain_mutex);
+}
 static void *bulk_worker(void *arg) {
     struct worker *w=arg;
     unsigned char *buf=malloc(1u<<20);
@@ -370,7 +436,7 @@
         0
     };
     if(!buf || pthread_setschedparam(pthread_self(),SCHED_OTHER,&sp)) {
-        reader_error=1;
+        p8_reader_failed();
         free(buf);
         return NULL;
     }
@@ -378,7 +444,7 @@
     while(!reader_stop && !reader_error) {
         int rc=epoll_wait(w->epfd,ev,256,20);
         if(rc<0 && errno!=EINTR) {
-            reader_error=1;
+            p8_reader_failed();
             break;
         }
         drain_bulk(w,buf);
@@ -553,6 +619,7 @@
     return -1;
 }
 static const struct pointer_build *pointer_build(const char *bin,unsigned long load,const char *table) {
+    (void)bin;
     if(load_recipe(table)) return NULL;
     char id[129]={
         0
@@ -727,6 +794,815 @@
     printf("POINTER_SEED_DONE inserted=%u probe_won_or_exited=%u unavailable=%u skip=%u\n",inserted,raced,failed,skip);
     return 0;
 }
+/* Compact streaming SHA-256, FIPS 180-4. No shell command, artifact pathname
+ * substitution, libcrypto dependency or fixture identity enters the descriptor. */
+struct p8_sha {
+    uint32_t h[8];
+    uint64_t bytes;
+    size_t used;
+    unsigned char block[64];
+};
+static uint32_t p8_rotr(uint32_t x,unsigned n) {
+    return (x>>n)|(x<<(32-n));
+}
+static void p8_sha_block(struct p8_sha *s)
+{
+    static const uint32_t k[64]={
+        0x428a2f98,0x71374491,0xb5c0fbcf,0xe9b5dba5,0x3956c25b,0x59f111f1,0x923f82a4,0xab1c5ed5,
+        0xd807aa98,0x12835b01,0x243185be,0x550c7dc3,0x72be5d74,0x80deb1fe,0x9bdc06a7,0xc19bf174,
+        0xe49b69c1,0xefbe4786,0x0fc19dc6,0x240ca1cc,0x2de92c6f,0x4a7484aa,0x5cb0a9dc,0x76f988da,
+        0x983e5152,0xa831c66d,0xb00327c8,0xbf597fc7,0xc6e00bf3,0xd5a79147,0x06ca6351,0x14292967,
+        0x27b70a85,0x2e1b2138,0x4d2c6dfc,0x53380d13,0x650a7354,0x766a0abb,0x81c2c92e,0x92722c85,
+        0xa2bfe8a1,0xa81a664b,0xc24b8b70,0xc76c51a3,0xd192e819,0xd6990624,0xf40e3585,0x106aa070,
+        0x19a4c116,0x1e376c08,0x2748774c,0x34b0bcb5,0x391c0cb3,0x4ed8aa4a,0x5b9cca4f,0x682e6ff3,
+        0x748f82ee,0x78a5636f,0x84c87814,0x8cc70208,0x90befffa,0xa4506ceb,0xbef9a3f7,0xc67178f2
+    };
+    uint32_t w[64];
+    for (unsigned i=0;i<16;++i) {
+        w[i]=0;
+        for (unsigned j=0;j<4;++j) w[i]=(w[i]<<8)|s->block[4*i+j];
+    }
+    for (unsigned i=16;i<64;++i) {
+        uint32_t x=w[i-15],y=w[i-2];
+        w[i]=w[i-16]+(p8_rotr(x,7)^p8_rotr(x,18)^(x>>3))+w[i-7]+(p8_rotr(y,17)^p8_rotr(y,19)^(y>>10));
+    }
+    uint32_t a=s->h[0],b=s->h[1],c=s->h[2],d=s->h[3],e=s->h[4],f=s->h[5],g=s->h[6],h=s->h[7];
+    for (unsigned i=0;i<64;++i) {
+        uint32_t t=h+(p8_rotr(e,6)^p8_rotr(e,11)^p8_rotr(e,25))+((e&f)^(~e&g))+k[i]+w[i];
+        h=g;
+        g=f;
+        f=e;
+        e=d+t;
+        t+=(p8_rotr(a,2)^p8_rotr(a,13)^p8_rotr(a,22))+((a&b)^(a&c)^(b&c));
+        d=c;
+        c=b;
+        b=a;
+        a=t;
+    }
+    s->h[0]+=a;
+    s->h[1]+=b;
+    s->h[2]+=c;
+    s->h[3]+=d;
+    s->h[4]+=e;
+    s->h[5]+=f;
+    s->h[6]+=g;
+    s->h[7]+=h;
+}
+static void p8_sha_init(struct p8_sha *s)
+{
+    *s=(struct p8_sha){
+        {
+            0x6a09e667,0xbb67ae85,0x3c6ef372,0xa54ff53a,0x510e527f,0x9b05688c,0x1f83d9ab,0x5be0cd19
+        },0,0,{
+            0
+        }
+    };
+}
+static void p8_sha_add(struct p8_sha *s,const void *ptr,size_t n)
+{
+    const unsigned char *p=ptr;
+    s->bytes+=n;
+    for (size_t i=0;i<n;++i) {
+        s->block[s->used++]=p[i];
+        if (s->used==64) {
+            p8_sha_block(s);
+            s->used=0;
+        }
+    }
+}
+static void p8_sha_end(struct p8_sha *s,unsigned char *out)
+{
+    uint64_t bits=s->bytes*8;
+    unsigned char one=128,zero=0;
+    p8_sha_add(s,&one,1);
+    while (s->used!=56) p8_sha_add(s,&zero,1);
+    unsigned char n[8];
+    for (unsigned i=0;i<8;++i) n[i]=(unsigned char)(bits>>(56-8*i));
+    p8_sha_add(s,n,8);
+    for (unsigned i=0;i<8;++i) {
+        for (unsigned j=0;j<4;++j) out[4*i+j]=(unsigned char)(s->h[i]>>(24-8*j));
+    }
+}
+static int p8_hash_file(const char *path,unsigned char *out)
+{
+    int fd=open(path,O_RDONLY|O_CLOEXEC);
+    if (fd<0) return -1;
+    struct p8_sha s;
+    p8_sha_init(&s);
+    unsigned char buf[65536];
+    ssize_t n;
+    while ((n=read(fd,buf,sizeof buf))>0) p8_sha_add(&s,buf,(size_t)n);
+    int rc=n<0 ? -1:0;
+    if (close(fd)) rc=-1;
+    if (!rc) p8_sha_end(&s,out);
+    return rc;
+}
+static void p8_put(unsigned char *p,uint64_t v,unsigned n)
+{
+    for (unsigned i=0;i<n;++i) p[i]=(unsigned char)(v>>(8*i));
+}
+static uint64_t p8_get(const unsigned char *p,unsigned n)
+{
+    uint64_t v=0;
+    for (unsigned i=0;i<n;++i) v|=(uint64_t)p[i]<<(8*i);
+    return v;
+}
+struct p8_program {
+    struct bpf_program *bp;
+    uint32_t id;
+    unsigned char digest[32];
+    pgwt_waits_optional skip;
+};
+static struct p8_program p8_programs[4096];
+static unsigned long p8_counter_values[9][256];
+static int p8_counter_available[9],p8_counter_loaded[9];
+static unsigned char p8_recorder_hash[32];
+static unsigned p8_tracing_applicable;
+static pgwt_waits_optional p8_setting(unsigned i)
+{
+    struct kernel_state state;
+    if (i<2) {
+        kernel_state(&state);
+        if (i==0) return (pgwt_waits_optional){
+            state.ftrace>=0,state.ftrace>=0 ? (uint64_t)state.ftrace:0
+        };
+        if (!strcmp(state.model,"none")) return (pgwt_waits_optional){
+            true,0
+        };
+        if (!strcmp(state.model,"voluntary")) return (pgwt_waits_optional){
+            true,1
+        };
+        if (!strcmp(state.model,"full")) return (pgwt_waits_optional){
+            true,2
+        };
+        return (pgwt_waits_optional){
+            strcmp(state.model,"unreadable")!=0,strcmp(state.model,"unreadable") ? 3:0
+        };
+    }
+    if (!p8_tracing_applicable) return (pgwt_waits_optional){
+        false,0
+    };
+    FILE *f=fopen("/sys/kernel/tracing/tracing_on","r");
+    if (!f) f=fopen("/sys/kernel/debug/tracing/tracing_on","r");
+    unsigned value=0;
+    int ok=f && fscanf(f,"%u",&value)==1;
+    if (f && fclose(f)) ok=0;
+    return (pgwt_waits_optional){
+        ok!=0,ok ? value:0
+    };
+}
+/* A CPU-list parser independent of libbpf: actual IDs, not inferred 0..N-1.
+ * -2 is a syntactically valid set outside the contract's CPU-id limit; -1 is
+ * unavailable/malformed evidence. Online/offline state is not read here. */
+static int p8_parse_possible(const char *text,unsigned ids[256],unsigned *count)
+{
+    bool present[256]={
+        false
+    },outside=false,first=true;
+    uint64_t previous=0;
+    const unsigned char *p=(const unsigned char *)text;
+    unsigned entries=0;
+    for (;;) {
+        uint64_t bounds[2]={
+            0,0
+        };
+        for (unsigned side=0;side<2;++side) {
+            if (*p<'0' || *p>'9') return -1;
+            while (*p>='0' && *p<='9') {
+                bounds[side]=bounds[side]*10+(*p++-'0');
+                if (bounds[side]>UINT32_MAX) return -1;
+            }
+            if (!side && *p=='-') {
+                ++p;
+                continue;
+            }
+            if (!side) bounds[1]=bounds[0];
+            break;
+        }
+        if (bounds[1]<bounds[0] || (!first && bounds[0]<=previous)) return -1;
+        previous=bounds[1];
+        first=false;
+        if (bounds[1]>255) outside=true;
+        unsigned end=bounds[1]<256 ? (unsigned)bounds[1]:255;
+        if (bounds[0]<256) {
+            for (unsigned id=(unsigned)bounds[0];id<=end;++id) {
+                if (present[id]) return -1;
+                present[id]=true;
+                ++entries;
+            }
+        }
+        if (*p==',') {
+            ++p;
+            continue;
+        }
+        while (*p==' ' || *p=='\t' || *p=='\r' || *p=='\n') ++p;
+        if (*p) return -1;
+        break;
+    }
+    if (outside) return -2;
+    if (!entries) return -1;
+    unsigned n=0;
+    for (unsigned id=0;id<256;++id) {
+        if (present[id]) ids[n++]=id;
+    }
+    *count=n;
+    return 0;
+}
+static int p8_read_possible(unsigned ids[256],unsigned *count)
+{
+    FILE *f=fopen("/sys/devices/system/cpu/possible","r");
+    if (!f) return -1;
+    char line[4096];
+    int rc=-1;
+    if (fgets(line,sizeof line,f) && fgetc(f)==EOF && !ferror(f)) rc=p8_parse_possible(line,ids,count);
+    if (fclose(f)) rc=-1;
+    return rc;
+}
+static unsigned p8_possible_identity(void)
+{
+    unsigned ids[256],count=0;
+    int rc=p8_read_possible(ids,&count);
+    if (rc==-2) return 2;
+    if (rc) return 1;
+    if (count!=p8_ncpu) return 2;
+    for (unsigned i=0;i<count;++i) {
+        if (ids[i]!=p8_cpu_ids[i]) return 2;
+    }
+    return 0;
+}
+static pgwt_waits_optional p8_counter(unsigned cpu,unsigned component)
+{
+    if (cpu>=256 || p8_cpu_rank[cpu]>=p8_ncpu || component>=9) return (pgwt_waits_optional){
+        false,0
+    };
+    if (!p8_identity_checked) {
+        p8_identity_status=p8_possible_identity();
+        p8_identity_checked=1;
+    }
+    if (p8_identity_status) return (pgwt_waits_optional){
+        false,0
+    };
+    if (!p8_counter_loaded[component]) {
+        const unsigned keys[9]={
+            0,1,3,4,0,1,2,3,4
+        };
+        const char *map=component<4 ? "cnt":"pointer_counts";
+        unsigned key=keys[component];
+        int fd=bpf_map__fd(bpf_object__find_map_by_name(owned_ob,map));
+        p8_counter_available[component]=bpf_map_lookup_elem(fd,&key,p8_counter_values[component])==0;
+        p8_counter_loaded[component]=1;
+    }
+    return (pgwt_waits_optional){
+        p8_counter_available[component]!=0,
+        p8_counter_available[component] ? p8_counter_values[component][p8_cpu_rank[cpu]]:0
+    };
+}
+static void p8_sample_wire(unsigned char *p,pgwt_waits_optional s)
+{
+    p[0]=(unsigned char)s.present;
+    p8_put(p+1,s.present ? s.value:0,8);
+}
+static int p8_allocate(void *ctx,size_t n,void **out)
+{
+    (void)ctx;
+    *out=malloc(n);
+    return *out ? 0:-2;
+}
+static void p8_release(void *ctx,void *ptr,size_t n)
+{
+    (void)ctx;
+    (void)n;
+    free(ptr);
+}
+static int p8_now(clockid_t clock_id,uint64_t *value)
+{
+    struct timespec stamp;
+    if (clock_gettime(clock_id,&stamp) || stamp.tv_sec<0 || stamp.tv_nsec<0 || stamp.tv_nsec>=1000000000L) return -3;
+    uint64_t seconds=(uint64_t)stamp.tv_sec,nanos=(uint64_t)stamp.tv_nsec;
+    if (seconds>(UINT64_MAX-nanos)/1000000000) return -4;
+    *value=seconds*1000000000+nanos;
+    return 0;
+}
+static int p8_sample(void *ctx,pgwt_cp_sample_kind kind,uint32_t id,unsigned component,pgwt_waits_optional *out)
+{
+    (void)ctx;
+    *out=(pgwt_waits_optional){
+        false,0
+    };
+    if (kind==PGWT_CP_CLOCK) {
+        if (component==0) p8_barrier_inventory_status=0;
+        if (component==6) {
+            memset(p8_counter_loaded,0,sizeof p8_counter_loaded);
+            p8_identity_checked=0;
+            p8_identity_status=0;
+        }
+        uint64_t stamp=0;
+        if (p8_now(CLOCK_MONOTONIC,&stamp)) return -3;
+        *out=(pgwt_waits_optional){
+            true,stamp
+        };
+    }
+    else if (kind==PGWT_CP_AUDIT) {
+        unsigned key=0;
+        unsigned long value=0;
+        if (!bpf_map_lookup_elem(sync_audit_fd,&key,&value)) *out=(pgwt_waits_optional){
+            true,value
+        };
+    }
+    else if (kind==PGWT_CP_CPU) *out=p8_counter(id,component);
+    else if (kind==PGWT_CP_SETTING) *out=p8_setting(component);
+    else if (kind==PGWT_CP_READER_ERRORS) *out=(pgwt_waits_optional){
+        true,p8_reader_errors
+    };
+    else if (kind==PGWT_CP_PRODUCER || kind==PGWT_CP_REACHED) {
+        if (id && id<=256 && p8_cpu_rank[id-1]<p8_ncpu) {
+            unsigned rank=p8_cpu_rank[id-1];
+            unsigned long *p=kind==PGWT_CP_PRODUCER ? mr[rank].producer:mr[rank].consumer;
+            *out=(pgwt_waits_optional){
+                true,__atomic_load_n(p,__ATOMIC_ACQUIRE)
+            };
+        }
+    }
+    else if (kind==PGWT_CP_SKIP) {
+        unsigned lo=0,hi=p8_nprograms;
+        while (lo<hi) {
+            unsigned mid=lo+(hi-lo)/2;
+            if (p8_programs[mid].id<id) lo=mid+1;
+            else hi=mid;
+        }
+        if (lo<p8_nprograms && p8_programs[lo].id==id) {
+            struct bpf_prog_info info={
+                0
+            };
+            unsigned size=sizeof info;
+            if (!bpf_obj_get_info_by_fd(bpf_program__fd(p8_programs[lo].bp),&info,&size) &&
+            size>=offsetof(struct bpf_prog_info,recursion_misses)+sizeof info.recursion_misses) {
+                *out=(pgwt_waits_optional){
+                    true,info.recursion_misses
+                };
+            }
+        }
+    }
+    return 0;
+}
+static int p8_inventory(void *ctx,unsigned *status)
+{
+    (void)ctx;
+    *status=0;
+    unsigned possible=p8_possible_identity();
+    if (possible==2 || p8_identity_status==2 || p8_barrier_inventory_status==2) {
+        *status=2;
+        return 0;
+    }
+    if (possible || p8_identity_status || p8_barrier_inventory_status) {
+        *status=1;
+        return 0;
+    }
+    for (unsigned i=0;i<p8_ncpu;++i) {
+        unsigned key=p8_cpu_ids[i];
+        unsigned id=0;
+        struct bpf_map_info info={
+            0
+        };
+        unsigned size=sizeof info;
+        struct bpf_map_info outer={
+            0
+        };
+        unsigned outer_size=sizeof outer;
+        if (bpf_obj_get_info_by_fd(p8_barrier_outer,&outer,&outer_size) ||
+        bpf_obj_get_info_by_fd(mr[i].fd,&info,&size)) {
+            *status=1;
+            return 0;
+        }
+        if (bpf_map_lookup_elem(p8_barrier_outer,&key,&id)) {
+            *status=errno==ENOENT ? 2:1;
+            return 0;
+        }
+        if (id!=info.id || info.max_entries!=mr[i].size || info.type!=BPF_MAP_TYPE_RINGBUF ||
+        outer.max_entries< p8_ncpu) {
+            *status=2;
+            return 0;
+        }
+    }
+    for (unsigned i=0;i<p8_nprograms;++i) {
+        struct bpf_prog_info info={
+            0
+        };
+        unsigned size=sizeof info;
+        if (bpf_obj_get_info_by_fd(bpf_program__fd(p8_programs[i].bp),&info,&size)) {
+            *status=1;
+            return 0;
+        }
+        if (info.id!=p8_programs[i].id) {
+            *status=2;
+            return 0;
+        }
+    }
+    return 0;
+}
+static int p8_write(void *ctx,const unsigned char *p,size_t n,size_t *written)
+{
+    (void)ctx;
+    ssize_t count=o ? write(fileno(o),p,n):-1;
+    *written=count>0 ? (size_t)count:0;
+    p8_written+=*written;
+    p8_written_crc=crc32(p8_written_crc,p,(uInt)*written);
+    if (*written!=n || count<0) werr++;
+    if (count<0) return -3;
+    return 0;
+}
+/* Verify the reopened complete chain against the exact bytes accepted by the
+ * write callback, using bounded buffers. No replacement chain after torn IO. */
+static int p8_verify(int fd)
+{
+    struct stat identity;
+    if (fstat(fd,&identity) || identity.st_dev!=p8_identity.st_dev || identity.st_ino!=p8_identity.st_ino ||
+    identity.st_size<0 || (uint64_t)identity.st_size!=p8_written) return -1;
+    unsigned char buf[65536],header[40];
+    uLong whole=crc32(0L,Z_NULL,0);
+    for (uint64_t at=0;at<p8_written;) {
+        size_t n=p8_written-at<sizeof buf ? (size_t)(p8_written-at):sizeof buf;
+        if (pread(fd,buf,n,(off_t)at)!=(ssize_t)n) return -1;
+        whole=crc32(whole,buf,(uInt)n);
+        at+=n;
+    }
+    if (whole!=p8_written_crc || pread(fd,header,24,0)!=24 || memcmp(header,"PGWTCP1\n",8)) return -1;
+    uint64_t at=0,previous=0,sequence=0;
+    uint32_t previous_crc=0;
+    while (at<p8_written) {
+        size_t fixed=at ? 40:24;
+        if (pread(fd,header,fixed,(off_t)at)!=(ssize_t)fixed) return -1;
+        uint64_t length=p8_get(header+(at ? 0:12),4);
+        if (length<(at ? 44u:28u) || length>p8_written-at || length>(at ? 16777216u:1048576u)) return -1;
+        if (at && (p8_get(header+8,8)!=sequence+1 || p8_get(header+16,8)!=at ||
+        p8_get(header+24,8)!=previous || p8_get(header+32,4)!=previous_crc)) return -1;
+        uLong c=crc32(0L,Z_NULL,0);
+        for (uint64_t pos=0;pos<length-4;) {
+            size_t take=length-4-pos<sizeof buf ? (size_t)(length-4-pos):sizeof buf;
+            if (pread(fd,buf,take,(off_t)(at+pos))!=(ssize_t)take) return -1;
+            c=crc32(c,buf,(uInt)take);
+            pos+=take;
+        }
+        if (pread(fd,buf,4,(off_t)(at+length-4))!=4 || p8_get(buf,4)!=c) return -1;
+        previous_crc=(uint32_t)c;
+        if (at) ++sequence;
+        previous=at;
+        at+=length;
+    }
+    return at==p8_written ? 0:-1;
+}
+static int p8_operation(void *ctx,pgwt_cp_operation op)
+{
+    (void)ctx;
+    unsigned long start=mono_ns();
+    int rc=0;
+    if (op==PGWT_CP_BARRIER) {
+        unsigned key=p8_cpu_ids[0];
+        int inner=mr[0].fd;
+        unsigned current=0;
+        struct bpf_map_info info={
+            0
+        };
+        unsigned size=sizeof info;
+        if (bpf_obj_get_info_by_fd(inner,&info,&size)) {
+            p8_barrier_inventory_status=1;
+            p8_barrier_ns=mono_ns()-start;
+            return -3;
+        }
+        if (bpf_map_lookup_elem(p8_barrier_outer,&key,&current)) {
+            p8_barrier_inventory_status=errno==ENOENT ? 2:1;
+            p8_barrier_ns=mono_ns()-start;
+            return -3;
+        }
+        if (current!=info.id) {
+            /* Never restore an old binding and erase its observed change. */
+            p8_barrier_inventory_status=2;
+            p8_barrier_ns=mono_ns()-start;
+            return -3;
+        }
+        /* Qualification-only negative arm. Never enabled outside K16G_TEST. */
+        if (!p8_no_barrier) rc=bpf_map_update_elem(p8_barrier_outer,&key,&inner,BPF_ANY);
+        p8_barrier_ns=mono_ns()-start;
+    }
+    else if (op==PGWT_CP_DRAIN_LOCK) rc=pthread_mutex_lock(&p8_drain_mutex);
+    else if (op==PGWT_CP_WAIT_WRITES) {
+        /* workers flush copied batches under the exclusion mutex */
+    }
+    else if (op==PGWT_CP_DRAIN_UNLOCK) rc=pthread_mutex_unlock(&p8_drain_mutex);
+    else if (op==PGWT_CP_FLUSH) rc=o ? fflush(o):-1;
+    else if (op==PGWT_CP_SYNC_CHECKPOINT || op==PGWT_CP_SYNC_FINAL) {
+        rc=o ? fsync(fileno(o)):-1;
+        p8_fsync_ns=mono_ns()-start;
+    }
+    else if (op==PGWT_CP_SYNC_DIRECTORY) {
+        rc=p8_dir>=0 ? fsync(p8_dir):-1;
+        p8_directory_ns=mono_ns()-start;
+    }
+    else if (op==PGWT_CP_CLOSE_STREAM || op==PGWT_CP_CLOSE_FINAL) {
+        rc=o ? fclose(o):-1;
+        o=NULL;
+    }
+    else if (op==PGWT_CP_REOPEN_VERIFY) {
+        int fd=open(p8_path,O_RDWR|O_APPEND|O_CLOEXEC|O_NOFOLLOW);
+        if (fd<0) return -1;
+        if (p8_verify(fd)) {
+            close(fd);
+            return -1;
+        }
+        o=fdopen(fd,"ab");
+        if (!o) {
+            close(fd);
+            return -1;
+        }
+    }
+    if (rc && (op==PGWT_CP_FLUSH || op==PGWT_CP_SYNC_CHECKPOINT || op==PGWT_CP_SYNC_DIRECTORY ||
+    op==PGWT_CP_CLOSE_STREAM || op==PGWT_CP_SYNC_FINAL || op==PGWT_CP_CLOSE_FINAL)) werr++;
+    return rc ? -3:0;
+}
+static int p8_drain(void *ctx,const pgwt_waits_optional *targets,size_t n,pgwt_cp_writer *writer)
+{
+    (void)ctx;
+    (void)writer;
+    unsigned char *buf=malloc(1u<<20);
+    if (!buf) {
+        p8_reader_failed();
+        return -3;
+    }
+    unsigned long deadline=mono_ns()+5000000000UL;
+    int rc=0;
+    for (;;) {
+        struct worker all={
+            .first=0,.last=p8_ncpu
+        };
+        drain_bulk_unlocked(&all,buf);
+        bool reached=true;
+        for (size_t i=0;i<n;++i) {
+            if (!targets[i].present || __atomic_load_n(mr[i].consumer,__ATOMIC_ACQUIRE)<targets[i].value) reached=false;
+        }
+        if (reader_error) {
+            rc=-3;
+            break;
+        }
+        if (reached) break;
+        if (mono_ns()>=deadline) {
+            rc=-3;
+            break;
+        }
+        usleep(100);
+        /* BUSY below target is retried, never accepted as empty. */
+    }
+    free(buf);
+    return rc;
+}
+static int p8_synced(void *ctx,uint64_t ordinal,uint64_t B,uint64_t E,uint64_t W)
+{
+    (void)ctx;
+    printf("CP_SYNCED checkpoint=%llu B=%llu E=%llu W=%llu\n",
+    (unsigned long long)ordinal,(unsigned long long)B,(unsigned long long)E,(unsigned long long)W);
+    fflush(stdout);
+    return 0;
+}
+static int p8_emit(const void *p,size_t n)
+{
+    if (n%64) return -1;
+    if (p8_writer) return pgwt_cp_writer_data(p8_writer,p,n/64);
+    if (n>sizeof p8_pending-p8_pending_bytes) return -1;
+    memcpy(p8_pending+p8_pending_bytes,p,n);
+    p8_pending_bytes+=n;
+    return 0;
+}
+static int p8_uuid(unsigned char *out,const char *path)
+{
+    FILE *f=fopen(path,"r");
+    if (!f) return -1;
+    char text[64];
+    int ok=fgets(text,sizeof text,f)!=NULL;
+    if (ok && (fgetc(f)!=EOF || ferror(f))) ok=0;
+    if (fclose(f)) ok=0;
+    if (!ok) return -1;
+    size_t length=strlen(text);
+    if (length==37 && text[36]=='\n') text[36]=0;
+    else if (length!=36) return -1;
+    unsigned at=0;
+    for (unsigned i=0;i<36;) {
+        if (i==8 || i==13 || i==18 || i==23) {
+            if (text[i++]!='-') return -1;
+            continue;
+        }
+        unsigned v=0;
+        for (unsigned j=0;j<2;++j) {
+            unsigned char c=(unsigned char)text[i+j];
+            unsigned digit;
+            if (c>='0' && c<='9') digit=c-'0';
+            else if (c>='a' && c<='f') digit=c-'a'+10;
+            else if (c>='A' && c<='F') digit=c-'A'+10;
+            else return -1;
+            v=(v<<4)|digit;
+        }
+        if (at>=16) return -1;
+        out[at++]=(unsigned char)v;
+        i+=2;
+    }
+    return at==16 ? 0:-1;
+}
+static int p8_open(struct bpf_object *ob,int outer,unsigned cpus,const char *path,const char *table)
+{
+    p8_ncpu=cpus;
+    p8_barrier_outer=outer;
+    p8_path=path;
+    unsigned char *initial=malloc(1u<<20);
+    if (!initial) return -1;
+    struct worker all={
+        .first=0,.last=cpus
+    };
+    drain_bulk_unlocked(&all,initial);
+    free(initial);
+    if (reader_error) return -1;
+    if (!o || !cpus || cpus>256 || !p8_nattached || p8_nattached>4096 || fstat(fileno(o),&p8_identity)) return -1;
+    const char *manifest=getenv("PGWT_CP_KERNEL_MANIFEST"),*dossier=getenv("PGWT_CP_QUALIFICATION");
+    bool qualified=manifest && dossier;
+    if ((manifest!=NULL)!=(dossier!=NULL)) return -1;
+    if (getenv("PGWT_CP_TRACING_APPLICABLE")) {
+        if (strcmp(getenv("PGWT_CP_TRACING_APPLICABLE"),"0") && strcmp(getenv("PGWT_CP_TRACING_APPLICABLE"),"1")) return -1;
+        p8_tracing_applicable=(unsigned)atoi(getenv("PGWT_CP_TRACING_APPLICABLE"));
+    }
+    else if (qualified) return -1;
+    else p8_tracing_applicable=1;
+    if ((getenv("PGWT_CP_NO_BARRIER") || getenv("PGWT_CP_INTERVAL_MS")) && !test_enabled) return -1;
+    p8_no_barrier=test_enabled && getenv("PGWT_CP_NO_BARRIER");
+    if (test_enabled && getenv("PGWT_CP_INTERVAL_MS")) {
+        char *end=NULL;
+        const char *text=getenv("PGWT_CP_INTERVAL_MS");
+        errno=0;
+        unsigned long interval=strtoul(text,&end,10);
+        if (errno || end==text || *end || !interval || interval>60000) return -1;
+        p8_interval_ms=interval;
+    }
+    char object[64];
+    snprintf(object,sizeof object,"/proc/self/fd/%d",p8_object_fd);
+    if (p8_hash_file(object,p8_recorder_hash)) return -1;
+    for (unsigned i=0;i<p8_nattached;++i) {
+        struct bpf_prog_info info={
+            0
+        };
+        unsigned size=sizeof info;
+        if (bpf_obj_get_info_by_fd(bpf_program__fd(p8_attached[i]),&info,&size)) return -1;
+        struct p8_program pr={
+            .bp=p8_attached[i],.id=info.id
+        };
+        pr.skip=(pgwt_waits_optional){
+            size>=offsetof(struct bpf_prog_info,recursion_misses)+sizeof info.recursion_misses,info.recursion_misses
+        };
+        struct p8_sha sha;
+        p8_sha_init(&sha);
+        p8_sha_add(&sha,"PGWT-PROGRAM-v1",sizeof("PGWT-PROGRAM-v1"));
+        p8_sha_add(&sha,p8_recorder_hash,32);
+        const char *names[2]={
+            bpf_program__section_name(pr.bp),bpf_program__name(pr.bp)
+        };
+        for (unsigned j=0;j<2;++j) {
+            if (!names[j] || strlen(names[j])>UINT32_MAX) return -1;
+            unsigned char length[4];
+            p8_put(length,strlen(names[j]),4);
+            p8_sha_add(&sha,length,4);
+            p8_sha_add(&sha,names[j],strlen(names[j]));
+        }
+        p8_sha_end(&sha,pr.digest);
+        unsigned at=p8_nprograms;
+        while (at && p8_programs[at-1].id>pr.id) {
+            p8_programs[at]=p8_programs[at-1];
+            --at;
+        }
+        p8_programs[at]=pr;
+        ++p8_nprograms;
+    }
+    size_t size=304+86*cpus+32*cpus+45*p8_nprograms;
+    unsigned char *d=calloc(1,size);
+    if (!d) return -1;
+    int rc=-1;
+    int random=open("/dev/urandom",O_RDONLY|O_CLOEXEC);
+    if (random<0) goto done;
+    ssize_t count=read(random,d,16);
+    int random_close=close(random);
+    if (count!=16 || random_close || p8_uuid(d+16,"/proc/sys/kernel/random/boot_id")) goto done;
+    d[6]=(unsigned char)((d[6]&15)|64);
+    d[8]=(unsigned char)((d[8]&63)|128);
+    memcpy(d+32,p8_recorder_hash,32);
+    char binary[64];
+    snprintf(binary,sizeof binary,"/proc/self/fd/%d",binary_fd);
+    if (p8_hash_file("/proc/self/exe",d+64) || p8_hash_file(binary,d+96) || p8_hash_file(table,d+128)) goto done;
+    if (qualified && (p8_hash_file(manifest,d+160) || p8_hash_file(dossier,d+192))) goto done;
+    p8_put(d+224,1,4);
+    uint64_t mono=0,real=0;
+    if (p8_now(CLOCK_MONOTONIC,&mono) || p8_now(CLOCK_REALTIME,&real)) goto done;
+    p8_put(d+228,mono,8);
+    p8_put(d+236,real,8);
+    d[244]=(unsigned char)qualified;
+    d[245]=(unsigned char)qualified;
+    d[246]=(unsigned char)p8_tracing_applicable;
+    d[247]=1;
+    p8_put(d+248,p8_reader_errors,8);
+    p8_sample_wire(d+256,(pgwt_waits_optional){
+        true,werr
+    });
+    for (unsigned i=0;i<3;++i) p8_sample_wire(d+265+9*i,p8_setting(i));
+    p8_put(d+292,cpus,4);
+    p8_put(d+296,cpus,4);
+    p8_put(d+300,p8_nprograms,4);
+    memset(p8_counter_loaded,0,sizeof p8_counter_loaded);
+    for (unsigned i=0;i<cpus;++i) {
+        size_t at=304+86*i;
+        p8_put(d+at,p8_cpu_ids[i],4);
+        char online[128];
+        snprintf(online,sizeof online,"/sys/devices/system/cpu/cpu%u/online",p8_cpu_ids[i]);
+        FILE *f=fopen(online,"r");
+        unsigned on=p8_cpu_ids[i]==0 ? 1:0;
+        if (f) {
+            if (fscanf(f,"%u",&on)!=1) on=0;
+            fclose(f);
+        }
+        d[at+4]=(unsigned char)(on!=0);
+        for (unsigned j=0;j<9;++j) p8_sample_wire(d+at+5+9*j,p8_counter(p8_cpu_ids[i],j));
+        at=304+86*cpus+32*i;
+        p8_put(d+at,p8_cpu_ids[i]+1,4);
+        p8_put(d+at+4,p8_cpu_ids[i],4);
+        p8_put(d+at+8,mr[i].size,8);
+        p8_put(d+at+16,__atomic_load_n(mr[i].producer,__ATOMIC_ACQUIRE),8);
+        p8_put(d+at+24,__atomic_load_n(mr[i].consumer,__ATOMIC_ACQUIRE),8);
+    }
+    for (unsigned i=0;i<p8_nprograms;++i) {
+        size_t at=304+118*cpus+45*i;
+        p8_put(d+at,p8_programs[i].id,4);
+        memcpy(d+at+4,p8_programs[i].digest,32);
+        p8_sample_wire(d+at+36,p8_programs[i].skip);
+    }
+    char directory[PATH_MAX];
+    if (strlen(path)>=sizeof directory) goto done;
+    strcpy(directory,path);
+    char *slash=strrchr(directory,'/');
+    if (!slash) strcpy(directory,".");
+    else if (slash==directory) slash[1]=0;
+    else *slash=0;
+    p8_dir=open(directory,O_RDONLY|O_DIRECTORY|O_CLOEXEC);
+    if (p8_dir<0) goto done;
+    pgwt_cp_config cfg={
+        {
+            NULL,p8_allocate,p8_release
+        },d,size,65536,
+        {
+            NULL,p8_sample,p8_operation,p8_inventory,p8_write,p8_drain,p8_synced
+        }
+    };
+    rc=pgwt_cp_writer_open(&cfg,&p8_writer);
+    if (!rc && p8_pending_bytes) rc=pgwt_cp_writer_data(p8_writer,p8_pending,p8_pending_bytes/64);
+    p8_pending_bytes=0;
+    if (!rc) printf("CP_POLICY qualified=%u interval_ms=%lu no_barrier=%u\n",(unsigned)qualified,p8_interval_ms,p8_no_barrier);
+    (void)ob;
+    done:
+    free(d);
+    return rc;
+}
+static int p8_tick(void)
+{
+    static unsigned long next;
+    unsigned long now=mono_ns();
+    unsigned long ms=p8_interval_ms;
+    if (!next) next=now+ms*1000000UL;
+    if (now<next) return 0;
+    unsigned long start=mono_ns();
+    p8_barrier_ns=p8_fsync_ns=p8_directory_ns=0;
+    int rc=pgwt_cp_writer_attempt(p8_writer);
+    unsigned long end=mono_ns();
+    next=end+ms*1000000UL;
+    /* no fabricated W or catch-up attempts */
+    printf("CP_COST barrier_ns=%lu fsync_ns=%lu directory_ns=%lu whole_ns=%lu\n",p8_barrier_ns,p8_fsync_ns,p8_directory_ns,end-start);
+    fflush(stdout);
+    return rc;
+}
+static void p8_destroy(void)
+{
+    if (p8_object_fd>=0) close(p8_object_fd);
+    if (p8_table_fd>=0) close(p8_table_fd);
+    pgwt_cp_writer_close(p8_writer);
+    p8_writer=NULL;
+    if (o) {
+        fclose(o);
+        o=NULL;
+    }
+    if (p8_dir>=0) {
+        close(p8_dir);
+        p8_dir=-1;
+    }
+    long page=sysconf(_SC_PAGESIZE);
+    for (unsigned i=0;i<p8_ncpu;++i) {
+        if (mr[i].consumer && mr[i].consumer!=MAP_FAILED) munmap(mr[i].consumer,(size_t)page);
+        if (mr[i].prod_map && mr[i].prod_map!=MAP_FAILED) munmap(mr[i].prod_map,(size_t)page+2*mr[i].size);
+        if (mr[i].fd>=0) close(mr[i].fd);
+    }
+    for (unsigned i=0;i<reader_threads;++i) {
+        if (workers[i].epfd>=0) close(workers[i].epfd);
+    }
+}
 static int capture_main(int argc, char **argv) {
     if (argc < 8) {
         fprintf(stderr, "usage\n");
@@ -739,7 +1615,9 @@
         fprintf(stderr,"F7 has no optimisation switches\n");
         return 2;
     }
-    unsigned r1=getenv("K16_READER") ? atoi(getenv("K16_READER")) : 0;
+    unsigned r1=1;
+    if (getenv("K16_READER") && strcmp(getenv("K16_READER"),"1")) return 2;
+    if (!strcmp(argv[7],"-")) return 2;
     unsigned capacity=1, ring_bytes=getenv("K15_RING_BYTES") ? strtoul(getenv("K15_RING_BYTES"),0,0) : 1u<<25;
     // Refuse test settings before any query, open, load or attach.
     unsigned test=getenv("K16G_TEST") && !strcmp(getenv("K16G_TEST"),"1");
@@ -750,7 +1628,7 @@
         return 2;
     }
     const char *test_envs[]={
-        "K18_STATE_CAPACITY","K19_POINTER_CAPACITY","K16_CAPACITY","K16_LOAD_ONLY","K15_NOGATE","K15_RA1","K15_RA2","K16_MUTANT_SKIP_EVERY","K21_NO_EARLY_SETTINGS","K21_NO_TERMINAL"
+        "K18_STATE_CAPACITY","K19_POINTER_CAPACITY","K16_CAPACITY","K16_LOAD_ONLY","K15_NOGATE","K15_RA1","K15_RA2","K16_MUTANT_SKIP_EVERY","K21_NO_EARLY_SETTINGS","K21_NO_TERMINAL","PGWT_CP_NO_BARRIER","PGWT_CP_INTERVAL_MS"
     };
     for(unsigned i=0;i<sizeof(test_envs)/sizeof(*test_envs);i++) if(getenv(test_envs[i]) && !test) {
         fprintf(stderr,"%s requires K16G_TEST=1\n",test_envs[i]);
@@ -794,7 +1672,11 @@
     binary_fd=open(proc_exe,O_RDONLY|O_CLOEXEC);
     if(binary_fd<0 || same_binary(pm,bin,&mapping)) return 2;
     snprintf(attach_bin,sizeof attach_bin,"/proc/self/fd/%d",binary_fd);
-    const struct pointer_build *build=pointer_build(bin,load,argv[4]);
+    p8_table_fd=open(argv[4],O_RDONLY|O_CLOEXEC);
+    if (p8_table_fd<0) return 2;
+    char table_artifact[64];
+    snprintf(table_artifact,sizeof table_artifact,"/proc/self/fd/%d",p8_table_fd);
+    const struct pointer_build *build=pointer_build(bin,load,table_artifact);
     if(!build) return 2;
     unsigned long bias=load ? 0 : mapping;
     unsigned long local=read_local(pm,build->mwei+bias);
@@ -835,24 +1717,14 @@
             return 2;
         }
     }
-    o = strcmp(argv[7], "-") ? fopen(argv[7], "wb") : NULL;
+    int output_fd=open(argv[7],O_WRONLY|O_CREAT|O_EXCL|O_CLOEXEC|O_NOFOLLOW,0600);
+    o=output_fd>=0 ? fdopen(output_fd,"wb"):NULL;
+    if (!o && output_fd>=0) close(output_fd);
     output_opened=!!o;
-    failure_reason="format sidecar failed";
-    if(strcmp(argv[7],"-")) {
-        if(!o) {
-            perror("output file");
-            return 1;
-        }
-        char *side=malloc(strlen(argv[7])+8);
-        sprintf(side,"%s.format",argv[7]);
-        FILE *f=fopen(side,"w");
-        if(!f) {
-            perror("format file");
-            return 1;
-        }
-        fprintf(f,"%u\n",record_bytes);
-        fclose(f);
-        free(side);
+    failure_reason="container output open failed";
+    if (!o) {
+        perror("output file");
+        return 1;
     }
     struct kernel_state kernel_start;
     failure_reason="kernel settings refused";
@@ -871,7 +1743,11 @@
     record_bytes=64;
     mutant_every=getenv("K16_MUTANT_SKIP_EVERY") ? strtoul(getenv("K16_MUTANT_SKIP_EVERY"),0,0) : 0;
     failure_reason="recorder object load failed";
-    struct bpf_object *ob = bpf_object__open_file(test && getenv("K16G_OBJECT") ? getenv("K16G_OBJECT") : "k22.bpf.o", NULL);
+    p8_object_fd=open(test && getenv("K16G_OBJECT") ? getenv("K16G_OBJECT") : "k22.bpf.o",O_RDONLY|O_CLOEXEC);
+    if (p8_object_fd<0) return 1;
+    char object_artifact[64];
+    snprintf(object_artifact,sizeof object_artifact,"/proc/self/fd/%d",p8_object_fd);
+    struct bpf_object *ob = bpf_object__open_file(object_artifact, NULL);
     if(ob && !libbpf_get_error(ob)) {
         // Both maps refuse overflow; capacity describes this server, not pid_max.
         bpf_map__set_max_entries(bpf_object__find_map_by_name(ob,"bstate"),getenv("K18_STATE_CAPACITY") ? strtoul(getenv("K18_STATE_CAPACITY"),0,0) : capacity);
@@ -911,6 +1787,12 @@
             if (!(mode & (256 | 512)) && !strncmp(n, "f_pwrite", 8)) bpf_program__set_autoload(bp, false);
         }
     }
+    struct bpf_map *p8_outer=bpf_object__find_map_by_name(ob,"rbs");
+    struct bpf_map *p8_inner=p8_outer ? bpf_map__inner_map(p8_outer):NULL;
+    if (!p8_inner || bpf_map__max_entries(p8_inner)!=ring_bytes) {
+        fprintf(stderr,"INNER_TEMPLATE REFUSED capacity differs from frozen object\n");
+        return 2;
+    }
     if (!set || bpf_object__load(ob)) {
         printf("K15 load FAIL set=%d\n", set);
         return 1;
@@ -928,9 +1810,14 @@
     int ring0_fd=-1;
     struct ring_buffer *rb = NULL;
     int ncpu = libbpf_num_possible_cpus(), rings = 0, ofd = bpf_map__fd(bpf_object__find_map_by_name(ob, "rbs"));
+    unsigned possible_count=0;
+    if (ncpu<1 || ncpu>256 || p8_read_possible(p8_cpu_ids,&possible_count) || possible_count!=(unsigned)ncpu) return 1;
+    for (unsigned i=0;i<256;++i) p8_cpu_rank[i]=256;
+    for (unsigned i=0;i<possible_count;++i) p8_cpu_rank[p8_cpu_ids[i]]=i;
     for (unsigned c = 0; c < (unsigned)ncpu && c < 256; c++) {
         int fd = ring_create(ring_bytes);
-        if (fd < 0 || bpf_map_update_elem(ofd, &c, &fd, 0)) {
+        unsigned cpu=p8_cpu_ids[c];
+        if (fd < 0 || bpf_map_update_elem(ofd, &cpu, &fd, 0)) {
             printf("K15 ring FAIL cpu=%u\n", c);
             return 1;
         }
@@ -1074,6 +1961,12 @@
         0
     };
     if(gate_set(4,&coverage) || seed_pointers(ob,pm,mwei,local,skip_seed)) return 1;
+    if (coverage.pad!=(unsigned)getpid()) {
+        fprintf(stderr,"CP_AUDIT_OWNER REFUSED owner=%u loader=%u\n",coverage.pad,(unsigned)getpid());
+        return 1;
+    }
+    printf("CP_AUDIT_OWNER loader_pid=%u observed_owner=%u\n",(unsigned)getpid(),coverage.pad);
+    if (p8_open(ob,ofd,(unsigned)ncpu,argv[7],table_artifact)) return 1;
     int gate_ok = !nf && (getenv("K15_NOGATE") ? 1 : !gate_set(1,&coverage));
     /* coverage starts HERE for every producer at once; K15_NOGATE = diagnostic: everything attached, gate never opened */
     struct timespec tg;
@@ -1098,7 +1991,10 @@
     unsigned poll_us = getenv("K15_POLL_US") ? (unsigned)atoi(getenv("K15_POLL_US")) : 1000;
     failure_reason="recording or finalization failed";
     while (!stop && !reader_error) {
-        if(!r1 && ring_buffer__consume(rb)<0) reader_error=1;
+        if (p8_tick()) {
+            reader_error=1;
+            break;
+        }
         usleep(poll_us);
     }
     // One synchronous BPF action closes admission, then records the boundary.
@@ -1173,7 +2069,7 @@
                 if (!st) continue;
                 if(st>t_stop) {
                     fprintf(stderr,"DETACH_START_AFTER_STOP pid=%u start=%lu stop=%lu\n",pid,st,t_stop);
-                    reader_error=1;
+                    p8_reader_failed();
                     continue;
                 }
                 struct rec r;
@@ -1207,7 +2103,7 @@
             }
             if(b.gap_start>t_stop) {
                 fprintf(stderr,"DETACH_GAP_AFTER_STOP pid=%u start=%lu stop=%lu\n",pid,b.gap_start,t_stop);
-                reader_error=1;
+                p8_reader_failed();
                 continue;
             }
             if(b.gap_start) {
@@ -1228,7 +2124,7 @@
         // Bookkeeping can still emit diagnostic records after workers stopped.
         // Its links are now quiescent: drain each ring once more before fclose.
         unsigned char *tail=malloc(1u<<20);
-        if(!tail) reader_error=1;
+        if(!tail) p8_reader_failed();
         else {
             for(unsigned t=0;t<reader_threads;t++) drain_bulk(&workers[t],tail);
             free(tail);
@@ -1254,6 +2150,7 @@
     on_ev(NULL,&nowake,sizeof nowake);
     /* The outer single finalizer owns the output, including early returns. */
     printf("F7 reader_error=%d\n",reader_error);
+    printf("CP_READER_ERRORS count=%llu\n",(unsigned long long)p8_reader_errors);
     {
         struct bpf_program *bp;
         bpf_object__for_each_program(bp, ob) {
@@ -1358,7 +2255,7 @@
     if(owned_ob)bpf_object__close(owned_ob);
     if(binary_fd>=0)close(binary_fd);
     if(output_opened) {
-        if(o && fflush(o)) werr++;
+        /* The container writer owns all stream flush/error accounting. */
         if(run_invalid || reader_error || werr) rc=rc ? rc : 1;
         if(rc) run_text(72,0,2,failure_reason);
         if(!(test_enabled && getenv("K21_NO_TERMINAL"))) {
@@ -1367,11 +2264,15 @@
             };
             on_ev(NULL,&terminal,sizeof terminal);
         }
-        if(o && fflush(o)) werr++;
-        if(o && fclose(o))werr++;
-        o=NULL;
+        /* The container writer owns all stream flush/error accounting. */
+        if (!p8_writer || pgwt_cp_writer_finish(p8_writer)) werr++;
+        if (o) {
+            if (fclose(o)) werr++;
+            o=NULL;
+        }
         if(werr && !rc)rc=1;
         printf("K21_TERMINAL status=%d reason=%s write_errors=%lu\n",rc,failure_reason,werr);
     }
+    p8_destroy();
     return rc;
 }
```
