# P3 round 2: accounting evaluator and executable gates

Refs #1007. Base/precondition: `b102cb1968081c43725be7eeba9f0caea410d2c7`.
The unit owns `src/core/pure_accounting.c`, this directory and the P3 runner.
The header remains byte-identical. Contracts, independent answers, upstream
implementations, registration and other pipeline tests are unchanged.
There is no resume, as-of, publication or durable cross-run storage work here.

## Runner modes and qualification

Without arguments, the runner builds the clean product and driver with the caller's
CC/CFLAGS and `-Werror`, qualifies the independent reference/frozen answers, and
runs every product check at the registered seed and counts: differential and hostile
corpora, coverage, prefixes/properties/protocol where applicable, resources/failure
injection, cleanup/nonpublication, clean witness configurations, and deterministic
scale shapes with their original counters and bounds. `PRODUCT_STAGES` lists the
shared product manifest; the setup build/reference/frozen checks precede it in both
modes. `--test-mode-completeness` probes the actual dispatcher with spies in both
modes. Unit mode runs no mutants or harness self-test controls and finishes with
`MODE=unit MUTANTS=NOT_RUN SELF_TEST=NOT_RUN`.
Historical command/output records below predate this split; use `--all` with
those commands when mutation and self-test qualification is intended.

`--all` adds every contract/product mutant and every harness self-test control,
then finishes with `MODE=all MUTANTS=<killed>/<total> SELF_TEST=PASS`. Steps 26–30
assert that exact final line (including the expected counts), and run self-test
once inside `--all`. Mutation and harness qualification is gated by these check
steps and the hosted Linux full-check, not by the unit tier. The lead records a
full `--all` qualification per unit on EL8 gcc 8.5 and Ubuntu gcc 13, with normal
and supported sanitizer flags, per revision of the unit, its tests, consumed
references/witnesses or compiler/runtime image. This is a qualification record,
not a gate. Linux qualification is owed to the lead; Mac results cannot replace it.

All subprocess timeouts are 1,800-second hang detectors, not performance budgets.
No deadline counts as a mutant kill or a complexity assertion. No runner schedules
more than four busy child processes at once, including nested shards and controls.

Clean witnesses now include every AM/product witness and both overflow-delta
cases. The positive public A protocol comparison and the clean 128-stream coverage
sample are product stages. Oracle and compiler pools use three workers, reserving
one of four slots for the foreground candidate; stages run sequentially.


## Representation and ownership

`prepare` consumes one complete, resolved lifetime. It copies raw records,
indexes sequences and replays the real `pgwt_waits_evaluate` through the feed.
It emits LIFE, complete callback-scoped W observations, original supports and
masks, boundary roles, distinct snapshot pairs, every elementary segment,
preselected stamped counts, complete row catalogs and qualifications. IDs are
zero-based per tag/lifetime; W links and raw ordinals are distinct optional
fields. Raw 62/63 anchors remain conflict members by W source membership even
without time overlap with the store fragment. W decides ownership.

The implementation uses heapsorts, ordered indexes, an endpoint sweep, cause
and word multiplicities, and a lazy named-support heap. Original masks decide
completion attribution before query clipping. Snapshot adjacency retains
conflicted stamps. Checked four-limb base-2^32 arithmetic implements sums,
subtraction and decimal output without floating point or compiler wide types.
The mathematical delta sum is checked above uint64 before comparison.

All evaluator/session/cursor/JSON allocations use the caller's accountant,
including old and new capacity during growth, bounded control/frame reserves,
source buffers, explicit stdio buffers and fixed libc stream reserves. Default
allowance is 1 GiB. Immutable source bytes, the caller's S projection and OS
file cache are outside this working-memory allowance. This is not an RSS cap.

The caller stages records and JSON privately, commits only on success and
returns all charges on failure. Cursor pointers last until its next operation;
W pointers/provenance are consumed before callback return. The private native
session uses an automatically removed temporary file outside the checkout;
pointers are cleared before serialization and source identity is restored on
replay. DELETE, nonascending IDs, mismatched source/verdict and malformed feeds
are rejected. Refusals bypass prepare callbacks and publish no partial answer.

Round 2 changes the product C only through GCC-safe statement layout, braces
and test-only visits. It changes no accounting rule or query algorithm. The
old/new evidence below checks complete A objects **and** preparation records.

## Oracle, generated coverage and hostile relations

The runner pins S/W/A references, imported shims and frozen answers by SHA-256,
qualifies all 178 S answers, 95 W answers, and 90 A scenarios / 212 evaluations,
then obtains generated expected objects only from the independent S→W→A chain.
Complete typed comparisons preserve bool/int, null/absent, array order, every
reason and exact integers. Preparation comparison covers all W fields,
provenance, original supports/masks, roles, pairs, segments, counts and catalogs.

Seed 202612023 generates exactly 4,096 streams (3,584 valid, 512 invalid).
The reviewed P2 grammar supplies random process productions; P3 independently
adds scheduler pairs, wake states, safe run settings, extreme integers and
arbitrary valid/invalid windows. P3 adds independent separating histories for
anchors, predecessor selection, barriers, original masks, numeric word order,
exit-read stamps, reason-3 endpoints, post-stop counts, reason-2/exit conflict,
a first kind 67 followed by a span reaching backward, and oversized bounds.

**Only generated results satisfy required coverage.** Frozen coverage is
printed separately as `FROZEN_COVERAGE gates=none`. Required positive counters
cover five classes, five causes, ten scheduler reasons, seven qualifications,
six count categories, four wake states, empty/partial/full/unsplit rows, points
without occupation, retained zero rows and zero-duration completions. The last
counter uses zero-only completion words from W results and selected completed
counts from A results, so an ordinary completion sharing a word cannot satisfy it.
The self-test filters out generated streams with uncovered occupation, then
runs the production differential collector on a 128-stream generated sample
and requires status 1 naming `class:uncovered`. A frozen-coverage contamination
regression would make this negative control green and the self-test fail.

Two generated R24 witnesses use ΔP=2^63, ΔS=2^63 and ΔS=2^63+3 on a nine-ns
segment: the checked sum exceeds uint64, whereas uint64 addition wraps to 0
or 3. Their expected objects come only from the reference chain. X11 is
separately executed and killed by **both** witnesses. MAX+MAX would not
separate this bug because its wrapped sum remains large.

