# P2 round 2b: deterministic whole-lifetime waits qualification

Refs #1007. Evaluates pure-waits-v1 r2 over the unchanged pure-stream-v1 r3
projection. `src/core/pure_waits.h` remains byte-identical to round 1.
The evaluator borrows a complete resolved lifetime, stop/exit context and source
token; only UPSERT observations are emitted, in ascending ID order. Lifetime
resolution, resumption, accounting, publication and the fallback-B coordinator
remain outside this unit. Round 2b qualifies the capped general evaluator over
hostile relations, including all 96 contract mutant IDs with explicit exceptions.

## Algorithm and cost

Let N be input records, R the interval/candidate relations visited, and K the
number of distinct sources selected for one observation. The engine retains
O(N) charged metadata, not an array of output objects. Preparing sequence, event,
failure and interval indexes costs O(N log N) in general. An O(N) ordering
check skips heapsort for indexes already in canonical order, including ordinary
sequence/event/support indexes and ascending source runs. Thereafter:

* **Matching (R07–R08):** failures and supports are indexed by raw start stamp.
  Binary searches restrict both degrees of the exact candidate relation to
  equal-stamp groups, including competing raw-only 62/63 outcomes. Ordinary
  nonexceptional calls take constant matching work; exceptional calls take
  O(log N + their equal-stamp failure/outcome group size). Large ambiguous
  groups can be quadratic.
* **Anchoring (R15):** the first kind-1 event alone is considered. Latest agreeing
  successful reads use their actual stamps, with the original inclusive barrier
  checks. The O(N) search runs once; its positive-sequence read set is cached
  once so repeated fragment-source queries do not rescan all records.
* **Loss eligibility (R18):** an implicit balanced interval tree, sorted by start
  and augmented with subtree maximum end, queries ts <= stamp < end. Kind 61
  excludes every store; kind 68 permits flag-64 stores. Queries stop at the
  first exclusion, costing O((1 + visited relations) log N) in general and
  O(log N + visited relations) for disjoint intervals. Equal-stamp barriers
  still precede stores, with all equal-stamp labels and sources preserved.
* **Ownership (R19–R20):** separate interval trees for supports, fragments and
  extents enumerate strict nonempty intersections. An O(N) sweep over sorted
  nonempty supports classifies call/support conflicts using the maximum earlier
  end and next nonempty start, including raw-only outcomes. Empty supports remain
  available for matching but do not contribute to subtree maxima. Fragment/loss
  qualification costs O((N + R) log N) in general, without an adjacency graph.
  Emission skips interval queries for calls already proved conflict-free. Dense
  overlaps can have quadratic relation counts, and remain exact. Source-copy
  costs are separate below.
* **Episodes (R11–R14):** one positive-sequence scan after ownership, then one
  linear pass linking markers to their owner. Emission visits only that owner's
  markers. Pending ownership, transparent failures, clearing and exact bounded
  continuation triples retain their original semantics.
* **Sources (R05/R15/R19):** after the store scan, the event index is compacted
  once to retain eligible stores and barriers. Each fragment starts its base
  provenance scan at its indexed opening; loss closures visit only their
  equal-stamp barrier group, stopping before any equal-stamp stores. Base
  provenance is independent of conflict additions. A reusable membership vector
  records touched entries, sorts only those K entries by sequence, and clears
  only those entries. This costs O(K log K) plus visited fragment events, or
  O(K) source work for an already ordered run, rather than O(N) for every
  observation. Indexed chunk reads
  remain repeatable throughout the callback. Long provenance copied into many
  conflicting calls can require quadratic work proportional to the output.

The balanced traversals have at most size_t-bit depth. A 32768-byte fixed charge
covers bounded automatic copies and nested traversals. Every engine array,
capacity-growth overlap, index and source workspace is charged before use and
before the first emit. An engine allocation refusal occurs before any callback.
The allowance is an allocation bound, not an RSS bound. The standard adapter
also charges its privately staged JSON and source buffers. On callback failure
it discards the staged result; all evaluator charges are released. Source bytes
and immutable caller input are outside the allowance. Default: 1073741824 bytes.

## Corpus and mutation gate

