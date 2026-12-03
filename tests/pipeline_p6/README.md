# P6 retained lifetime implementation — PARTIAL round 1

This tree is a coherent partial implementation, not a completed P6 gate.
`--all` and `--long` deliberately return 1 with a PARTIAL diagnostic.
Accounting record appends currently return `PGWT_LIFE_NEEDS_BATCH`; callers
replace the complete lifetime through `pgwt_life_rebuild`. Consequently the
required incrementally served 35-row frontier is not qualified. Do not interpret
semantic append equality, rebuild-only P0 coverage, or the scoped scale lines as
proof that the full round-1 requirements have passed.

CONTROLLING SCOPE DECISION: Refs #1007, comment 7245366437:
"Unseen PostgreSQL builds: ship pre-verified build-id tables".
The live issue comments were pasted in the execution transcript. The P6
authorization is comment 7357412213, Decision 4 and Decisions 5–7. Later
checkpoint-fsync/sites decisions do not expand this lifetime unit's scope;
its comparison still returns only preservation and the direct violating ordinal.

## Implementation

`pure_life.c` owns session-only native files. Raw records and original uint64
ordinals, complete W observations/provenance, complete A supports/masks/links,
boundaries, distinct snapshot pairs, fixed-width segment metadata, count keys,
row catalogs and qualifications remain on disk. Count key records are ordered by
`(stamp,category,word,id)`; stable IDs address the original complete metadata.
Segment keys are ordered by `(start,end,id)`. Each file has an explicitly charged
bounded page cache, with libc buffering disabled. No mapping or resident
per-record offset array is used. Pointer fields are erased before storage and
rebound only during callbacks. This is not restart storage.

B runs the unchanged W/A batch semantics under the supplied shared accountant,
reconstructs retained W control, and builds the indexes and cumulative/trailing
sufficient statistics. It replaces the entire lifetime. Failed candidates remain
null; trusted generations remain usable. Independent B roots own independent
files. Resumed generations refer directly to the original root, with counted
leases and immutable append-log roots, rather than chains of predecessor handles.
Generation manifests store scalar control, cuts and roots; numerical checkpoints
store row sums, final occupation, observed/final counts and reason multiplicities.

The W machine incrementally serves known ordered calls, points, retries, bounded
continuations and nonoverlapping store evolution. It keeps first-store identity,
latest/previous eligible read groups, read/loss barriers, pending episode state,
nearest predecessor, last two positive records and persistent provenance sets.
Every new kind 61, exceptional/unsupported outcome, raw-start disorder or strict
overlap takes B. Complete exceptional failure multiplicities are still resolved
by B; they are not claimed as an incremental implementation.

The A machine shares unchanged evidence for empty-delta W/b/Sc movement with fixed
h and exit. It virtualizes only synthetic trailing extents. Genuine finite ends
at the old stop take B. Rolling statistics remove leaving whole contributions,
replace clipped/crossing tail contributions, and update crossed Sc eligibility
bands. Intrinsic reasons, wake eligibility and as-of eligibility remain separate.
Empty refreshes reuse cached row statistics and do no evidence traversal.
New records, h changes, backwards context and dependencies beyond this route
return NEEDS_BATCH. Full A record-append COW indexes and reducers remain unfinished.

`pgwt_life_project` uses a numerical range cursor and preserves the complete A
window answer. Null W sinks do not traverse observations. Public range replay
also fetches original intersecting supports/masks, endpoint groups and referenced
observations/raw-anchor supports by indexed stable IDs. Full replay remains
lossless. `pgwt_life_live_project` emits exactly the six FigureLifetime summary
fields and, when requested, the complete ordered Segment array. The private
accounting helpers reuse the existing checked four-limb arithmetic.

Local comparison checks identity, direct raw-start/horizon-pair failures, final
partition cells, counts, endpoint/duration facts, closed annotations and published
scheduler segments. It returns no preservation-witness heuristic. A proved shared
unchanged-input shortcut has a private full-scan audit entry for qualification.
General changed-block comparison and its full resource qualification remain open.

## Qualification selections

Use Python 3.11 and both compilers with
`-std=c11 -Wall -Wextra -Werror -pedantic` and address/undefined sanitizers.
`CC=cc` selects Apple clang; the other compiler is the machine's gcc-16 executable.
No elapsed-time assertion is made. Every run prints elapsed seconds and load.
Builds and session files live in an external temporary directory and are removed.
Compilation has a 300-second infrastructure timeout; numerical comparisons have
no retry or tolerance.