A further 64 independent hostile streams cross empty/positive barriers,
raw/W conflicts, agreeing/disagreeing pairs, word/ownership uncertainty,
overflow/regression, all wake states and edge-adjacent windows, including near
UINT64_MAX. Each is compared in a physical permutation with source-read caps
1, 2, 3 and 64, then in reverse window order. Result-derived counters require
multiple and three reasons, null conflict words, uncovered/named/unclassified
time, zero-occupation completions, local splits beside lifetime arithmetic
qualifications, conflicts, cuts and exterior windows. The four required paired
feature-removal checks are retained. The hostile results are additional to the
fixed 4,096-stream corpus, not substituted for it.

## Counters and scale gates

Every variable-size record/support/count/event/snapshot/row/note scan in the
unit now calls the test hook at the actual visit, including the completion
join's inner scan, ignored raw records, duplicate pairs, event grouping, output
loops, wake scanning and query rendering. Ordered comparisons/searches, source
entries and query cursor reads retain their existing hooks. Fixed-width limb,
byte-swap and closed-vocabulary operations are bounded constants per visit;
this counter measures record/index work rather than instructions or bytes.

The specification's bounds remain:

| Counter | Required bound |
|---|---|
| record/comparison/index visits | `128(N+O+P+1)ceil(log2(N+O+P+2))+16R` |
| provenance entries | `8P+8O` |
| query item reads | `3Z` |

N=raw records, O=W observations, P=source entries, R=enumerated relations,
Z=all emitted records. Native scale staging checks IDs/order on every tag and
retains only the query projection; the native JSON reports its size as `query_Z`.
The implementation performs exactly `2*query_Z` cursor reads. Small dense
32/64-record cases also compare the complete representation with the reference.
Large distinct-word output streams to a bounded hashing sink.

The specification's 128× constant is deliberately loose: doubled sorting
would remain green. A **second, independent assertion is 1.5× the frozen
measured visit count** for every shape/size, rounded down, in `SCALE_BASELINES`.
The native visit hook stops with status 1 immediately on exceeding that bound.
The j-reset text-edit control resets the join index for every completion on
100,000 calls; it must fail at 63,220,723 visits against 63,220,722, without
waiting for a subprocess timeout. Timeouts remain infrastructure errors,
never complexity detections or semantic mutant kills.

| Shape | N | Measured visits | Specification bound | Extra 1.5× bound |
|---|---:|---:|---:|---:|
| calls | 100,000 | 42,147,148 | 729,602,432 | 63,220,722 |
| calls | 200,000 | 88,469,805 | 1,536,002,560 | 132,704,707 |
| calls | 400,000 | 185,387,792 | 3,225,602,688 | 278,081,688 |
| calls | 1,000,000 | 489,688,481 | 8,448,002,816 | 734,532,721 |
| same_store | 100,000 | 20,255,259 | 460,802,304 | 30,382,888 |
| same_store | 200,000 | 42,716,141 | 972,802,432 | 64,074,211 |
| same_store | 400,000 | 89,853,678 | 2,048,002,560 | 134,780,517 |
| same_store | 1,000,000 | 238,590,230 | 5,376,002,688 | 357,885,345 |
| words | 100,000 | 52,410,041 | 729,602,432 | 78,615,061 |
| words | 200,000 | 110,399,350 | 1,536,002,560 | 165,599,025 |
| words | 400,000 | 232,047,299 | 3,225,602,688 | 348,070,948 |
| words | 1,000,000 | 614,970,660 | 8,448,002,816 | 922,455,990 |
| masks_snapshots | 100,000 | 26,294,629 | 345,602,304 | 39,441,943 |
| masks_snapshots | 200,000 | 55,444,542 | 729,602,432 | 83,166,813 |
| masks_snapshots | 400,000 | 116,617,461 | 1,536,002,560 | 174,926,191 |
| masks_snapshots | 1,000,000 | 309,791,682 | 4,032,002,688 | 464,687,523 |

The raw/snapshot/provenance/join paths retain their original linear or indexed
algorithms. No wall-clock assertion is used. Scale invariants independently
check envelope partition, named/loss occupation and count population; resources
inject every allocation and raw/source/feed/sink/session/JSON failure index,
check exact-fit/one-byte-under limits, nonmutation, baseline charges, no partial
publication, malformed feeds and short nonempty source reads.

## Work per query window

Read from `catalogs`, `accumulate`, `find_row` and `render_life`: every valid
window reads all Z cursor items twice, copies every lifetime/catalog row, visits
each segment/count once and renders every row, including zeros. Intersecting
segments/counts perform row lookups bounded by the fixed 32-bit word domain
and five causes/classes. Rendering uncertainty children visits them once more
but never scans all rows for every parent. Thus the specified
`O(Z + rows + output)` per window is met. Window extent changes how many row
lookups/contributions occur, but not the two scans or required catalog output.
A narrow/exterior query is not indexed sublinear access. W windows cost
`O(W*(Z+rows+output))`; 10,000 windows necessarily repeat that work.
No algorithm change was authorised by a bound violation.

The native `--window-cost` measurement uses 100,000 records, compares full,
one-ns and exterior windows and prints both cursor reads and actual work:

```text
WINDOW_COST shape=calls N=100000 rows=5 query_Z=300006 window=full extent=300011 visits=1800022 cursor_reads=600012 output_bytes=2033 cpu_seconds=0.075031
WINDOW_COST shape=calls N=100000 rows=5 query_Z=300006 window=one_ns extent=1 visits=600026 cursor_reads=600012 output_bytes=1955 cpu_seconds=0.042152
WINDOW_COST shape=calls N=100000 rows=5 query_Z=300006 window=exterior extent=1 visits=600022 cursor_reads=600012 output_bytes=1955 cpu_seconds=0.042138
WINDOW_COST shape=words N=100000 rows=100004 query_Z=400005 window=full extent=300011 visits=6337888 cursor_reads=800010 output_bytes=31701691 cpu_seconds=0.214102
WINDOW_COST shape=words N=100000 rows=100004 query_Z=400005 window=one_ns extent=1 visits=1000036 cursor_reads=800010 output_bytes=31701638 cpu_seconds=0.111125
WINDOW_COST shape=words N=100000 rows=100004 query_Z=400005 window=exterior extent=1 visits=1000018 cursor_reads=800010 output_bytes=31701638 cpu_seconds=0.109905
```

