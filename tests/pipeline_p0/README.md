# Pipeline P0 against pure-asof-v1 r4

This standard-library rig qualifies byte transport, stateless reference agreement,
an independent derived-stream builder, hostile histories and fault sensitivity.
The candidate remains a private copy of the references. Generated comparisons
establish transport/schema consistency and sensitivity to planted faults, with
the shared-reference limitations listed below. No production F engine or
incremental implementation is qualified by this registration.

The registration migration is **PARTIAL**: the complete Python 3.11.7 `--all`
qualification passed but measured 601.684 seconds (end load 6.505). The required
complete scheduled default below 300 seconds is not met. No cases were removed
to meet sizing, and no elapsed-time assertion was introduced.

## Run and modes

Use Python 3.11 from the repository root; all five contract locations now default
to the repository's reviewed contracts, including the composed r4 answers.

```sh
PYENV_VERSION=3.11.7 python3 -B tests/test_pipeline_p0.py
PYENV_VERSION=3.11.7 python3 -B tests/test_pipeline_p0.py --all --seed 202612020 --jobs 8
PYENV_VERSION=3.11.7 python3 -B tests/test_pipeline_p0.py --compare-jobs 1,8 --seed 202612020
PYENV_VERSION=3.11.7 python3 -B tests/test_pipeline_p0.py --all --long --jobs 8
```

Unit mode executes every product check: both contract checkers, anchors, derived
streams, fixed witnesses, point equality and every generated/stream/depth cohort.
`--all` adds the 24 planted faults, their separation and harness controls. The
actual dispatcher is checked with spies in both modes. The last line is asserted
by check step 25, using the integration unit's `pipeline_qualification` helper:

```text
MODE=unit MUTANTS=NOT_RUN SELF_TEST=NOT_RUN
MODE=all MUTANTS=24/24 SELF_TEST=PASS
```

Differences/survivors exit 1; input/build/import/crash/transport/mutation failures
exit 2. Child/handshake timeouts are 1,800-second hang detectors. There is no
elapsed-time assertion or retry. Every reported timing includes the load average.
`--section` and balanced `--sample-per-class` are development subsets and cannot
qualify `--all`. Optional kept-recording/replay inputs remain unsupported and
fail explicitly when supplied.

## Frozen inputs and isolation

`oracle.HASHES` pins S/W/A/K/F computational files, all four r4 import shims and
the r4 expected/extractor bytes. The four upstream computations are copied from
their pinned contract modules, rather than copying path-dependent runpy shims.
The extractor validates both immutable base-r3/overlay-r4 chains and composes
both answer sets in memory. All 747 complete objects must equal expected.json.
Every gate runs BOTH `oracle-v1/extract_expected.py --check` and
`reference/run_all.py` under isolated Python, including the contract's independent
witness/property checks. The 88 inputs, 230 O objects and 517 Q objects are
mandatory. Reference projectors are qualified against both composed sets.

The 137 checkpoint scenarios retain filename/content SHA-256
`3dde58588f1fc4e4cace7248a540c87e55bbaeaf77b380554238b43567cb6e8f`.
Pins, complete F layer bytes and expected computational copies are verified again
at exit. Reference identities are reviewed pins, not an independent contract ledger.

Expected copies are read-only under a temporary root separate from candidate
scratch, unrelated to candidate argument paths. Candidate arguments, environment
and working directory cannot name that root. Only system PATH, locale and
SYSTEMROOT are inherited. Each process imports its own computational tree.
This is path/import isolation, not a filesystem security boundary against a
malicious candidate with arbitrary filesystem access.

Cold qualification and every fault process clear reference caches for each
logical request. The default retains K's three bounded pure-function caches,
keyed by complete raw bytes (plus W for prefix_valid); all return immutable
facts. Every retained byte prefix still enters a fresh K.read_bytes call.
An additional 16-entry immutable F-context cache is keyed by BOTH the exact
accepted bytes and the complete K result. Different stop/diagnostic states or
different accepted DATA cannot share a context. Selector/source/window metadata
is projected afresh; no candidate result enters an expected computation.
Each immutable context additionally holds at most eight complete projection
results. Their key includes source id, disposition, exact typed windows and the
ordered concrete selectors. Outer request ids/checks are built afresh, and every
returned field remains compared. Equivalent current/concrete selections still
appear separately in the wire response. All fault candidates disable these
caches so a hit cannot borrow another request's reach marker.
`--cold-snapshots` disables in-memory memoization for canonical qualification.
Cold/warm controls distinguish K stops, accepted DATA bytes and every projection-parameter dimension.
Anchors, derived streams and historical fixed answers always force cold checks.

The disk answer cache is expected-side only, keyed by frozen reference
hashes and the complete canonical request. Its per-key lock is local to this
cache; it never substitutes for the machine-wide check lock. Generated final-F
requests populate it before separation uses identical requests. The temporary
expected tree/cache lifecycle encloses both stages and all workers; cache misses
on these warm separation requests are errors. Nothing candidate-produced enters
an expected cache or expected computation.

## Protocol and scheduling

`protocol.run_candidate(command, requests)` uses bounded JSONL pipes without a
shell. Requests have exactly `id,stage,op,source_id,input_hex,writer,selector,
windows,disposition,allowance,chunk_sizes`. Stages are S/W/A/K/F; operations are
evaluate/reset/append/project/close. Irrelevant fields are null. Responses have
exactly `id,exec,result,checks`; execution is OK/LIMIT/OOM/IO/ARGUMENT/CANCELLED.
Checks assert input nonmutation, source identity and no operational-refusal
payload. Exact typed comparisons distinguish bool/int/float, null/absent, array
order and every reason. Duplicate keys, NaN and Infinity are rejected.
Extra/missing responses, unexpected exits and timeouts are infrastructure failures.

