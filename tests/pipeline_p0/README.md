# Pipeline P0, round 3

This Python standard-library rig qualifies byte transport, stateless reference
agreement, an independent derived-stream builder, hostile histories and fault
sensitivity. The generated differential compares frozen references with candidate
copies of themselves. It establishes transport/schema consistency, retention,
projector agreement on frozen anchors and sensitivity to the planted faults.
Generated answers are not an independent semantic oracle. The 19 audit witnesses
add a separate regression gate: today's references must reproduce the complete
kept audit answers. No incremental engine is implemented or qualified here.

## Run and exit statuses

From the repository root, supply all five locations (defaults remain under
`contracts/`). A missing or empty location exits 2.

```sh
p0_locations=(
  --checkpoint-reference "$HOME/work/git/pg_wait_tracer/tests/results/pure-mvp/u1d/ckpt/reference-r4"
  --checkpoint-scenarios "$HOME/work/git/pg_wait_tracer/tests/results/pure-mvp/u1d/ckpt/bundle-r4/scenarios"
  --asof-reference "$HOME/pgwt-cache/oracle/pure-asof-v1-r3/reference"
  --asof-answers "$HOME/work/git/pg_wait_tracer/tests/results/pure-mvp/u1d/asof/answers-r3"
  --asof-scenarios "$HOME/work/git/pg_wait_tracer/tests/results/pure-mvp/u1d/asof/bundle-r3/scenarios"
)
python3 -B tests/test_pipeline_p0.py --all --seed 202612020 --jobs 8 "${p0_locations[@]}"
python3 -B tests/test_pipeline_p0.py --all --long --seed 202612020 --jobs 8 "${p0_locations[@]}"
python3 -B tests/test_pipeline_p0.py --section generated --sample-per-class 1 --jobs 1 "${p0_locations[@]}"
python3 -B tests/test_pipeline_p0.py --section generated --sample-per-class 1 --jobs 3 "${p0_locations[@]}"
```

Exit 0 means the selected checks passed; differences and surviving faults exit 1;
build/import/crash/transport/mutation infrastructure failures exit 2. There is no
clock assertion, at any job count. The runner reports `ELAPSED seconds=... jobs=...
load_average=...`, stage timings and five slowest histories. The external gate
owns its timeout. Timing snapshots do not establish that the machine was idle.

The default keeps all 2,870 histories' S/W/A/K stages. Only the F stages of the
4,096-source and 4,096-tie histories and their early-close duplicates move under
`--long`. Default fault separation stops each fault immediately after at least
three distinct generated histories separate in each of two classes. Its table
contains deterministic lower bounds. `--long` evaluates every history and prints
the exhaustive table, including stress F stages. This changes neither history
bytes nor the combined input hash. Each default fault has its own fixed scan
order; parallelism across faults cannot change its stopping point or results.

`--section` is a development subset after anchor qualification; it cannot accompany
`--all`. `--sample-per-class` requires `--section generated`; subset reports do not
claim the full stream/depth gates. `--all` rejects sampling. Optional recording and
kept-checkpoint replay inputs remain explicitly unsupported; supplied inputs fail
rather than silently skip. No registration files or other units are changed.

## Frozen inputs and isolation

`oracle.HASHES` pins S/W/A/K/F computational files, import shims, S/W/A expected
answers and both F manifests. Manifest entries pin every F answer and scenario.
The 137 checkpoint scenarios have combined filename/content SHA-256
`3dde58588f1fc4e4cace7248a540c87e55bbaeaf77b380554238b43567cb6e8f`.
Pins and expected computational copies are verified again at exit. Reference
identities are self-declared pins, not an independent contract ledger.

Expected copies are read-only under a temporary root separate from candidate
scratch, unrelated to candidate argument paths. Candidate arguments, environment
and working directory cannot name that root. Only system PATH, locale and
SYSTEMROOT are inherited. Each process imports its own computational tree.
This is path/import isolation, not a filesystem security boundary against a
malicious candidate with arbitrary filesystem access.

Expected evaluation clears the reference caches for each logical request. The
only cross-request answer sharing is an expected-side disk cache keyed by the
frozen reference hashes and SHA-256 of the entire canonical request. Its per-key
lock prevents duplicate cold computation; it does not bypass machine check locks.
Candidates never receive its path or answers. Generated final-prefix F requests
and separation F requests have identical bytes, including ids, selectors, windows
and dispositions. Generated K append answers are cached only under stateless
complete-prefix requests, never under chunk-only keys. All mutation trees, reach
logs, cache files and control jobs are temporary and outside the checkout.

## Protocol and sharding

`protocol.run_candidate(command, requests)` uses JSONL without a shell. Requests
have exactly `id,stage,op,source_id,input_hex,writer,selector,windows,disposition,
allowance,chunk_sizes`. Stages are S/W/A/K/F; operations are evaluate/reset/append/
project/close. Irrelevant fields are null. Responses have exactly
`id,exec,result,checks`; execution is OK/LIMIT/OOM/IO/ARGUMENT/CANCELLED. Checks
assert input nonmutation, source identity and no operational-refusal payload.
Typed comparison distinguishes bool/int/float, null/absent, array order and exact
reasons. Duplicate keys, NaN and Infinity are rejected. Extra/missing responses,
unexpected exits and timeouts are infrastructure failures.

F selector arrays return complete selections in supplied order from one fresh
Snapshot for that exact logical request. No reference function is patched or
memoized. Scalar anchors qualify both reference projectors against both complete
655-object frozen answer sets. Generated inputs use the oracle projector.

`--jobs N` uses deterministic longest-work-first generated shards and one clean
candidate process per populated shard. Workers are capped at the logical CPU
count. Default separation parallelizes whole faults; long separation shards their
histories as well. Hashes use canonical history-name-ordered lines
`name:sha256(raw)\n`, independent of scheduling. Per-history times include expected
evaluation, candidate backpressure and controls, not just candidate CPU.
The reference adapter spills bytes and reconstructs whole inputs; this is not a
working-memory test or an incremental implementation.