The oracle selections require all five location arguments from the brief:
`--checkpoint-reference`, `--checkpoint-scenarios`, `--asof-reference`,
`--asof-answers`, and `--asof-scenarios`. Their values are never stored in this tree.
The following are independently selectable CLI flags:

| Selection | What it actually checks |
|---|---|
| `--step1 --generated 4096 --jobs 4` | All 95 W / 212 A anchors, complete prepared objects, repeated and ranged projection, and old/new rebuild equivalence. Jobs 1/4 use the same ordered corpus/hash. |
| `--append-diff --generated 4096 --jobs 4` | Seed 202612026; 256 histories in each of the sixteen specified append classes. After each canonical group, compare complete private W/A output with B and unchanged independent W/A references, all boundary ±1/exterior windows, live summaries/segments and local diagnostics. Includes actual finish. Most record updates currently use B. |
| `--w-resume` | P0 witnesses plus store/read/loss schedules, original and >2^32 ordinals, complete W equality after each transition and continued operation after B. |
| `--life-context` | W and Sc movement with no records, complete A equality with fresh B, independent live figures, predecessor close, and normal/full-audit comparison consistency. |
| `--compare` | Pinned local preservation/direct-ordinal witnesses and the additional rulings, without the contested witness sentence. |
| `--range-evidence --controls` | Complete original range items and ancient raw-anchor supports outside the window, at ordinary and 41-bit ordinals; a real lost-anchor-link edit must execute successfully with unchanged numerical output and lose the intended complete support objects. This is a focused kind-62 witness, not full frontier coverage. |
| `--rig-rebuild` | P0 anchors, all 25 classes, 19 witnesses and 3,086 histories, with real C W/A outputs. This is explicitly rebuild scope. |
| `--rig-stream` | W/A reset/append/project/repeat/close byte transport, representative 25 classes and the 19 witnesses; chunks really split source bytes. This is not checkpoint framing or publication. |
| `--live --live-all-windows` | All available external scenario windows plus frontier inputs; complete numerical summaries/segments and zero evidence visits on cached refresh. Default `--live` selects endpoint/horizon windows. |
| `--step2 --controls` | 100k/1M fixed-window exactness, all owned visit/I/O counters, flat retained and trusted+candidate charges, cached summaries and a one-nanosecond W advance. Real full-scan and full-history-summary edits must fail their intended gates after successful identical numerical execution. |
| `--w-scale --controls` | 100k/1M same-word provenance, bounded append and full replay, complete object equality against unchanged W, flat memory; actual whole-prefix and resident-index edits must fail. |
| `--resource-foundation` | Every allocation and reached P3-adapter callback in four rebuilding/projecting witnesses, exact fit / one byte under, IO/cancellation and cleanup. |
| `--io-resources` | Every reached create/open/seek/read/write/flush/close/remove in eight B/resume/project/range/close/provenance phases; cleanup and byte-identical trusted representation/live summary after each failure. Also real sparse offsets above 2^32. |
| `--limit-diagnostic` | Exact fit succeeds; one byte under returns LIMIT with no figures and zero remaining charge. The diagnostic captures used/requested bytes at allocation failure, before cleanup. |
| `--self-test` | The production typed comparator and shared counter-kill decision reject survivor/crash/upstream/unreached/unrelated/wrong-request outcomes. |

P0 numerical candidate code imports no evaluator or answer module. It retains
source bytes only and calls the real C engine. Ordinary multi-lifetime transport
joins the lifetime arrays emitted by `pgwt_life_project`; it does not calculate
figures in Python. Reference trees are pinned/read-only and isolated between
sequential selections. The P3 representation checker is reused unchanged after
independent S identity assignment and lifetime selection.

## Recorded evidence

The complete tool transcripts contain compiler, command, status, timing and load.
Core completed result lines include:

- `LIFE anchors_W=95 anchors_A=212 differences=0`.
- `LIFE_REBUILD histories=4096 differences=0 hash=84f22e4b318b51e9c7d17f03c853a0c78ac625ae98a7e2e3485fdc42d72b8286`.
- `OLD_NEW union=STEP1 fixtures=4281 differences=0 hash=c426990b3fb7bb18f5af406a37fb3e6b12b1102bff1ec878258eefb38bcdba8f` (both compilers, jobs 1 and 4).
- `APPEND_BATCH histories=4096 transitions=15361 differences=0 hash=068f0aae09a57f84b775b897fa66b3278f1217c319a8e1de72b8dddd8cad3a37`, routes `NEEDS_BATCH=14848 READY=513`, private-generation/B scope (clang jobs 4 and gcc jobs 1; each class has 256 histories).
- `RIG_REBUILD classes=25 fixed_loaded=19 histories=3086 responses=22205 derived_responses=15812 classes_with_numerics=25 candidate=REAL_WA differences=0 hash=3cf6808375569d16482e2d32724610b13821445394feab9ee98a7527fd4c1e0e`.
- `RIG_STREAM classes=25 fixed_loaded=19 responses=2290 candidate=REAL_WA differences=0 hash=d86d931702e51cb34df302700939c1a5bc84b75408156c83aaf480af8cda2e26 chunks=[1, 7, 64, 4096]`, byte-protocol/B scope.
- `LIVE_NUMERICS fixtures_loaded=606 malformed_skipped=1 queries=170690 differences=0 hash=aaa0a96a4fc6bd679ab3baf3800d002e71bb881097380d89b8b7a3ac667f7c0f`, rebuild/unchanged-resume scope.
- `LIFE_CONTEXT histories=3436 transitions=20616 routes={'READY': 20616} differences=0 hash=ef53827a5390cdf155ed4603d1a4b7ce18a4199e48c7d5c304fc7432ecb9e76d`.
- `RESOURCE_FOUNDATION witnesses=4 injections=26446 cleanup=PASS`.
- `IO_RESOURCE injections=4540 kinds=8 cleanup=PASS candidate_publication=none_on_failure`.
- `RANGE_EVIDENCE queries=16 ancient_supports=6 differences=0 hash=3def06da33b38effaec6c5aca68921df896eae74623852212bd31bee2885238c` (both compilers), with six intended complete-object mutant differences after successful numerical equality.
- Sparse metadata, index and source reads at byte offset `4295032832`, 41-bit original ordinals and UINT32_MAX source sequences passed with cleanup to zero under both compilers.
- `LIMIT_DIAGNOSTIC PASS limit=2586404 used=2520861 requested=65544 exact_fit=PASS one_under=LIMIT cleanup=0` (clang).
- The gcc diagnostic also passed: `limit=2588420 used=2522853 requested=65568`, exact fit OK, one under LIMIT, cleanup zero.
- Existing P2/P3 self-tests passed. Their preserved-batch mutation suites passed: W 96 IDs / 141 variants (138 killed, 3 documented not expressible); A 91 IDs / 170 alternatives (169 semantic kills, 1 not expressed), plus its 11 existing product edits. These are batch-path requalifications, not completed P6 retained-path mutation qualification.

Measured clang counters at fixed row/dependency cardinality:

| Gate / quantity | 100k | 1M | Bound |
|---|---:|---:|---|
| Numerical project work / data items | 1840 / 32 | 1992 / 32 | 7232 / 7424 |
| Public range work / data items | 8698 / 70 | 9912 / 70 | 15728 / 15920 |
| Cached cumulative / trailing summary work | 106 / 106 | 106 / 106 | 13056 / 15360; zero evidence/I/O visits |
| W advance + preservation shortcut work | 2648 | 2912 | 23936 / 28160 |
| Retained after B (bytes) | 1148914 | 1148914 | Equal at both n |
| Trusted + unchanged candidate (bytes / peak) | 1230986 / 1230986 | 1230986 / 1230986 | Equal at both n |
| Trusted + W-advanced candidate (bytes / peak) | 1404323 / 1404323 | 1404323 / 1404323 | Equal at both n |
| Same-word W append work | 593 | 679 | 6528 / 7680 |
| Same-word W complete replay work | 748718 | 7220550 | 800099 / 8000099 |
| Same-word W retained / peak (bytes) | 876006 / 877166 | 876006 / 877166 | Equal at both n |