Generated tasks are fixed cohorts of at most 24 name-sorted histories in one
class. `--jobs` changes execution concurrency, never cohort membership, input
bytes, stream assignments or the complete canonical transcript. At most two
cohort workers run at once; each owns one candidate, so at most four children
can be busy. Separation uses the same limit and retains its fixed per-fault scan
order and exact three-histories-in-two-classes decision. NF2 prioritizes its
contract-defined below-stop point/call cohorts before the remaining generated
histories; the full separation inventory is retained, no answers choose that
order, and `--long` remains exhaustive. The 4,096-source/tie F
stress cases remain under `--long`; S/W/A/K retain every history in both modes.

Aggregate guards verify the complete inventory, distinct names/bytes, all class
hashes and depths, feature-removal controls and all 2,094 stream sequences.
Canonical per-history transcripts hash every request and every response field,
independently on expected and actual sides; sorting by history identity makes
the fold independent of completion order. `--compare-jobs 1,8` executes complete
qualifications sequentially and compares their canonical results and separation
outcomes. Per-history and overall timings are measurements only.

The reference adapter stages/spills bytes and recomputes whole inputs. This is
not a working-memory or incremental-engine qualification.

## Corpus and depth

Round one's unchanged 1,152 encoded histories retain concatenated-byte SHA-256
`496c9338e818e72784ff1ca4172724240aae3d60d8e3aaf0ecdbd49e1b6ff5d9`.
The runner prints it before and after. Round-two's 2,850-history combined name/hash
manifest was `2635498ad7bda79c715276eb215e0d02cd644cbbdaf7ae812266e68055c300fe`.
The historical round-two baseline still enforces the changes made in round three.
Only classes 2, 3, 4, 6, 9, 12, 13, 17 and 18 changed then: class 17's zero-extent delivery;
extension relations in 2/3/4/9/12/13/18; exit-plus-one additions in 3/12; and
long transport additions in 6. Every existing round-three history stays byte-identical in round four.
The measured 2,870-history manifest is pinned at
`1f6c24db2e546e0a404feced18615ea6e66319277885d6c81de58d97ce543f01`.
The runner prints measured combined and per-class hashes before and after the
generated run, checks their equality, and checks that old manifest on both passes.
Only classes 24, 26 and 27 are added. The full 3,086-history hash is
`ec71744e285a89aa19b48d58d1e73123acecd5d50e1a2758d81efd86d22de1ec`.
The unmeasured literal `ROUND2_BEFORE` line has been removed.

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
| 24 | published final point at 120, actual stop 119/120/121; move only the terminal to 900 |
| 26 | delayed span starting at h-1/h/h+1 and ending W-1/W/W+1; remove the span |
| 27 | published final zero-duration call at 120, actual stop 119/120/121; move only the terminal to 900 |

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
Missing defining records fail this evaluated gate. Each new class has 72 histories.
Class 26 has 72 deep histories, and classes 24/27 each have 24. Classes 24/27
can earn depth only from a changed finished warning with both finishes admitted;
their checkpoint bytes are identical under the negative control. Their h-setting
record crosses the first W at W-1/W/W+1. Counts must be strictly below h to
be final, so moving a count to h or above cannot isolate this preservation
clause. The meaningful final-tail boundary is the actual stop at count-1/count/
count+1. Class 26 supplies the full raw h and observation-stamp W crossings.
Late-record refusals do not earn its depth: those variants qualify at actual
finish, where both streams are admitted and W changes under span removal.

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
runner. After the separately frozen r4 field overlay is composed, today's F `evaluate_fixture` results (all
saved snapshots/selectors/windows) or complete finished A answers must equal
the composed historical answers in full. Additional candidate comparisons cover every original block
boundary and finished S/W/A. A changed kept value fails naming the witness.

The independently derived r4 witness-field overlay is documented in
[WITNESS-r4.md](WITNESS-r4.md). Historical answers and all inputs are pinned and
unchanged. The exact overlay is frozen before comparison, composed over those
answers, and applied to every affected O selector, including earlier OK objects.
Every field then compares exactly. `WITNESS_EXCLUSIONS count=0` is unconditional;
there are no status-based masks or unresolved exemptions.

## Stream delivery

Every sequence sends reset, the measured byte appends, project with empty input,
and close. Every response compares against a stateless evaluation of exactly
that retained prefix, including partial records. K always reads the exact bytes;
immutable F knowledge may use the fully keyed cache described above. W/A use actual DATA bytes; F uses
container bytes. The exact append count is asserted per sequence after delivery;
all chunked modes must send more than one append.

Each of sizes 1, 7 and 64 covers 54 distinct histories spanning all 25 classes,
including both probe versions in every original class. Whole-block mode adds
528 histories. Eight new histories each contain several lifetimes, a complete
4,096-byte text message and many records: **each W/A/F byte input exceeds
12,288 bytes**, and 4096 mode requires at least three appends per sequence.
There are 2,094 sequences in the default run. The old 48-history small-chunk
sample and 528-history whole-block sample are retained; two members of each
new class add small-chunk coverage. `STREAM_APPENDS` reports each mode's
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
Round four adds NF2 (skip the old-count subset) and NF5 (accept a late record
at W-1). NF2 separates in classes 24 and 27; NF5 separates in classes 16 and
26. There are 24 permanent faults. NF1/NF3 are not counted as qualified faults;
the reachability arguments below explain the reserved class ids 23/25.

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