These are CPU seconds on this machine with gcc-16 `-O2`, test hooks and bounded
hashing output, not the reviewer's elapsed measurement or a speed guarantee.
The exact commands were the `gcc-O2` build below (output named `window-cost`),
then `/private/tmp/p3-r2-evidence/window-cost --window-cost calls 100000` and
`/private/tmp/p3-r2-evidence/window-cost --window-cost words 100000`, both exit 0.

## Rule implementation map

The product paths below preserve the round-one rules; names avoid stale line
numbers after instrumentation. Fixture/expected-side responsibilities remain
in the harness and immutable references.

| Rule | Product / harness paths |
|---|---|
| R01 | `pgwt_accounting_prepare`, `query_inner`, adapter refusal bypass |
| R02 | `read_raw`, `request_bytes`, reviewed wire encoder |
| R03 | `valid_window`, `window_fields`, `query_inner` |
| R04 | `rowcmp`, `unique_rows`, `catalogs`, `render_life` |
| R05 | `read_raw`, `prepare_inner`, `render_life` |
| R06 | `render_life` envelope/window intersection |
| R07 | `observation`, `raw_supports`, source membership |
| R08 | `read_raw`, `union_intervals`, `output_supports` |
| R09 | `sweep`, active cause/word multiplicities and heap |
| R10 | `collect_events`, `endpoints`, `sweep` |
| R11 | `collect_snapshots`, `add_snapshot` |
| R12 | `pgwt_accounting_wake`, `accumulate`, `query_inner` |
| R13 | `arithmetic`, `collect_snapshots`, `sweep` |
| R14 | `sweep`, `accumulate`, `scheduler` |
| R15 | `contribution`, `scheduler`, `triple`, uncertainty parent accumulation |
| R16 | `accumulate`, clipping with no invented snapshot |
| R17 | `observation`, `output_supports`, original-mask intersection |
| R18 | `observation`, `accumulate`, named point counts |
| R19 | `observation`, separate unclassified-call category |
| R20 | `observation`, raw barrier/actual disposition stamps |
| R21 | `accumulate`, `render_life`, named-row count summation |
| R22 | `read_raw`, `observation`, `raw_supports`, `collect_snapshots`, `catalogs` |
| R23 | public APIs, copied cursor metadata, adapter input snapshots |
| R24 | `number`, `add`, `sub`, `arithmetic`, `integer` |
| R25 | W dispositions consumed by `observation`, `sweep`; no inferred populations |
| R26 | `load`, `frozen`, `check_prepared`, `differential`, `mutation_decision` |

## Mutant enumeration

Every temporary copy needs a unique anchor, successful build/import, a reached
marker, successful execution and a complete-object difference at the intended
field. Crashes, refusals of valid targets, build failures, unreachable changes
and unrelated differences are infrastructure errors. M54–M57 explicitly test
INVALID inputs: their intended difference is accepting the stream or giving
an invalid query precedence over its refusal, not an upstream rejection kill.
M58/M60 (and the M59 logical boundary) change temporary copies of the real
Python request encoder before C execution, not emitted JSON. Python copies are
compiled/imported and mark the reached coercion branch. Temporary W/S copies
exercise decisions owned by those dependencies; tracked dependencies stay
unchanged. Generated C copies receive lexical whitespace formatting and compile
with the same warning/sanitizer flags as the clean unit. Mutant compilation
uses -O0; the clean driver uses -O2. Up to three independent compiler jobs run
in parallel, while reference evaluation and reached/intended-assertion decisions
remain in deterministic enumeration order on the main thread. The expected side
is never evaluated by compiler workers.

M91's intended assertion is the integration nonmutation check: both mutants
must execute successfully, produce **identical complete JSON**, hit the mutation
and make `input_unchanged` false. This explicit exception concerns integration
assertions, not permission to count unrelated JSON differences as kills.
Self-tests retain no-op/survivor, wrong expected value, bool/int corruption,
empty corpus, missing/duplicate anchor, build, crash, unreachable, unrelated,
duplicate-key, disabled-charge, partial-output, source-token and feature controls.
Each requires its exact status and diagnostic through the production functions.

There are 170 enumerated contract alternatives: 169 killed and one not
expressible. M61.delivery-order is not expressible at this resolved-lifetime boundary:
the adapter receives S's lifetime projection without physical delivery positions;
its cursor ordinals are canonical within-lifetime ordinals (see `adapter.c`).
P3 does not assign raw records across lifetime groups. That alternative belongs
to S's identity assignment. No accounting kill is claimed for it.
M61's separate cumulative-value mixing mutant is killed. No other alternative
is declared equivalent or unexpressed. A survivor/invalid result still fails.

M70.first67-from-zero uses a generated later span with an earlier ts, so the
wrong support can overlap the envelope and produce a genuine answer difference.
M77.omit-reason2-end uses a generated disagreement with the exit snapshot;
the frozen scenario's agreeing duplicate alone cannot separate omission.
M75 skips conflicted stamps with a preceding-unique adjacency iterator; X05
bridges them with a backward index scan, so their recipes are distinct.
The runner also rejects any product recipe identical to a contract recipe.
The duplicated X03 (M35 byte copy) is replaced by a distinct stale lazy-heap
support-end mutant. X11 adds checked-versus-wrapping delta addition.

