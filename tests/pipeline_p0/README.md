# Pipeline P0, round 2

This standard-library Python rig checks byte transport, stateless reference
agreement, an independent derived-stream builder, hostile histories and fault
sensitivity. **In this round, `differences=0` compares the frozen references with
a copy of themselves.** It establishes transport/schema consistency, deterministic
answers under cache clearing, byte retention across chunks, reference projector
agreement and sensitivity to the planted candidate faults. It does not establish
an independent semantic oracle, an incremental engine, frontier soundness,
working-memory bounds, capture correctness or durability. Reference bugs shared
by both sides remain invisible. The frozen S/W/A/F answers qualify the references
before any generated-input work; they do not make generated answers independent.

**Qualification remains partial:** the measured full runs exceed the brief's
180-second runtime requirement. Passing semantic checks does not qualify this
round while that requirement remains unmet; see the measured evidence below.

## Run and exit statuses

From the repository root:

```sh
python3 -B tests/test_pipeline_p0.py --all --seed 202612020 --jobs 8 \
  --checkpoint-reference <checkpoint-reference-directory> \
  --checkpoint-scenarios <checkpoint-scenarios-directory> \
  --asof-reference <asof-reference-directory> \
  --asof-answers <frozen-asof-answer-directory> \
  --asof-scenarios <asof-scenarios-directory>
```

Defaults remain under `contracts/pure-checkpoint-v1/{reference,scenarios}` and
`contracts/pure-asof-v1/{reference,oracle-v1,scenarios}`. Missing/empty locations,
changed pinned inputs, import/build/crash/transport failures and invalid mutations
exit 2; differences or surviving mutants exit 1. Required inputs never skip.
Full runs with `--jobs 8` also exit 1 when their measured wall time exceeds
180 seconds, after printing the complete semantic results and timing breakdown.
`--generated` describes the unchanged 1,152-history original generator; round-two
histories are additive. `--section` runs a development subset after anchor
qualification; it cannot accompany `--all`. `--separation-sample` is a development
sample and is explicitly labelled; it is not an exhaustive qualification.
For a quick reproducible serial/sharded comparison use `--section generated
--sample-per-class 2 --jobs 1` and the same command with `--jobs 8`. This
balanced 44-history subset prints SUBSET lines and the complete corpus hash,
and never claims the full coverage or stream-count gates. `--all` rejects
sampling. Optional recording/checkpoint replay arguments remain explicitly unsupported.
No integration guards, machine checks, registration files or other units are run
or changed by this runner.

## Frozen inputs and isolation

`oracle.HASHES` pins S/W/A/K/F computational files, import shims, S/W/A expected
answers and both F manifests. Manifest entries pin every F answer and scenario.
The 137 checkpoint scenarios have a frozen combined filename/content SHA-256
(`3dde58588f1fc4e4cace7248a540c87e55bbaeaf77b380554238b43567cb6e8f`).
All pinned files and expected computational copies are verified again at exit.
Reference identities are self-declared pins, not an independent contract ledger.

The expected reference copy is read-only under a temporary root separate from
candidate scratch. It is neither ancestor, sibling nor descendant of a candidate
argument path. Candidate arguments, environment and working directory are
checked not to name that root. The environment uses the system default PATH, locale and
SYSTEMROOT; no expected path or Python import variables are inherited. Each
process imports its own tree. This is path/import isolation, not a filesystem
security boundary against a malicious candidate with arbitrary filesystem access.

Every expected evaluation clears the reference caches and uses the exact supplied
bytes, writer evidence, selection and windows. There is no retained expected
semantic state. The separation pass may use a disk-only expected cache keyed by
the frozen reference hash manifest and SHA-256 of the entire request. A private per-key file lock prevents concurrent expected workers from computing
the same cold cache entry repeatedly. This is separate from machine check locks.
Candidates never receive its location or answers and never use this cache. Generated K
append results can populate stateless cache entries for the exact complete prefix;
chunk-only requests are never used as cache keys for retained-input answers. Expected data,
mutation trees, reach logs and control jobs are temporary and outside the checkout.

## Protocol and sharding