Twenty-six subprocess controls drive the production loader, comparator and fault
suite. Injected controls include no-op survival, unreachable mutation, unrelated
object difference, bad syntax, a runtime-raising replacement, non-OK execution and
two requests where only the first reaches the mutation. Parent checks both the
prescribed exit and named diagnostic. Clean, wrong expected value, empty corpus,
invalid anchors, typed comparisons, syntax/crash and hidden payload controls remain.
Eight separation controls invoke the real `fault_shard`, nested `rule_met`
and `report`: two/three histories in one class, one/two histories per two
classes, a non-intended difference, an unreached mutation, and a passing case
that must stop at exactly three histories in each of two classes, plus the
two-request reach control. Another control requires exit 2 for rejection while traversing the intended
assertion path in `exercise_fault`. The damaged-decision experiments below
invoke these same production functions.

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

- Isolated NF1 named-word and NF3 published-split preservation failures that
  independently decide an admitted reference result. Their obligations remain
  compared by the references; no qualifying planted faults/classes 23/25 are
  claimed. The contract arguments below delimit this gap. NF2 is now reached
  through an accepted actual finish, rather than a later live cut.
- Broad coverage by the 4,096-byte and block stream modes: 4096 covers one
  class (6), and blocks covers seven classes. Small modes cover all 25.

## Preservation reachability and the new final-tail population

Line citations in this section use the pinned `--asof-reference` directory:
F = `CONTRACT.md`, K = `CHECKPOINT-CONTRACT.md`, S = `STREAM-CONTRACT.md`,
W = `WAITS-CONTRACT.md`, A = `ACCOUNTING-CONTRACT.md`. These are static
arguments under the admitted contracts, not claims that a search proves absence.

**Shared admission lemma.** K R12 lines 444–449 and R13 line 475,
S lines 344–358, and F lines 119–130 imply that a newly selected sequenced
record has an ordering stamp at least the preceding W, strictly above old h.
Dense positive sequences cannot insert an earlier sequence into a trusted
selection. Below-h raw starts already trigger F lines 174–180, except kind 61
anchored at an already selected hook-4 failure. Selected closed lifetimes cannot
acquire another admitted sequence: exit is N and no span can exceed exit
(S lines 355–358). Apply the following arguments also to the actual-tail
comparison required by F lines 211–215.

**NF1, named word only (reserved class 23).** A named support's word is the
immutable numeric word of its old call or opening store (W lines 280–305).
New overlapping call/store support removes ownership rather than substituting
a different named word (W lines 395–423; A lines 282–296). The exceptional
backdated kind 61 can suppress stores, but its loss mask covers those stamps
and the affected formerly named cells become uncovered (W lines 361–381;
A lines 262–280). The earlier class comparison then already refuses. An actual
stop removing a named cell fails coverage before word comparison. No admitted
case changing only the word of an old final named cell is constructed. F line
184 still requires both class and word; the reference check is unchanged.

**NF2, old final counts (class 24 plus second class 27).** This clause does
independently decide a final-tail warning. An open store at 100 keeps occupation
pending (F lines 248–255), while a point, or zero-duration completed call, at
120 is final once h advances beyond 120 (F lines 298–304). The actual terminal
can have T=119 while S still admits those non-stop-dependent observations
(S lines 228–241). Their facts remain present but their counts lie past the
actual envelope boundary (A lines 485–489, 519–523). Only the old-count subset
then fails. Both finishes return FINISHED_OK; the reference carries
LIVE_CHECKPOINT_CONTRADICTED and NF2 incorrectly omits that warning
(F lines 211–215, 318–330). T=120/121 retain the count. The negative control
changes only actual T to 900, leaving every checkpoint and count record intact.
Each new count class crosses T=119/120/121 and a horizon-setting failure at
the first W-1/W/W+1, in eight variants per pair. Subsequent 400/600 cuts
publish the count for all three failure-stamp relations. Permanent NF2 must
separate in both count classes; no semantic refusal is manufactured.

**NF3, published scheduler retention (reserved class 25).** A published segment
has unique real snapshot endpoints and no A refusal (A lines 398–417). Its
end is strictly below h and the checked split cursor unless closed
(F lines 265–277). A lines 308–336 enumerate every real boundary and snapshot
source. Newly selected ordinary support cannot introduce an interior boundary
or pair below h without an earlier direct failure. The exceptional 61 has no
snapshot, starts at an existing barrier and ends at least at old W; any newly
masked old split fails class preservation first. A new 67 starts uncertainty
at its sequenced predecessor, at least old h (A lines 213–219). Raw anchor
endpoints already supplied their boundaries and pairs. The temporary h-only
boundary cannot carry a published split. Moving the actual stop inside a
published segment removes final-cell coverage, so that earlier comparison
already fails. No independent NF3 difference is claimed, and F line 187's
obligation remains intact.

The final-tail counterexample prevents extending the live-arrival argument to
NF2. The count-only fault and two new classes test that distinction. No contract
or expected answer was changed.

## Registration-unit measurements (r4)

The complete default command was:

```sh
PYENV_VERSION=3.11.7 python3 -B tests/test_pipeline_p0.py --all --seed 202612020 --jobs 8
```

It exited 0 with all required numerical inventories: S=178, W=95, A=212,
F=747, derived scenarios=88, fixed/pinned answers=19/19, witness exclusions=0,
generated histories=3,086, stream sequences=2,094, faults=24/0/0 and all 26
self-test controls passing. The explicit disk-cache audit verified 37,136
entries, including every one of the 3,082 default final-F requests (four F
stress histories remain under `--long`).