| ID | Alternatives | Witnesses | Intended fields | Outcome |
|---|---|---|---|---|
| M01 | fields, no-answer | 1 | schema | 2 KILLED |
| M02 | right-inclusive, left-exclusive, apportion | 2 | counts, scheduler | 3 KILLED |
| M03 | closing-values | 3 | scheduler | 1 KILLED |
| M04 | bridge-gap, omit-outside | 4 | classes | 2 KILLED |
| M05 | earlier-zero | 5 | classes | 1 KILLED |
| M06 | invent-start, drop-subrow-word | 6 | classes | 2 KILLED |
| M07 | lexical, merge-counts | lexical, 7 | classes, counts | 2 KILLED |
| M08 | redundant-completion, discard-boundary | 8 | counts, scheduler | 2 KILLED |
| M09 | exit-as-close, publish-bounded | 9 | counts, scheduler | 2 KILLED |
| M10 | complete-at-stop | 10 | counts | 1 KILLED |
| M11 | bound-as-return, named-bound | 11 | counts, classes | 2 KILLED |
| M12 | double-disposition | 12 | counts | 1 KILLED |
| M13 | require-predecessor, erase-known-word | 13 | coverage, classes | 2 KILLED |
| M14 | named-file-endpoints | 14 | classes | 1 KILLED |
| M15 | ignore-ownership-occupation, ignore-ownership-count | 15 | classes, counts | 2 KILLED |
| M16 | word-zero, outside | 16 | classes | 2 KILLED |
| M17 | exclude-uncertainty, drop-unclassified-count | 17 | classes, counts | 2 KILLED |
| M18 | unknown-exit-word, entry-stamp | 18, exit-stamp | classes, counts | 2 KILLED |
| M19 | raw62-count, ignore-endpoints | 19 | counts, scheduler | 2 KILLED |
| M20 | raw63-named | 20 | classes | 1 KILLED |
| M21 | point-duration, point-at-exit, omit-row-point | 21 | classes, counts | 3 KILLED |
| M22 | every-raw32 | 22 | counts | 1 KILLED |
| M23 | per-episode | 23 | counts | 1 KILLED |
| M24 | attached-latch-point, substitute-latch-word | 24 | counts, classes | 2 KILLED |
| M25 | drop-orphan-point | 25 | counts | 1 KILLED |
| M26 | complete-bound, consumed-marker | 26 | counts | 2 KILLED |
| M27 | sum-supports, choose-conflicting-word | 27 | classes | 2 KILLED |
| M28 | store-priority, call-priority, restore-remainders | 28 | classes | 3 KILLED |
| M29 | exclude-raw-remainder | 29 | classes | 1 KILLED |
| M30 | counter-snapshots, loss-overlay | 30 | scheduler, classes | 2 KILLED |
| M31 | also-at-start | 31 | scheduler | 1 KILLED |
| M32 | reason3-snapshot | reason3-end | scheduler | 1 KILLED |
| M33 | sum-mask-lengths | 33 | classes | 1 KILLED |
| M34 | restore-before-loss | 34 | classes | 1 KILLED |
| M35 | keep-named, erase-completion, query-clipped-mask | 35 | counts | 3 KILLED |
| M36 | reconstruct-in-loss, omit-qualification | 36 | counts, qualifications | 2 KILLED |
| M37 | discard-empty-before-W, positive-empty-mask | 37 | counts, classes | 2 KILLED |
| M38 | ignore-hook4-mask | 38 | classes | 1 KILLED |
| M39 | errno-snapshot, syscall-snapshot | 39 | scheduler | 2 KILLED |
| M40 | witness-envelope, scheduler-envelope | 40 | coverage | 2 KILLED |
| M41 | diagnostic-split | 41 | scheduler | 1 KILLED |
| M42 | carry-forward, terminal-pre1 | 42 | scheduler | 2 KILLED |
| M43 | omit-retry, omit-timeout | 43 | scheduler | 2 KILLED |
| M44 | zero-is-null, force-asleep | 44 | scheduler | 2 KILLED |
| M45 | wrap-negative-P, clamp-negative-P, remove-completion | 45 | scheduler, counts | 3 KILLED |
| M46 | only-P-monotone | 46 | scheduler | 1 KILLED |
| M47 | clamp-CPU | 47 | scheduler | 1 KILLED |
| M48 | first, last, minimum, maximum | 48 | scheduler | 4 KILLED |
| M49 | agreement-is-conflict | 49 | scheduler | 1 KILLED |
| M50 | outer-endpoints-only | 50 | qualifications | 1 KILLED |
| M51 | absent-is-zero, empty-is-unavailable | 51 | scheduler | 2 KILLED |
| M52 | one-pid, one-segment, one-window | 52, wake-local | scheduler | 3 KILLED |
| M53 | sum-counters, select-first, select-last, drop-second-reason | 53 | missing_wake, scheduler | 4 KILLED |
| M54 | accept-no-flag16, query-before-refusal | 54 | status | 2 KILLED |
| M55 | query-before-refusal, salvage-no-terminal | 55 | status | 2 KILLED |
| M56 | trust-terminal-close | 56 | status | 1 KILLED |
| M57 | default-writer-errors | 57 | status | 1 KILLED |
| M58 | boolean, string, fraction, oversized, shape | 58, oversized-window | status | 5 KILLED |
| M59 | equal-edges | 59 | status | 1 KILLED |
| M60 | swap-reversed | 60 | status | 1 KILLED |
| M61 | combine-cumulative-lifetimes, delivery-order | 61 | scheduler | 1 KILLED; 1 NOT_EXPRESSED (reason above) |
| M62 | carry-zero-store, allocate-reuse-gap | 62 | counts, coverage | 2 KILLED |
| M63 | binary64-totals | 63 | scheduler | 1 KILLED |
| M64 | binary64-stamps, boundary-overflow | 64 | classes | 2 KILLED |
| M65 | exit-from-zero | 65 | coverage | 1 KILLED |
| M66 | extend-boundary, post-boundary-count | 66, post-boundary | coverage, counts | 2 KILLED |
| M67 | require-duration, require-envelope-occupation | 67 | counts | 2 KILLED |
| M68 | drop-interior-snapshot, invent-query-snapshot | 68 | scheduler | 2 KILLED |
| M69 | uncertainty-before-loss, discard-secondary-reasons, double-clipped-length | 69 | classes, scheduler | 3 KILLED |
| M70 | first67-from-zero, invent-completion, invent-unclassified | first67-earlier-span, 70 | classes, counts | 3 KILLED |
| M71 | thread-hits-as-waits, fabricate-thread-lifetimes, post-stop-diagnostic-evidence | 71 | counts, lifetimes, qualifications | 3 KILLED |
| M72 | label-infers-missing-call, unsupported-correction | 72 | counts, scheduler | 2 KILLED |
| M73 | barrier-end-for-support, barrier-end-for-disposition | 73 | counts | 2 KILLED |
| M74 | closed-address-edge | 74 | qualifications | 1 KILLED |
| M75 | skip-conflicted-adjacency | 75 | qualifications | 1 KILLED |
| M76 | query-local-qualifications, lifetime-failure-poisons-local-split | 76 | qualifications, scheduler | 2 KILLED |
| M77 | omit-reason2-end, also-at-start | reason2-conflict, 77 | qualifications, scheduler | 2 KILLED |
| M78 | masked-named-completion, erase-unattributed-completion | 78 | counts | 2 KILLED |
| M79 | erase-open-word, open-is-named, publish-open-split, complete-open | 79 | classes, scheduler, counts | 4 KILLED |
| M80 | publish-CPU-alone | 80 | scheduler | 1 KILLED |
| M81 | omit-pre67-support, use-unsequenced-witness | 81 | classes | 2 KILLED |
| M82 | store-before-barrier, discard-empty-hook4 | 82 | counts | 2 KILLED |
| M83 | guess-flag256-word, open-over-conflict | 83 | classes | 2 KILLED |
| M84 | open-over-start-unknown, omit-open-disposition | 84 | classes, counts | 2 KILLED |
| M85 | independent-lifetime-only, all-on-one-word, one-completion-per-word | 85 | counts | 3 KILLED |
| M86 | zero-support-inside-mask | 86 | counts | 1 KILLED |
| M87 | require-W-for-raw-conflict | 87 | classes | 1 KILLED |
| M88 | preceding-span-start | 88 | classes | 1 KILLED |
| M89 | bounded-over-conflict, erase-unanimous-word, sum-overlapping-supports | 89 | classes | 3 KILLED |
| M90 | start-unknown-over-loss, loss-is-end-bound | 90 | classes | 2 KILLED |
| M91 | mutate-stream-runtime, mutate-waits-runtime | 2 | input_unchanged | 2 KILLED |
| X01 | lost-endpoint | 4 | classes | KILLED |
| X02 | word-multiplicity | 89 | classes | KILLED |
| X03 | stale-heap-end | 7 | classes | KILLED |
| X04 | excluded-anchor-membership | anchor | classes | KILLED |
| X05 | bridge-conflicting-snapshots | 75 | qualifications | KILLED |
| X06 | coalesced-boundaries | 68 | scheduler | KILLED |
| X07 | truncated-sums | wide | scheduler | KILLED |
| X08 | nullable-subtotal | 89 | scheduler | KILLED |
| X09 | query-local-catalog | 7 | classes | KILLED |
| X10 | duplicate-lifetime-count | 2 | counts | KILLED |
| X11 | wrapping-delta-sum | overflow and overflow+3 | scheduler | KILLED |