## Corpus and depth

Round one's unchanged 1,152 encoded histories retain concatenated-byte SHA-256
`496c9338e818e72784ff1ca4172724240aae3d60d8e3aaf0ecdbd49e1b6ff5d9`.
The runner prints it before and after. Round-two's 2,850-history combined name/hash
manifest was `2635498ad7bda79c715276eb215e0d02cd644cbbdaf7ae812266e68055c300fe`.
Per-class baseline hashes enforce the authorised changes. Only classes
2, 3, 4, 6, 9, 12, 13, 17 and 18 change: class 17's zero-extent delivery;
extension relations in 2/3/4/9/12/13/18; exit-plus-one additions in 3/12; and
long transport additions in 6. Every other round-two history stays byte-identical.
The runner prints both combined hashes and this complete changed-class list.

All original early-close variants remain. Their span ends precede the second
watermark, agreeing endpoint pairs reach later publication, and below-h starts
are promoted to h. Cut status counts remain separate before/after this addition.
The forced-cut original/early-close F cohorts each contain 1,150 histories in
the default and 1,152 under `--long`; S/W/A/K always retain all originals.
Original classes cross a common probe; the six frontier classes cross their own
records:

| Class | Feature / negative control |
|---|---|
| 17 | kind 61 over a store at h; observed/unknown start, zero/changed/flag-64 closing stores, earlier cells; remove kind 61 |
| 18 | h from kind-60 hook 1/2/3/5/6, scheduler pairs on both sides; remove that failure |
| 19 | raw 62/63 first-store anchor, same-batch/delayed overlap; remove anchor |
| 20 | same-batch/cross-cut call overlap above prior h; break strict overlap |
| 21 | second outcome at h of an already matched failure; remove outcome |
| 22 | new pids and unrelated earlier ordinal, direct/preservation failures; remove failing evidence |

A history is deep only when removing its defining records or relation changes a
named W/A/F result **at the publication cut where that feature acts**. Both
prefixes are checked through K. LATE_RECORD and ADDRESS_GAP refusals cannot earn
live-cut depth. STREAM_PREFIX_INVALID can count only in the deliberate validity
classes 4/5/6, when the feature removal changes that refusal itself. Other classes
must reach admitted evaluation. A completed publication cut may qualify W/A only
when both finished F observations are admitted (FINISHED_OK); historical
checkpoint warnings are distinct from a finished refusal. Later payloads cannot
supply a difference at an earlier cut. The negative control retains the probe and
repairs positive sequences after deletions so a manufactured gap cannot qualify.
At least 12 deep histories and 72 total histories are required in every class.
Missing defining records fail this evaluated gate.

Class 17's 72 zero-extent variants are rebuilt: kind 61 arrives in the initial
DATA batch, before the first checkpoint, together with the closing store. Their sequence numbers follow observation-stamp order, placing a below-store
zero extent before that store. All 72 must be admitted at this first cut; they
are no longer delivered below an already accepted watermark. Nonzero extents
retain later delivery and the raw/stamp Cartesian relations. Own-record K
selection and actual prior-h checks remain for those later arrivals. Class 22
retains eight same-cut direct/preservation leave-one-out controls; five non-hook4
horizon kinds must reach admitted evaluation. Text/provenance, tie stress,
warning, retraction, silent-boundary and stopped-latch gates remain.

## Fixed witnesses

The 19 fixture JSON files are unchanged copies of w1/w1b/w1c/w1d/w2/w5–w16 and
finished f1/f1c. Each has the complete reference answer kept at the audit beside
it. W answers come from `frontier-audit-fable/out`; finished accounting answers
come from `rulings-fable/wit/out-ref-f1*`. No kept answer is regenerated by this
runner. Before candidate comparisons, today's F `evaluate_fixture` results (all
saved snapshots/selectors/windows) or complete finished A answers must equal
those files in full. Additional candidate comparisons cover every original block
boundary and finished S/W/A. A changed kept value fails naming the witness.

The sole exception in fixed answers is `witness_record` on CERTIFICATE_INVALID
objects of w1 and w1d. The separate generated exception is only refused class-22
objects. All other fields, OK objects and other witnesses compare exactly.
`WITNESS_UNRESOLVED` counts the affected expected objects in differential
comparisons; the kept-answer exceptions are the same two fixed cases. No replacement
witness rule is invented; a diagnostic-only difference cannot separate a fault.

## Stream delivery

Every sequence sends reset, the measured byte appends, project with empty input,
and close. Every response compares against a fresh stateless evaluation of exactly
that retained prefix, including partial records. W/A use actual DATA bytes; F uses
container bytes. The exact append count is asserted per sequence after delivery;
all chunked modes must send more than one append.

Each of sizes 1, 7 and 64 covers 48 distinct histories spanning all 22 classes,
including both probe versions in every original class. Whole-block mode adds
528 histories. Eight new histories each contain several lifetimes, a complete
4,096-byte text message and many records: **each W/A/F byte input exceeds
12,288 bytes**, and 4096 mode requires at least three appends per sequence.
There are 2,040 sequences in the default run. `STREAM_APPENDS` reports each mode's
sequence/history/class/early-close counts and actual min/max/total appends.
This qualifies fragmentation/retention, not incremental computation or bounded RAM.

## Faults and controls

The original sixteen faults remain. N1/N1b use inclusive endpoint/duration finality;
N2 permanently retains old h; N3 omits raw first-store anchors; N4 skips an equal
store's kind 61. N5 is removed: its former computation was output-identical to
F_omitted_preservation on round two's 2,850-history corpus and provided no distinct fault.
S_exit_slack_one instead assigns raw ts using a one-tick tolerance. Dedicated
class-3 and class-12 cases place a successor at exactly predecessor exit+1;
that fault must separate at least three histories in each of two classes.