`protocol.run_candidate(command, requests)` uses JSONL, without a shell. Requests
have exactly `id,stage,op,source_id,input_hex,writer,selector,windows,disposition,
allowance,chunk_sizes`. Stages are S/W/A/K/F; operations are evaluate/reset/append/
project/close. Irrelevant fields are null. Responses have exactly `id,exec,result,
checks`; execution is OK/LIMIT/OOM/IO/ARGUMENT/CANCELLED. Mandatory checks assert
input nonmutation, source identity and absence of an operational-refusal payload.
Typed comparison distinguishes bool/int, null/absent, array order and exact
reasons. Successful wire comparisons use builtin-type validation, Python equality
and canonical JSON equality; non-matches use the original path diagnostic. The
production int/bool and float/int controls protect this fast path; the wire loader rejects duplicate keys, NaN and Infinity. Extra/missing
responses, unexpected exits and timeouts are infrastructure failures.

F selectors may be a scalar or a nonempty array. An array returns `selections`
in the supplied order, each containing the same complete observation and figures
as a scalar request. A fresh Snapshot serves the exact input within that logical
request; no reference function is patched or memoized. This avoids rebuilding
identical prefix models for the final-prefix historical selectors. Scalar
anchors still qualify every complete result against both frozen answer sets.

`--jobs N` uses deterministic longest-work-first process shards based on record,
window and provenance sizes and one clean candidate
process per populated generated shard. Empty shards are omitted when N exceeds
the history count; active workers are capped at the logical CPU count. Each
worker has its own expected interpreter.
The generated combined SHA-256 hashes the canonical history-name-ordered lines
`name:sha256(raw)\n`, independent of scheduling or N. The report includes total wall time and the slowest five histories.
Per-history times include expected evaluation, candidate backpressure and controls;
they are elapsed pipeline times, not candidate CPU measurements.
Fault separation has its own candidate copy/process per fault/shard.
The reference adapter stages bytes through a spill buffer and then reconstructs
whole inputs: this is explicitly **not** a candidate working-memory test.

## Corpus and feature gates

The original `cases.generate` remains unchanged, with seed 202612020. Its 1,152
encoded histories have combined concatenated-byte SHA-256
`496c9338e818e72784ff1ca4172724240aae3d60d8e3aaf0ecdbd49e1b6ff5d9`.
The runner prints the hash before and after the additions and requires equality.
The raw-start h-1/h/h+1 and stamp W-1/W/W+1 relations in round one's 16 classes
apply to a **common probe**, not to each class's own feature records.

Round two adds an early-closing probe version of each original history. Its
closing spans are stamped below the second cut and its at-h endpoint pair agrees
with the initial probe pair. Its below-h span start is promoted to h to avoid
a deliberate direct refusal masking later publication. The original
histories remain unchanged. Counts of OK, CERTIFICATE_INVALID, ASOF_INELIGIBLE
and NO_CHECKPOINT are printed for each cut, separately before/after this addition.

The 19 fixed witnesses are the audit's w1/w1b/w1c/w1d/w2/w5–w16 and finished f1
and f1c. Their original JSON is copied unchanged. Complete results are compared,
including each original block boundary and all available selectors. Finished
witnesses compare complete S, W and A objects. Expected answers always come from
fresh frozen-reference evaluation of these same bytes.

Six added classes vary their own feature records:

| Class | Feature and negative control |
|---|---|
| 17 | kind 61 over a store at h; zero/changed/flag-64 stores, observed/unknown start, zero/nonzero extent and earlier cells; remove kind 61 |
| 18 | h supplied by hook 1/2/3/5/6 kind 60, scheduler pairs on both sides and later cuts; remove that failure |
| 19 | raw 62/63 first-store anchor, same-batch or delayed call overlap; remove anchor |
| 20 | same-batch/cross-cut call overlap above the previous h; move the second call to break strict overlap |
| 21 | second outcome at h of an already matched failure; remove second outcome |
| 22 | new pids after the first cut, unrelated earlier ordinal, direct and preservation failures; remove failing evidence |