## Commands, compilers and recorded evidence

All commands run from the repository root. Exit codes: 0=satisfied,
1=assertion/survivor, 2=build/import/crash/protocol/infrastructure. All generated
build/session/mutation artifacts are temporary and outside the checkout.
`CC` selects a compiler; `CFLAGS` applies to the clean and mutation builds.
Default round is 2. The unchanged P0 JSONL adapter remains available via
`python3 -B tests/test_pipeline_p3.py --candidate`.

GCC: Homebrew GCC 16.2.0, `/opt/homebrew/bin/gcc-16`.
Clang: Apple clang 17.0.0, `clang-1700.0.13.5`.
`adapter.c` is included by `driver.c`; the commands compile both in that
translation unit, plus the product and real S/W dependencies. There are no
warning suppressions. Create the external scratch directory with
`mkdir -p /private/tmp/p3-r2-evidence` before repeating these commands.
The three required GCC builds each exit 0 with no output:

```sh
/opt/homebrew/bin/gcc-16 -std=c11 -O0 -Wall -Wextra -Werror -pedantic -DPGWT_ACCOUNTING_TEST -Isrc/core src/core/pure_accounting.c src/core/pure_stream.c src/core/pure_waits.c tests/pipeline_p3/driver.c -o /private/tmp/p3-r2-evidence/gcc-O0
/opt/homebrew/bin/gcc-16 -std=c11 -O2 -Wall -Wextra -Werror -pedantic -DPGWT_ACCOUNTING_TEST -Isrc/core src/core/pure_accounting.c src/core/pure_stream.c src/core/pure_waits.c tests/pipeline_p3/driver.c -o /private/tmp/p3-r2-evidence/gcc-O2
/opt/homebrew/bin/gcc-16 -std=c11 -O3 -Wall -Wextra -Werror -pedantic -DPGWT_ACCOUNTING_TEST -Isrc/core src/core/pure_accounting.c src/core/pure_stream.c src/core/pure_waits.c tests/pipeline_p3/driver.c -o /private/tmp/p3-r2-evidence/gcc-O3
```

An additional GCC ASan/UBSan build of the same files at -O0 and its
`--api-test` both exit 0 (`API PASS`). The final gated runs below compile the
clean unit at -O2 and every computational mutant at -O0, all with portable C11,
`-Wall -Wextra -Werror -pedantic` and both sanitizers.

### Round-two command receipts

Start: 2026-12-03 03:29:26 UTC. One correction round; deadline 08:29:26 UTC.
These are measured local results, not Linux/remote qualifications. The successful
Clang sanitizer run preceded overlapping compiler jobs and ran concurrently
with the GCC mutant probe and old/new evidence. The GCC runs use the final
parallel compiler scheduler. The default-build run measured **162.190 s**, below
five minutes on this shared machine; no time threshold is asserted. An idle
machine was not separately reserved. Load above 12 was observed (14.37) during
the default-build run and reported; long mode waited for load below 12.

The first Clang `--all` invocation exited **2** before the accounting stage:
`INFRASTRUCTURE 'lifetimes'` in the newly added frozen coverage reporter on a
refused reference object. The reporter now handles objects without lifetimes.
The second invocation below exited **0**. There were exactly two Clang `--all`
invocations, two GCC `--all` invocations, and one long invocation.

Command, exit **0**:

```sh
env CFLAGS='-fsanitize=address,undefined -fno-omit-frame-pointer' python3 -B tests/test_pipeline_p3.py --all --seed 202612023 --generated 4096
```

