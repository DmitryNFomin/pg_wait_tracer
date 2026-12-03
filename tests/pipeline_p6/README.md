# P6 retained lifetimes — PARTIAL continuation of round 1

The continuation implements accounting record append with disk COW indexes and
shared reducers, complete retained failure matching, and bounded append routing
checks. It is still **PARTIAL**. The full `--all` and `--long` gates remain red.
The 35 frontier edits, all 18 product edits, feature-removal coverage for every
row, all scale/failure shapes and `OLD_NEW union=ALL` are not qualified.
Full A replay and the explicit full comparison audit exceed their separate
`3Z + 8P + 64` work budget; measured values below are an unmet gate.

The inherited README reported 14,848 B transitions out of 15,361. The expanded
continuation corpus has 15,532 transitions: 10,155 incremental and 5,377 B.
Every B transition has an independently derived departure; ordinary B is zero.
There are 555 byte-exact incremental continuations after complete B replacement.
These are scoped append results, not a `FRONTIER rows=35 uncovered=0` claim.

CONTROLLING SCOPE DECISION: Refs #1007, comment 7245366437:
"Unseen PostgreSQL builds: ship pre-verified build-id tables".
All five live issue comments were pasted in the execution transcript. Comment
7357412213 authorizes Decision 4 and Decisions 5–7. Checkpoint publication,
selection, framing and the checkpoint-wide witness remain outside P6.

## Retained implementation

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
| `--step1 --generated 4096 --jobs 1` or `4` | All 95 W / 212 A anchors, complete prepared objects, range/repeated queries, generated histories and old/new original-API comparison. |
| `--append-diff --generated 4096 --jobs 1` or `4` | Sixteen classes, each 256 histories; complete retained/B/independent W/A, all boundary ±1/exterior windows, live summaries/segments, refresh, preservation/direct diagnostics, routing/work gates, finish and continuation after B. |
| `--append-diff --controls` | One ordinary append forced to B must fail APPEND_ROUTE; nearest-failure matching must lose the intended old association after a second user; wrong F-count finality must alter only point-event F counts at t=h, with a feature-removal control. Successful complete objects and the intended difference are required before classifying a kill. |
| `--a-scale --controls` | 100k/1M calls, one append, complete batch and independent live answers, fixed-window project/range equality and visit bounds, flat resident/candidate peak, cached refresh, changed-block comparison and full-scan/repeated-work controls. Explicit full replay/audit cost is reported separately as UNQUALIFIED. |
| `--sc-scale --controls` | After a real accounting append, Sc moves from 100 to 102 across only ancient `[99,101)`; complete fresh-B and independent geometry, d=0/t=1 work gate, whole-prefix control and lost-Sc-advance semantic control with input removal. |
| `--failure-scale --controls` | 100k/1M records in distinct failure groups with fixed live matching degree; exact changed-old-object footprint checked independently at 100 records; complete W, fresh-B windows and independent live geometry; d=1/t=5 and flat-memory gates, whole-prefix control. |
| `--old-new-append --generated 4096 --jobs 1` or `4` | Every canonical append prefix and its full boundary-window set through the four original APIs at the original baseline and current source; 19,628 byte-preserving fixtures. This is APPEND_PREFIXES, not union=ALL. |
| `--closure-scale --controls` | 100k/1M same-stamp same-word sources, one hook-4 closure; complete representation, original ordered provenance and both live windows equal B; independent complete live geometry; d=1/t=6 work and flat-memory gates, whole-prefix control. |
| `--step2 --controls` | 100k/1M base project/range and unchanged/W-advanced caches; full-scan and full-history-summary edits must execute numerically unchanged and fail resource gates. |
| `--w-scale --controls` | 100k/1M same-word W provenance, bounded append, complete replay and flat memory; repeated prefix, resident-index and null-waits-sink traversal controls. Both base and incremental null-sink calls require zero observation/provenance work. Independent batch-oracle loops in the replay sink are excluded from candidate work. |
| `--io-resources --limit-diagnostic` | Every reached file operation in fourteen B/resume/project/range/close/compare phases, including hook-4 closure and range replay; new A append/query allocations, delta callbacks, JSON and sink failures; exact fit/one-under and wide offsets. This is a witness matrix, not every required shape's failure matrix. |
| `--resource-foundation` | Existing four rebuilding/querying allocation/callback witnesses with exact fit and cleanup. |
| `--range-evidence --controls` | Complete range items and ancient raw-anchor evidence at ordinary and 41-bit ordinals; lost-anchor link control. |
| `--compare --w-resume --life-context` | Pinned local diagnostics, W/store schedules and empty-delta W/Sc movement, with complete independent/B equality. |
| `--rig-rebuild --rig-stream` | All 25 P0 classes / 19 pinned witnesses through real C W/A; actual 1/7/64/4096 byte chunks. Candidate transport retains source bytes and rebuilds numerical roots; it is not incremental coordinator qualification. |
| `--live --live-all-windows` | All available external windows, complete independent live summaries/segments and warm-cache checks. |
| `--self-test` | Shared production kill-decision and exact typed-comparator controls reject survivors, crashes, refusals, unreached/wrong-request and unrelated differences. |

## Recorded continuation results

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

Full replay/audit **does not** meet its separate budget, even after replacing
repeated searches with ordered walks:

| Cost | 100k measured / bound | 1M measured / bound |
|---|---:|---:|
| Base full A replay | 6,211,162 / 3,500,085 | 62,111,082 / 35,000,085 |
| COW full A replay | 10,127,466 / 3,500,120 | 101,300,702 / 35,000,120 |
| Full comparison audit | 11,832,565 / 7,000,141 | 118,317,939 / 70,000,141 |