Raw-start and stamp equality relations are crossed on the defining spans where
meaningful. Zero-length loss and point-only hooks cannot independently vary their
raw start and observation stamp; those variants retain the valid equal stamp.
Additional small cross-feature histories supply the original faults' previously
missing intersections (exit crossing, sequence priority, loss/anchor, split-latch,
old-h scheduler boundaries and anchor/call membership). They are counted in their
semantic class and never replace original histories.

For **each class**, the negative control removes its defining records or breaks
its defining relation in the same history while retaining the probe. Deep coverage
requires an actual changed W, A or F result and prints its named evaluated path;
at least 12 histories per class must flip, and each class must have at least 72
histories. Five new span classes check their own raw start against F's actual
prior horizon. The point-only hook class checks that its hook sets h=100+r. All
six check their own record's strict K selection at W-1 versus W/W+1; zero-length
loss skips the independent stamp relation. Class 22 checks 2–4 pids
and the lower ordinal of an unrelated newly arriving pid. Eight same-cut joint
failure cases each remain refused when either the direct or preservation cause
is removed separately. Presence-only checks and a common-probe refusal cannot qualify.
Deleting feature records repairs positive sequences to avoid manufacturing a
sequence gap. The text control deliberately breaks ordered chunk assembly;
its downstream refusal is a W-level change. Silent lifetimes are checked as
retained W lifetime objects. Not every history must flip: those which do not
flip do not count as deep.

Stream sequences send reset, byte appends and project with empty input, followed
by close. Every response is compared with a fresh stateless evaluation of exactly
the corresponding prefix, including partial records. The sequence sample excludes the largest stress histories, which still run through the full generated checks. W/A use actual stream bytes;
F uses container bytes. At least 2,000 sequences cover 1, 7, 64, 4096-byte and whole
block delivery: W/A append complete original DATA payloads, and F appends the
container header and complete frames. The smallest chunk modes are concentrated on a few complete
histories; 4096-byte and block sequences supply most of the denominator. This
exercises byte retention/fragmentation, not incremental computation or bounded RAM.

`witness_record` is unresolved only for refused as-of objects in class 22 and
witnesses w1/w1d. The runner reports each masked object as WITNESS_UNRESOLVED;
all their other fields still compare. It does not freeze a replacement witness
rule. Other cases compare witness_record exactly. Unresolved diagnostic fields
cannot qualify a fault separation.

## Faults and controls

The original 16 candidate-only faults remain, plus N1 inclusive endpoint finality,
N1b inclusive duration finality, N2 permanently retained old h, N3 excluded
first-store anchors, N4 skipped equal-store kind 61 and N5 preservation ignored
when direct tests pass. Each primary kill requires a unique mutation anchor,
successful compile/import/exit, a hit in the exact request, a complete-object
difference and a difference at its intended assertion path. A crash, unreachable
fault or unrelated difference is invalid, never a kill.

The separation table counts distinct frozen fixtures, fixed witnesses and
histories **per class**, not requests or windows. Every candidate difference must
have reached the mutation in that request and changed its intended field family
(with lifetime/window indexes allowed to vary). Counts from multiple selectors
are unioned. Every history is visited. Generated F separation uses observations
and the global `[0,UINT64_MAX)` projection, including its complete segment array;
these F faults change window-independent facts/status or full-segment fields.
The restoration assertion includes individual segment splits as well as row
scheduler figures, so aggregate cancellation cannot hide a bad restored segment.
Frozen F fixtures retain all their windows. Generated accounting faults and the
clean-corpus comparison retain every edge window. Each fault must separate at least three generated histories in at
least two classes. N1/N1b mutate the actual candidate observation projector's
strict comparison; they are not manufactured output differences.

Thirteen child controls exercise clean pass, no-op survival, unreachable fault,
unrelated difference, broken fault, wrong expected field, empty corpus, invalid
anchors, syntax failure, crash and hidden refusal payload, plus int/bool and float/int response distinctions. The four injected
fault controls invoke **the same faults_suite/exercise_fault functions used by
--all**, and require exit statuses 1, 2, 2, 2. They check the named diagnostic as
well as the status. No private copy of the kill decision exists.