```text
LOAD_AVERAGE 5.55 6.02 9.23
COMPILER Apple clang version 17.0.0 (clang-1700.0.13.5) CFLAGS=-fsanitize=address,undefined -fno-omit-frame-pointer
FROZEN_COVERAGE gates=none cause:end_bounded=5 cause:end_unobserved=8 cause:open_at_stop=9 cause:ownership_conflict=27 cause:start_unknown=12 class:named_wait=65 class:outside_wait=64 class:ownership_not_established=56 class:unclassified_kernel_call=2 class:uncovered=28 count:completed_waits=64 count:ends_not_observed=22 count:open_at_stop=10 count:point_events=9 count:unattributed_completions=21 count:unclassified_calls=4 points_without_occupation=7 qualification:AFTER_STORE_DURING_ADDRESS_LOSS=1 qualification:CALL_OVERLAP=13 qualification:EVIDENCE_AFTER_BOUNDARY=2 qualification:OFFCPU_EXCEEDS_SEGMENT=2 qualification:SNAPSHOT_CONFLICT=3 qualification:STORE_CALL_OVERLAP=3 qualification:TOTAL_REGRESSION=7 reason:MISSING_SNAPSHOT=63 reason:MISSING_WAKE=14 reason:MISSING_WAKE_COUNTER=1 reason:MULTIPLE_WAKE_COUNTERS=1 reason:OFFCPU_EXCEEDS_SEGMENT=2 reason:OWNERSHIP_NOT_ESTABLISHED=117 reason:SNAPSHOT_CONFLICT=4 reason:TOTAL_REGRESSION=5 reason:UNCOVERED=28 reason:WINDOW_CUT=38 retained_zero_rows=126 split:empty=831 split:full=88 split:none=181 split:partial=7 wake:absent=3 wake:multiple=1 wake:positive=6 wake:zero=185 zero_duration_completions=3
ACCOUNTING scenarios=90 evaluations=212 differences=0
GENERATED valid=3584 invalid=512 differences=0
COVERAGE required_zero=0
AM_ACCOUNTING alternatives=170 semantic_kills=169 not_expressed=1
MUTANTS ids=91 alternatives=ALL product=11 survived=0 invalid=0 not_expressed=1
HOSTILE streams=64 evaluations=20640 source_chunks=1,2,3,64 permutations=64 reverse_windows=64 differences=0
RESOURCE_TOTAL witnesses=6 injections=11170 malformed_feeds=6 short_reads=PASS
RESOURCE PASS
SCALE_COUNTERS PASS
SELF_TEST PASS
WALL_CLOCK seconds=387.886 load_average=7.29 8.16 9.27
```

The same sanitizer gate with GCC, exit **0**:

```sh
env CC=/opt/homebrew/bin/gcc-16 CFLAGS='-fsanitize=address,undefined -fno-omit-frame-pointer' python3 -B tests/test_pipeline_p3.py --all --seed 202612023 --generated 4096
```

```text
LOAD_AVERAGE 7.59 8.09 9.17
COMPILER gcc-16 (Homebrew GCC 16.2.0) 16.2.0 CFLAGS=-fsanitize=address,undefined -fno-omit-frame-pointer
ACCOUNTING scenarios=90 evaluations=212 differences=0
GENERATED valid=3584 invalid=512 differences=0
COVERAGE required_zero=0
AM_ACCOUNTING alternatives=170 semantic_kills=169 not_expressed=1
MUTANTS ids=91 alternatives=ALL product=11 survived=0 invalid=0 not_expressed=1
HOSTILE streams=64 evaluations=20640 source_chunks=1,2,3,64 permutations=64 reverse_windows=64 differences=0
RESOURCE_TOTAL witnesses=6 injections=11170 malformed_feeds=6 short_reads=PASS
RESOURCE PASS
SCALE_COUNTERS PASS
SELF_TEST PASS
WALL_CLOCK seconds=326.438 load_average=7.16 8.13 8.93
```

Default-build gate/timing qualification with GCC, exit **0**:

```sh
env -u CFLAGS CC=/opt/homebrew/bin/gcc-16 python3 -B tests/test_pipeline_p3.py --all --seed 202612023 --generated 4096
```

```text
LOAD_AVERAGE 6.93 7.98 8.84
COMPILER gcc-16 (Homebrew GCC 16.2.0) 16.2.0 CFLAGS=
ACCOUNTING scenarios=90 evaluations=212 differences=0
GENERATED valid=3584 invalid=512 differences=0
COVERAGE required_zero=0
AM_ACCOUNTING alternatives=170 semantic_kills=169 not_expressed=1
MUTANTS ids=91 alternatives=ALL product=11 survived=0 invalid=0 not_expressed=1
HOSTILE streams=64 evaluations=20640 source_chunks=1,2,3,64 permutations=64 reverse_windows=64 differences=0
RESOURCE_TOTAL witnesses=6 injections=11170 malformed_feeds=6 short_reads=PASS
RESOURCE PASS
SCALE_COUNTERS PASS
SELF_TEST PASS
WALL_CLOCK seconds=162.190 load_average=11.37 9.40 9.26
```

The sole unexpressed alternative (not a survivor or infrastructure kill):

```text
M61.delivery-order NOT_EXPRESSED: The adapter supplies S-resolved lifetime records and W observations. It has no physical delivery positions; its cursor ordinals are canonical within a lifetime. P3 does not assign raw records across lifetime groups. A delivery-order assignment mutant belongs to S; an upstream admission failure would not be an accounting kill. M61.combine-cumulative-lifetimes separately tests P3 isolation.
```

All generated coverage counts below come from the 4,096-stream corpus only.
Clang and GCC counts agree exactly. Frozen counts are diagnostic, never added.
The long corpus is additional evidence, not the source of these default gates.

| Generated result feature | Count |
|---|---:|
| cause:end_bounded | 7,621 |
| cause:end_unobserved | 11,386 |
| cause:open_at_stop | 1,094 |
| cause:ownership_conflict | 66,037 |
| cause:start_unknown | 13,363 |
| class:named_wait | 11,282 |
| class:outside_wait | 24,329 |
| class:ownership_not_established | 29,860 |
| class:unclassified_kernel_call | 4,782 |
| class:uncovered | 23,252 |
| count:completed_waits | 141,104 |
| count:ends_not_observed | 168,553 |
| count:open_at_stop | 3,224 |
| count:point_events | 33,514 |
| count:unattributed_completions | 113,497 |
| count:unclassified_calls | 124,632 |
| points_without_occupation | 13,510 |
| qualification:AFTER_STORE_DURING_ADDRESS_LOSS | 17,019 |
| qualification:CALL_OVERLAP | 46,860 |
| qualification:EVIDENCE_AFTER_BOUNDARY | 1,811 |
| qualification:OFFCPU_EXCEEDS_SEGMENT | 29,919 |
| qualification:SNAPSHOT_CONFLICT | 13,571 |
| qualification:STORE_CALL_OVERLAP | 46,483 |
| qualification:TOTAL_REGRESSION | 19,863 |
| reason:MISSING_SNAPSHOT | 61,651 |
| reason:MISSING_WAKE | 97,656 |
| reason:MISSING_WAKE_COUNTER | 32,020 |
| reason:MULTIPLE_WAKE_COUNTERS | 64,996 |
| reason:OFFCPU_EXCEEDS_SEGMENT | 59,342 |
| reason:OWNERSHIP_NOT_ESTABLISHED | 129,361 |
| reason:SNAPSHOT_CONFLICT | 49,780 |
| reason:TOTAL_REGRESSION | 54,112 |
| reason:UNCOVERED | 23,252 |
| reason:WINDOW_CUT | 9,661 |
| retained_zero_rows | 121,387 |
| split:empty | 331,932 |
| split:full | 3,754 |
| split:none | 187,248 |
| split:partial | 2,004 |
| wake:absent | 1,782 |
| wake:multiple | 3,564 |
| wake:positive | 1,785 |
| wake:zero | 3,592 |
| zero_duration_completions | 6,941 |