Five implemented P6 product edits are killed at their intended evidence/resource gates
only after successful complete numerical equality: lost-anchor link, whole-prefix replay,
lifetime-sized resident index, full-scan range cursor, full-history cumulative
refresh. The remaining 13 product edits and 35 frontier edits are not qualified.
Some gcc builds hit the earlier 90-second infrastructure timeout under heavy
shared load; those attempts were not comparisons or kills. Successful reruns and
serialized qualification are identified in the tool transcript. No idle-machine
300-second full-gate timing is claimed.

Selected successful timings (seconds, with load start/end as 1/5/15-minute averages):

| Command selection | Compiler / jobs | Seconds | Load start | Load end |
|---|---|---:|---|---|
| `--step1 --generated 4096` | clang / 4 | 320.813 | 6.526 / 10.130 / 11.660 | 28.794 / 21.004 / 16.084 |
| `--step1 --generated 4096` | clang / 1 | 1239.793 | 10.235 / 7.170 / 7.938 | 10.127 / 26.446 / 26.229 |
| `--step1 --step2 --w-scale --io-resources --compare --rig-rebuild --w-resume --live --live-all-windows --life-context --append-diff --generated 4096` | gcc / 1 | 2417.828 | 35.505 / 29.827 / 18.504 | 13.912 / 14.361 / 15.048 |
| `--append-diff --generated 4096` | clang / 4 | 213.281 | 8.280 / 6.603 / 7.769 | 12.693 / 10.046 / 9.018 |
| `--live --live-all-windows` | clang | 124.428 | 7.317 / 11.378 / 11.641 | 17.653 / 13.728 / 12.507 |
| `--range-evidence --controls` | clang | 19.983 | 10.027 / 12.066 / 15.026 | 11.646 / 12.304 / 15.042 |
| `--range-evidence --controls` | gcc | 55.577 | 10.985 / 12.106 / 14.906 | 13.085 / 12.632 / 14.934 |
| `--resource-foundation` (final diagnostic-snapshot rerun) | clang | 451.721 | 16.875 / 13.554 / 15.130 | 10.665 / 13.036 / 14.441 |

Every row exited 0. Oracle selections used all five runtime location arguments,
seed 202612026 and round 1. Both compilers used the strict flags and sanitizers
listed above. See the exact commands and unrounded load values in the transcript.

Final required full-gate attempts: `--all --round 1 --seed 202612026
--generated 4096 --jobs 4` and `--jobs 1`, each compiler, all five reference
arguments, each exited **1** with `PARTIAL: full round-1 qualification is not
implemented; select the documented scoped checks.` The final `--long --round 1
--seed 202612026 --generated 65536` attempt also exited **1**. Each stopped
before running a corpus, with internal elapsed `0.000` seconds and load
`10.73779296875 / 12.7919921875 / 14.29541015625`. These are explicit unmet
gates, not successful qualification or matching full-gate hashes. Implementation
stopped at that failed gate, before the 300-minute limit.

## Corrected frontier routing inventory (35 rows)

Line references below are implementation locations, not claims that a row's
required normal/exception/feature-removal gates passed. `L` is
`src/core/pure_life.c`; `A` is `src/core/pure_accounting.c`. In every nonempty
accounting arrival the additional common B route is `L:1632` (delta inspection).
The table intentionally exposes the remaining fast-path gaps.

