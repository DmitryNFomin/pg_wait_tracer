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
| `--product-edits --controls` | The separate eighteen-product inventory, including full scale/resource controls. New native-field, window-subtraction and publication/heap-charge faults run through the same C driver and independent baseline. A complete inventory line prints only after all eighteen controls finish. |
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
| [W R06](../../src/core/pure_life.c#L5149) | resume_record; shared W retained call descriptor | `zero-call-is-point` |
| [W R07](../../src/core/pure_life.c#L5110) | retain_failures and invalidate_failure_call; full multiplicities and old users | `retain-unique-failure-after-second-user` |
| [W R08](../../src/core/pure_life.c#L1811) | retain_reads and raw 62/63 supports; original first-store anchors | `discard-raw-read-anchor` |
| [W R09](../../src/core/pure_life.c#L4964) | resume_record and narrow_continuation; bounded ends stay unobserved | `tighten-bounded-end-to-entry` |
| [W R10](../../src/core/pure_life.c#L1720) | actual_finish B and waits_emit; actual stop never supplies an observed return | `stop-is-observed-return` |
| [W R11](../../src/core/pure_life.c#L1764) | retain_sequence and retained pending_episode identity | `forget-retained-episode-identity` |
| [W R12](../../src/core/pure_life.c#L4954) | annotate_observation; retained pending id, armed state and source tree | `discard-retry-source` |
| [W R13](../../src/core/pure_life.c#L1759) | record_transparent and nearest nontransparent predecessor/retry_target | `ignore-transparent-predecessor` |
| [W R14](../../src/core/pure_life.c#L4964) | narrow_continuation and deferred last_two positive-sequence records | `approximate-continuation-word` |
| [W R15](../../src/core/pure_life.c#L5034) | resume_store; latest eligible read agreement/barriers and unbounded-age anchor sources | `discard-first-store-anchor` |
| [W R16](../../src/core/pure_life.c#L5011) | close_store; complete pending support; every new kind 61 still requires B | `discard-closing-store-source` |
| [W R17](../../src/core/pure_life.c#L4973) | interrupt_fragment and interruption_root; ordinary exits resume, conflicted-store dependencies use W R19 B | `ignore-exit-interruption` |
| [W R18](../../src/core/pure_life.c#L5333) | kind61 B; includes the whole fragment closed by a store at old h and cells below h | `skip-kind61-batch-dependency` |
| [W R19](../../src/core/pure_life.c#L5364) | preflight original support/active-store conflicts B; includes raw 62/63 first-store anchor membership | `ignore-open-store-overlap` |
| [W R20](../../src/core/pure_life.c#L5364) | preflight overlap/loss B; symmetric qualification comes from the complete B output | `omit-symmetric-overlap-qualification` |
| [W R21](../../src/core/pure_life.c#L5149) | resume_record and cow_resume kind effects; kind 67 reaches A without a W observation | `ignore-accounting-only-67` |
| [W R22](../../src/core/pure_life.c#L2138) | pgwt_life_resume stop/context movement; actual finish B | `freeze-silent-stop-view` |
| [A R05](../../src/core/pure_life.c#L3328) | cow_item LIFE metadata and native envelope/view extension | `freeze-envelope-end` |
| [A R06](../../src/core/pure_life.c#L2626) | pgwt_life_project/live_project and shared A envelope/window geometry | `discard-exterior-query-duration` |
| [A R07](../../src/core/pure_life.c#L5527) | cow_resume support/count replacement and original kind-67 predecessor | `forget-67-predecessor-support` |
| [A R08](../../src/core/pure_life.c#L5527) | pending mask tree, original extents and eligible-store closure; kind61 B | `keep-hook4-mask-open-after-store` |
| [A R09](../../src/core/pure_life.c#L5527) | cow_resume lowers start to the complete changed support; shared retained region sweep | `repartition-only-suffix-of-changed-support` |
| [A R10](../../src/core/pure_life.c#L2161) | O1_only_old_h B, transient live_next h split, no retained evidence boundary at an O1-only old h | `retain-old-h-evidence-boundary` |
| [A R11](../../src/core/pure_life.c#L4788) | cow_snapshot and direct_record; all distinct pairs retained, including conflicts at h | `deduplicate-snapshot-by-stamp` |
| [A R12](../../src/core/pure_life.c#L2626) | query wake/cursor context and original endpoint arithmetic; actual finish B | `lose-wake-context` |
| [A R13](../../src/core/pure_life.c#L4788) | previous_pair/last_pair, cow_pair_bits and lifetime qualification counts | `forget-conflicted-adjacency` |
| [A R14](../../src/core/pure_life.c#L2508) | whole segments, live_next O1/O2/O4 and life_advance_split crossed-Sc band | `lose-Sc-band-update` |
| [A R15](../../src/core/pure_life.c#L5481) | cow_advance_live and paired original-evidence contribution adjustments; nullable aggregate rendering | `omit-new-aggregate-contributions` |
| [A R16](../../src/core/pure_life.c#L2282) | range_rewind/range_next and replay_range dependency closure; crossing segments fetched whole | `omit-crossing-query-segment` |
| [A R17](../../src/core/pure_life.c#L4840) | cow_count_masks; strict half-open mask intersections, including empty support | `ignore-original-mask-for-completion` |
| [A R18](../../src/core/pure_life.c#L5149) | retained W point/triple recognition and shared retained-observation count reducer | `discard-point_events` |
| [A R19](../../src/core/pure_life.c#L5149) | shared retained-observation unclassified completion reducer | `discard-unclassified_calls` |
| [A R20](../../src/core/pure_life.c#L5454) | cow_interruption plus exit/barrier disposition; synthetic open counts remain excluded from live figures | `move-interruption-disposition-to-current-stop` |
| [A R21](../../src/core/pure_life.c#L2594) | half-open selection, t<=b, strict t<h finality and closed-lifetime exemption | `include-count-at-h-in-final` |
| [A R22](../../src/core/pure_life.c#L4741) | cow_publish_quals, original snapshots/adjacency and full replacement after B | `retain-stale-qualification-catalog` |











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