The complete per-history canonical transcript SHA-256 is
`e0b0a1e26d5038b236e1c71a1ba9f5326d957bb145872e533764266615c8e228`.
It equals the cold expected-side baseline across the entire generated/stream
corpus, including every field and every request. Frozen and historical answers
were independently qualified on every full invocation.

Measured timings, including host load at the end of each stage:

| Stage | Seconds | Load |
|---|---:|---:|
| Contract extraction/reference checkers | 7.064 | 3.102 |
| Generated/stream/depth/cache inventory | 492.051 | 6.393 |
| Separation, all 24 faults | 88.145 | 6.636 |
| Self-test | 4.432 | 6.505 |
| Complete scheduled default | 601.684 | 6.505 |

Initial load was 3.129/5.842/8.739; timings are measurements, not an idle-host
claim or a default assertion. This misses the 300-second requirement and must
not be reported as a completed sizing qualification.

The separate sequential `--compare-jobs 1,8 --seed 202612020` command exited 0.
It ran complete `--all` qualifications without changing implementation files
between them, and compared coverage, cuts, stream inventories, fault outcomes,
controls and complete canonical transcripts:

| Jobs | Complete seconds | End load |
|---|---:|---:|
| 1 | 1,344.556 | 5.396 |
| 8 | 926.612 | 12.745 |

Both runs retained the per-history transcript hash above and ended with
`MODE=all MUTANTS=24/24 SELF_TEST=PASS`. The aggregate result was
`SHARD_IDENTITY PASS jobs=1,8 histories=3086`, canonical summary SHA-256
`2580e75d092fa391607b5201e67afa6fc4a956ef54ee8e891b3eec578067c2fa`.
The two jobs=8 measurements both miss sizing; no idle-machine qualification
is claimed.

Disposable-copy controls were red when the rig invocation was removed, when a
cache key omitted K state/accepted bytes/source id, and when separation accepted
another request's reach. The last edit changes the separation control's exit
from its prescribed 2 to 1, so the real parent self-test rejects it. The exact
registration helper also rejects a runner that quietly reports unit mode.
The registration regression exercises default contract resolution from the
unit tier's `tests/` working directory. Both registration guards and check.sh's
syntax check passed. `make check-fast` and report/brief-gate script execution
were excluded by this unit's brief; no check-fast stamp is claimed.

## Historical evidence — P0 round four before r4 registration, 2026-12-03

The remaining log excerpts describe the unchanged predecessor rig and r3 oracle.
They are provenance only; their timings, 655-object counts, exclusion lines and
unregistered status do not describe the r4 gate above.

The commands below ran from the repository root with the five `p0_locations`
arguments shown above. Python 3.11.7 is the qualification interpreter; the
system interpreter is Python 3.14.7. Every listed rig command ran under both.
No integration/brief/report gate scripts, SSH, pushes or PR actions ran.
All durations below include the accompanying measured shared-machine load.

### Default, Python 3.11.7

```sh
PYENV_VERSION=3.11.7 python3 -B tests/test_pipeline_p0.py --all --seed 202612020 --jobs 8 "${p0_locations[@]}"
```
```text
INTERPRETER version=3.11.7
ANCHORS S=178 W=95 A=212 F=655 differences=0
DERIVED scenarios=83 differences=0
WITNESSES fixed=19 pinned_answers=19 differences=0
WITNESS_UNRESOLVED cases=2 source=fixed
STREAM sequences=2094 differences=0 modes={'1': 162, '4096': 24, '64': 162, '7': 162, 'blocks': 1584}
WITNESS_UNRESOLVED cases=76 source=generated
GENERATED histories=3086 differences=0 sha256=ec71744e285a89aa19b48d58d1e73123acecd5d50e1a2758d81efd86d22de1ec
FAULTS killed=24 survived=0 invalid=0
SEPARATION_SCOPE stop_at_rule histories=3086 F=final-prefix-all-windows
SEPARATION_CACHE final_prefix=PASS expected_only=true
SELF_TEST controls=24 passed=24 separation_controls=7 intended_rejection=PASS
ELAPSED seconds=534.880 jobs=8 load_average=11.015
EXIT 0
```

### Default, Python 3.14.7

```sh
python3 -B tests/test_pipeline_p0.py --all --seed 202612020 --jobs 8 "${p0_locations[@]}"
```
```text
INTERPRETER version=3.14.7
ANCHORS S=178 W=95 A=212 F=655 differences=0
DERIVED scenarios=83 differences=0
WITNESSES fixed=19 pinned_answers=19 differences=0
WITNESS_UNRESOLVED cases=2 source=fixed
STREAM sequences=2094 differences=0 modes={'1': 162, '4096': 24, '64': 162, '7': 162, 'blocks': 1584}
WITNESS_UNRESOLVED cases=76 source=generated
GENERATED histories=3086 differences=0 sha256=ec71744e285a89aa19b48d58d1e73123acecd5d50e1a2758d81efd86d22de1ec
FAULTS killed=24 survived=0 invalid=0
SEPARATION_SCOPE stop_at_rule histories=3086 F=final-prefix-all-windows
SEPARATION_CACHE final_prefix=PASS expected_only=true
SELF_TEST controls=24 passed=24 separation_controls=7 intended_rejection=PASS
ELAPSED seconds=493.581 jobs=8 load_average=9.969
EXIT 0
```

### Serial and sharded generated subsets

The four commands were run sequentially:

```sh
PYENV_VERSION=3.11.7 python3 -B tests/test_pipeline_p0.py --section generated --sample-per-class 1 --seed 202612020 --jobs 1 "${p0_locations[@]}"
PYENV_VERSION=3.11.7 python3 -B tests/test_pipeline_p0.py --section generated --sample-per-class 1 --seed 202612020 --jobs 3 "${p0_locations[@]}"
python3 -B tests/test_pipeline_p0.py --section generated --sample-per-class 1 --seed 202612020 --jobs 1 "${p0_locations[@]}"
python3 -B tests/test_pipeline_p0.py --section generated --sample-per-class 1 --seed 202612020 --jobs 3 "${p0_locations[@]}"
```

Python 3.11.7, jobs=1:

```text
ANCHORS S=178 W=95 A=212 F=655 differences=0
SUBSET_SCOPE histories=25 per_class=1
SUBSET_STREAM sequences=171 differences=0
SUBSET histories=25 differences=0 sha256=8f69b6585fc0fb2e8b5505d560d5665adb7a0aaa17fc694a242c9309a34233be
ELAPSED seconds=85.626 jobs=1 load_average=4.994
EXIT 0
```

Python 3.11.7, jobs=3:

```text
ANCHORS S=178 W=95 A=212 F=655 differences=0
SUBSET_SCOPE histories=25 per_class=1
SUBSET_STREAM sequences=171 differences=0
SUBSET histories=25 differences=0 sha256=8f69b6585fc0fb2e8b5505d560d5665adb7a0aaa17fc694a242c9309a34233be
ELAPSED seconds=52.015 jobs=3 load_average=6.931
EXIT 0
```

Python 3.14.7, jobs=1:

```text
ANCHORS S=178 W=95 A=212 F=655 differences=0
SUBSET_SCOPE histories=25 per_class=1
SUBSET_STREAM sequences=171 differences=0
SUBSET histories=25 differences=0 sha256=8f69b6585fc0fb2e8b5505d560d5665adb7a0aaa17fc694a242c9309a34233be
ELAPSED seconds=110.527 jobs=1 load_average=4.958
EXIT 0
```

Python 3.14.7, jobs=3:

```text
ANCHORS S=178 W=95 A=212 F=655 differences=0
SUBSET_SCOPE histories=25 per_class=1
SUBSET_STREAM sequences=171 differences=0
SUBSET histories=25 differences=0 sha256=8f69b6585fc0fb2e8b5505d560d5665adb7a0aaa17fc694a242c9309a34233be
ELAPSED seconds=63.274 jobs=3 load_average=7.158
EXIT 0
```

All 28 subset result lines, including each class/depth line and input
hash, are identical across jobs 1/3 and both interpreters.

### Production fault separation and reachability

The default scans stop at the rule and report lower bounds. Both interpreters
printed the following identical new-fault rows and separating ids:

```text
SEPARATION NF5_late_W_minus_one 3 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 6 0 0 0 0 0 0 0 3 0
SEPARATING_HISTORIES fault=NF5_late_W_minus_one class=16 ids=g16-r+0-s+0-v2,g16-r+0-s+0-v2-early-close,g16-r+0-s+0-v3,g16-r+0-s+0-v3-early-close,g16-r+0-s+0-v6,g16-r+0-s+0-v6-early-close
SEPARATING_HISTORIES fault=NF5_late_W_minus_one class=26 ids=g26-r+0-s-1-v0,g26-r+0-s-1-v1,g26-r+0-s-1-v2
SEPARATION NF2_old_counts_ignored 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 3 0 3
SEPARATING_HISTORIES fault=NF2_old_counts_ignored class=24 ids=g24-r-1-s+0-v0,g24-r-1-s+0-v1,g24-r-1-s+0-v2
SEPARATING_HISTORIES fault=NF2_old_counts_ignored class=27 ids=g27-r-1-s+0-v0,g27-r-1-s+0-v1,g27-r-1-s+0-v2
```

All 134 compared full-run result lines (anchors, depth, cut status, stream
instrumentation, corpus hashes, separation and controls) are identical between
interpreters. The complete separation table is:

```text
SEPARATION fault frozen fixed conformant_calls_points overlapping_calls_stores permutations_pid_reuse_late_exits equal_stamp_multiplicity_ambiguity combined_sequence_faults_priority interleaved_long_text duplicated_failure_candidates same_word_stores_retry_provenance old_hook4_kind61_closures kind68_address_gaps raw_only_62_63_conflicts zero_length_touching_supports absent_agreeing_conflicting_snapshots maximum_width_arithmetic first_store_latest_read_raw_only silent_lifetimes_latches_warned_finishes kind61_equal_h_closing_store nonhook4_h_scheduler_resegmentation raw_first_store_anchor_overlap call_overlap_above_h_across_cuts second_outcome_at_h multipid_direct_and_preservation final_point_count_before_stop late_span_watermark_boundary final_zero_call_count_before_stop
SEPARATION S_lifetime_by_end 1 0 0 0 4 0 0 0 0 0 0 0 0 3 0 0 0 0 0 0 0 0 0 0 0 0 0
SEPARATION S_tied_record_deduplication 4 0 0 0 0 3 0 1 1 1 0 0 0 3 2 0 0 0 0 0 0 0 2 0 0 0 0
SEPARATION S_wrong_sequence_priority 1 0 0 0 0 6 3 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0
SEPARATION K_inclusive_W 1 0 1 3 3 2 0 0 0 0 0 0 0 0 2 0 0 0 0 2 0 0 0 0 0 0 0
SEPARATION K_split_latch_reopening 1 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 3 0 6 0 0 0 0 0 0 0
SEPARATION W_nonunique_failure_matching 2 0 0 0 0 0 0 0 3 0 0 0 0 0 0 0 0 0 0 0 0 0 3 0 0 0 0
SEPARATION W_asymmetric_overlap 2 1 0 9 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 3 0 0 0 0 0 0
SEPARATION W_loss_crossing_anchor 1 0 0 0 0 0 0 0 0 0 6 0 0 0 0 0 3 0 0 0 0 0 0 0 0 0 0
SEPARATION W_truncated_sources 54 2 0 6 0 0 0 0 0 0 3 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0
SEPARATION A_null_to_zero 58 1 0 6 3 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0
SEPARATION A_interpolated_window_split 12 0 0 6 3 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0
SEPARATION F_wrong_synthetic_terminal 62 13 0 6 3 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0
SEPARATION F_omitted_preservation 1 4 0 1 0 0 0 0 0 0 2 0 0 0 0 0 0 0 2 0 3 0 0 4 0 0 0
SEPARATION F_frozen_silent_boundary 2 0 0 4 0 0 0 0 0 0 0 0 0 3 0 0 0 0 0 0 0 0 0 0 0 0 0
SEPARATION F_blind_finished_restoration 5 0 0 0 6 0 0 0 0 0 0 0 0 3 0 0 0 0 0 0 0 0 0 0 0 0 0
SEPARATION F_suppressed_warning 4 0 0 6 0 0 0 0 0 0 3 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0
SEPARATION N1_final_end_inclusive 18 9 0 6 2 0 0 0 0 0 0 0 0 3 0 0 0 0 0 0 0 0 0 0 0 0 0
SEPARATION N1b_duration_inclusive 14 7 1 1 3 0 0 0 0 0 0 0 0 6 0 0 0 0 0 0 0 0 0 0 0 0 0
SEPARATION N2_permanent_old_h 0 1 0 0 0 0 0 0 0 0 0 0 0 0 6 0 0 0 0 3 0 0 0 0 0 0 0
SEPARATION N3_excluded_first_store_anchor 0 1 0 6 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 3 0 0 0 0 0 0
SEPARATION N4_kind61_equal_store_skipped 0 2 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 3 0 0 0 0 4 0 0 0
SEPARATION S_exit_slack_one 0 0 0 0 8 0 0 0 0 0 0 0 0 3 0 0 0 0 0 0 0 0 0 0 0 0 0
SEPARATION NF5_late_W_minus_one 3 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 6 0 0 0 0 0 0 0 3 0
SEPARATION NF2_old_counts_ignored 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 3 0 3
```

NF1/NF3 use the explicit reachability arguments above; they are not included
in the killed denominator.

### Self-test, compilation and damaged-decision controls

```sh
PYENV_VERSION=3.11.7 python3 -B tests/test_pipeline_p0.py --section self-test "${p0_locations[@]}"
python3 -B tests/test_pipeline_p0.py --section self-test "${p0_locations[@]}"
```

Python 3.11.7:

```text
CONTROL intended_path_rejection child_exit=2 PASS
CONTROL separation_two_in_one child_exit=1 PASS
CONTROL separation_one_in_two child_exit=1 PASS
CONTROL separation_three_in_one child_exit=1 PASS
CONTROL separation_two_in_two child_exit=1 PASS
CONTROL separation_unrelated child_exit=1 PASS
CONTROL separation_unreached child_exit=2 PASS
CONTROL separation_rule_met child_exit=0 PASS
SELF_TEST controls=24 passed=24 separation_controls=7 intended_rejection=PASS
ELAPSED seconds=10.164 jobs=8 load_average=48.243
EXIT 0
```

Python 3.14.7:

```text
CONTROL intended_path_rejection child_exit=2 PASS
CONTROL separation_two_in_one child_exit=1 PASS
CONTROL separation_one_in_two child_exit=1 PASS
CONTROL separation_three_in_one child_exit=1 PASS
CONTROL separation_two_in_two child_exit=1 PASS
CONTROL separation_unrelated child_exit=1 PASS
CONTROL separation_unreached child_exit=2 PASS
CONTROL separation_rule_met child_exit=0 PASS
SELF_TEST controls=24 passed=24 separation_controls=7 intended_rejection=PASS
ELAPSED seconds=13.498 jobs=8 load_average=55.640
EXIT 0
```

Every Python source file was read and searched for post-3.11 syntax/APIs
(including same-quote nested f-strings, type statements, PEP 695 generics and
itertools.batched). The one offending f-string now uses a hoisted local count.
Compilation used fresh temporary copies of both authorised paths; a repeatable
recipe is:

```sh
p0_compile=$(mktemp -d)
mkdir -p "$p0_compile/tests"
cp -R tests/pipeline_p0 "$p0_compile/tests/pipeline_p0"
cp tests/test_pipeline_p0.py "$p0_compile/tests/test_pipeline_p0.py"
PYENV_VERSION=3.11.7 python3 -B -m compileall -q "$p0_compile/tests/pipeline_p0" "$p0_compile/tests/test_pipeline_p0.py"
python3 -B -m compileall -q "$p0_compile/tests/pipeline_p0" "$p0_compile/tests/test_pipeline_p0.py"
rm -rf "$p0_compile"
```

```text
COMPILE interpreter=3.11.7 exit=0 seconds=0.077 load_average=(63.7265625, 31.92529296875, 17.38427734375)
COMPILE interpreter=3.14.7 exit=0 seconds=0.112 load_average=(63.7265625, 31.92529296875, 17.38427734375)
```