Scratch edits of the production decision were measured to make the self-test red:

Each edit used a separate temporary copy of this rig and the unchanged S/W/A
contract inputs, followed by `--section self-test` with the five supplied
locations. In `exercise_fault`, the edits were: delete both reach-file/exact-hit
checks; replace `return False, 'survived'` with `return True, 'survived'`; and
replace the unrelated-difference rejection (`intended is None`) with
`intended = detail`. No edit changed the self-test's prescribed outcomes.

```text
reach_deleted exit=1 FAIL: self-test prescribed outcome: unreachable_mutation $: 2 != 1
survivor_is_kill exit=1 FAIL: self-test prescribed outcome: noop_survives $: 1 != 0
unrelated_is_kill exit=1 FAIL: self-test prescribed outcome: unrelated_difference $: 2 != 0
```

## What the rig still cannot reach

- An independent incremental implementation, its resume/forced-B path, complete
  replacement after successful B, spill/allocation/I/O failure or resource limits.
- A proof of dependency completeness for the frontier table; finite differential
  cases cannot establish it, and shared reference defects remain invisible.
- A resolved contract/independent answer for the disputed witness diagnostic,
  including faults whose sole observable effect is that unresolved field.
- Natural loss frequency, hour-scale fallback rate, capture/barrier correctness,
  physical completeness, checkpoint durability or machine/kernel qualification.
- Legacy kind-90 replay and long kept-recording replay; optional inputs fail
  explicitly instead of being silently reinterpreted.
- Independent acceptance of the anchor-membership rule in the merged 212-object
  accounting set: that set misses it. P0's f1/f1c and generated anchor cases are
  the additional gate for this rule, on admitted nonconformant store/call overlap.


## Measured qualification — 2026-12-03

The commands below use the five locations supplied in the implementation brief,
with the account home expressed as `$HOME`. Input paths remain CLI arguments.

```sh
p0_locations=(
  --checkpoint-reference "$HOME/work/git/pg_wait_tracer/tests/results/pure-mvp/u1d/ckpt/reference-r4"
  --checkpoint-scenarios "$HOME/work/git/pg_wait_tracer/tests/results/pure-mvp/u1d/ckpt/bundle-r4/scenarios"
  --asof-reference "$HOME/pgwt-cache/oracle/pure-asof-v1-r3/reference"
  --asof-answers "$HOME/work/git/pg_wait_tracer/tests/results/pure-mvp/u1d/asof/answers-r3"
  --asof-scenarios "$HOME/work/git/pg_wait_tracer/tests/results/pure-mvp/u1d/asof/bundle-r3/scenarios"
)
python3 -B tests/test_pipeline_p0.py --all --seed 202612020 --jobs 8 "${p0_locations[@]}"
python3 -B tests/test_pipeline_p0.py --section generated --sample-per-class 2 --jobs 1 "${p0_locations[@]}"
python3 -B tests/test_pipeline_p0.py --section generated --sample-per-class 2 --jobs 8 "${p0_locations[@]}"
```

The 44-history serial and sharded runs returned 0 and had 30 identical semantic
result lines, including the complete corpus hash and subset hash. Their runner
wall times were 17.662 and 11.111 seconds respectively. The subset is a sharding
comparison; it does not claim full coverage, fault separation or 2,000 streams.

| Original/clean-probe cohort | Cut | OK | Refused | Refused share | Ineligible |
|---|---:|---:|---:|---:|---:|
| Original | 1 | 918 | 234 | 20.3% | 0 |
| Original | 2 | 408 | 744 | 64.6% | 0 |
| Original | 3 | 102 | 1,050 | 91.1% | 0 |
| Clean probe | 1 | 918 | 234 | 20.3% | 0 |
| Clean probe | 2 | 846 | 306 | 26.6% | 0 |
| Clean probe | 3 | 846 | 306 | 26.6% | 0 |

Each row counts one forced-cut observation per history, denominator 1,152.
Refused here means CERTIFICATE_INVALID, including all its reasons; NO_CHECKPOINT
and ASOF_INELIGIBLE were both zero in these forced-cut rows. These percentages
must not be described as all RETROACTIVE_EVIDENCE.