Measured default-build scale counters, with both specification and tighter
bounds (same deterministic counts under both sanitizers/compilers):

```text
SCALE shape=calls N=100000 O=100000 P=100000 R=0 Z=900007 comparisons=42147148/729602432 tight=63220722 provenance=100000/1600000 query=600012/2700021 peak=71376120 seconds=0.655
SCALE shape=calls N=1000000 O=1000000 P=1000000 R=0 Z=9000007 comparisons=489688481/8448002816 tight=734532721 provenance=1000000/16000000 query=6000012/27000021 peak=570498296 seconds=7.324
SCALE shape=same_store N=100000 O=1 P=99999 R=0 Z=300010 comparisons=20255259/460802304 tight=30382888 provenance=99999/800000 query=200014/900030 peak=46243248 seconds=0.189
SCALE shape=same_store N=1000000 O=1 P=999999 R=0 Z=3000010 comparisons=238590230/5376002688 tight=357885345 provenance=999999/8000000 query=2000014/9000030 peak=369204656 seconds=2.087
SCALE shape=words N=100000 O=100000 P=100000 R=0 Z=1000006 comparisons=52410041/729602432 tight=78615061 provenance=100000/1600000 query=800010/3000018 peak=71376120 seconds=0.810
SCALE shape=words N=1000000 O=1000000 P=1000000 R=0 Z=10000006 comparisons=614970660/8448002816 tight=922455990 provenance=1000000/16000000 query=8000010/30000018 peak=570498296 seconds=8.103
SCALE shape=masks_snapshots N=100000 O=25000 P=25000 R=0 Z=500007 comparisons=26294629/345602304 tight=39441943 provenance=25000/400000 query=350012/1500021 peak=47029712 seconds=0.262
SCALE shape=masks_snapshots N=1000000 O=250000 P=250000 R=0 Z=5000007 comparisons=309791682/4032002688 tight=464687523 provenance=250000/4000000 query=3500012/15000021 peak=417406200 seconds=3.391
```

Standalone self-test, exit **0** (after reusing the actual differential collector
for the generated-class removal control):

```sh
python3 -B tests/test_pipeline_p3.py --self-test
```

```text
LOAD_AVERAGE 8.25 8.77 9.02
COMPILER Apple clang version 17.0.0 (clang-1700.0.13.5) CFLAGS=
ACCOUNTING scenarios=90 evaluations=212 differences=0
CONTROL_DIAGNOSTIC generated-class-removal status=1 missing generated result-derived coverage: ["class:unclassified_kernel_call","class:uncovered","cause:open_at_stop","reason:UNCOVERED","reason:SNAPSHOT_CONFLICT","reason:TOTAL_REGRESSION","reason:MISSING_WAKE_COUNTER","qualification:SNAPSHOT_CONFLICT","qualification:TOTAL_REGRESSION","count:point_events","count:open_at_stop","zero_duration_completions","points_without_occupation"]
CONTROL generated-class-removal exit=1 PASS
CONTROL_DIAGNOSTIC join-reset status=1 scale comparison/index bound shape=calls N=100000 SCALE_COUNTER_LIMIT comparisons=63220723 bound=63220722
CONTROL join-reset exit=1 PASS
SELF_TEST PASS
WALL_CLOCK seconds=11.625 load_average=8.05 8.71 8.99
```

Old/new evidence, run **once**, exit **0**. It builds
`git show b102cb19:src/core/pure_accounting.c` with the current driver in a
temporary directory under clang, along with a current clang build. It compares
all frozen inputs, every generated class/stream and all 64 hostile histories.
Only A objects and preparation records are preservation evidence; internal
instrumentation statistics intentionally differ and never serve as truth.

```sh
python3 -B tests/test_pipeline_p3.py --old-against-new --seed 202612023 --generated 4096
```

```text
LOAD_AVERAGE 9.13 7.03 9.35
OLD_NEW frozen_streams=90 evaluations=212 differences=0
OLD_NEW streams=4250 evaluations=17565 prepared_items=4478272 generated=4096 hostile=64 complete_object_differences=0 representation_differences=0 compiler=clang seconds=233.347
```

Unchanged independent reference command, exit **0**:

```sh
python3 -I contracts/pure-accounting-v1/reference/run_all.py
```

```text
90-first-store-before-loss: PASS (3 evaluations)
90/90 scenarios; 212/212 evaluation result objects equal expected.json
```

After the full runs, M75 was made a separate adjacency-iterator recipe
from X05's backward search, and the registry gained its duplicate-recipe guard.
The final complete mutant-only replay (same immutable references and full typed
objects), exit **0**, was:

```sh
env CFLAGS='-fsanitize=address,undefined -fno-omit-frame-pointer' python3 -B tests/test_pipeline_p3.py --mutants-only
```

```text
COMPILER Apple clang version 17.0.0 (clang-1700.0.13.5) CFLAGS=-fsanitize=address,undefined -fno-omit-frame-pointer
M75.skip-conflicted-adjacency KILLED witness=75 assertion=qualifications
AM_ACCOUNTING alternatives=170 semantic_kills=169 not_expressed=1
MUTANTS ids=91 alternatives=ALL product=11 survived=0 invalid=0 not_expressed=1
WALL_CLOCK seconds=54.351 load_average=7.75 6.83 7.70
```

The revised M75 was also built and executed in isolation under GCC with both
sanitizers and the same mutation-decision function, exit 0:
`M75.skip-conflicted-adjacency KILLED witness=75 assertion=qualifications`.
The standalone self-test above exercises the final shared generated-coverage
collector. Changes after the full-run receipts concern those test controls,
M75's temporary computational copy and documentation; product results are
unchanged.

### Long evidence, exit 0

The command was invoked **once** and completed successfully, including both
full large stateless-reference comparisons and the final self-test:

```sh
python3 -B tests/test_pipeline_p3.py --long --seed 202612023 --generated 65536
```