Each of the review's four edits was applied separately to a fresh temporary
copy of the unit and entry point, with the original contracts linked read-only.
The command for every edit was the corresponding `--section self-test` command
above, run from that copy's root with the same five arguments. The real parent
self-test exited 1 in every case; no prescribed outcome was changed.

| Edit | Exact change |
|---|---|
| rejection_absent | Replace the `unrelated rejection before intended assertion` raise in `exercise_fault.at` with `return {'absent': True}` |
| intended_true | Insert `return True` at the start of `separation.intended` |
| report_one_in_one | Change report's `sum(n >= 3 ...) < 2` to `sum(n >= 1 ...) < 1` |
| rule_and_report_one_in_one | Apply the preceding report change and change `rule_met` to one history in one class |

Python 3.11.7:

```text
DAMAGE rejection_absent exit=1 seconds=7.234 load_average=(58.3115234375, 39.33544921875, 22.4033203125)
FAIL: self-test prescribed outcome: intended_path_rejection $: 2 != 0
DAMAGE intended_true exit=1 seconds=9.294 load_average=(65.49853515625, 41.5107421875, 23.37353515625)
FAIL: self-test prescribed outcome: separation_unrelated $: 1 != 0
DAMAGE report_one_in_one exit=1 seconds=7.370 load_average=(70.74365234375, 42.99609375, 24.00390625)
FAIL: self-test prescribed outcome: separation_two_in_one $: 1 != 0
DAMAGE rule_and_report_one_in_one exit=1 seconds=7.332 load_average=(76.52880859375, 45.1650390625, 24.99560546875)
FAIL: self-test prescribed outcome: separation_two_in_one $: 1 != 0
```

Python 3.14.7:

```text
DAMAGE rejection_absent exit=1 seconds=8.877 load_average=(82.5712890625, 47.49609375, 26.05859375)
FAIL: self-test prescribed outcome: intended_path_rejection $: 2 != 0
DAMAGE intended_true exit=1 seconds=12.087 load_average=(88.91796875, 50.0009765625, 27.197265625)
FAIL: self-test prescribed outcome: separation_unrelated $: 1 != 0
DAMAGE report_one_in_one exit=1 seconds=9.460 load_average=(94.9580078125, 52.56982421875, 28.37451171875)
FAIL: self-test prescribed outcome: separation_two_in_one $: 1 != 0
DAMAGE rule_and_report_one_in_one exit=1 seconds=9.752 load_average=(92.57421875, 53.4423828125, 28.9658203125)
FAIL: self-test prescribed outcome: separation_two_in_one $: 1 != 0
```

### Measured byte identities before and after

Both interpreters produced identical bytes. Each existing class below is equal
before/after, with no changed or deleted existing history; 216 histories were
added in new classes only. The runner prints these as separate `phase=before`
and `phase=after` lines and fails if the manifests differ. The old 22-class
combined digest is independently pinned on each pass.

```text
ROUND1_BEFORE histories=1152 sha256=496c9338e818e72784ff1ca4172724240aae3d60d8e3aaf0ecdbd49e1b6ff5d9
ROUND3_BEFORE histories=2870 sha256=1f6c24db2e546e0a404feced18615ea6e66319277885d6c81de58d97ce543f01
CORPUS_SHA256 histories=3086 sha256=ec71744e285a89aa19b48d58d1e73123acecd5d50e1a2758d81efd86d22de1ec
ROUND3_AFTER histories=2870 sha256=1f6c24db2e546e0a404feced18615ea6e66319277885d6c81de58d97ce543f01
CORPUS_EXISTING_UNCHANGED histories=2870 classes=22 PASS
ROUND1_AFTER histories=1152 sha256=496c9338e818e72784ff1ca4172724240aae3d60d8e3aaf0ecdbd49e1b6ff5d9
```