The unchanged round-1 corpus retains 95 frozen complete answers, 4096 valid and
512 invalid generated streams, and all 63 variants of M01–M48. Original variant
counts are independently checked against immutable `MUTANTS.md`; each candidate
must build, reach its unique anchor and differ in both the complete object and
its named field. M35's earlier-stamp fault widens both index queries as well as
its predicate, including later-stamped competing outcomes. M01 and M16.2 retain their adapter envelope mutations.

The default run additionally requires 8192 randomized S-VALID streams, seed
202612023 (printed). A sequence clock on a small stamp grid generates frequent
same-stamp events and empty spans, independent raw start stamps for nested and
interleaved supports, individual record-kind choices, random store runs, exact
continuation triples, retry joins, ambiguous failure groups, unknown words,
losses and open/exit/before-observation endings. Each stream has 1–4 PIDs, PID
reuse, shuffled delivery and lifetimes reaching several hundred records. Small
randomized prefixes deliberately sample rare anchor and rejection boundaries;
they are followed by freely mixed productions, not scaled fixed lifetimes.

Both immutable references evaluate the same input bytes to obtain expected
complete objects. Every object is compared at cursor batch sizes 1, 7 and 64.
Coverage is derived from reference lifetimes and complete reference
observations. Continuation triples require the returned marker sources/notes
and absence of separate marker observations. Anchor rejections require an
actual first-store fragment with null start and exactly one blocking cause in
the resolved evidence, rather than counting every predicate present. Every printed counter must be positive: episode joins,
continuation triples, each of nine first-store anchor types, each rejection by
hooks 1–5, flags 128/256/512, kind 67 and kinds 61/68, ambiguous failure groups
and ownership conflicts. No expected answer or tolerance is generated from C.

X01–X05 are extra product mutations, applied only to temporary `pure_waits.c`
copies and killed by complete-object differences in this same randomized class:

| ID | Fault | Required differing field |
|---|---|---|
| X01 | Failure uniqueness ignores raw-only 62/63 outcomes | source_seqs |
| X02 | Inclusive anchor extent endpoint becomes strict | start |
| X03 | Implicit flag-128 entry failure does not reject anchors | start |
| X04 | Flag-64 stores become eligible inside kind 61 | kind |
| X05 | Episode join ignores pending ownership | episode |

A build failure, crash, unrelated refusal or missing candidate-only reach marker
is infrastructure failure, never a kill. The self-test's empty control runs the
real frozen loader against a newly created empty scenario directory. Other
controls retain prescribed clean, no-op, incorrect expected, bad/duplicate
anchor, build, crash, unreachable, source-token and hidden-failure outcomes.
Allocation/cursor/sink injections and exact-fit/one-byte-under checks remain.

## Hostile relations

An independent per-case seeded generator supplies 8,192 S-VALID cases, seed
202612022. The shapes include deeply nested and interleaved call supports with
raw-only competitors; large many-to-many failure groups; old coalesced loss
closures referenced by late overlapping calls; long same-word provenance
shared by multiple calls; record counts 2^k-1, 2^k and 2^k+1; and thousands of
records at one stamp. Sparse large cases retain up to 4,096 tied records and
2,049 shared stores, while ordinary cases stay small for the naive reference.
Times/PIDs/words/delivery vary independently, including stamps near UINT64_MAX.
No reviewer attack program or frozen scenario is copied or changed.

Each reference answer is computed once in the four-process pool. Every
complete result is compared at batches 1/7/64; batch 7 keeps supplied
sanitizers. Coverage requires positive returned overlap/ambiguity notes,
loss-closed fragments whose base sources reach a later call, genuinely shared
source sets, source lists >=1,024 entries, preserved capacity-boundary
multiplicity in S plus retained observation IDs in W, and S tie groups >=2,048
with retained W observations. No generation label counts toward coverage.
The targeted run's largest per-case reference time was 0.088795 seconds under
load; this measurement is reported and never a timing assertion.

Three distinct shapes (deep overlap, old loss closures, shared provenance)
exercise exact-fit and one-byte-under charged allowances. A direct, checked
source sink avoids JSON staging allocations: the under-fit evaluator must
return LIMIT with zero callbacks, null result and zero held bytes. The normal
staged-JSON resource/failure injections remain separate and unchanged.