| Row | Serving code or explicit B route |
|---|---|
| W R06 | Known calls: `L:3020` resume_record; preflight/departures `L:3187`. A arrival still B. |
| W R07 | Exceptional calls/matching multiplicities use `L:3187` NEEDS_BATCH and `L:1392` complete rebuild. |
| W R08 | New raw 62/63 use `L:3187` B. Rebuilt latest-read groups/anchor provenance: `L:1321`, `L:1380`. |
| W R09 | Bounded known calls and retained pending control: `L:3020`; exceptional variants B at `L:3187`. |
| W R10 | Actual finish/stop outcome: `L:3187` B, reconstructed by `L:1392`. |
| W R11 | Pending episode/first identity: `L:1275`, `L:3020`, persistent replacement `L:2750`. |
| W R12 | Retry/timeout annotations: `L:3020`, `L:2885`, appendable sources `L:2848`. |
| W R13 | Nearest nontransparent predecessor and retry target: `L:1275`, `L:3020`. |
| W R14 | Last-two positive records and exact triple: `L:1275`, `L:2895`, `L:3020`. |
| W R15 | Raw first-store/read agreement and fragment evolution: `L:1321`, `L:2962`; overlap/dependency departures B at `L:3187`. |
| W R16 | Closing fragment: `L:2940`; every newly selected kind 61 B at `L:3187`, replacing via `L:1564`. |
| W R17 | Exit/barrier disposition: `L:2904`, `L:3020`; silent stop refresh at `L:3187`. |
| W R18 | Every kind 61 B at `L:3187`; eligible loss/barrier updates at `L:2904`; complete eligibility reconstructed by B. |
| W R19 | Strict active-store/call overlap and retained conflict checks B at `L:3187`; full original anchor evidence available at `L:2197`. |
| W R20 | Strict call/call and call/loss preflight B at `L:3187`; original support data rebuilt by `L:1498`. |
| W R21 | Kind effects/diagnostics: `L:3020`, read barriers `L:1321`; A-affecting 67 currently B through `L:1632`. |
| W R22 | Silent W movement `L:3187`; actual finish B there. No synthetic observed return. |
| A R05 | a/b metadata and silent b movement: `L:606`, `L:1632`; new evidence B at `L:1632`. |
| A R06 | Coverage intersections/exterior reconstruction: `A:1325`, with generation context `L:1955`. |
| A R07 | Original supports/anchor links: `L:1498`, `L:2197`, `L:2216`; changed supports/67 use B at `L:1632`. |
| A R08 | Original masks retained by B; open synthetic extents at `L:606`; every new record (including 61/closing store) B at `L:1632`. |
| A R09 | Shared last-tail extent `L:606`; changed support partition B at `L:1632`/`L:1498`. |
| A R10 | Genuine boundary roles retained; transient h split `L:1792`; every h change B at `L:1632` (includes O1-only old h). |
| A R11 | Distinct indexed snapshot groups `L:1775`; direct pair membership `L:2405`; new groups currently B. |
| A R12 | Query wake state remains supplied to unchanged A; live wake eligibility `A:1278`. Actual finish B. |
| A R13 | Full snapshot adjacency/qualifications rebuilt at `L:1498`; new snapshot groups currently B. |
| A R14 | Whole range segments `L:1712`, O1/O2 arithmetic `L:1792`, crossed Sc band `L:1923`, clipping `A:1042`. |
| A R15 | Per-row sufficient statistics `A:1042`, cloning/update `A:1165`/`A:1188`, nullable rendering `A:1289`; COW generation update `L:1955`. |
| A R16 | Indexed range cursor `L:1712`, ordinary project `L:2036`, complete public evidence exit `L:2255`. |
| A R17 | Original completion categories/masks rebuilt at `L:1498`; changed candidates B at `L:1632`; finality application `A:1042`. |
| A R18 | Point candidates rebuilt at `L:1498`; W deferred triple at `L:3020`; A incremental point updates remain B. |
| A R19 | Unclassified completion candidates rebuilt at `L:1498`, stamped selection `L:1712`; arrival currently B. |
| A R20 | Complete category replacement via `L:1564`; synthetic-stop count omitted from live figures at `A:1042`; stop-stamp replay at `L:606`. |
| A R21 | Half-open range and t<=b at `L:1712`; strict t<h / exit exception at `L:1792`; row/lifetime count bins at `A:1042`. |
| A R22 | Whole qualification catalog in B and every range; departures/new evidence B at `L:1632`; diagnostics compare complete evidence at `L:2738`. |

## Work remaining before round-1 Done

1. Incremental A record updates (COW stamp indexes, observations/support changes,
   row/catalog growth, snapshots/qualifications, counts and accumulator changes),
   plus unserved W failure/outcome matching cases. Preserve the current exact B,
   generation ownership, guards, four original APIs and complete outputs.
2. Full corrected-frontier result-derived normal/exception coverage and input
   removal controls; all 35 frontier edits and the remaining product edits;
   requalify every WM/AM alternative through the retained paths.
3. All remaining scale shapes and controls, general changed-block/full-audit work
   bounds, complete cursor/source/sink failure matrices, large capped-B refusal
   and recovery evidence, and full `OLD_NEW union=ALL`.
4. Full compiler/jobs-1/4 gate identity, the complete long command, and idle-host
   timing. The scoped evidence above does not discharge these unfinished gates.

Round 2's sequential external fallback, large finished path, 256 MiB replay and
replay tool remain excluded. No checkpoint-wide admission, publication or witness
policy is implemented here.