| Class | Histories | SHA-256 before | SHA-256 after |
|---|---:|---|---|
| 1 | 144 | `b8cb70f66410a97967aac59fd90f86af36a57eb6d9c8c813bed101ac1db0664f` | `b8cb70f66410a97967aac59fd90f86af36a57eb6d9c8c813bed101ac1db0664f` |
| 2 | 150 | `9145fe0f87e25e59e7c66d17fc25ff7b638f149121a5d49289a2e3753e0f4435` | `9145fe0f87e25e59e7c66d17fc25ff7b638f149121a5d49289a2e3753e0f4435` |
| 3 | 156 | `ef60d2ef6f88d2d6df44e759dcdaa05090dd16c0ee42e45e707f72774d233e4a` | `ef60d2ef6f88d2d6df44e759dcdaa05090dd16c0ee42e45e707f72774d233e4a` |
| 4 | 150 | `649a3a144fc82b28a083f629ac7f2963b876a349dec183c4f9b8f6fd7ecd0a16` | `649a3a144fc82b28a083f629ac7f2963b876a349dec183c4f9b8f6fd7ecd0a16` |
| 5 | 144 | `22dd4692a29f6fe0927c9c39849da64529af483bc49e248ff63b13fc4d48688f` | `22dd4692a29f6fe0927c9c39849da64529af483bc49e248ff63b13fc4d48688f` |
| 6 | 152 | `bca0cf7304f66f83d828c5c0cdc7a3a05f940c852e3ed88a4f8e6561669a19cd` | `bca0cf7304f66f83d828c5c0cdc7a3a05f940c852e3ed88a4f8e6561669a19cd` |
| 7 | 144 | `d099b11243113775845eb5876e72ddc3cf1ed44a22b36a9ec2c4d54515f4bd7a` | `d099b11243113775845eb5876e72ddc3cf1ed44a22b36a9ec2c4d54515f4bd7a` |
| 8 | 144 | `7376f1b008a10a64d1ba1db993ad50a878a9f4d4d571962edbf9bdab9b7c701a` | `7376f1b008a10a64d1ba1db993ad50a878a9f4d4d571962edbf9bdab9b7c701a` |
| 9 | 150 | `48fd30e1f3d8b389b1ad6992175f80bea8d3a80a6925960472fc1a531460c4a5` | `48fd30e1f3d8b389b1ad6992175f80bea8d3a80a6925960472fc1a531460c4a5` |
| 10 | 144 | `35cc589ab076fc999c3a209f462239206220d1903488fe6f2274f2c647bee4ca` | `35cc589ab076fc999c3a209f462239206220d1903488fe6f2274f2c647bee4ca` |
| 11 | 144 | `db518215a38adc1bd34483df96ed3d1a9abfdacf3e47e8e905080bfd44941f6d` | `db518215a38adc1bd34483df96ed3d1a9abfdacf3e47e8e905080bfd44941f6d` |
| 12 | 156 | `ad03c49b2e22997a104e61f9ed24223fc39895ec5b73d2b9c96b58ed19748910` | `ad03c49b2e22997a104e61f9ed24223fc39895ec5b73d2b9c96b58ed19748910` |
| 13 | 150 | `55868d86d49457439e41ed89698571a5b11246107d44ba9cdf820041457b3619` | `55868d86d49457439e41ed89698571a5b11246107d44ba9cdf820041457b3619` |
| 14 | 144 | `582baeee541ac120a8c828d9a98e5c963fb86c57a82f3178e53868a4fe3b81fc` | `582baeee541ac120a8c828d9a98e5c963fb86c57a82f3178e53868a4fe3b81fc` |
| 15 | 144 | `2bbbe0ebe676f97c365fdf23e9d72a858b0e29296cce40baaed7518523a9e28c` | `2bbbe0ebe676f97c365fdf23e9d72a858b0e29296cce40baaed7518523a9e28c` |
| 16 | 144 | `43a24dd2b43f65659df1b166ad2f54259a1fb869c7efba1fd723ae2658142722` | `43a24dd2b43f65659df1b166ad2f54259a1fb869c7efba1fd723ae2658142722` |
| 17 | 144 | `c866c07f9086d0991cfa5567b14b3abf04687aca7db7249ca1dd927fc9da2c19` | `c866c07f9086d0991cfa5567b14b3abf04687aca7db7249ca1dd927fc9da2c19` |
| 18 | 78 | `0a2ccebb5f682a1e4bccb542fa8b9746ebb299087797da9c0a81c73c621cd7ba` | `0a2ccebb5f682a1e4bccb542fa8b9746ebb299087797da9c0a81c73c621cd7ba` |
| 19 | 72 | `cc1d4c7119f68f810357f09baea5d03c2af158f5506a1b9b85f3663d704e5ab5` | `cc1d4c7119f68f810357f09baea5d03c2af158f5506a1b9b85f3663d704e5ab5` |
| 20 | 72 | `e09adafd6d4c6e6c022d9f99787893b19df3f0208c9333adf75a3ad34b0ee7d0` | `e09adafd6d4c6e6c022d9f99787893b19df3f0208c9333adf75a3ad34b0ee7d0` |
| 21 | 72 | `a2601025726e623c5aa5f11888396b597100e2693df8f287e1b78fca5ddbd727` | `a2601025726e623c5aa5f11888396b597100e2693df8f287e1b78fca5ddbd727` |
| 22 | 72 | `514e7d7d4ae81b238df36a528f7967ec63a24eebe285990fcb24edea3ef6fca8` | `514e7d7d4ae81b238df36a528f7967ec63a24eebe285990fcb24edea3ef6fca8` |
| 24 | 72 | `3765631eefe9441e8534564fa015bac2ebd663e9bb48b5154e73d6ce1d31327e` | `3765631eefe9441e8534564fa015bac2ebd663e9bb48b5154e73d6ce1d31327e` |
| 26 | 72 | `705ac8df4aa82249e0b53999693c7037a24a5edfd62fc46f102ed3c3623f7b9a` | `705ac8df4aa82249e0b53999693c7037a24a5edfd62fc46f102ed3c3623f7b9a` |
| 27 | 72 | `7524e797a7752ccbe0386b384f581f7c9bae2bc11b818bc65b1532a05f4b82f0` | `7524e797a7752ccbe0386b384f581f7c9bae2bc11b818bc65b1532a05f4b82f0` |


### Final scope checks

```console
$ git status --short
 M tests/pipeline_p0/README.md
 M tests/pipeline_p0/mutants.py
 M tests/pipeline_p0/round2_cases.py
 M tests/pipeline_p0/round2_runtime.py
 M tests/pipeline_p0/separation.py
 M tests/test_pipeline_p0.py
$ git diff --check
(no output; exit 0)
$ grep -rl /"Users"/ tests/pipeline_p0 tests/test_pipeline_p0.py | wc -l
0
```

The concatenated shell quoting above passes the requested home-path pattern
without embedding it in this document. The actual literal-pattern command also
printed 0. All nine prior cannot-reach bullets remain verbatim. Existing history
bytes, references, frozen answers and witness pins are unchanged.

One authorised implementation round; about 38 wall-clock minutes; gate-box
hours 0. The optional `--long` run was not used. There is no idle-machine timing
claim. The requested subject, blank line and short body are in
`.codex-commit-msg`; the dispatch wrapper owns the commit. No PR or push.