## Mutation scope

The inventory independently checks every immutable MUTANTS.md semicolon count:
96 IDs / 141 variants. Each executable variant builds and reaches its changed
C/adapter decision and differs in its intended complete-object field. M96 uses
the contract's separate stream identity/nonmutation assertions; its complete W
object must stay unchanged, so an unrelated output difference is not a kill.
Invalid R01 witnesses use successful evaluation of the actual INVALID projection
and an intentionally wrong refusal serialization, never an upstream crash.

The corpus union comprises all frozen answers, the independent separating
witnesses, 4,608 differential streams, 8,192 randomized streams and 8,192 hostile
streams. Mutation search stops on a separating reached witness rather than
running the full Cartesian product after a kill. Contract variants retain their
mandatory named witnesses; X01–X05 search the qualified generated union using
cached oracle answers. Builds/runs use four workers with deterministic result
and witness order. Failed builds, crashes, refusals, unreached decisions and
wrong-field differences are never kills.

Two independent added witnesses are mandatory. `exit-stamp` places a successful
read between an entry and an exit read, so M89.3 changes the first-store start.
`barrier-tie` separates store-before-barrier processing from barrier-first
processing without the kind-61 eligibility rule masking that error (M88.2).

Three variants have no faithful mutation at this unit's boundary and are
reported NOT_EXPRESSIBLE, never killed:

| Variant | Reason |
|---|---|
| M59.1 | A1 has erased physical delivery order before the canonical cursor. |
| M61 | Scenario id/description is absent from both wire and C; 02/61 have identical execution bytes. |
| M74 | Missing writer count has no wire representation; the reviewed logical adapter rejects it before C. |

## Deterministic work gate and timing

Every driver build enables `PGWT_WAITS_WORK(n)` through a test-only forced
include. With the macro absent the evaluator defaults to a no-op; its public
header and results are unchanged. The counter covers sort comparisons, binary
searches, interval nodes, record scans, matching, anchor/exit scans, the support
sweep, episodes, base provenance and each emitted touched entry. Missing or
zero instrumentation fails the gate.

The default run measures 100,000, 200,000, 400,000 and 1,000,000 records for
plain calls and one same-word store run with interleaved reads. It gates both
exact doublings with `work(2N) <= 2.2 * work(N)` and the million-record bound
with the fixed constants below. These are the ordinary linear scale shapes;
dense relations and repeatedly copied provenance are output/relationship-bound.

| Shape | Measured work at 1M | Work/record | Fixed bound/record | Margin |
|---|---:|---:|---:|---:|
| calls | 15,999,998 | 15.999998 | 20 | 25.0% |
| store_reads | 14,500,001 | 14.500001 | 18 | 24.14% |

A text-edit control clears the entire selection on every observation, counting
each visit. It successfully executes the calls evaluator, then the very same
work-bound function rejects 1,015,998 -> 4,031,998 -> 16,063,998 work at
1k/2k/4k records with status 1. This is a gate self-test, never a kill.

Default scale correctness compares complete objects with the immutable S/W
references at 3,000 records per shape. `--scale-test` retains the 2.6x timing
ratios, normalized final 2.5N step, 120-second limit and complete reference
comparison at 100,000 records per shape. The calls reference is quadratic;
this explicit command can take tens of minutes. Elapsed time and load average
are printed in every mode; no default-run wall-clock assertion is made.
Every scale run checks observation/source counts and order, charged memory and
cleanup; immutable input is caller-owned.

## Execution

The default run computes randomized reference answers once in four processes,
with ordered results and deterministic SHA-256 hashes. Input and answer JSONL
files live in temporary storage outside the checkout. The driver receives the
entire randomized corpus in one call per cursor batch: 7 on the clean build
with the supplied CFLAGS, 1 and 64 on a plain -O1 build. The differential stage
also computes a reference once per fixture. Mutants build without sanitizers,
four at a time; the clean candidate retains all supplied sanitizers.