```text
LOAD_AVERAGE 9.12 9.01 9.12
COMPILER Apple clang version 17.0.0 (clang-1700.0.13.5) CFLAGS=
ACCOUNTING scenarios=90 evaluations=212 differences=0
GENERATED valid=57344 invalid=8192 differences=0
GENERATED total=65536 differences=0
COVERAGE required_zero=0
AM_ACCOUNTING alternatives=170 semantic_kills=169 not_expressed=1
MUTANTS ids=91 alternatives=ALL product=11 survived=0 invalid=0 not_expressed=1
HOSTILE streams=64 evaluations=20640 source_chunks=1,2,3,64 permutations=64 reverse_windows=64 differences=0
RESOURCE_TOTAL witnesses=6 injections=11170 malformed_feeds=6 short_reads=PASS
RESOURCE PASS
SCALE_COUNTERS PASS
LARGE_REFERENCE shape=same_store N=200000 complete_objects=1 differences=0 seconds=2585.461
LARGE_REFERENCE shape=same_store N=400000 complete_objects=1 differences=0 seconds=7805.798
LARGE_REFERENCE complete_objects=2 differences=0
SELF_TEST PASS
WALL_CLOCK seconds=11252.623 load_average=4.85 4.53 4.56
```

Additional native scale sizes, measured values beside their bounds:

```text
SCALE shape=calls N=200000 O=200000 P=200000 R=0 Z=1800007 comparisons=88469805/1536002560 tight=132704707 provenance=200000/3200000 query=1200012/5400021 peak=142679000 seconds=0.726
SCALE shape=calls N=400000 O=400000 P=400000 R=0 Z=3600007 comparisons=185387792/3225602688 tight=278081688 provenance=400000/6400000 query=2400012/10800021 peak=285285336 seconds=1.449
SCALE shape=same_store N=200000 O=1 P=199999 R=0 Z=600010 comparisons=42716141/972802432 tight=64074211 provenance=199999/1600000 query=400014/1800030 peak=92380400 seconds=0.257
SCALE shape=same_store N=400000 O=1 P=399999 R=0 Z=1200010 comparisons=89853678/2048002560 tight=134780517 provenance=399999/3200000 query=800014/3600030 peak=184655088 seconds=0.555
SCALE shape=words N=200000 O=200000 P=200000 R=0 Z=2000006 comparisons=110399350/1536002560 tight=165599025 provenance=200000/3200000 query=1600010/6000018 peak=142679000 seconds=1.027
SCALE shape=words N=400000 O=400000 P=400000 R=0 Z=4000006 comparisons=232047299/3225602688 tight=348070948 provenance=400000/6400000 query=3200010/12000018 peak=285285336 seconds=2.130
SCALE shape=masks_snapshots N=200000 O=50000 P=50000 R=0 Z=1000007 comparisons=55444542/729602432 tight=83166813 provenance=50000/800000 query=700012/3000021 peak=93953272 seconds=0.399
SCALE shape=masks_snapshots N=400000 O=100000 P=100000 R=0 Z=2000007 comparisons=116617461/1536002560 tight=174926191 provenance=100000/1600000 query=1400012/6000021 peak=187800824 seconds=0.832
```

The immutable accounting reference's after-store qualification scans every
record for each unflagged kind-1 record, even on a no-address-loss store stream.
The two unchanged shapes therefore required 40 billion and 160 billion such
record checks. The oracle and input shapes were not edited to avoid that cost.
The complete 200,000-record comparison took 2,585.461 s; 400,000 took
7,805.798 s. These are full reference-chain elapsed times, not product query
timings. Both complete objects matched. Load samples during this stage reached
80.30 and later returned below 12. No tolerance, retry or timing assertion was
introduced.


### Final scope and hand-back

Items 1–9 are complete, with the explicitly reported M61.delivery-order
alternative outside this adapter's resolved-lifetime boundary. All other
contract alternatives and all product mutants were killed; no alternative is
silently treated as equivalent. Product results and the public header are
preserved. The final commit message is in `.codex-commit-msg` for the wrapper.

Commands from the repository root, exit **0**:

```sh
git diff b102cb19 -- src/core/pure_accounting.h | wc -l
# 0
git diff --check
# no output
git status --short
```

```text
 M src/core/pure_accounting.c
 M tests/pipeline_p3/README.md
 M tests/pipeline_p3/adapter.c
 M tests/pipeline_p3/cases.py
 M tests/pipeline_p3/driver.c
 M tests/pipeline_p3/mutants.py
 M tests/test_pipeline_p3.py
```

Correction rounds: **1** (P3 round 2 overall). Remote gate hours: **0**.
Token use was not recorded. Verification completed at 2026-12-03T07:16:36.978206+00:00;
actual elapsed minutes: **227.183**, within the 300-minute limit.
The earlier full-run failure and subsequent test-control refinements are recorded
above. Scratch scripts and binaries were removed; temporary evidence logs are
removed after these receipts are saved. No PR or push was performed.


## Integration scheduling

The product manifest is shared by unit and `--all` modes. Scale checks run as a
product stage. Mutants and harness controls run sequentially after product stages
in `--all` only; no self-test subprocess arm overlaps the compiler/oracle pools.
The oracle pool uses spawn. No accounting rule or gate bound changed.

## Integration round 2 measurements (2026-12-03)

Ten-core Mac; Python 3.11.7. Unit commands used CFLAGS unset, with CC unset
(`cc`, Apple clang 17) and then `CC=/opt/homebrew/bin/gcc-16`. The full
qualification used CC unset and
`CFLAGS=' -fsanitize=address,undefined -fno-omit-frame-pointer'`.
Load is the one-minute average at command completion; these are loaded timings,
not idle estimates. Every row exited 0.

| Command | Seconds | Load average |
|---|---:|---:|
| `PYENV_VERSION=3.11.7 python3 -B tests/test_pipeline_p3.py` (cc unit) | 141.893 | 9.676 |
| `PYENV_VERSION=3.11.7 python3 -B tests/test_pipeline_p3.py` (gcc-16 unit) | 194.146 | 10.632 |
| `PYENV_VERSION=3.11.7 python3 -B tests/test_pipeline_p3.py --all --seed 202612023 --generated 4096` (core_cflags) | 359.511 | 13.077 |

Both unit runs ended with `MODE=unit MUTANTS=NOT_RUN SELF_TEST=NOT_RUN`.
The full run ended with `MODE=all MUTANTS=180/180 SELF_TEST=PASS`.
Mutant kills before/current: 180/180; self-test controls before/current:
19/19. Mutation recipes are byte-identical to `5a85fa3e`.