Every primary kill requires a unique source anchor, successful compile/import/
execution, reach in the exact separating request and a complete-object difference
at the intended assertion. Non-OK execution, crashes, unreachable changes and
unrelated differences are invalid, not kills. `FAULTS invalid` is measured on the
production exception path. Separation counts distinct histories, not windows or
requests; it also checks successful execution and exact request reach.

Six-variant cross-feature extensions now vary meaningful relations rather than
only noise: anchor calls cross prior h and next W; old-h/latch cases move the
h-setting point and the closing store around W; loss/anchor cases cross the
latest-read anchor and first W; sequence-priority points cross W with coupled
point stamps; exit-crossing spans cross the exit and first W. New exit-plus-one
variants supplement these intersections. All extension variants remain additive.

Sixteen subprocess controls drive the production loader, comparator and fault
suite. Injected controls include no-op survival, unreachable mutation, unrelated
object difference, bad syntax, a runtime-raising replacement, non-OK execution and
two requests where only the first reaches the mutation. Parent checks both the
prescribed exit and named diagnostic. Clean, wrong expected value, empty corpus,
invalid anchors, typed comparisons, syntax/crash and hidden payload controls remain.
The damaged-decision experiments below invoke these same production functions.

## What the rig still cannot reach

- An independent oracle for generated histories, or dependency-completeness proof
  for the frontier table; shared reference defects remain invisible there.
- Incremental/resume/forced-B engines, full replacement after B, bounded working
  memory, resource refusals, allocation/spill/I/O failures or checkpoint durability.
- The primary as-of projector on generated histories or in the planted F faults;
  its frozen-anchor agreement is narrower qualification.
- Deliberately generated forced-cut ASOF_INELIGIBLE/NO_CHECKPOINT populations;
  partial-input/current requests can return those statuses without qualifying them.
- A new zero-extent kind 61 delivered at old h after a watermark: K's late-record
  rule forbids it. The rebuilt before-checkpoint variants test its reachable form.
- Pid reuse/exits within frontier classes 17–22 (fixed w10–w13 and original/additive
  classes 3/12 cover other lifetime paths).
- Kinds 22/53/54/66/68 within those six frontier classes.
- Natural loss frequency, hour-scale fallback rate, capture/barrier correctness,
  physical completeness, machine/kernel qualification or long kept-recording and
  legacy kind-90 replay.
- Independent acceptance of raw-anchor membership by the merged 212-object A
  anchor set, which misses it; f1/f1c and generated anchor cases add that gate.

## Measured evidence — 2026-12-03
Qualification is **partial**. The first default attempt passed before the final
corpus/cache refinements. The second default attempt failed on an incorrect new
assertion that an unfinished raw stream should already be VALID. That assertion
is corrected: zero extents must pass K certificate admission and the F checkpoint
observation must be OK. The corrected probe admits all 72 zero extents and all 72
flip under feature removal. The two-default-run allowance is exhausted; no final
default re-run is claimed. The idle-machine 3–5 minute target is unverified.
Observed shared-machine one-minute load reached 93.09; all durations below are
measurements with the reported load, not idle-machine qualification.
The five location arguments are exactly the `p0_locations` array above. No
brief/report-audit scripts, integration gates, SSH/VMs, push or PR actions ran.

### Earlier default attempt (before final refinements)
```sh
python3 -B tests/test_pipeline_p0.py --all --seed 202612020 --jobs 8 "${p0_locations[@]}"
```
```text
RUNTIME_LOAD jobs=8 cpus=10 averages=(8.03369140625, 13.560546875, 12.3671875)
CORPUS_SHA256 histories=2870 sha256=6984ba373e3c441f7b19e6c2f4caf2eab508fd93d4fc73eefcbc1eacbfc4179d
STREAM sequences=2040 differences=0 modes={'1': 144, '4096': 24, '64': 144, '7': 144, 'blocks': 1584}
GENERATED histories=2870 differences=0 sha256=6984ba373e3c441f7b19e6c2f4caf2eab508fd93d4fc73eefcbc1eacbfc4179d
TIMING generated seconds=624.864
FAULTS killed=22 survived=0 invalid=0
TIMING separation seconds=63.341
SELF_TEST controls=16 passed=16 injected_exits=1,2,2,2,2,2,2
ELAPSED seconds=706.795 jobs=8 load_average=13.075
EXIT 0
```

### Final recorded default attempt; incorrect assertion subsequently corrected
```sh
python3 -B tests/test_pipeline_p0.py --all --seed 202612020 --jobs 8 "${p0_locations[@]}"
```
```text
RUNTIME_LOAD jobs=8 cpus=10 averages=(5.212890625, 16.28369140625, 21.37646484375)
ANCHORS S=178 W=95 A=212 F=655 differences=0
TIMING anchors seconds=0.648
DERIVED scenarios=83 differences=0
TIMING derived seconds=0.189
WITNESSES fixed=19 pinned_answers=19 differences=0
WITNESS_UNRESOLVED cases=2 source=fixed
TIMING witnesses seconds=0.374
TIMING point-equality seconds=0.102
ROUND1_BEFORE histories=1152 sha256=496c9338e818e72784ff1ca4172724240aae3d60d8e3aaf0ecdbd49e1b6ff5d9
ROUND2_BEFORE histories=2850 sha256=2635498ad7bda79c715276eb215e0d02cd644cbbdaf7ae812266e68055c300fe
CORPUS_CHANGED classes=2,3,4,6,9,12,13,17,18 reasons=3:long-chunks;4:kind61-delivery;6:extension-relations+exit-plus-one
CORPUS_SHA256 histories=2870 sha256=1f6c24db2e546e0a404feced18615ea6e66319277885d6c81de58d97ce543f01
ROUND2_AFTER histories=2870 sha256=1f6c24db2e546e0a404feced18615ea6e66319277885d6c81de58d97ce543f01
ASOF_STRESS histories=4 mode=long-only default_stages=S,W,A,K
FAIL: g17-r+0-s+1-v12: zero-extent reaches stream evaluator $: 'VALID' != 'INVALID'
EXIT 1
```