The original complete history objects, including windows and metadata, were also
compared against the generator at the branch's starting HEAD: all 1,152 were
unchanged. The printed original concatenated-byte hash before/after is separate
from the generated name/digest-manifest hash.

The full command returned **1** because the runtime gate failed. Every semantic
comparison and all fault/coverage controls below passed. The measured runtime
does not qualify the brief's idle-machine target; load averages are snapshots,
not proof that the machine was idle. Remaining work is runtime reduction and a
qualifying idle-machine run under 180 seconds. No such qualification is claimed.

Across all generated cohorts, each history contributes once to every cut it has:

| Cut | Histories | OK | Refused | Refused share | Ineligible | No checkpoint |
|---|---:|---:|---:|---:|---:|---:|
| 1 | 2850 | 2286 | 564 | 19.8% | 0 | 0 |
| 2 | 2850 | 1652 | 1198 | 42.0% | 0 | 0 |
| 3 | 2850 | 1198 | 1652 | 58.0% | 0 | 0 |
| 4 | 144 | 108 | 36 | 25.0% | 0 | 0 |
| 5 | 18 | 0 | 18 | 100.0% | 0 | 0 |

### Full-run result lines

```text
ANCHORS S=178 W=95 A=212 F=655 differences=0
DERIVED scenarios=83 differences=0
WITNESSES fixed=19 differences=0
WITNESS_UNRESOLVED cases=2 source=fixed
ROUND1_BEFORE histories=1152 sha256=496c9338e818e72784ff1ca4172724240aae3d60d8e3aaf0ecdbd49e1b6ff5d9
CORPUS_SHA256 histories=2850 sha256=2635498ad7bda79c715276eb215e0d02cd644cbbdaf7ae812266e68055c300fe
STREAM sequences=2016 differences=0 modes={'1': 3, '4096': 1005, '64': 3, '7': 3, 'blocks': 1002}
WITNESS_UNRESOLVED cases=76 source=generated
GENERATED histories=2850 differences=0 sha256=2635498ad7bda79c715276eb215e0d02cd644cbbdaf7ae812266e68055c300fe
ROUND1_AFTER histories=1152 sha256=496c9338e818e72784ff1ca4172724240aae3d60d8e3aaf0ecdbd49e1b6ff5d9
FAULTS killed=22 survived=0 invalid=0
SELF_TEST controls=13 passed=13 injected_exits=1,2,2,2
```

### Feature-bound coverage

```text
COVERAGE multipid_joint_failures=8 PASS
COVERAGE own_features classes=6 raw_relations=3 stamp_relations=3 PASS
COVERAGE scheduler_hooks=1:18,2:18,3:24,5:9,6:9
COVERAGE text_lengths=31,32,33,4096 sources=1,2,4096 tie_records=4096 staging_buffer_records=32
COVERAGE conformant_calls_points histories=144 deep=108 negative=W:$.lifetimes
COVERAGE overlapping_calls_stores histories=150 deep=114 negative=W:$.kernel_call.ownership
COVERAGE permutations_pid_reuse_late_exits histories=150 deep=114 negative=W:$.lifetimes
COVERAGE equal_stamp_multiplicity_ambiguity histories=150 deep=108 negative=W:$.lifetimes[1].exit_stamp
COVERAGE combined_sequence_faults_priority histories=144 deep=54 negative=W:$.reason
COVERAGE interleaved_long_text histories=144 deep=108 negative=W:$.reason
COVERAGE duplicated_failure_candidates histories=144 deep=108 negative=W:$.kernel_call.notes.ambiguous_entry_failure
COVERAGE same_word_stores_retry_provenance histories=144 deep=54 negative=W:$.observations.source_seqs.length[0]
COVERAGE old_hook4_kind61_closures histories=150 deep=114 negative=W:$.lifetimes[0].observations
COVERAGE kind68_address_gaps histories=144 deep=108 negative=W:$.lifetimes[0].observations[0].duration_ns
COVERAGE raw_only_62_63_conflicts histories=144 deep=108 negative=A:$.0.lifetimes[0].classes[1].subrows
COVERAGE zero_length_touching_supports histories=150 deep=108 negative=W:$.lifetimes
COVERAGE absent_agreeing_conflicting_snapshots histories=150 deep=96 negative=A:$.0.lifetimes[0].qualifications
COVERAGE maximum_width_arithmetic histories=144 deep=108 negative=A:$.0.lifetimes[0].qualifications
COVERAGE first_store_latest_read_raw_only histories=144 deep=36 negative=W:$.store_probe.start_status[0]
COVERAGE silent_lifetimes_latches_warned_finishes histories=144 deep=108 negative=W:$.lifetimes
COVERAGE kind61_equal_h_closing_store histories=144 deep=144 negative=F:$[0].figures[0].boundary_ns
COVERAGE nonhook4_h_scheduler_resegmentation histories=78 deep=78 negative=F:$[0].figures[2].lifetimes[0].rows[2].final_ns
COVERAGE raw_first_store_anchor_overlap histories=72 deep=72 negative=F:$[0].figures[0].lifetimes
COVERAGE call_overlap_above_h_across_cuts histories=72 deep=48 negative=W:$.kernel_call.ownership[0]
COVERAGE second_outcome_at_h histories=72 deep=24 negative=W:$.kernel_call.notes.ambiguous_entry_failure
COVERAGE multipid_direct_and_preservation histories=72 deep=72 negative=F:$[0].observation.certificate_checkpoint
```