```console
env CFLAGS='-fsanitize=address,undefined -fno-omit-frame-pointer' python3 -B tests/test_pipeline_p2.py --all --seed 202612022 --generated 4608
python3 -B tests/test_pipeline_p2.py --self-test
python3 -B tests/test_pipeline_p2.py --scale-test
python3 -I contracts/pure-waits-v1/reference/run_all.py
git diff 012ec2dd -- src/core/pure_waits.h | wc -l
git status --short
```

Exit codes: 0 satisfied, 1 assertion/surviving mutant, 2 build/import/crash/
timeout/protocol/infrastructure failure. C is compiled only by this machine's
compiler (`CC`, default `cc`). Temporary builds, mutation copies and subprocess
working directories live outside the checkout and are removed on exit. No
output is written under `tests/results/` and no contract status is edited.

## Round 2b evidence

Live authority was read with:

```console
gh api repos/DmitryNFomin/pg_wait_tracer/issues/1007/comments --paginate --jq '.[] | select(.id==7245366437 or .id==7357412213) | {id,body}'
# exit 0; live comment excerpts:
# 7245366437: "Unseen PostgreSQL builds: ship pre-verified build-id tables"
# 7357412213: "Decision 4 (Pipeline r2 plan): GO — start P0, P1, P2 now. Commit to the Revision 2 shape including the exact batch fallback B"
```

CONTROLLING SCOPE DECISION: #1007 comment 7245366437:
"Unseen PostgreSQL builds: ship pre-verified build-id tables".

The full sanitized default command ran exactly twice. Before wire-request
caching it passed in 376.923 seconds, final load average 15.82. The final run
passed in 336.095 seconds, final load average 76.27; a separate during-run
reading was 70.35 at approximately 316 seconds. These are shared-machine
measurements, not idle qualification. **The requested under-five-minute idle
measurement remains owed.** The two-run allowance is exhausted; no timing
assertion or tolerance was added to the default gate. Optional item 5 (dense
source scan) was not implemented.

The final command and its result lines are below. Both randomized and hostile
answer hashes match the earlier non-cached runs exactly.

```console
env CFLAGS='-fsanitize=address,undefined -fno-omit-frame-pointer' python3 -B tests/test_pipeline_p2.py --all --seed 202612022 --generated 4608
# exit 0
WAITS expected=95/95 reference=95/95
COVERAGE class1=512 class2=512 class3=512 class4=512 class5=512 class6=512 class7=512 class8=512
DIFFERENTIAL valid=4096 invalid=512 differences=0
RANDOMIZED valid=8192 differences=0 sha256=83032fac971142b19b0e24704ac2f0c38e6f64c0e5911631263ce811ec28b70c
RANDOMIZED_COVERAGE episode_joins=88415 continuation_triples=87724 ambiguous_failure_groups=27997 ownership_conflicts=473719 anchor_2=2377 anchor_20_entry=952 anchor_20_exit=942 anchor_22_entry=885 anchor_22_exit=894 anchor_32=941 anchor_62=970 anchor_63=930 anchor_66=948 reject_hook1=814 reject_hook2=782 reject_hook3=828 reject_hook4=817 reject_hook5=847 reject_flag128=1078 reject_flag256=2517 reject_flag512=1266 reject_kind67=913 reject_kind61=898 reject_kind68=908
HOSTILE cases=8192 differences=0 seed=202612022 sha256=f69cb30f7df14336108033737c4c77cc428403ad49ca0dc898f7246bf337e952 reference_max_seconds=0.119435 deep_overlap=42212 ambiguous_groups=13832 old_loss_closures=1365 shared_provenance=1365 long_sources=140 capacity_minus=708 capacity_exact=690 capacity_plus=695 thousands_tied=11
HOSTILE_RESOURCE shape=0 exact_fit=43072 one_under=LIMIT emits=0 held=0
HOSTILE_RESOURCE shape=2 exact_fit=68416 one_under=LIMIT emits=0 held=0
HOSTILE_RESOURCE shape=3 exact_fit=1115968 one_under=LIMIT emits=0 held=0
RESOURCE allocations=63 sinks=7 cursors=27 exact_fit=40015
RESOURCE PASS
MUTANTS ids=96 variants=141 killed=138 survived=0 invalid=0 not_expressible=3
EXTRA_MUTANTS killed=5 survived=0 invalid=0
CONTROL quadratic exit=1 PASS
SELF_TEST PASS
WORK shape=calls ratios=2.000001,2.000001 per_record=15.999998 constant=20 PASS
WORK shape=store_reads ratios=1.999999,2.000000 per_record=14.500001 constant=18 PASS
IDENTITY nonmutation=PASS refusal_nonleakage=PASS
ELAPSED seconds=336.095 load_average=76.27
```