### Corrected rig, single long run
```sh
python3 -B tests/test_pipeline_p0.py --all --long --seed 202612020 --jobs 8 "${p0_locations[@]}"
```
```text
RUNTIME_LOAD jobs=8 cpus=10 averages=(27.0810546875, 44.69580078125, 35.91357421875)
ANCHORS S=178 W=95 A=212 F=655 differences=0
TIMING anchors seconds=0.833
DERIVED scenarios=83 differences=0
TIMING derived seconds=0.229
WITNESSES fixed=19 pinned_answers=19 differences=0
WITNESS_UNRESOLVED cases=2 source=fixed
TIMING witnesses seconds=0.472
TIMING point-equality seconds=0.127
ROUND1_BEFORE histories=1152 sha256=496c9338e818e72784ff1ca4172724240aae3d60d8e3aaf0ecdbd49e1b6ff5d9
ROUND2_BEFORE histories=2850 sha256=2635498ad7bda79c715276eb215e0d02cd644cbbdaf7ae812266e68055c300fe
CORPUS_CHANGED classes=2,3,4,6,9,12,13,17,18 reasons=3:long-chunks;4:kind61-delivery;6:extension-relations+exit-plus-one
CORPUS_SHA256 histories=2870 sha256=1f6c24db2e546e0a404feced18615ea6e66319277885d6c81de58d97ce543f01
ROUND2_AFTER histories=2870 sha256=1f6c24db2e546e0a404feced18615ea6e66319277885d6c81de58d97ce543f01
ASOF_STRESS histories=4 mode=included default_stages=S,W,A,K
COVERAGE conformant_calls_points histories=144 deep=144 negative=W:cut[1]$.lifetimes
COVERAGE overlapping_calls_stores histories=150 deep=146 negative=W:cut[1]$.kernel_call.ownership[0]
COVERAGE permutations_pid_reuse_late_exits histories=156 deep=150 negative=W:cut[1]$.lifetimes
COVERAGE equal_stamp_multiplicity_ambiguity histories=150 deep=144 negative=W:cut[1]$.lifetimes[1].exit_stamp
COVERAGE combined_sequence_faults_priority histories=144 deep=72 negative=W:cut[1]$.reason
COVERAGE interleaved_long_text histories=152 deep=116 negative=W:cut[1]$.status
COVERAGE duplicated_failure_candidates histories=144 deep=126 negative=W:cut[1]$.kernel_call.notes.ambiguous_entry_failure
COVERAGE same_word_stores_retry_provenance histories=144 deep=72 negative=W:cut[1]$.observations.source_seqs.length[0]
COVERAGE old_hook4_kind61_closures histories=150 deep=150 negative=W:cut[2]$.lifetimes[0].observations
COVERAGE kind68_address_gaps histories=144 deep=108 negative=W:cut[finished]$.lifetimes[0].observations[0].duration_ns
COVERAGE raw_only_62_63_conflicts histories=144 deep=144 negative=A:cut[1]$.0.lifetimes[0].classes[1].subrows
COVERAGE zero_length_touching_supports histories=156 deep=150 negative=W:cut[1]$.lifetimes
COVERAGE absent_agreeing_conflicting_snapshots histories=150 deep=150 negative=A:cut[1]$.0.lifetimes[0].qualifications
COVERAGE maximum_width_arithmetic histories=144 deep=108 negative=A:cut[finished]$.0.lifetimes[0].qualifications
COVERAGE first_store_latest_read_raw_only histories=144 deep=36 negative=W:cut[finished]$.store_probe.start_status[0]
COVERAGE silent_lifetimes_latches_warned_finishes histories=144 deep=144 negative=W:cut[1]$.lifetimes
COVERAGE kind61_equal_h_closing_store histories=144 deep=144 negative=F:cut[1]$.figures[2].lifetimes[0].counts.final.completed_waits
COVERAGE nonhook4_h_scheduler_resegmentation histories=78 deep=78 negative=F:cut[1]$.figures[2].lifetimes[0].rows[2].final_ns
COVERAGE raw_first_store_anchor_overlap histories=72 deep=72 negative=F:cut[1]$.figures[0].lifetimes
COVERAGE call_overlap_above_h_across_cuts histories=72 deep=48 negative=W:cut[2]$.kernel_call.ownership[0]
COVERAGE second_outcome_at_h histories=72 deep=24 negative=W:cut[2]$.kernel_call.notes.ambiguous_entry_failure
COVERAGE multipid_direct_and_preservation histories=72 deep=72 negative=F:cut[2]$.figures[0].boundary_ns
COVERAGE zero_extent_admitted=72 PASS
COVERAGE multipid_joint_failures=8 PASS
COVERAGE own_features classes=6 raw_relations=3 stamp_relations=3 PASS
COVERAGE scheduler_hooks=1:18,2:18,3:24,5:9,6:9
COVERAGE text_lengths=31,32,33,4096 sources=1,2,4096 tie_records=4096 staging_buffer_records=32
CUT_STATUS before cut=1 OK=918 CERTIFICATE_INVALID=234 ASOF_INELIGIBLE=0 NO_CHECKPOINT=0
CUT_STATUS before cut=2 OK=408 CERTIFICATE_INVALID=744 ASOF_INELIGIBLE=0 NO_CHECKPOINT=0
CUT_STATUS before cut=3 OK=102 CERTIFICATE_INVALID=1050 ASOF_INELIGIBLE=0 NO_CHECKPOINT=0
CUT_STATUS after cut=1 OK=918 CERTIFICATE_INVALID=234 ASOF_INELIGIBLE=0 NO_CHECKPOINT=0
CUT_STATUS after cut=2 OK=846 CERTIFICATE_INVALID=306 ASOF_INELIGIBLE=0 NO_CHECKPOINT=0
CUT_STATUS after cut=3 OK=846 CERTIFICATE_INVALID=306 ASOF_INELIGIBLE=0 NO_CHECKPOINT=0
CUT_STATUS frontier cut=1 OK=548 CERTIFICATE_INVALID=18 ASOF_INELIGIBLE=0 NO_CHECKPOINT=0
CUT_STATUS frontier cut=2 OK=490 CERTIFICATE_INVALID=76 ASOF_INELIGIBLE=0 NO_CHECKPOINT=0
CUT_STATUS frontier cut=3 OK=346 CERTIFICATE_INVALID=220 ASOF_INELIGIBLE=0 NO_CHECKPOINT=0
CUT_STATUS frontier cut=4 OK=108 CERTIFICATE_INVALID=36 ASOF_INELIGIBLE=0 NO_CHECKPOINT=0
CUT_STATUS frontier cut=5 OK=0 CERTIFICATE_INVALID=18 ASOF_INELIGIBLE=0 NO_CHECKPOINT=0
STREAM sequences=2040 differences=0 modes={'1': 144, '4096': 24, '64': 144, '7': 144, 'blocks': 1584}
STREAM_APPENDS mode=1 sequences=144 histories=48 classes=22 early_close=18 min=448 max=2966 total=182416
STREAM_APPENDS mode=4096 sequences=24 histories=8 classes=1 early_close=0 min=4 max=4 total=96
STREAM_APPENDS mode=64 sequences=144 histories=48 classes=22 early_close=18 min=7 max=47 total=2882
STREAM_APPENDS mode=7 sequences=144 histories=48 classes=22 early_close=18 min=64 max=424 total=26120
STREAM_APPENDS mode=blocks sequences=1584 histories=528 classes=7 early_close=142 min=3 max=9 total=7494
WITNESS_UNRESOLVED cases=76 source=generated
GENERATED histories=2870 differences=0 sha256=1f6c24db2e546e0a404feced18615ea6e66319277885d6c81de58d97ce543f01
SLOWEST history=g08-r+0-s+0-v3-early-close seconds=162.755
SLOWEST history=g08-r+0-s+0-v3 seconds=132.239
SLOWEST history=g04-r+0-s+0-v1 seconds=27.067
SLOWEST history=g04-r+0-s+0-v1-early-close seconds=26.640
SLOWEST history=g12-r+0-s+0-v0 seconds=23.372
TIMING generated seconds=428.060
ROUND1_AFTER histories=1152 sha256=496c9338e818e72784ff1ca4172724240aae3d60d8e3aaf0ecdbd49e1b6ff5d9
FAULTS killed=22 survived=0 invalid=0
TIMING faults seconds=2.434
SEPARATION_SCOPE exhaustive histories=2870 F=final-prefix-all-windows
SEPARATION fault frozen fixed conformant_calls_points overlapping_calls_stores permutations_pid_reuse_late_exits equal_stamp_multiplicity_ambiguity combined_sequence_faults_priority interleaved_long_text duplicated_failure_candidates same_word_stores_retry_provenance old_hook4_kind61_closures kind68_address_gaps raw_only_62_63_conflicts zero_length_touching_supports absent_agreeing_conflicting_snapshots maximum_width_arithmetic first_store_latest_read_raw_only silent_lifetimes_latches_warned_finishes kind61_equal_h_closing_store nonhook4_h_scheduler_resegmentation raw_first_store_anchor_overlap call_overlap_above_h_across_cuts second_outcome_at_h multipid_direct_and_preservation
SEPARATION S_lifetime_by_end 1 0 0 0 4 0 0 0 0 0 0 0 0 4 0 0 0 0 0 0 0 0 0 0
SEPARATION S_tied_record_deduplication 4 0 0 0 0 72 0 8 54 54 0 0 0 108 108 0 0 0 24 0 0 0 72 0
SEPARATION S_wrong_sequence_priority 1 0 0 0 0 6 54 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0
SEPARATION K_inclusive_W 1 0 24 26 26 14 12 24 24 24 24 0 24 24 26 24 6 12 24 26 24 24 24 24
SEPARATION K_split_latch_reopening 1 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 36 0 6 0 0 0 0
SEPARATION W_nonunique_failure_matching 2 0 0 0 0 0 0 0 108 0 0 0 0 0 0 0 0 0 0 0 0 0 24 0
SEPARATION W_asymmetric_overlap 2 1 0 114 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 60 0 0 0
SEPARATION W_loss_crossing_anchor 1 0 0 0 0 0 0 0 0 0 6 0 0 0 0 0 36 0 0 0 0 0 0 0
SEPARATION W_truncated_sources 54 2 108 114 108 72 54 116 108 108 114 108 108 108 108 108 108 108 144 0 72 48 48 72
SEPARATION A_null_to_zero 58 1 108 114 114 72 54 116 108 108 114 108 108 114 114 108 108 108 144 78 72 72 72 72
SEPARATION A_interpolated_window_split 12 0 72 78 78 54 54 8 18 72 6 0 0 78 60 0 72 0 90 78 36 72 72 72
SEPARATION F_wrong_synthetic_terminal 62 13 144 150 150 78 72 152 144 144 144 0 144 150 150 144 36 72 144 78 72 72 72 72
SEPARATION F_omitted_preservation 1 4 0 1 0 0 0 0 0 0 52 0 0 0 0 0 0 0 12 0 32 0 0 16
SEPARATION F_frozen_silent_boundary 2 0 104 108 104 68 52 112 104 104 0 0 104 110 82 80 26 68 120 78 30 24 48 56
SEPARATION F_blind_finished_restoration 5 0 72 72 78 36 36 8 0 36 0 0 0 78 42 0 36 0 72 72 0 72 48 72
SEPARATION F_suppressed_warning 4 0 46 52 46 28 23 46 77 46 114 108 46 46 46 46 88 64 36 0 72 40 24 60
SEPARATION N1_final_end_inclusive 18 9 144 150 146 68 52 152 144 144 144 0 104 150 104 104 36 68 84 0 60 72 72 72
SEPARATION N1b_duration_inclusive 14 7 104 104 146 68 52 112 144 124 0 0 104 150 104 104 26 68 36 0 0 72 72 72
SEPARATION N2_permanent_old_h 0 1 0 0 0 0 0 0 0 0 0 0 0 0 6 0 0 0 0 78 0 0 0 0
SEPARATION N3_excluded_first_store_anchor 0 1 0 6 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 60 0 0 0
SEPARATION N4_kind61_equal_store_skipped 0 2 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 12 0 0 0 0 16
SEPARATION S_exit_slack_one 0 0 0 0 8 0 0 0 0 0 0 0 0 8 0 0 0 0 0 0 0 0 0 0
SEPARATION_CACHE final_prefix=PASS expected_only=true
TIMING separation seconds=960.325
CONTROL clean_candidate child_exit=0 PASS
CONTROL int_bool_comparison child_exit=1 PASS
CONTROL float_int_comparison child_exit=1 PASS
CONTROL noop_survives child_exit=1 PASS
CONTROL unreachable_mutation child_exit=2 PASS
CONTROL fault_runtime_crash child_exit=2 PASS
CONTROL fault_execution_status child_exit=2 PASS
CONTROL per_request_reach child_exit=2 PASS
CONTROL unrelated_difference child_exit=2 PASS
CONTROL broken_fault child_exit=2 PASS
CONTROL wrong_expected_field child_exit=1 PASS
CONTROL empty_corpus child_exit=1 PASS
CONTROL missing_duplicate_anchors child_exit=2 PASS
CONTROL syntax_build_failure child_exit=2 PASS
CONTROL crash child_exit=2 PASS
CONTROL hidden_refusal_payload child_exit=1 PASS
SELF_TEST controls=16 passed=16 injected_exits=1,2,2,2,2,2,2
TIMING self-test seconds=4.044
ELAPSED seconds=1404.868 jobs=8 load_average=29.107
EXIT 0
```