### Exhaustive separation table

```text
SEPARATION_SCOPE exhaustive histories=2850 F=observations+global-window A=all-windows
SEPARATION fault frozen fixed conformant_calls_points overlapping_calls_stores permutations_pid_reuse_late_exits equal_stamp_multiplicity_ambiguity combined_sequence_faults_priority interleaved_long_text duplicated_failure_candidates same_word_stores_retry_provenance old_hook4_kind61_closures kind68_address_gaps raw_only_62_63_conflicts zero_length_touching_supports absent_agreeing_conflicting_snapshots maximum_width_arithmetic first_store_latest_read_raw_only silent_lifetimes_latches_warned_finishes kind61_equal_h_closing_store nonhook4_h_scheduler_resegmentation raw_first_store_anchor_overlap call_overlap_above_h_across_cuts second_outcome_at_h multipid_direct_and_preservation
SEPARATION S_lifetime_by_end 1 0 0 0 6 0 0 0 0 0 0 0 0 6 0 0 0 0 0 0 0 0 0 0
SEPARATION S_tied_record_deduplication 4 0 0 0 0 72 0 0 54 54 0 0 0 108 108 0 0 0 24 0 0 0 72 0
SEPARATION S_wrong_sequence_priority 1 0 0 0 0 6 54 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0
SEPARATION K_inclusive_W 1 0 24 24 24 12 12 24 24 24 24 0 24 24 24 24 6 12 24 24 24 24 24 24
SEPARATION K_split_latch_reopening 1 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 36 0 6 0 0 0 0
SEPARATION W_nonunique_failure_matching 2 0 0 0 0 0 0 0 108 0 0 0 0 0 0 0 0 0 0 0 0 0 24 0
SEPARATION W_asymmetric_overlap 2 1 0 114 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 60 0 0 0
SEPARATION W_loss_crossing_anchor 1 0 0 0 0 0 0 0 0 0 6 0 0 0 0 0 36 0 0 0 0 0 0 0
SEPARATION W_truncated_sources 54 2 108 114 108 72 54 108 108 108 114 108 108 108 108 108 108 108 120 0 72 48 48 72
SEPARATION A_null_to_zero 58 1 108 114 108 72 54 108 108 108 114 108 108 108 114 108 108 108 120 78 72 72 72 72
SEPARATION A_interpolated_window_split 12 0 72 78 72 54 54 0 18 72 6 0 0 72 60 0 72 0 69 78 36 72 72 72
SEPARATION F_wrong_synthetic_terminal 62 13 144 150 144 72 72 144 144 144 144 0 144 144 150 144 36 72 72 78 72 72 72 72
SEPARATION F_omitted_preservation 1 4 0 6 0 0 0 0 0 0 52 0 0 0 0 0 0 0 12 0 32 0 0 16
SEPARATION F_frozen_silent_boundary 2 0 104 104 104 68 52 104 104 104 0 0 104 104 86 80 26 68 48 78 30 24 48 56
SEPARATION F_blind_finished_restoration 5 0 72 72 72 36 36 0 0 36 0 0 0 72 42 0 36 0 36 72 0 72 48 72
SEPARATION F_suppressed_warning 4 0 46 52 46 28 23 46 77 46 114 108 46 46 46 46 88 64 84 0 72 40 24 60
SEPARATION N1_final_end_inclusive 18 9 144 144 144 0 0 144 144 144 144 0 0 144 0 0 36 0 144 0 0 72 72 72
SEPARATION N1b_duration_inclusive 14 7 0 0 144 0 0 0 144 72 0 0 0 144 0 0 0 0 72 0 0 72 72 72
SEPARATION N2_permanent_old_h 0 1 0 0 0 0 0 0 0 0 0 0 0 0 6 0 0 0 0 78 0 0 0 0
SEPARATION N3_excluded_first_store_anchor 0 1 0 6 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 60 0 0 0
SEPARATION N4_kind61_equal_store_skipped 0 2 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 12 0 0 0 0 16
SEPARATION N5_preservation_ignored_direct_passes 1 4 0 6 0 0 0 0 0 0 52 0 0 0 0 0 0 0 12 0 32 0 0 16
```