The final standalone self-test and immutable reference commands also passed:

```console
python3 -B tests/test_pipeline_p2.py --self-test
# exit 0; last lines:
CONTROL crash exit=2 PASS
CONTROL unreachable exit=2 PASS
CONTROL source-token exit=1 PASS
CONTROL partial-output exit=1 PASS
SELF_TEST PASS
IDENTITY nonmutation=PASS refusal_nonleakage=PASS
ELAPSED seconds=24.749 load_average=57.17

python3 -I contracts/pure-waits-v1/reference/run_all.py
# exit 0; last lines:
93-on-store-zero-in-address-loss: PASS
94-repeated-retry: PASS
95-failure-two-outcomes: PASS
95/95 scenario result objects equal expected.json
```

## Explicit long-run stop

The single permitted timing run failed, so implementation/testing stopped;
there was no retry and no timing-bound change. It successfully evaluated the
400,000-call case, then rejected the measured 200,000-to-400,000 time ratio.
The 100,000-record reference comparisons and store/read long measurements were
not reached. They remain owed, along with idle default-runtime qualification.
The deterministic default work gate passed both doublings on both shapes.

```console
python3 -B tests/test_pipeline_p2.py --scale-test
# exit 1; complete output:
SCALE shape=calls records=100000 seconds=0.172339 charged_bytes=34637632 work=1599998
SCALE shape=calls records=200000 seconds=0.035385 charged_bytes=69240640 work=3199998
FAIL SCALE growth calls 200000->400000: 0.035385->0.092261
ELAPSED seconds=1.321 load_average=22.96
```

## Old/new migration evidence

A one-off temporary script copied the current driver/adapter and built both
`git show 012ec2dd:src/core/pure_waits.c` and the current source with local
`cc -std=c11 -O1 -g -Wall -Wextra -Werror`. Each corpus was encoded once into
one request file reused for both binaries, cursor batch 7. It compared the raw
serialized complete `exec/result` bytes, separately checked identity, input
nonmutation and released charges, and counted the returned observations. It
used no product-derived expected answer and is not part of the gate. The one
logically unrepresentable frozen fixture was handled by the unchanged logical
adapter in both runs and is explicitly separated from C wire evaluations.

```console
python3 -B /private/tmp/p2_old_new.py
# exit 0; temporary script removed after evidence was recorded:
OLD_NEW class=frozen cases=95 wire=94 logical=1 lifetimes=102 observations=124 differences=0 bytes=IDENTICAL sha256=9c69e3a51ec4472eac8bb3fc34c8ed87b6cf1a3d0f883b4532cfecac08b372de
OLD_NEW class=differential cases=4608 wire=4608 logical=0 lifetimes=5632 observations=6811 differences=0 bytes=IDENTICAL sha256=d667539ed65c560f52183ade6910b31ad5ab04a2e291349f7fa9d9ff59033f35
OLD_NEW class=randomized cases=8192 wire=8192 logical=0 lifetimes=37538 observations=1047447 differences=0 bytes=IDENTICAL sha256=c0f41964916e145a969fca119d4100715622d3d97723b1532d2e299e9a000897
OLD_NEW class=hostile cases=8192 wire=8192 logical=0 lifetimes=8192 observations=94805 differences=0 bytes=IDENTICAL sha256=3e75c66495e0ed4ad2db28d0a5fb43aad8d2a70cf56cf08ae70f1e6dfe68e43d
OLD_NEW total cases=21087 wire=21086 logical=1 lifetimes=51464 observations=1149187 differences=0
ELAPSED seconds=89.701 load_average=76.79
```