### Corrected rig, serial subset
```sh
python3 -B tests/test_pipeline_p0.py --section generated --sample-per-class 1 --seed 202612020 --jobs 1 "${p0_locations[@]}"
```
```text
RUNTIME_LOAD jobs=1 cpus=10 averages=(18.1611328125, 25.732421875, 31.4296875)
ANCHORS S=178 W=95 A=212 F=655 differences=0
TIMING anchors seconds=1.807
TIMING point-equality seconds=0.238
ROUND1_BEFORE histories=1152 sha256=496c9338e818e72784ff1ca4172724240aae3d60d8e3aaf0ecdbd49e1b6ff5d9
ROUND2_BEFORE histories=2850 sha256=2635498ad7bda79c715276eb215e0d02cd644cbbdaf7ae812266e68055c300fe
CORPUS_CHANGED classes=2,3,4,6,9,12,13,17,18 reasons=3:long-chunks;4:kind61-delivery;6:extension-relations+exit-plus-one
CORPUS_SHA256 histories=2870 sha256=1f6c24db2e546e0a404feced18615ea6e66319277885d6c81de58d97ce543f01
ROUND2_AFTER histories=2870 sha256=1f6c24db2e546e0a404feced18615ea6e66319277885d6c81de58d97ce543f01
ASOF_STRESS histories=4 mode=long-only default_stages=S,W,A,K
SUBSET_SCOPE histories=22 per_class=1
SUBSET_COVERAGE conformant_calls_points histories=1 deep=1 negative=W:cut[1]$.lifetimes
SUBSET_COVERAGE overlapping_calls_stores histories=1 deep=1 negative=W:cut[3]$.kernel_call.ownership
SUBSET_COVERAGE permutations_pid_reuse_late_exits histories=1 deep=1 negative=W:cut[1]$.lifetimes[0].exit_stamp
SUBSET_COVERAGE equal_stamp_multiplicity_ambiguity histories=1 deep=0 negative=none
SUBSET_COVERAGE combined_sequence_faults_priority histories=1 deep=0 negative=none
SUBSET_COVERAGE interleaved_long_text histories=1 deep=0 negative=none
SUBSET_COVERAGE duplicated_failure_candidates histories=1 deep=1 negative=W:cut[finished]$.kernel_call.notes.ambiguous_entry_failure
SUBSET_COVERAGE same_word_stores_retry_provenance histories=1 deep=0 negative=none
SUBSET_COVERAGE old_hook4_kind61_closures histories=1 deep=1 negative=W:cut[2]$.lifetimes[0].observations
SUBSET_COVERAGE kind68_address_gaps histories=1 deep=1 negative=W:cut[finished]$.lifetimes[0].observations[0].duration_ns
SUBSET_COVERAGE raw_only_62_63_conflicts histories=1 deep=1 negative=A:cut[1]$.0.lifetimes[0].classes[1].subrows
SUBSET_COVERAGE zero_length_touching_supports histories=1 deep=1 negative=W:cut[1]$.lifetimes
SUBSET_COVERAGE absent_agreeing_conflicting_snapshots histories=1 deep=1 negative=A:cut[2]$.2.lifetimes[0].classes[2].scheduler.measured.asleep_ns
SUBSET_COVERAGE maximum_width_arithmetic histories=1 deep=1 negative=A:cut[finished]$.0.lifetimes[0].qualifications
SUBSET_COVERAGE first_store_latest_read_raw_only histories=1 deep=0 negative=none
SUBSET_COVERAGE silent_lifetimes_latches_warned_finishes histories=1 deep=1 negative=W:cut[1]$.lifetimes
SUBSET_COVERAGE kind61_equal_h_closing_store histories=1 deep=1 negative=F:cut[3]$.figures[2].lifetimes[0].counts.final.ends_not_observed
SUBSET_COVERAGE nonhook4_h_scheduler_resegmentation histories=1 deep=1 negative=F:cut[1]$.figures[2].lifetimes[0].rows[2].final_ns
SUBSET_COVERAGE raw_first_store_anchor_overlap histories=1 deep=1 negative=F:cut[1]$.figures[0].lifetimes
SUBSET_COVERAGE call_overlap_above_h_across_cuts histories=1 deep=1 negative=W:cut[3]$.kernel_call.ownership[1]
SUBSET_COVERAGE second_outcome_at_h histories=1 deep=1 negative=W:cut[3]$.kernel_call.notes.ambiguous_entry_failure
SUBSET_COVERAGE multipid_direct_and_preservation histories=1 deep=1 negative=F:cut[3]$.figures[0].boundary_ns
SUBSET_STREAM sequences=144 differences=0
WITNESS_UNRESOLVED cases=1 source=subset
SUBSET histories=22 differences=0 sha256=7e990a8e432fd61747166a47925233035325e4dde3bb2bf735d995c1b7826de8
TIMING generated seconds=320.537
ROUND1_AFTER histories=1152 sha256=496c9338e818e72784ff1ca4172724240aae3d60d8e3aaf0ecdbd49e1b6ff5d9
ELAPSED seconds=326.877 jobs=1 load_average=35.613
EXIT 0
```