### Production-path self-test controls

```text
CONTROL clean_candidate child_exit=0 PASS
CONTROL int_bool_comparison child_exit=1 PASS
CONTROL float_int_comparison child_exit=1 PASS
CONTROL noop_survives child_exit=1 PASS
CONTROL unreachable_mutation child_exit=2 PASS
CONTROL unrelated_difference child_exit=2 PASS
CONTROL broken_fault child_exit=2 PASS
CONTROL wrong_expected_field child_exit=1 PASS
CONTROL empty_corpus child_exit=1 PASS
CONTROL missing_duplicate_anchors child_exit=2 PASS
CONTROL syntax_build_failure child_exit=2 PASS
CONTROL crash child_exit=2 PASS
CONTROL hidden_refusal_payload child_exit=1 PASS
SELF_TEST controls=13 passed=13 injected_exits=1,2,2,2
```

### Timing and five slowest histories

```text
RUNTIME_LOAD jobs=8 cpus=10 averages=(62.9287109375, 56.87548828125, 38.20849609375)
TIMING anchors seconds=0.636
TIMING derived seconds=0.187
TIMING witnesses seconds=0.349
TIMING point-equality seconds=0.098
SLOWEST history=g08-r+0-s+0-v3-early-close seconds=170.942
SLOWEST history=g08-r+0-s+0-v3 seconds=144.168
SLOWEST history=g04-r+0-s+0-v0 seconds=10.297
SLOWEST history=g14-r+0-s+0-v0 seconds=9.487
SLOWEST history=g04-r+0-s+0-v0-early-close seconds=9.015
TIMING generated seconds=258.119
TIMING faults seconds=3.043
TIMING separation seconds=169.573
TIMING self-test seconds=1.992
WALL_CLOCK seconds=440.152 exceeds_180=true dominant=generated
FAIL: runtime requirement: full --jobs 8 took 440.152s; limit=180s
EXIT 1 WALL 440.233
```

The three temporary production edits were repeated with the final controls:

```text
reach_deleted exit=1 FAIL: self-test prescribed outcome: unreachable_mutation $: 2 != 1
survivor_is_kill exit=1 FAIL: self-test prescribed outcome: noop_survives $: 1 != 0
unrelated_is_kill exit=1 FAIL: self-test prescribed outcome: unrelated_difference $: 2 != 0
```

The serial/sharded subset commands both returned 0; their final result lines were:

