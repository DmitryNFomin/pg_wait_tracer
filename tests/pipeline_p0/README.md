# Pipeline P0, round 1

This is a Python standard-library differential rig, hostile-history generator,
independent as-of derived-stream builder, and mutation sensitivity check. The
candidate is an isolated **buffer-and-recompute reference copy**. It supplies no
evidence of incremental-engine correctness, frontier soundness, performance,
allocation accounting, barrier qualification, or durability. P6 must replace the
candidate and pass these witnesses and its own product mutants.

Run from the repository root:

```sh
python3 -B tests/test_pipeline_p0.py --all --seed 202612020 --generated 1152
```

Until the checkpoint/as-of contracts land, supply all five locations explicitly:

```sh
python3 -B tests/test_pipeline_p0.py --all --seed 202612020 --generated 1152 \
  --checkpoint-reference <checkpoint-reference-directory> \
  --checkpoint-scenarios <checkpoint-scenarios-directory> \
  --asof-reference <asof-reference-directory> \
  --asof-answers <frozen-asof-answer-directory> \
  --asof-scenarios <asof-scenarios-directory>
```

The defaults are `contracts/pure-checkpoint-v1/{reference,scenarios}` and
`contracts/pure-asof-v1/{reference,oracle-v1,scenarios}`. The reference directories
must contain `reader.py` and `asof.py`, respectively. The latter must also contain
the four imported upstream evaluators. Answer-set names may be `sol/`, `sonnet/`
or `answers-sol/`, `answers-sonnet/`, each with `MANIFEST.tsv`, `answers/`, and
`observations/`. The two frozen manifest formats are accepted without changing
their bytes. Every supplied answer and scenario digest in them is verified.

A missing, empty, changed, or ambiguous required location exits **2**, naming its
argument. There are no required-input skips. Exit **1** means an assertion
difference or surviving mutant; exit **2** also covers import/build failures,
crashes, timeouts, malformed JSON/protocol, and invalid mutation anchors. No
failure is retried or converted into a kill. `--section` selects a development
subset but always qualifies the anchors first; it does not print unexecuted
Done lines. `--all` and `--section` cannot be combined.

## Candidate boundary

`protocol.run_candidate(command: list[str], requests: Iterable[dict])` launches
without a shell and yields JSONL responses. Requests have exactly
`id,stage,op,source_id,input_hex,writer,selector,windows,disposition,allowance,chunk_sizes`.
Stages are S/W/A/K/F; operations are evaluate/reset/append/project/close. Writer
evidence applies only to S/W/A, windows to A/F, and selector/disposition to F;
irrelevant fields are null. Bytes are lowercase hex; integers never pass through
floating point. Optional chunk sizes must describe all supplied bytes exactly.

Responses have exactly `id,exec,result,checks`. Execution is
OK/LIMIT/OOM/IO/ARGUMENT/CANCELLED. Operational refusals require null result.
The three mandatory boolean checks are `input_unchanged`,
`source_identity_preserved`, and `refusal_has_no_payload`. All must be true;
the transport also checks non-OK payload absence directly. S/W/K results are
complete contract objects; A batches complete objects by decimal window index;
F batches one complete `observation` and a window-ordered `figures` array. The
batch wrappers introduce no fields into the closed contract objects themselves.

The reference candidate retains bytes by `(stage,source_id)`: reset empties,
append extends, project with empty input uses retained bytes, and close removes
them. Reset/close return the stage's fresh empty-input evaluation. Other requests
evaluate their explicit bytes. No semantic state is retained between requests.
The allowance field is reserved for actual engines; this reference adapter makes
no working-memory claim. Request production and each candidate response have a
600-second timeout, with the waiting request identified on response timeout.
Extra/missing responses, duplicate request ids/JSON keys, and nonzero child exits
are infrastructure failures. Fault checks drain the child before counting kills.

## Independent expected side

`oracle.py:HASHES` is the frozen content hash manifest: S/W/A, their import
shims, K, F and all F upstream modules, the three `expected.json` files, and both
as-of manifests. Paths are not identities. The parent imports byte-identical,
read-only computational copies into a temporary expected tree. A child process
imports a different tree containing only its candidate copies. Every reference
cache is cleared before a fresh logical evaluation; only input bytes are
retained for append operations. Reference identities are checked again at exit.

Before generation or mutation, qualify 178 S objects, 95 W objects, 212 A
scenario/window objects, and all 655 F objects (201 observations, 454 figures)
against both frozen F answer sets. Malformed logical fixtures are refused by S's
fixture adapter before serialization: booleans and out-of-width integers cannot
be coerced into bytes. Malformed F containers follow F R02, including every
requested null-selector observation and figure. No candidate output is an oracle.