### Corrected rig, sharded subset
```sh
python3 -B tests/test_pipeline_p0.py --section generated --sample-per-class 1 --seed 202612020 --jobs 3 "${p0_locations[@]}"
```
```text
RUNTIME_LOAD jobs=3 cpus=10 averages=(35.61328125, 30.7578125, 31.759765625)
ANCHORS S=178 W=95 A=212 F=655 differences=0
TIMING anchors seconds=1.380
TIMING point-equality seconds=0.218
ROUND1_BEFORE histories=1152 sha256=496c9338e818e72784ff1ca4172724240aae3d60d8e3aaf0ecdbd49e1b6ff5d9
ROUND2_BEFORE histories=2850 sha256=2635498ad7bda79c715276eb215e0d02cd644cbbdaf7ae812266e68055c300fe
CORPUS_CHANGED classes=2,3,4,6,9,12,13,17,18 reasons=3:long-chunks;4:kind61-delivery;6:extension-relations+exit-plus-one
CORPUS_SHA256 histories=2870 sha256=1f6c24db2e546e0a404feced18615ea6e66319277885d6c81de58d97ce543f01
ROUND2_AFTER histories=2870 sha256=1f6c24db2e546e0a404feced18615ea6e66319277885d6c81de58d97ce543f01
ASOF_STRESS histories=4 mode=long-only default_stages=S,W,A,K
SUBSET_SCOPE histories=22 per_class=1
SUBSET_COVERAGE conformant_calls_points histories=1 deep=1 negative=W:cut[1]$.lifetimes
SUBSET_COVERAGE overlapping_calls_stores histories=1 deep=1 negative=W:cut[3]$.kernel_call.ownership
SUBSET_COVERAGE permutations_pid_reuse_late_exits histories=1 deep=1 negative=W:cut[1]$.lifetimes[0].exit_stamp
SUBSET_COVERAGE equal_stamp_multiplicity_ambiguity histories=1 deep=0 negative=none
SUBSET_COVERAGE combined_sequence_faults_priority histories=1 deep=0 negative=none
SUBSET_COVERAGE interleaved_long_text histories=1 deep=0 negative=none
SUBSET_COVERAGE duplicated_failure_candidates histories=1 deep=1 negative=W:cut[finished]$.kernel_call.notes.ambiguous_entry_failure
SUBSET_COVERAGE same_word_stores_retry_provenance histories=1 deep=0 negative=none
SUBSET_COVERAGE old_hook4_kind61_closures histories=1 deep=1 negative=W:cut[2]$.lifetimes[0].observations
SUBSET_COVERAGE kind68_address_gaps histories=1 deep=1 negative=W:cut[finished]$.lifetimes[0].observations[0].duration_ns
SUBSET_COVERAGE raw_only_62_63_conflicts histories=1 deep=1 negative=A:cut[1]$.0.lifetimes[0].classes[1].subrows
SUBSET_COVERAGE zero_length_touching_supports histories=1 deep=1 negative=W:cut[1]$.lifetimes
SUBSET_COVERAGE absent_agreeing_conflicting_snapshots histories=1 deep=1 negative=A:cut[2]$.2.lifetimes[0].classes[2].scheduler.measured.asleep_ns
SUBSET_COVERAGE maximum_width_arithmetic histories=1 deep=1 negative=A:cut[finished]$.0.lifetimes[0].qualifications
SUBSET_COVERAGE first_store_latest_read_raw_only histories=1 deep=0 negative=none
SUBSET_COVERAGE silent_lifetimes_latches_warned_finishes histories=1 deep=1 negative=W:cut[1]$.lifetimes
SUBSET_COVERAGE kind61_equal_h_closing_store histories=1 deep=1 negative=F:cut[3]$.figures[2].lifetimes[0].counts.final.ends_not_observed
SUBSET_COVERAGE nonhook4_h_scheduler_resegmentation histories=1 deep=1 negative=F:cut[1]$.figures[2].lifetimes[0].rows[2].final_ns
SUBSET_COVERAGE raw_first_store_anchor_overlap histories=1 deep=1 negative=F:cut[1]$.figures[0].lifetimes
SUBSET_COVERAGE call_overlap_above_h_across_cuts histories=1 deep=1 negative=W:cut[3]$.kernel_call.ownership[1]
SUBSET_COVERAGE second_outcome_at_h histories=1 deep=1 negative=W:cut[3]$.kernel_call.notes.ambiguous_entry_failure
SUBSET_COVERAGE multipid_direct_and_preservation histories=1 deep=1 negative=F:cut[3]$.figures[0].boundary_ns
SUBSET_STREAM sequences=144 differences=0
WITNESS_UNRESOLVED cases=1 source=subset
SUBSET histories=22 differences=0 sha256=7e990a8e432fd61747166a47925233035325e4dde3bb2bf735d995c1b7826de8
TIMING generated seconds=76.829
ROUND1_AFTER histories=1152 sha256=496c9338e818e72784ff1ca4172724240aae3d60d8e3aaf0ecdbd49e1b6ff5d9
ELAPSED seconds=81.947 jobs=3 load_average=23.419
EXIT 0
```