```text
ANCHORS S=178 W=95 A=212 F=655 differences=0
ROUND1_BEFORE histories=1152 sha256=496c9338e818e72784ff1ca4172724240aae3d60d8e3aaf0ecdbd49e1b6ff5d9
CORPUS_SHA256 histories=2850 sha256=2635498ad7bda79c715276eb215e0d02cd644cbbdaf7ae812266e68055c300fe
SUBSET_SCOPE histories=44 per_class=2
SUBSET_COVERAGE conformant_calls_points histories=2 deep=2 negative=W:$.lifetimes
SUBSET_COVERAGE overlapping_calls_stores histories=2 deep=2 negative=W:$.kernel_call.ownership
SUBSET_COVERAGE permutations_pid_reuse_late_exits histories=2 deep=2 negative=W:$.reason
SUBSET_COVERAGE equal_stamp_multiplicity_ambiguity histories=2 deep=0 negative=none
SUBSET_COVERAGE combined_sequence_faults_priority histories=2 deep=0 negative=none
SUBSET_COVERAGE interleaved_long_text histories=2 deep=0 negative=none
SUBSET_COVERAGE duplicated_failure_candidates histories=2 deep=2 negative=W:$.kernel_call.notes.ambiguous_entry_failure
SUBSET_COVERAGE same_word_stores_retry_provenance histories=2 deep=0 negative=none
SUBSET_COVERAGE old_hook4_kind61_closures histories=2 deep=2 negative=W:$.lifetimes[0].observations
SUBSET_COVERAGE kind68_address_gaps histories=2 deep=2 negative=W:$.lifetimes[0].observations[0].duration_ns
SUBSET_COVERAGE raw_only_62_63_conflicts histories=2 deep=2 negative=A:$.0.lifetimes[0].classes[1].subrows
SUBSET_COVERAGE zero_length_touching_supports histories=2 deep=0 negative=none
SUBSET_COVERAGE absent_agreeing_conflicting_snapshots histories=2 deep=2 negative=A:$.2.lifetimes[0].classes[2].scheduler.measured.asleep_ns
SUBSET_COVERAGE maximum_width_arithmetic histories=2 deep=2 negative=A:$.0.lifetimes[0].qualifications
SUBSET_COVERAGE first_store_latest_read_raw_only histories=2 deep=0 negative=none
SUBSET_COVERAGE silent_lifetimes_latches_warned_finishes histories=2 deep=2 negative=W:$.lifetimes
SUBSET_COVERAGE kind61_equal_h_closing_store histories=2 deep=2 negative=F:$[2].figures[0].lifetimes[0].rows
SUBSET_COVERAGE nonhook4_h_scheduler_resegmentation histories=2 deep=2 negative=F:$[0].figures[2].lifetimes[0].rows[2].final_ns
SUBSET_COVERAGE raw_first_store_anchor_overlap histories=2 deep=2 negative=F:$[0].figures[0].lifetimes
SUBSET_COVERAGE call_overlap_above_h_across_cuts histories=2 deep=2 negative=W:$.kernel_call.ownership[1]
SUBSET_COVERAGE second_outcome_at_h histories=2 deep=2 negative=W:$.kernel_call.notes.ambiguous_entry_failure
SUBSET_COVERAGE multipid_direct_and_preservation histories=2 deep=2 negative=F:$[0].observation.certificate_checkpoint
SUBSET_STREAM sequences=27 differences=0
WITNESS_UNRESOLVED cases=2 source=subset
SUBSET histories=44 differences=0 sha256=1e97f625e467cfad49e6272266434eff98c775bee7314de436f5e32f0d0b4faa
ROUND1_AFTER histories=1152 sha256=496c9338e818e72784ff1ca4172724240aae3d60d8e3aaf0ecdbd49e1b6ff5d9
```

Cost: one authorized implementation round; token usage is not exposed by this
session; gate-box hours 0 (all checks were local, with no SSH/VM use). Earlier
full serial development runs took 6,348.779 and 6,569.546 seconds, and earlier
full eight-shard runs took 384.188–1,565.887 seconds. Those used earlier rig
revisions and sometimes concurrent runs; they are development cost evidence,
not idle-machine qualification. The final commands above are the reviewable
result. The production-path controls caught each of the three damaged kill
decisions; the runtime gate caught the remaining qualification failure.