A batches use the unchanged `prepare_lifetime` and `query_lifetime` primitives,
preparing each exact input once within a request. F batches use the supplied
`oracle_answer` projector on a fresh supplied `Snapshot`; its admission,
retrospective checks, and preservation checks still run normally. Both supplied
F projectors are qualified against both frozen answer sets before generation.
This avoids repeating quadratic preparation for every window of a long store
history. No reference file or function is changed, and prepared state never
passes from one request to the next.

`derived.py` walks only K-accepted DATA extents, assigning physical positions
and global ordinals itself. Its selector never calls K's selector or F's builder.
It selects complete pre-B process records with observation stamp strictly below
W, retains pre-B run records in physical order, removes only actual kind 73,
appends exact synthetic 73/78 bytes, and supplies OK/0 writer evidence. Actual
terminals and stop-dependent records remain. S refusal precedes the point-pair
admission guard. Finished selection uses all accepted actual DATA and actual
FINAL evidence. For every snapshot in all 83 F scenarios, compare bytes,
ordinals, writer inputs, complete S/W objects, admission reason, and complete A
preprocessing (supports, original masks, snapshots, segments, and qualifications)
against the corresponding F models. First kind 1 includes raw-only stores.

## Generator and coverage

The local `random.Random(seed)` generator enumerates exactly
16 classes × 3 raw-start relations × 3 observation-stamp relations × 8 variants.
The first probe horizon is h=150; the second checkpoint is W=400. A span probe
has raw start h-1/h/h+1 and closing stamp W-1/W/W+1. A separate span supplies an
agreeing/conflicting pair at h. Variant bits select delivery order, pair conflict,
and available/unavailable wake baseline. Process permutations preserve text order
within each physical text key. Encoded byte hashes must be distinct; fixture
names never supply numerical evidence. Separate valid point/exit equality
witnesses use ts=end=W rather than impossible independent point timestamps.

Every history has three checkpoint attempts (200/400/600), a silent third
attempt, an actual terminal DATA tail, and FINAL. Header and every original block
boundary are tested through reset/append/project/close and fresh stateless
evaluation. Historical selectors, current, terminal-without-FINAL, and finished
are checked. Windows include `[0,UINT64_MAX)`, exterior and long-pending windows,
every evidence boundary +/-1, whole neighboring evidence segments, and five
separate invalid-window values. Terminal and external-close failures, positive
and multiple wake records remain in the denominator.

Long-text lengths are 31/32/33/4096 bytes; store and retry source sets have
1/2/4096 members. The 4096-record equal-stamp stress preserves multiplicity. The
candidate delivery buffer holds 32 records and spills unchanged staged bytes;
delivery chunks are 97 bytes. References subsequently recompute on full bytes;
the staging bound is not a bound on reference working memory. Both large text
and provenance must reach successful admitted paths, not just refusal branches.

The printed `COVERAGE` table has one row per class, 72 histories per row, a
successful relevant `deep` count, F O/Q result-status columns, and `S:`, `W:`,
`A:` actual-evaluation status columns. Thus status counts count objects, not
distinct histories. Assertions check the actual semantic evidence: overlapping
ownership, PID reuse, tied multiplicity, sequence-priority/ambiguity refusals,
assembled text, ambiguous failure matching, complete provenance, hook-4 extents,
on-store evidence inside address loss, raw-only conflicts, zero-duration calls,
snapshot ties, maximum-width arithmetic failure, unknown first-store starts,
silent boundaries, stopped latches, and warned actual finishes. Zero relevant
coverage fails. `GENERATED_PROGRESS` reports each completed class.

## Planted faults

Each row replaces unique text in a temporary candidate computational copy. It
must compile/import, finish successfully, record a hit in the named request,
and differ at the specified intended assertion location as well as in the
complete typed contract object. An unrelated difference is invalid, exit 2.
Expected files and answers are never patched. Each `FAULT` stdout line includes
the separating case, named assertion, and actual failing field.