### Deliberately damaged rig controls
Each edit used its own temporary copy of this rig, the unchanged contract inputs
and the same five location arguments. The first three ran `--section self-test`
through the production `faults_suite`/`exercise_fault` path. Edits: catch the
`run_candidate` InfrastructureError and return a kill; delete the non-OK execution
rejection; replace exact `{id, fault}` reach matching with fault-name-only matching.
No prescribed self-test outcome changed. The pinned control ran `--section
witnesses` after incrementing w1 `0/1.boundary_ns`. The generator control removed
class 17's kind-61 deliveries and drove all 144 affected histories through the
production `negative_control` and `require_depth` gate. Each temporary tree was
deleted. Commands were the same Python entry point/locations above; the targeted
generator driver invoked those production functions directly.
```text
crash_is_killed exit=1
FAIL: self-test prescribed outcome: fault_runtime_crash $: 2 != 0
execution_check_deleted exit=1
FAIL: self-test prescribed outcome: fault_execution_status $: 2 != 0
reach_per_fault exit=1
FAIL: self-test prescribed outcome: per_request_reach $: 2 != 0
pinned_value_changed exit=1
FAIL: pinned witness w1-kind61-at-h-over-closing-store $.0/1.boundary_ns: 201 != 200
```
```text
class17_defining_record_deleted exit=1
STRIPPED class=17 histories=144 deep=0
FAIL: feature coverage kind61_equal_h_closing_store: histories=144 deep=0 required=72/12
```