Header check:

```console
git diff 012ec2dd -- src/core/pure_waits.h | wc -l
# exit 0
0
```

C was compiled only by this machine's compiler: Apple clang 17, arm64, local
`cc` (`CC` was unset). The host reports 10 CPUs. The commit message is supplied
to the wrapper; no PR or push is part of this unit.

## Final tree and remaining qualification

```console
git diff --check
# exit 0; empty output
git status --short
# exit 0
 M src/core/pure_waits.c
 M tests/pipeline_p2/README.md
 M tests/pipeline_p2/cases.py
 M tests/pipeline_p2/driver.c
 M tests/pipeline_p2/mutants.py
 M tests/test_pipeline_p2.py
```

Items 1, 3, 4, 6 and 7 are complete. Item 2's batching/cache/parallelism changes
are complete, but the idle under-five-minute measurement is unverified. The
explicit timing gate failed on its single allowed run; neither 100,000-record
reference comparison was reached. Optional item 5 was skipped. No required
check was retried after that failure and neither timing threshold was changed.
One implementation round, approximately 43 minutes including closeout, with
two full default runs and one explicit scale attempt. `.codex-commit-msg` is
ready for the wrapper. All scratch scripts/logs and temporary builds are outside
the checkout and are removed at closeout.

## Contract mutant inventory