| Fault | Separating case | Complete-object assertion |
|---|---|---|
| S lifetime by end | added span-crossing-exit | raw-ts lifetime assignment/refusal |
| S tied-record deduplication | S 132 | every tied observation retained |
| S wrong duplicate/regression priority | S 163 | duplicate before regression |
| K inclusive W | K 05 | strict-W process ordinals |
| K split latch reopening | K 32 | permanent split cursor stop |
| W nonunique matching | W 95 | bipartite unique failure sources |
| W asymmetric overlap | W 49 | call-side ownership qualification |
| W loss-crossing anchor | W 90 | unknown first-store duration |
| W truncated sources | W 43 | complete source sequence array |
| A null to zero | A 51 | withheld measured triple |
| A interpolated window split | A 04 | no partial-segment scheduler triple |
| F wrong synthetic terminal | F 29 | exact checkpoint coverage boundary |
| F omitted preservation | F 69, attempt 2 | retrospective certificate refusal |
| F frozen silent-lifetime boundary | F 63, attempt 2 | moving pending occupation |
| F blind finished restoration | F 64, finished | segment-specific measured triple |
| F suppressed warning | F 78, finished | mandatory warning payload |

Nine self-test controls run in actual child processes. Expected outcomes are:
clean candidate 0; no-op mutation survives 1; wrong expected field 1; empty corpus
1; missing and duplicate anchors 2; syntax/build failure 2; crash 2; unreachable
mutation 2; hidden operational-refusal payload 1. The parent checks both exit
status and the named diagnostic, so unrelated failures cannot satisfy controls.

## Scope and evidence

All build copies, mutation trees, reach logs, and control jobs use automatically
removed temporary directories outside the checkout. No status, contract, answer,
registration, result, baseline, production, or other unit's file is written.
Successful output contains the five required Done lines, the coverage table,
16 fault witnesses, 9 child outcomes, per-part times, and overall wall-clock
seconds with `exceeds_300` and the dominant part.

The optional arguments print explicit SKIP lines when absent. Missing supplied
replay paths fail; replay itself is excluded from this round and is refused
explicitly if requested. No legacy kind-90 input is reinterpreted as a production
container. The 35-row frontier matrix and its independent audit belong to round
2; registration and machine-wide checks belong to the integration owner.

## Qualification evidence — 2026-12-02

Repository-root command: `python3 -B tests/test_pipeline_p0.py --all --seed 202612020 --generated 1152` with the five external location options documented above. Exit status 0. No replay was requested.

```text
ANCHORS S=178 W=95 A=212 F=655 differences=0
DERIVED scenarios=83 differences=0
GENERATED histories=1152 differences=0
FAULTS killed=16 survived=0 invalid=0
SELF_TEST controls=9 passed=9
TIMING anchors seconds=1.128
TIMING derived seconds=0.307
TIMING generated seconds=457.243
TIMING faults seconds=3.487
TIMING self-test seconds=2.323
WALL_CLOCK seconds=464.790 exceeds_300=true dominant=generated
```

The run exceeded 300 seconds; generated-history evaluation and full-object comparison dominated. The separate empty-directory run used the same command with only `--checkpoint-reference` changed, returned exit status 2, and printed `ERROR: --checkpoint-reference: missing reader.py`.

Measured coverage (status columns count result objects):

```text
COVERAGE class histories deep A:INVALID_STREAM A:INVALID_WINDOW A:OK CERTIFICATE_INVALID FINISHED_INVALID FINISHED_OK INVALID_WINDOW NO_CHECKPOINT OK S:INVALID S:VALID W:INVALID W:VALID
COVERAGE conformant_calls_points 72 54 996 270 2718 5860 5070 5544 2990 8112 25152 18 54 18 54
COVERAGE overlapping_calls_stores 72 54 942 270 2556 5548 4800 5220 2990 7680 23682 18 54 18 54
COVERAGE permutations_pid_reuse_late_exits 72 54 996 270 2718 5860 5070 5544 2990 8112 25152 18 54 18 54
COVERAGE equal_stamp_multiplicity_ambiguity 72 36 1596 180 1416 6348 4896 2904 1640 16320 10324 36 36 36 36
COVERAGE combined_sequence_faults_priority 72 27 2166 135 1251 7942 5835 2556 1495 17688 11596 45 27 45 27
COVERAGE interleaved_long_text 72 54 708 270 1854 4196 3630 3816 2990 5808 17312 18 54 18 54
COVERAGE duplicated_failure_candidates 72 54 780 270 2070 4612 3990 4248 2990 6384 19272 18 54 18 54
COVERAGE same_word_stores_retry_provenance 72 54 888 270 2394 5236 4530 4896 2990 7248 22212 18 54 18 54
COVERAGE old_hook4_kind61_closures 72 54 996 270 2718 8112 5070 5544 2790 8112 23100 18 54 18 54
COVERAGE kind68_address_gaps 72 54 942 270 2556 11520 4800 5220 540 27840 0 18 54 18 54
COVERAGE raw_only_62_63_conflicts 72 54 924 270 2502 5444 4710 5112 2990 7536 23192 18 54 18 54
COVERAGE zero_length_touching_supports 72 54 996 270 2718 5860 5070 5544 2990 8112 25152 18 54 18 54
COVERAGE absent_agreeing_conflicting_snapshots 72 18 852 270 2286 5028 4350 4680 2990 6960 21232 18 54 18 54
COVERAGE maximum_width_arithmetic 72 54 690 270 1800 4092 3540 3708 2990 5664 16822 18 54 18 54
COVERAGE first_store_latest_read_raw_only 72 54 1068 270 2700 10865 5196 5508 1130 25146 5585 18 54 18 54
COVERAGE silent_lifetimes_latches_warned_finishes 72 54 852 270 2286 6768 4350 4680 2000 14790 12652 18 54 18 54
COVERAGE text_lengths=31,32,33,4096 sources=1,2,4096 tie_records=4096 chunk_bytes=97 candidate_buffer_records=32
```