No replay/audit budget is enlarged, and no full qualification PASS is printed.
The large append, range, cached-refresh, Sc and closure gates have their own
specified footprints and detecting controls.

## Incremental versus B evidence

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

`L` is `src/core/pure_life.c`, `A` is `src/core/pure_accounting.c`.
The table identifies the implementation or explicit B route, not a completed
35-edit qualification. The four original evaluators retain their signatures and
complete semantic results; the header diff against `7b2b4983` is additions only.

| Row | Serving code / departure |
|---|---|
| W R06 | L:4883 `resume_record`; shared batch call descriptor in `pure_waits.c`. |
| W R07 | L:4844 `retain_failures`, old unique-association invalidation immediately above it. |
| W R08 | L:4844 matching groups; L:1657 latest reads; L:5248 original raw 62/63 supports. |
| W R09 | L:4883 bounded call descriptor and L:4698 exact continuation predicate. |
| W R10 | L:1981 actual-finish B, complete `pgwt_waits_machine_rebuild`. |
| W R11 | L:1610 pending/armed episode control; L:4883 unknown-word/ownership checks. |
| W R12 | L:4688 annotations and persistent source insertions. |
| W R13 | L:1610 nearest nontransparent predecessor and retry target. |
| W R14 | L:4698 exact triple; L:4883 deferred point/annotation replacement. |
| W R15 | L:1657 latest-read groups; L:4768 first-store anchoring; resume preflight overlap B. |
| W R16 | L:4745 complete fragment closure; every kind 61 requests B in resume preflight. |
| W R17 | L:4707 barrier/exit disposition, retained interruption root; L:1981 silent context. |
| W R18 | Resume preflight and equal-stamp barrier preparation; every new kind 61 takes B. |
| W R19 | Resume preflight tests original call/store support intersections; overlap B; L:2645 original anchor links. |
| W R20 | Resume preflight call/call/loss tests on original supports; overlap B. |
| W R21 | L:4883 kind effects; L:1657 read barriers; L:5248 accounting-only 67. |
| W R22 | L:1981 W movement; actual finish B; synthetic stop creates no observed return. |
| A R05 | L:5248 envelope and b; LIFE reads bind the current cut. |
| A R06 | A:1582 complete coverage reconstruction; range/LIFE context stays separate from evidence. |
| A R07 | A retained-observation reducer; L:5248 W support/count changes and 67 predecessor; L:2645 original anchors. |
| A R08 | L:5248 pending-mask index and original masks; equal-stamp eligible stores close hook-4 masks; kind 61 B. |
| A R09 | L:4589 shared batch partition sweep on changed whole evidence. |
| A R10 | L:1981 genuine-boundary test versus O1-only old-h B; L:2213 transient h split/finality. |
| A R11 | L:4558 all distinct snapshot pairs; direct raw/horizon-pair diagnostics use indexed membership. |
| A R12 | Supplied wake context and A:1582 checked rendering; actual run finish uses B. |
| A R13 | L:4519 adjacency arithmetic; L:4558 retained previous/conflicted groups and qualification counts. |
| A R14 | L:2213 whole evidence and O1/O2/O4; L:2352 crossed Sc band; A:1253 direct clipping. |
| A R15 | A:1388 COW clone, A:1426 paired adjustments, A:1438 reclip, A:1582 nullable rendering; L:5202 generation update. |
| A R16 | L:2147 numerical range; public range dependency closure and original metadata locators. |
| A R17 | L:4578 original-mask classification; L:5248 support/count replacement before finality. |
| A R18 | L:4883 deferred W point/triple; shared retained-observation count reducer. |
| A R19 | Shared retained-observation reducer emits unclassified completion at its end. |
| A R20 | L:4707/L:5175 retained interruption and bounded disposition; synthetic open counts remain excluded from live figures. |
| A R21 | L:2147 half-open selection / t<=b; L:2213 strict t<h and exit exemption; A:1253 row/lifetime count bins. |
| A R22 | L:4479 complete qualification catalog, L:4558 adjacency, L:5248 replacement; explicit kind-61/overlap/old-h departures B. |

## Completed command evidence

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

## Still required for round-1 Done

1. Qualify every corrected frontier row with normal/exception result evidence,
   input-removal controls and all 35 meaningful frontier edits. Requalify all
   contract alternatives on the retained paths and finish all 18 specified
   product edits; the legacy batch runs and additional routing/comparison
   controls do not substitute for that inventory.
2. Meet the unchanged `3Z+8P+64` full A replay/full comparison audit budget.
   Finish all other shape/resource/descriptor gates, including nonempty prunable intervals, masks/snapshots, catalog growth,
   O1-only replacement, repeated store-loss B, and failure injection for each
   required shape. The completed Sc, distinct failure-group and long-provenance closure
   shapes cover only their stated footprints.
3. Run `OLD_NEW union=ALL`, full compiler/jobs identity and the complete long
   corpus. The real-engine P0 transport currently has explicit rebuild scope.
4. Obtain passing `--all --round 1 --seed 202612026 --generated 4096 --jobs 4`
   and jobs 1 for both compilers, and `--long --round 1 --seed 202612026
   --generated 65536`. Until all the above is implemented these exit 1 before
   a corpus; no full `FRONTIER_MUTANTS`, `PRODUCT_MUTANTS`, `SCALE_COUNTERS`,
   `RESOURCE` or `OLD_NEW union=ALL` PASS is claimed.


## Final attempts and tree checks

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
The final short status contains only the ten owned files: the three core C
files; this README, adapter, cases, driver, mutants and rig; and
`tests/test_pipeline_p6.py`. No excluded file or expected answer was modified.
The generated repository bytecode cache was removed. The prescribed commit
message is in `.codex-commit-msg`; the wrapper performs the commit.