```text
SHARD_COMPARISON jobs=1,3 result_lines=34 identical=true subset_sha256=7e990a8e432fd61747166a47925233035325e4dde3bb2bf735d995c1b7826de8
```
Cost: one authorised implementation round; tokens are not exposed by this
session; gate-box hours 0. Both permitted full default attempts and the single
long run were used. Remaining qualification: a passing full default run on the
corrected tree, and the 3–5 minute idle-machine measurement, require a new
authorisation beyond this brief's run cap. The capability limits are listed above.

### Scope and path checks

The concatenated shell quoting below passes the literal home-directory pattern
to grep without embedding it in this document.

```console
$ git status --short
 M tests/pipeline_p0/README.md
 M tests/pipeline_p0/candidate_reference.py
 M tests/pipeline_p0/mutants.py
 M tests/pipeline_p0/round2_cases.py
 M tests/pipeline_p0/round2_runtime.py
 M tests/pipeline_p0/separation.py
 M tests/test_pipeline_p0.py
?? tests/pipeline_p0/witnesses/f1-anchor62-finished.answers.json
?? tests/pipeline_p0/witnesses/f1c-anchor62-no-call.answers.json
?? tests/pipeline_p0/witnesses/w1-kind61-at-h-over-closing-store.answers.json
?? tests/pipeline_p0/witnesses/w10-span-at-exit-stamp.answers.json
?? tests/pipeline_p0/witnesses/w11-successor-first-span-at-exit-stamp.answers.json
?? tests/pipeline_p0/witnesses/w12-successor-span-above-exit.answers.json
?? tests/pipeline_p0/witnesses/w13-span-below-exit-with-successor.answers.json
?? tests/pipeline_p0/witnesses/w14-kind61-at-h-unknown-start.answers.json
?? tests/pipeline_p0/witnesses/w15-anchor62-flip.answers.json
?? tests/pipeline_p0/witnesses/w16-anchor62-flip-three-cuts.answers.json
?? tests/pipeline_p0/witnesses/w1b-single-cut.answers.json
?? tests/pipeline_p0/witnesses/w1c-kind61-above-h.answers.json
?? tests/pipeline_p0/witnesses/w1d-other-pid-first.answers.json
?? tests/pipeline_p0/witnesses/w2-h-from-kind60-hook3.answers.json
?? tests/pipeline_p0/witnesses/w5-overlap-above-h-same-batch.answers.json
?? tests/pipeline_p0/witnesses/w6-overlap-across-cuts.answers.json
?? tests/pipeline_p0/witnesses/w7-second-outcome-at-h.answers.json
?? tests/pipeline_p0/witnesses/w8-hook4-at-h-after-cut.answers.json
?? tests/pipeline_p0/witnesses/w9-exit-below-old-diagnostic.answers.json
$ grep -rl /"Users"/ tests/pipeline_p0 tests/test_pipeline_p0.py | wc -l
0
$ git diff --check
(no output; exit 0)
```