Reached separating assertions from the same complete run:

```text
FAULT S_lifetime_by_end witness=span-crossing-exit assertion=complete.S.raw_ts_lifetime_assignment FAIL $.reason: 'LIFETIME_STRUCTURE' != 'SEQUENCE_REGRESSION'
FAULT S_tied_record_deduplication witness=132-tied-lifetime-order assertion=complete.S.equal_stamp_multiplicity FAIL $.lifetimes.1.observations: length 6 != 2
FAULT S_wrong_sequence_priority witness=163-priority-duplicate-regression assertion=complete.S.duplicate_before_regression FAIL $.reason: 'SEQUENCE_DUPLICATE' != 'SEQUENCE_REGRESSION'
FAULT K_inclusive_W witness=05 assertion=complete.K.strict_W_cut FAIL $.cut.process_records: length 0 != 1
FAULT K_split_latch_reopening witness=32 assertion=complete.K.permanent_split_latch FAIL $.split_checked_through: 100 != 300
FAULT W_nonunique_failure_matching witness=95-failure-two-outcomes assertion=complete.W.bipartite_unique_match FAIL $.lifetimes.0.observations.0.source_seqs: length 2 != 3
FAULT W_asymmetric_overlap witness=49-store-contains-call assertion=complete.W.symmetric_store_call_conflict FAIL $.lifetimes.0.observations.1.ownership: 'unknown' != 'kernel'
FAULT W_loss_crossing_anchor witness=90-first-store-barriers assertion=complete.W.first_store_loss_barrier FAIL $.lifetimes.1.observations.0.duration_ns: type NoneType != int
FAULT W_truncated_sources witness=43-redundant-store assertion=complete.W.all_provenance_sources FAIL $.lifetimes.0.observations.0.source_seqs: length 3 != 1
FAULT A_null_to_zero witness=51 assertion=complete.A.withheld_nonempty_triples FAIL $.0.lifetimes.0.classes.0.scheduler.measured.asleep_ns: type NoneType != int
FAULT A_interpolated_window_split witness=04 assertion=complete.A.no_partial_segment_split FAIL $.2.lifetimes.0.classes.4.scheduler.measured.asleep_ns: type NoneType != int
FAULT F_wrong_synthetic_terminal witness=29-store-closed assertion=complete.F.exact_synthetic_stop FAIL $.figures.0.lifetimes.0.coverage.end_ns: 200 != 201
FAULT F_omitted_preservation witness=69-anchored-extent-over-final-wait assertion=complete.F.anchored_extent_preservation_backstop FAIL $.observation.status: 'CERTIFICATE_INVALID' != 'OK'
FAULT F_frozen_silent_boundary witness=63-three-silent-lifetimes assertion=complete.F.silent_lifetime_moving_boundary FAIL $.figures.0.lifetimes.0.rows.4.ns: 200 != 100
FAULT F_blind_finished_restoration witness=64-positive-counter-at-finish assertion=complete.F.individual_finished_segment_restoration FAIL $.figures.1.lifetimes.0.rows.2.scheduler.measured.asleep_ns: type NoneType != int
FAULT F_suppressed_warning witness=78-finished-after-retrospective-evidence assertion=complete.F.required_finished_warning_payload FAIL $.observation.live_checkpoint_warning: keys ['W_ns', 'W_state', 'absent', 'checkpoint', 'reason']
```