| ID | Variants and intended assertions | Witnesses | Result |
|---|---|---|---|
| M01 | M01: lifetimes | 1 | 1 killed |
| M02 | M02: duration_ns | 2 | 1 killed |
| M03 | M03: syscall | 3 | 1 killed |
| M04 | M04: kind | 4 | 1 killed |
| M05 | M05: id | 5 | 1 killed |
| M06 | M06: episode | 6 | 1 killed |
| M07 | M07.1: id; M07.2: end | 7 | 2 killed |
| M08 | M08: kind | 8 | 1 killed |
| M09 | M09: notes | 9 | 1 killed |
| M10 | M10: duration_ns | 10 | 1 killed |
| M11 | M11: kind | 11 | 1 killed |
| M12 | M12: kind | 12 | 1 killed |
| M13 | M13.1: end; M13.2: id | 13 | 2 killed |
| M14 | M14: duration_ns | 14 | 1 killed |
| M15 | M15.1: end; M15.2: syscall | 15 | 2 killed |
| M16 | M16.1: end_upper; M16.2: exit_stamp; M16.3: word_status | 16 | 3 killed |
| M17 | M17.1: duration_ns; M17.2: word_status | 17 | 2 killed |
| M18 | M18: source_seqs | 18 | 1 killed |
| M19 | M19.1: source_seqs; M19.2: no_kernel_wait | 19 | 2 killed |
| M20 | M20: source_seqs | 20 | 1 killed |
| M21 | M21.1: source_seqs; M21.2: no_kernel_wait | 21 | 2 killed |
| M22 | M22.1: word; M22.2: source_seqs | 22 | 2 killed |
| M23 | M23: syscall | 23 | 1 killed |
| M24 | M24: syscall | 24 | 1 killed |
| M25 | M25: syscall | 25 | 1 killed |
| M26 | M26: syscall | 26 | 1 killed |
| M27 | M27: syscall | 27 | 1 killed |
| M28 | M28: source_seqs | 28 | 1 killed |
| M29 | M29: word_status | 29 | 1 killed |
| M30 | M30: kind | 30 | 1 killed |
| M31 | M31: kind | 31 | 1 killed |
| M32 | M32.1: syscall; M32.2: notes | 32 | 2 killed |
| M33 | M33.1: syscall; M33.2: source_seqs | 33 | 2 killed |
| M34 | M34.1: syscall; M34.2: source_seqs | 34 | 2 killed |
| M35 | M35: source_seqs | 35 | 1 killed |
| M36 | M36: kind | 36 | 1 killed |
| M37 | M37: kind | 37 | 1 killed |
| M38 | M38.1: kind; M38.2: syscall | 38 | 2 killed |
| M39 | M39: ownership | 39 | 1 killed |
| M40 | M40: ownership | 40 | 1 killed |
| M41 | M41: end | 41 | 1 killed |
| M42 | M42: word | 42 | 1 killed |
| M43 | M43: id | 43 | 1 killed |
| M44 | M44: start | 44 | 1 killed |
| M45 | M45: kind | 45 | 1 killed |
| M46 | M46: kind | 46 | 1 killed |
| M47 | M47.1: end_upper; M47.2: end; M47.3: timing_source | 47 | 3 killed |
| M48 | M48: duration_ns | 48 | 1 killed |
| M49 | M49.1: ownership; M49.2: duration_ns; M49.3: source_seqs | 49 | 3 killed |
| M50 | M50.1: end; M50.2: ownership | 50 | 2 killed |
| M51 | M51.1: end; M51.2: source_seqs; M51.3: source_seqs | 51 | 3 killed |
| M52 | M52: id | 52 | 1 killed |
| M53 | M53: kind | 53 | 1 killed |
| M54 | M54.1: kind; M54.2: lifetimes | 54 | 2 killed |
| M55 | M55: kind | 55 | 1 killed |
| M56 | M56.1: end; M56.2: schema | 56 | 2 killed |
| M57 | M57: end | 57 | 1 killed |
| M58 | M58: lifetimes | 58 | 1 killed |
| M59 | M59.2: id; M59.1: boundary unavailable | 59 | 1 killed; 1 not expressible |
| M60 | M60: lifetimes | 60 | 1 killed |
| M61 | M61: boundary unavailable | outside C | 1 not expressible |
| M62 | M62: status | 62 | 1 killed |
| M63 | M63: status | 63 | 1 killed |
| M64 | M64: status | 64 | 1 killed |
| M65 | M65: status | 65 | 1 killed |
| M66 | M66: reason | 66 | 1 killed |
| M67 | M67.1: ownership; M67.2: duration_ns | 67 | 2 killed |
| M68 | M68: notes | 68 | 1 killed |
| M69 | M69: kind | 69 | 1 killed |
| M70 | M70.1: id; M70.2: episode | 70 | 2 killed |
| M71 | M71.1: id; M71.2: source_seqs | 71 | 2 killed |
| M72 | M72: episode | 72 | 1 killed |
| M73 | M73: ownership | 73 | 1 killed |
| M74 | M74: boundary unavailable | outside C | 1 not expressible |
| M75 | M75.1: ownership; M75.2: end | 75 | 2 killed |
| M76 | M76.1: no_kernel_wait; M76.2: source_seqs; M76.3: start | 76 | 3 killed |
| M77 | M77.1: kind; M77.2: word | 77 | 2 killed |
| M78 | M78: kind | 78 | 1 killed |
| M79 | M79.1: episode; M79.2: source_seqs | 79 | 2 killed |
| M80 | M80: kind | 80 | 1 killed |
| M81 | M81: ownership | 81 | 1 killed |
| M82 | M82: start | 82 | 1 killed |
| M83 | M83: episode | 83 | 1 killed |
| M84 | M84: episode | 84 | 1 killed |
| M85 | M85: episode | 85 | 1 killed |
| M86 | M86.1: source_seqs; M86.2: word | 86 | 2 killed |
| M87 | M87: source_seqs | 87 | 1 killed |
| M88 | M88.1: source_seqs; M88.2: source_seqs | 88, barrier-tie | 2 killed |
| M89 | M89.1: start; M89.2: start; M89.3: start; M89.4: source_seqs | 89, exit-stamp | 4 killed |
| M90 | M90.1: start; M90.2: start; M90.4: start; M90.3: start | 90 | 4 killed |
| M91 | M91: start | 91 | 1 killed |
| M92 | M92.1: call_family; M92.2: call_family; M92.3: syscall | 92 | 3 killed |
| M93 | M93.1: start; M93.2: start | 93 | 2 killed |
| M94 | M94.1: source_seqs; M94.2: episode | 94 | 2 killed |
| M95 | M95.1: source_seqs; M95.2: source_seqs | 95 | 2 killed |
| M96 | M96.1: identity; M96.2: nonmutation | 54, 56 | 2 killed |
