# P4 round 3: batch stream normalization

`pure_normalize.{c,h}` implements S r3 through the reviewed external sorter.
The successful handle owns session-local files; it never retains source bytes
or calls the whole-buffer validator. Include `pure_waits.h` for cursor and
memory types, without linking the waits evaluator. This unit computes no waits,
accounting, checkpoint containers, durations, synthetic closes or derived words.

The eight owned files are the two production files, `test_pipeline_p4.py`, and
this directory's `driver.c`, `adapter.c`, `cases.py`, `mutants.py`, `README.md`.
Registration and other units' existing files are outside this unit.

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

The clean supplemental fixtures retain the original tiny-buffer configurations,
including the excluded-FIRST_FLAG prefix witness and its pinned checkpoint answer.
The product arm uses one child, scales use one, and the mutant shard uses at most
two. Self-test starts after both shards join and uses at most four children.
`--workers 1` or `--workers 2` changes scheduling only; witnesses, counts, answers
and ordered results are unchanged. Mutation candidates still omit sanitizer flags.


## Algorithm and ownership

1. Scan physical records, decode all eleven fields, collect local/run/terminal
   and opt-in faults, and spool selected unchanged records with source ordinals
   and physical offsets. One tagged sort orders exits by `(pid,ts,ordinal)` and
   text by `(kind,val,phase,ordinal)`. Stream each complete text key, preserving
   repeated messages. Store the first setting message per category on disk and
   compare later messages through charged block buffers; no message-sized RAM.
2. Sort process records by `(pid,raw ts,ordinal)` and merge-walk the sorted exit
   tape. A strict comparison advances exits, so every equal-raw-start group
   uses the same boundary. Check ambiguity, span bounds and exact exit/stop
   relationships with their available dependencies.
3. Sort annotated process records by the contract's complete canonical key.
   Stream records and a `(pid,lifetime)` catalog to disk, preserving every tie
   and duplicate. Track positive sequence extrema, adjacent duplicates, gaps,
   first flags and exit sequence. Only a lifetime with a decrease needs the
   exceptional sequence sort; it excludes nonadjacent duplicates before the
   final single prioritized refusal is selected. With at most two records,
   every duplicate is adjacent and the canonical pass already has exact gap
   and regression facts, so no exceptional allocation or reread is necessary.
   Other exceptional sorts use at most `count * (sizeof(entry)+8)` sort-buffer
   bytes, capped by the configured buffer. The exceptional pass advances a
   shared records-tape reader in catalog order. Consecutive regressing lifetimes
   reuse the prefetched block; intervening ordinary lifetimes skip within that
   block or discard it when their range extends beyond it. Each record range
   still supplies only that lifetime's records to its sequence sort.

The private host-format tapes are spool, exits, canonical records, lifetime
catalog, physical-order run records and text comparison bytes. Catalog entries
contain cursor ranges and actual optional exits. They are deleted on close;
there are no reusable indexes. Records retain all raw fields, uint64 ordinals
and physical offsets; on-disk records contain no pointers.

Every owned allocation uses the supplied `pgwt_waits_memory` alias. One charged
control block holds the session, copied directory/paths, six 65,536-byte file
buffers and a 4,096-byte reservation for fixed scalar workspace. Sort buffers,
sorter control/workspace and independent cursor buffers use the same accountant.
Each cursor also charges its control storage plus 128 bytes of workspace.
The test accountant charges max-alignment/bookkeeping overhead before allocation.
Source storage, oracle work and OS file cache are outside the engine allowance.
Adapter output is private and charged, including simultaneous old/new capacity.

All descriptor I/O retries short transfers and EINTR. Zero inside a declared
range is IO. Indexed source reads continue until each record is complete.
Callback execution errors propagate, distinct from contract refusals. An
unsuccessful build returns no session; a contract refusal exposes only the
verdict/token. Cursor leases must close before their session; rewind and replay
positions are independent. The tests poison the borrowed source after build.

`K_PREFIX` first checks all preceding local/text grammar and opt-in placement,
then retains process stamps strictly below W and every run record. It omits
only UNFINISHED, WRITER_STATUS_UNKNOWN and WRITER_CLOSE_FAILED, and ignores
external writer evidence. Present terminal fields and available dependencies
still apply. This verdict certifies prefix usability only. No terminal or exit
is manufactured. FIRST_FLAG is a per-record local rule: flag 8 is present if
and only if a sequenced record has sequence 1. `pgwt_normalize_record` reports
it before W selection, including on excluded records. The existing canonical
checks remain as guards; sequence order and lifetime checks remain non-local.
`local()` is called only by `pgwt_normalize_record`, whose production caller
is `scan`; the test driver also exercises it directly.

## Oracle, protocol and qualification

The unchanged S reference is pinned by SHA-256:
`02229107c22a310ac04591457aa507c8038ec9882bc93ed1595a527b1c04470e`.
Its complete results must first match all 178 frozen answers. A disagreement
stops the runner. Whole-buffer A1 is a second comparator on bounded fixtures,
never a production path or a scale implementation. Expected answers never come
from candidate normalization.

The runner compiles temporary copies outside the checkout with `${CC:-cc}`,
`-std=c11`, warning errors, and supplied CFLAGS. The clean binary keeps the
requested ASan/UBSan instrumentation. Mutants remove `-fsanitize=...` and run
at most two at a time in the registered shard; each has private source, adapter state and scratch. Identical immutable
translation units may reuse compiled objects within that temporary run; each
changed translation unit is recompiled and every mutant is linked by the
compiler. Cached objects are published by atomic rename; decisions and printed
results stay in manifest order, independently of worker count. Temporary
directories are removed on exit. Exit statuses are 0 for
satisfied requirements, 1 for assertion failure/survival, and 2 for build,
import, crash, timeout, malformed output, unreachable or unrelated mutations.

`--candidate` exposes the unchanged P0 JSONL S request/response field sets.
Only raw bytes and external writer inputs reach C. Responses include all three
mandatory identity/nonmutation/refusal checks. S is a batch evaluate operation;
unsupported stateful operations return ARGUMENT. A and K are other units' stages.
The C test transport is private, below this JSONL boundary.

The deterministic generator (seed 202612024) constructs random small-grid
interleavings of every process kind, physical permutations, reuse, independent
span starts/observation stamps, diagnostics, interleaved chunked text, writer
states and combined faults. Complete typed objects are compared, preserving
integer/bool, null/absent and array-order differences. Long mode uses 65,536
histories; the gate uses 4,096. SHA-256 keys bound duplicate-history bookkeeping.

Result-derived coverage requires all 22 refusals, VALID, diagnostics-only
lifetimes, reused pids, duplicate diagnostics, every run kind that can occur in
VALID output, opt-in and nontrivial tie reordering. Kinds 69/72 are fatal and
cannot appear in a valid projection. Paired feature changes retain the 21
adjacent-priority transition checks and the text assembly/settings comparisons.

Round 2 adds 16 strict-prefix settings histories in categories 1 and 3, within
and across phases, and 12 unsigned-wide stamp histories. Counts require the
actual SETTINGS_CHANGED result, returned stamp/exit ranges at least 2^63 apart,
or a duplicate verdict after an exceptional pass. P11 and P12 use these same
generated classes. Thirty text/exit stress streams count assembled messages
from returned raw bytes, multiple keys/phases/messages across merge passes,
late/early exits in returned lifetimes, exit-only pids, and actual contiguous
reuse chains of at least 64 lifetimes. Duplicate exits require an ambiguity
refusal following the corresponding valid repair; repeated invalidation text
must reach RUN_INVALID_RECORD, then FIELD_COMBINATION when left unterminated.

All 231 reason pairs and 1,540 triples are enumerated. The feasible 227 pairs
and 1,464 triples run in two physical delivery orders, reversing movable fault
blocks while retaining within-key chunk order and required terminal placement.
Writer evidence has no physical position. Duplicate and NOT_LAST terminals
also move around the other blocks. For every stream the unchanged reference's
collected faults must contain every requested reason; its complete answer is
the sole expected object. Malformed framing returns immediately, so those
combinations additionally inspect the underlying complete records before the
partial tail is appended. The candidate must report the reference's priority
winner, including masked lower-priority faults from other pids.

Four pairs and 76 triples are infeasible. Each is printed with the literal
contract line(s) responsible. Their minimal exclusions are UNFINISHED with
TERMINAL_DUPLICATE, TERMINAL_NOT_LAST or TERMINAL_FAILED, and TERMINAL_DUPLICATE
with TERMINAL_NOT_LAST (S section 7, lines 301–303 and 312). No sequence or
lifetime combination is excluded merely because it needs a separate pid.

Prefix qualification loads `prefix_valid` and `locally_valid` from the
checkpoint contract's unmodified `reference/reader.py`. Both reference files
are hash-pinned and their hashes are printed before any build:

| File | SHA-256 |
|---|---|
| `reader.py` | `a711f3a4272c6143622574783bd1800dce3369bf0381634fd7c108b2b0e2f06e` |
| `stream_validate.py` | `02229107c22a310ac04591457aa507c8038ec9882bc93ed1595a527b1c04470e` |

Use `--checkpoint-reference DIR`. The default is
`contracts/pure-checkpoint-v1/reference` when present. Without a usable location,
every run including prefix qualification or its product mutant exits 2 and
names the missing reference; it never skips this stage. The checkpoint reference is present in the integrated checkout.

The stage checks 8,192 independently generated histories at seed 202612024,
with random W and random complete-record cut positions, plus 16 named paired
feature-removal controls (8,224 cases total). Every preceding record's product
local mask must match the checkpoint reference's collected local faults and
its `locally_valid` trust decision. Coverage counts derive from actual mask
separation after repairing the feature, never generator labels alone. Only
the 8,192 random cases contribute to these counters; the 16 named pairs are
checked independently and cannot satisfy random coverage. A self-test replaces
all random inputs with empty valid prefixes, retains every named pair, and
requires status 1 from this coverage gate. They
cover both first-flag polarities inside/outside selection, excluded kind/field/
reserved-bit faults, complete/cut text and present/absent terminals. Named
R08_1 through R08_6 cases exercise all six whole-stream/prefix rule differences,
including strict end-stamp selection, selection-only sequence checks, external
writer evidence, and optional terminal/exit dependencies.

The earlier complete-object prefix checks remain supplemental: they observe
the pinned S reference's local, text and final faults plus prepared projection,
without removing FIRST_FLAG or synthesizing completion evidence. Independent
checkpoint verdict and per-record trust qualification is mandatory in the gate.

<details>
<summary>All 80 infeasible pair/triple combinations and their contract clauses</summary>

| Combination | Contract clauses making it impossible |
|---|---|
| UNFINISHED, TERMINAL_DUPLICATE | CONTRACT.md:301 — No kind 78; CONTRACT.md:302 — More than one kind 78 |
| UNFINISHED, TERMINAL_NOT_LAST | CONTRACT.md:301 — No kind 78; CONTRACT.md:303 — The single kind 78 is not the last physical record |
| UNFINISHED, TERMINAL_FAILED | CONTRACT.md:301 — No kind 78; CONTRACT.md:312 — Terminal `val` is nonzero |
| TERMINAL_DUPLICATE, TERMINAL_NOT_LAST | CONTRACT.md:302 — More than one kind 78; CONTRACT.md:303 — The single kind 78 is not the last physical record |
| MALFORMED_INPUT, UNFINISHED, TERMINAL_DUPLICATE | CONTRACT.md:301 — No kind 78; CONTRACT.md:302 — More than one kind 78 |
| MALFORMED_INPUT, UNFINISHED, TERMINAL_NOT_LAST | CONTRACT.md:301 — No kind 78; CONTRACT.md:303 — The single kind 78 is not the last physical record |
| MALFORMED_INPUT, UNFINISHED, TERMINAL_FAILED | CONTRACT.md:301 — No kind 78; CONTRACT.md:312 — Terminal `val` is nonzero |
| MALFORMED_INPUT, TERMINAL_DUPLICATE, TERMINAL_NOT_LAST | CONTRACT.md:302 — More than one kind 78; CONTRACT.md:303 — The single kind 78 is not the last physical record |
| UNKNOWN_KIND, UNFINISHED, TERMINAL_DUPLICATE | CONTRACT.md:301 — No kind 78; CONTRACT.md:302 — More than one kind 78 |
| UNKNOWN_KIND, UNFINISHED, TERMINAL_NOT_LAST | CONTRACT.md:301 — No kind 78; CONTRACT.md:303 — The single kind 78 is not the last physical record |
| UNKNOWN_KIND, UNFINISHED, TERMINAL_FAILED | CONTRACT.md:301 — No kind 78; CONTRACT.md:312 — Terminal `val` is nonzero |
| UNKNOWN_KIND, TERMINAL_DUPLICATE, TERMINAL_NOT_LAST | CONTRACT.md:302 — More than one kind 78; CONTRACT.md:303 — The single kind 78 is not the last physical record |
| RESERVED_FLAG, UNFINISHED, TERMINAL_DUPLICATE | CONTRACT.md:301 — No kind 78; CONTRACT.md:302 — More than one kind 78 |
| RESERVED_FLAG, UNFINISHED, TERMINAL_NOT_LAST | CONTRACT.md:301 — No kind 78; CONTRACT.md:303 — The single kind 78 is not the last physical record |
| RESERVED_FLAG, UNFINISHED, TERMINAL_FAILED | CONTRACT.md:301 — No kind 78; CONTRACT.md:312 — Terminal `val` is nonzero |
| RESERVED_FLAG, TERMINAL_DUPLICATE, TERMINAL_NOT_LAST | CONTRACT.md:302 — More than one kind 78; CONTRACT.md:303 — The single kind 78 is not the last physical record |
| FIELD_COMBINATION, UNFINISHED, TERMINAL_DUPLICATE | CONTRACT.md:301 — No kind 78; CONTRACT.md:302 — More than one kind 78 |
| FIELD_COMBINATION, UNFINISHED, TERMINAL_NOT_LAST | CONTRACT.md:301 — No kind 78; CONTRACT.md:303 — The single kind 78 is not the last physical record |
| FIELD_COMBINATION, UNFINISHED, TERMINAL_FAILED | CONTRACT.md:301 — No kind 78; CONTRACT.md:312 — Terminal `val` is nonzero |
| FIELD_COMBINATION, TERMINAL_DUPLICATE, TERMINAL_NOT_LAST | CONTRACT.md:302 — More than one kind 78; CONTRACT.md:303 — The single kind 78 is not the last physical record |
| UNFINISHED, TERMINAL_DUPLICATE, TERMINAL_NOT_LAST | CONTRACT.md:301 — No kind 78; CONTRACT.md:302 — More than one kind 78 |
| UNFINISHED, TERMINAL_DUPLICATE, WRITER_STATUS_UNKNOWN | CONTRACT.md:301 — No kind 78; CONTRACT.md:302 — More than one kind 78 |
| UNFINISHED, TERMINAL_DUPLICATE, WRITER_CLOSE_FAILED | CONTRACT.md:301 — No kind 78; CONTRACT.md:302 — More than one kind 78 |
| UNFINISHED, TERMINAL_DUPLICATE, WRITE_ERROR | CONTRACT.md:301 — No kind 78; CONTRACT.md:302 — More than one kind 78 |
| UNFINISHED, TERMINAL_DUPLICATE, RUN_INVALID_RECORD | CONTRACT.md:301 — No kind 78; CONTRACT.md:302 — More than one kind 78 |
| UNFINISHED, TERMINAL_DUPLICATE, ADMISSION_REFUSED | CONTRACT.md:301 — No kind 78; CONTRACT.md:302 — More than one kind 78 |
| UNFINISHED, TERMINAL_DUPLICATE, PROGRAM_SKIPPED | CONTRACT.md:301 — No kind 78; CONTRACT.md:302 — More than one kind 78 |
| UNFINISHED, TERMINAL_DUPLICATE, SETTINGS_CHANGED | CONTRACT.md:301 — No kind 78; CONTRACT.md:302 — More than one kind 78 |
| UNFINISHED, TERMINAL_DUPLICATE, SETTING_UNSAFE | CONTRACT.md:301 — No kind 78; CONTRACT.md:302 — More than one kind 78 |
| UNFINISHED, TERMINAL_DUPLICATE, TERMINAL_FAILED | CONTRACT.md:301 — No kind 78; CONTRACT.md:302 — More than one kind 78 |
| UNFINISHED, TERMINAL_DUPLICATE, LIFETIME_AMBIGUOUS | CONTRACT.md:301 — No kind 78; CONTRACT.md:302 — More than one kind 78 |
| UNFINISHED, TERMINAL_DUPLICATE, LIFETIME_STRUCTURE | CONTRACT.md:301 — No kind 78; CONTRACT.md:302 — More than one kind 78 |
| UNFINISHED, TERMINAL_DUPLICATE, SEQUENCE_DUPLICATE | CONTRACT.md:301 — No kind 78; CONTRACT.md:302 — More than one kind 78 |
| UNFINISHED, TERMINAL_DUPLICATE, SEQUENCE_REGRESSION | CONTRACT.md:301 — No kind 78; CONTRACT.md:302 — More than one kind 78 |
| UNFINISHED, TERMINAL_DUPLICATE, SEQUENCE_GAP | CONTRACT.md:301 — No kind 78; CONTRACT.md:302 — More than one kind 78 |
| UNFINISHED, TERMINAL_DUPLICATE, FIRST_FLAG | CONTRACT.md:301 — No kind 78; CONTRACT.md:302 — More than one kind 78 |
| UNFINISHED, TERMINAL_NOT_LAST, WRITER_STATUS_UNKNOWN | CONTRACT.md:301 — No kind 78; CONTRACT.md:303 — The single kind 78 is not the last physical record |
| UNFINISHED, TERMINAL_NOT_LAST, WRITER_CLOSE_FAILED | CONTRACT.md:301 — No kind 78; CONTRACT.md:303 — The single kind 78 is not the last physical record |
| UNFINISHED, TERMINAL_NOT_LAST, WRITE_ERROR | CONTRACT.md:301 — No kind 78; CONTRACT.md:303 — The single kind 78 is not the last physical record |
| UNFINISHED, TERMINAL_NOT_LAST, RUN_INVALID_RECORD | CONTRACT.md:301 — No kind 78; CONTRACT.md:303 — The single kind 78 is not the last physical record |
| UNFINISHED, TERMINAL_NOT_LAST, ADMISSION_REFUSED | CONTRACT.md:301 — No kind 78; CONTRACT.md:303 — The single kind 78 is not the last physical record |
| UNFINISHED, TERMINAL_NOT_LAST, PROGRAM_SKIPPED | CONTRACT.md:301 — No kind 78; CONTRACT.md:303 — The single kind 78 is not the last physical record |
| UNFINISHED, TERMINAL_NOT_LAST, SETTINGS_CHANGED | CONTRACT.md:301 — No kind 78; CONTRACT.md:303 — The single kind 78 is not the last physical record |
| UNFINISHED, TERMINAL_NOT_LAST, SETTING_UNSAFE | CONTRACT.md:301 — No kind 78; CONTRACT.md:303 — The single kind 78 is not the last physical record |
| UNFINISHED, TERMINAL_NOT_LAST, TERMINAL_FAILED | CONTRACT.md:301 — No kind 78; CONTRACT.md:303 — The single kind 78 is not the last physical record |
| UNFINISHED, TERMINAL_NOT_LAST, LIFETIME_AMBIGUOUS | CONTRACT.md:301 — No kind 78; CONTRACT.md:303 — The single kind 78 is not the last physical record |
| UNFINISHED, TERMINAL_NOT_LAST, LIFETIME_STRUCTURE | CONTRACT.md:301 — No kind 78; CONTRACT.md:303 — The single kind 78 is not the last physical record |
| UNFINISHED, TERMINAL_NOT_LAST, SEQUENCE_DUPLICATE | CONTRACT.md:301 — No kind 78; CONTRACT.md:303 — The single kind 78 is not the last physical record |
| UNFINISHED, TERMINAL_NOT_LAST, SEQUENCE_REGRESSION | CONTRACT.md:301 — No kind 78; CONTRACT.md:303 — The single kind 78 is not the last physical record |
| UNFINISHED, TERMINAL_NOT_LAST, SEQUENCE_GAP | CONTRACT.md:301 — No kind 78; CONTRACT.md:303 — The single kind 78 is not the last physical record |
| UNFINISHED, TERMINAL_NOT_LAST, FIRST_FLAG | CONTRACT.md:301 — No kind 78; CONTRACT.md:303 — The single kind 78 is not the last physical record |
| UNFINISHED, WRITER_STATUS_UNKNOWN, TERMINAL_FAILED | CONTRACT.md:301 — No kind 78; CONTRACT.md:312 — Terminal `val` is nonzero |
| UNFINISHED, WRITER_CLOSE_FAILED, TERMINAL_FAILED | CONTRACT.md:301 — No kind 78; CONTRACT.md:312 — Terminal `val` is nonzero |
| UNFINISHED, WRITE_ERROR, TERMINAL_FAILED | CONTRACT.md:301 — No kind 78; CONTRACT.md:312 — Terminal `val` is nonzero |
| UNFINISHED, RUN_INVALID_RECORD, TERMINAL_FAILED | CONTRACT.md:301 — No kind 78; CONTRACT.md:312 — Terminal `val` is nonzero |
| UNFINISHED, ADMISSION_REFUSED, TERMINAL_FAILED | CONTRACT.md:301 — No kind 78; CONTRACT.md:312 — Terminal `val` is nonzero |
| UNFINISHED, PROGRAM_SKIPPED, TERMINAL_FAILED | CONTRACT.md:301 — No kind 78; CONTRACT.md:312 — Terminal `val` is nonzero |
| UNFINISHED, SETTINGS_CHANGED, TERMINAL_FAILED | CONTRACT.md:301 — No kind 78; CONTRACT.md:312 — Terminal `val` is nonzero |
| UNFINISHED, SETTING_UNSAFE, TERMINAL_FAILED | CONTRACT.md:301 — No kind 78; CONTRACT.md:312 — Terminal `val` is nonzero |
| UNFINISHED, TERMINAL_FAILED, LIFETIME_AMBIGUOUS | CONTRACT.md:301 — No kind 78; CONTRACT.md:312 — Terminal `val` is nonzero |
| UNFINISHED, TERMINAL_FAILED, LIFETIME_STRUCTURE | CONTRACT.md:301 — No kind 78; CONTRACT.md:312 — Terminal `val` is nonzero |
| UNFINISHED, TERMINAL_FAILED, SEQUENCE_DUPLICATE | CONTRACT.md:301 — No kind 78; CONTRACT.md:312 — Terminal `val` is nonzero |
| UNFINISHED, TERMINAL_FAILED, SEQUENCE_REGRESSION | CONTRACT.md:301 — No kind 78; CONTRACT.md:312 — Terminal `val` is nonzero |
| UNFINISHED, TERMINAL_FAILED, SEQUENCE_GAP | CONTRACT.md:301 — No kind 78; CONTRACT.md:312 — Terminal `val` is nonzero |
| UNFINISHED, TERMINAL_FAILED, FIRST_FLAG | CONTRACT.md:301 — No kind 78; CONTRACT.md:312 — Terminal `val` is nonzero |
| TERMINAL_DUPLICATE, TERMINAL_NOT_LAST, WRITER_STATUS_UNKNOWN | CONTRACT.md:302 — More than one kind 78; CONTRACT.md:303 — The single kind 78 is not the last physical record |
| TERMINAL_DUPLICATE, TERMINAL_NOT_LAST, WRITER_CLOSE_FAILED | CONTRACT.md:302 — More than one kind 78; CONTRACT.md:303 — The single kind 78 is not the last physical record |
| TERMINAL_DUPLICATE, TERMINAL_NOT_LAST, WRITE_ERROR | CONTRACT.md:302 — More than one kind 78; CONTRACT.md:303 — The single kind 78 is not the last physical record |
| TERMINAL_DUPLICATE, TERMINAL_NOT_LAST, RUN_INVALID_RECORD | CONTRACT.md:302 — More than one kind 78; CONTRACT.md:303 — The single kind 78 is not the last physical record |
| TERMINAL_DUPLICATE, TERMINAL_NOT_LAST, ADMISSION_REFUSED | CONTRACT.md:302 — More than one kind 78; CONTRACT.md:303 — The single kind 78 is not the last physical record |
| TERMINAL_DUPLICATE, TERMINAL_NOT_LAST, PROGRAM_SKIPPED | CONTRACT.md:302 — More than one kind 78; CONTRACT.md:303 — The single kind 78 is not the last physical record |
| TERMINAL_DUPLICATE, TERMINAL_NOT_LAST, SETTINGS_CHANGED | CONTRACT.md:302 — More than one kind 78; CONTRACT.md:303 — The single kind 78 is not the last physical record |
| TERMINAL_DUPLICATE, TERMINAL_NOT_LAST, SETTING_UNSAFE | CONTRACT.md:302 — More than one kind 78; CONTRACT.md:303 — The single kind 78 is not the last physical record |
| TERMINAL_DUPLICATE, TERMINAL_NOT_LAST, TERMINAL_FAILED | CONTRACT.md:302 — More than one kind 78; CONTRACT.md:303 — The single kind 78 is not the last physical record |
| TERMINAL_DUPLICATE, TERMINAL_NOT_LAST, LIFETIME_AMBIGUOUS | CONTRACT.md:302 — More than one kind 78; CONTRACT.md:303 — The single kind 78 is not the last physical record |
| TERMINAL_DUPLICATE, TERMINAL_NOT_LAST, LIFETIME_STRUCTURE | CONTRACT.md:302 — More than one kind 78; CONTRACT.md:303 — The single kind 78 is not the last physical record |
| TERMINAL_DUPLICATE, TERMINAL_NOT_LAST, SEQUENCE_DUPLICATE | CONTRACT.md:302 — More than one kind 78; CONTRACT.md:303 — The single kind 78 is not the last physical record |
| TERMINAL_DUPLICATE, TERMINAL_NOT_LAST, SEQUENCE_REGRESSION | CONTRACT.md:302 — More than one kind 78; CONTRACT.md:303 — The single kind 78 is not the last physical record |
| TERMINAL_DUPLICATE, TERMINAL_NOT_LAST, SEQUENCE_GAP | CONTRACT.md:302 — More than one kind 78; CONTRACT.md:303 — The single kind 78 is not the last physical record |
| TERMINAL_DUPLICATE, TERMINAL_NOT_LAST, FIRST_FLAG | CONTRACT.md:302 — More than one kind 78; CONTRACT.md:303 — The single kind 78 is not the last physical record |

</details>

## Mutants and self-tests

All M01–M191 are expressed and killed: 215 separately built contract variants
and 15 product variants. No ID is equivalent, unexpressed or not applicable.
M45 and M161 exercise the logical fixture adapter; M38 exercises the null-session
refusal interface. All remaining mutations edit the candidate normaliser,
output adapter or the candidate-only sorter copy as specified.

| Contract IDs | Variants | Qualification |
|---|---:|---|
| M01–M96 | 109 | All round-1 alternatives rerun |
| M97–M191 | 106 | All round-2 alternatives |
| M32 / M38 / M56 / M70 | 2 / 3 / 7 / 5 | Address roles / refusal interfaces / failure payload / extent and pointer alternatives |
| M131 / M139 | 4 / 2 | Global cursor, repeated message, uname, missing phase / safety-only and unsafe-first |
| M145 / M147 / M160 | 5 / 2 / 3 | Boundaries and ties / crossing spans / unjustified completeness prerequisites |
| All other IDs | 1 each | Named frozen witness from MUTANTS.md |
| P01–P10 | 10 | Original product faults rerun |
| P11 / P12 / P13 | 1 / 1 / 1 | Missing setting-length comparison / signed-difference uint64 comparator / missing local first flag |
| P14 / P15 | 1 / 1 | Loaded-block skip fails to advance position / uses loaded instead of loaded minus position |

The original product faults exercise raw-start assignment, a truncated tie,
omitted ordinal order, duplicate loss at a sorter spill, local-only duplicate
checks, premature regression, lost fault bits, shared text-key state, normalized
settings and reordered run records. P11 and P12 close review gaps X03 and X12.
P13 removes only the new local first-flag check. It is killed through K_PREFIX
with the W-excluded seq=4/flags=24 exit, whose checkpoint-reference fault set is
exactly `{FIRST_FLAG}`. M07, M08 and M191 suppress the new local enforcement as
well as their original canonical guard so their named contract defects remain
observable. All 215 contract variants and all 15 product variants must die.

Every patch anchor must occur exactly once. A successful build, reached changed
production statement/expression and intended complete-object difference are
mandatory. Interface mutants require their named interface assertion. Crashes,
resource refusals, unrelated mismatches and upstream rejection are never kills.

The self-test calls the same corpus loader, full-object comparator and mutation
decision as the real run: clean returns 0; no-op, incorrect expected field and
empty corpus return 1; unreachable/unrelated mutation, bad/duplicate anchor,
build failure and crash return 2. Disabled charging and partial publication
must fail their actual production checks with exit 1. A unique text edit reducing
`BLOCK_BYTES` from 65,536 to 128 must make the actual descriptor-call scale
assertion fail with exit 1; this is also a self-test control.
Independent self-test children run four at a time with ordered output and
unchanged status/marker assertions, using the same isolation as mutant builds.
The integration adapter also splits three statements for GCC warning errors;
its behavior and serialized objects are unchanged. Temporary C mutants
use the accounting runner's lexical statement-line formatting convention so
GCC warning errors still compile every intended edit. Strings, comments, macros
and for-loop headers are preserved; no warning is suppressed.

## Loaded-block skip cases

Six named cases compare complete objects with the unmodified stream reference
at buffers/fan-ins 224/2, 4096/3 and 8 MiB/16. The first has a regressing
three-record lifetime, five ordinary ten-record lifetimes, a regressing
ten-record lifetime with a nonadjacent duplicate, and 400 ordinary one-record
lifetimes: 463 entries (48,152 bytes), all within one records block. Variations
change the gaps and trailing population. Two larger cases skip beyond the
remaining bytes of a partially consumed 64-KiB block. P14 omits position
advancement; P15 compares skip with `loaded` rather than `loaded-position`.
Both must build, reach the edit, and change the reference's SEQUENCE_DUPLICATE
verdict. Self-test controls also run these edits through the gated named corpus
and require status 1 at the intended complete-object assertion.

## Scale and resource checks

The gate checks N=100,000 and 1,000,000 process records, plus one actual terminal,
for reverse delivery, all-stamp-equal diagnostics, dense positive ties, late
physical exit, a nonadjacent duplicate behind regression, and short regressing
lifetimes of three and ten records. Three-record counts round down to a multiple
of three (99,999 / 999,999). Both short-lifetime shapes assert a positive
exceptional-pass lifetime count equal to N/width. Replay compares
every retained record and ordinal twice against independently prescribed input
positions and complete payloads, including high uint64 values and exact duplicate
multiplicity. Invalid cases expose the single prioritized refusal only.

Actual decision-path hooks count ordinary record visits, comparator invocations,
records pushed to sorters and **all descriptor calls**: the normaliser's own
pread, pwrite, create, close, unlink and truncate, plus the sorter's descriptor
operations. Source callbacks and test transport are outside the engine; scale
sources generate records without file I/O. With T=N+1 total input
records, required bounds are `16T+32` ordinary visits,
`64T ceil(log2(T+2))` comparator calls, and `0.1T+256` default-buffer total descriptor calls.
This harness also bounds sorter input by `4T` and charged peak below 10,000,000
bytes for every shape exercised by this gate, including both three-record and
ten-record regressing lifetimes. This is measured coverage of those shapes,
not a universal bound over arbitrary input shapes. Missing/zero counters fail.
Every timing prints the current one-minute load average. Long mode adds
200,000/400,000 sizes and timings; gate timing has no hard assertion.

A 224-byte sort buffer and fan-in two force at least three merge passes in each
ordinary phase, through a 257-record tie and 8,192 bytes of interleaved text.
Separate 131,072-byte settings compare across charged replay blocks and detect
a conflict in the final byte, independently of exact-byte safety.

Resource tests inject each allocation of the valid multipass witness with
LIMIT/OOM/CANCELLED, every reachable descriptor/source/origin operation of that
witness, short transfers, EINTR, zero transfers, cursor reads and exceptional-sort
allocation failures. They verify unchanged caller input, exact execution code,
no published partial result, zero remaining charge, no descriptor/file leaks,
exact-fit/one-byte-under allowances and ordinals/offsets above 2^32.

## Direct commands

Run from the repository root, with `CHECKPOINT_REFERENCE` set to the external
checkpoint reference directory (the option is unnecessary once its default
directory exists):

```console
env CFLAGS='-fsanitize=address,undefined -fno-omit-frame-pointer' python3 -B tests/test_pipeline_p4.py --all --seed 202612024 --generated 4096 --checkpoint-reference "$CHECKPOINT_REFERENCE"
python3 -B tests/test_pipeline_p4.py --self-test
python3 -I contracts/pure-stream-v1/reference/run_all.py
```

The separately priced evidence command is:

```console
python3 -B tests/test_pipeline_p4.py --long --round 2 --seed 202612024 --generated 65536 --checkpoint-reference "$CHECKPOINT_REFERENCE"
```

Run the long command at most once in the dispatched round. Report load above
12 explicitly; timing on a loaded shared machine is noisy. It is outside the
gate. The default qualification is round 3; `--round 1` and `--round 2` remain
command-line compatibility spellings and run all current requirements too. The migration comparison is evidence only:

```console
python3 -B tests/test_pipeline_p4.py --old-against-new --seed 202612024 --generated 4096 --checkpoint-reference "$CHECKPOINT_REFERENCE"
```

It obtains the old C file using `git show 26935f2b:src/core/pure_normalize.c`,
builds it with the current driver in a temporary directory, and compares exact
C response bytes (execution, complete primary/secondary objects and interface
checks, excluding cost instrumentation) on frozen answers, all generated classes
and every feasible priority combination in both orders. WHOLE differences are
forbidden. The prefix comparison lists every differing case's checkpoint-reference
fault set and requires FIRST_FLAG in each. Migration evidence supplies no
expected answers to the gate.
No repository-wide checks, registration scripts or remote gates belong here.

## Contract section to implementation map

Line numbers below refer to `src/core/pure_normalize.c` at the round-1 base
`fe5cee14`. Rounds 2–3 change exceptional-sort cost; round 3 also applies the
first-flag rule in the local grammar before selection.
Section 1 is provenance/precedence, and section 11 includes a logical fixture
boundary that necessarily runs before the byte-only C interface.

| S section | C lines and implementation |
|---|---|
| 1 — sources/precedence | 133–220 encode the frozen grammar; 667–715 preserve the S result boundary. Source citations themselves are documentary. |
| 2 — inputs/scope | 468–513 collect writer/terminal evidence; 667–715 separate execution errors from verdicts. |
| 3 — wire layout | 53–68 decode every exact little-endian field; 458–466 continue short reads; 677–680 reject incomplete framing. |
| 4 — flags | 89–103, 138–150 enforce masks/combinations; round-3 local() enforces first flags before selection; canonical guards remain. |
| 5 — process grammar | 140–203 enforce local points/spans, words, diagnostics and kind-60 payload; 545–553 check exit relationships. |
| 6 — run grammar/text/settings/opt-in | 204–217, 395–456, 481–499 and 526–533 implement local metadata, complete text groups, exact settings, placement and terminal-dependent equality. |
| 7 — refusal order | 126–129 retain bits; 468–513, 518–563 and 600–648 collect applicable faults; 705–711 select one closed reason. |
| 8 — lifetimes/order | 346–370 supply total keys; 518–563 merge exits by raw start; 565–648 check sequences and exceptional duplicates without truncating ties. |
| 9 — output | 637 retains unchanged canonical records; 702–715 expose only a successful session or verdict/token; 722–775 provide lifetime and physical-run replay. |
| 10 — declared limits | 545–546 retain actual optional exits; 637 copies raw evidence; 722–775 replay only retained facts, without continuity inference or invented observations. |
| 11 — scenario notation/independence | 222–227 are the byte-only local decoder; 677–680 enforce wire framing. Logical type/width/text-shorthand rejection is in `cases.py:uint/encode`, before serialization. |


## Round-3 execution evidence

The supplied base is `26935f2b05b4ce91c2881417bd96f44183f2227f` on
`agent/1007-pipeline-p4`. This unit is compiled and tested on macOS only.
The header stays byte-identical. Round-3 measurements follow below.

Strict compilation, all four commands exit 0 with no diagnostics:

```console
clang -std=c11 -Wall -Wextra -Werror -pedantic -c src/core/pure_normalize.c -o /private/tmp/p4-clang.o
/opt/homebrew/bin/gcc-16 -std=c11 -Wall -Wextra -Werror -pedantic -c src/core/pure_normalize.c -o /private/tmp/p4-gcc.o
clang -std=c11 -Wall -Wextra -Werror -pedantic -DPGWT_NORMALIZE_TEST -c src/core/pure_normalize.c -o /private/tmp/p4-clang-test.o
/opt/homebrew/bin/gcc-16 -std=c11 -Wall -Wextra -Werror -pedantic -DPGWT_NORMALIZE_TEST -c src/core/pure_normalize.c -o /private/tmp/p4-gcc-test.o
```

The required run without the reference option exits 2 before building:

```console
$ env CFLAGS='-fsanitize=address,undefined -fno-omit-frame-pointer' python3 -B tests/test_pipeline_p4.py --all --seed 202612024 --generated 4096
LOAD_AVERAGE start=8.687988
INFRASTRUCTURE missing checkpoint reference <checkout>/contracts/pure-checkpoint-v1/reference/reader.py; --checkpoint-reference <dir> is mandatory
exit=2
```

Separate harness and unchanged-contract checks:

```console
$ python3 -B tests/test_pipeline_p4.py --self-test
CONTROL charging exit=1 PASS
CONTROL partial-output exit=1 PASS
CONTROL block-size exit=1 PASS
SELF_TEST PASS
WALL_CLOCK seconds=35.581 load_average=14.886230
LOAD_AVERAGE end=14.886230
exit=0
$ python3 -I contracts/pure-stream-v1/reference/run_all.py
97-refusal-sequence: PASS
98-refusal-reason: PASS
99-refusal-unused: PASS
178/178 scenario result objects equal expected.json
exit=0
```

Load exceeded 12 during the separate mutant/self-test preparation runs
(15.135254 / 14.886230 at completion). Gate timings below record their own load.

Prefix requests are batched in groups of 64, each retaining its own W and raw
cut bytes. The earlier complete-object prefix tests use the same batching and
retain short-source-read checks; no comparison, fault or case is omitted.

Authorization was read live using:

```console
gh api repos/DmitryNFomin/pg_wait_tracer/issues/1007/comments --paginate --jq '.[] | select(.id==7245366437 or .id==7357412213) | (.id|tostring)+" "+.body'
```

Comment 7357412213 quotes the owner's Decision 4: "GO — start P0, P1, P2 now.
Commit to the Revision 2 shape including the exact batch fallback B".
CONTROLLING SCOPE DECISION: #1007 comment 7245366437:
"Unseen PostgreSQL builds: ship pre-verified build-id tables".

The initial sanitizer gate, before batching the legacy prefix requests, passed
in 338.373 seconds at one-minute load 11.448730 initially and 9.047363 finally;
load reached 16.333984 during scale measurements. The final gate below uses the
batched runner. Neither run asserts a wall-clock limit.

### Migration evidence (one run, outside the gate)

The current driver built the supplied base C file once. Complete WHOLE response
bytes match on 15,938 streams (424,734 records; 50,135,572 semantic response
bytes), including all frozen, generated and feasible priority classes. Logical
malformed fixtures have no faithfully serialized records; their complete
unchanged-adapter refusal objects are compared separately. The
8,224 prefix comparisons differ in exactly 153 cases; every differing case's
checkpoint-reference fault set is exactly `{FIRST_FLAG}`. The runner asserts
FIRST_FLAG membership for every difference before printing it.

<details>
<summary>Exact migration counts and all differing prefix cases</summary>

```console
$ python3 -B tests/test_pipeline_p4.py --old-against-new --seed 202612024 --generated 4096 --checkpoint-reference "$CHECKPOINT_REFERENCE"
LOAD_AVERAGE start=8.803223
OLD_NEW base=26935f2b mode=WHOLE streams=15938 records=424734 frozen=178 round1=4096 round2=58 priority=3382 prefix_generated=8224 semantic_bytes=50135572 byte_differences=0
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-245 W=0 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-419 W=0 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-467 W=1 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-481 W=15 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-601 W=1 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-749 W=1 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-863 W=1 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-877 W=1 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-917 W=0 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-1127 W=0 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-1163 W=1 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-1167 W=1 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-1173 W=15 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-1211 W=15 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-1249 W=1 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-1253 W=1 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-1265 W=1 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-1341 W=0 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-1353 W=1 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-1379 W=1 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-1473 W=15 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-1599 W=0 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-1613 W=0 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-1635 W=1 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-1695 W=0 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-1753 W=0 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-1757 W=0 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-1785 W=15 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-1819 W=1 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-1949 W=0 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-2083 W=0 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-2119 W=1 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-2141 W=1 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-2191 W=1 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-2223 W=1 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-2225 W=1 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-2331 W=1 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-2375 W=15 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-2395 W=0 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-2433 W=15 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-2481 W=1 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-2483 W=1 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-2535 W=15 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-2567 W=15 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-2615 W=0 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-2687 W=1 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-2691 W=1 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-2761 W=1 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-2767 W=7 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-2771 W=0 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-2809 W=1 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-2981 W=0 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-2993 W=0 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-2995 W=1 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-3041 W=0 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-3071 W=0 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-3111 W=0 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-3177 W=1 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-3179 W=0 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-3197 W=1 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-3227 W=1 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-3243 W=1 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-3401 W=1 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-3457 W=1 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-3545 W=1 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-3617 W=0 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-3719 W=0 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-3771 W=1 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-3851 W=0 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-3911 W=0 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-4047 W=0 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-4243 W=0 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-4433 W=0 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-4463 W=0 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-4521 W=0 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-4563 W=0 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-4565 W=1 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-4615 W=1 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-4635 W=0 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-4649 W=1 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-4771 W=1 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-4779 W=0 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-4943 W=1 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-4965 W=1 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-5039 W=4 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-5123 W=0 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-5199 W=15 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-5221 W=0 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-5245 W=15 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-5261 W=1 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-5373 W=1 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-5469 W=0 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-5493 W=1 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-5607 W=1 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-5655 W=0 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-5717 W=1 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-5781 W=1 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-5819 W=0 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-5821 W=1 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-5837 W=1 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-6065 W=2 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-6091 W=15 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-6099 W=0 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-6113 W=1 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-6173 W=1 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-6205 W=15 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-6231 W=1 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-6305 W=0 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-6345 W=0 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-6547 W=1 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-6583 W=1 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-6645 W=1 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-6705 W=1 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-6769 W=0 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-6831 W=15 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-6835 W=15 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-6855 W=0 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-6871 W=0 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-6891 W=0 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-7007 W=15 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-7017 W=1 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-7067 W=1 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-7081 W=1 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-7127 W=0 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-7135 W=0 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-7139 W=1 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-7141 W=15 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-7203 W=1 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-7251 W=0 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-7357 W=0 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-7523 W=15 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-7539 W=0 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-7547 W=0 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-7647 W=1 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-7657 W=0 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-7689 W=1 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-7727 W=0 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-7737 W=1 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-7775 W=1 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-7785 W=15 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-7843 W=1 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-7929 W=0 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-7933 W=1 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-7955 W=0 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-7973 W=1 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-7979 W=0 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-7995 W=0 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-8009 W=0 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-8049 W=1 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-8073 W=0 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=random-prefix-8145 W=1 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=excluded_flag8_seq_not1 W=15 faults=["FIRST_FLAG"]
OLD_NEW_PREFIX_DIFFERENCE case=excluded_seq1_no_flag8 W=15 faults=["FIRST_FLAG"]
OLD_NEW mode=K_PREFIX cases=8224 differences=153 without_first_flag=0 fault_sets={"[\"FIRST_FLAG\"]":153}
WALL_CLOCK seconds=104.040 load_average=7.239746
LOAD_AVERAGE end=7.239746
exit=0
```

</details>

### Final sanitizer gate

The final runner passed in **237.601 seconds**, under five minutes on this
shared machine, at one-minute load 6.899902 initially and 8.524902 finally.
There is no timing assertion. All reference, coverage, resource, mutation and
self-test requirements passed. No long run was needed in round 3.

```console
$ env CFLAGS='-fsanitize=address,undefined -fno-omit-frame-pointer' python3 -B tests/test_pipeline_p4.py --all --seed 202612024 --generated 4096 --checkpoint-reference "$CHECKPOINT_REFERENCE"
LOAD_AVERAGE start=6.899902
CHECKPOINT_REFERENCE file=reader.py sha256=a711f3a4272c6143622574783bd1800dce3369bf0381634fd7c108b2b0e2f06e
CHECKPOINT_REFERENCE file=stream_validate.py sha256=02229107c22a310ac04591457aa507c8038ec9882bc93ed1595a527b1c04470e
NORMALIZE expected=178/178 reference=178/178
GENERATED total=4096 differences=0
GENERATED_ROUND2 prefix_category_1=8 prefix_category_3=8 wide_valid=4 wide_exits=4 wide_exceptional=4 differences=0
PROTOCOL stage=S complete_objects=PASS mandatory_checks=PASS
PREFIX checks=729 strict_selection=PASS dependencies=PASS all_pre_B_grammar=PASS
PREFIX_MODE PASS
PREFIX_RULE name=R08_1_excluded_flag8_seq_not1 feature=INVALID control=VALID PASS
PREFIX_RULE name=R08_1_excluded_seq1_no_flag8 feature=INVALID control=VALID PASS
PREFIX_RULE name=R08_1_inside_flag8_seq_not1 feature=INVALID control=VALID PASS
PREFIX_RULE name=R08_1_inside_seq1_no_flag8 feature=INVALID control=VALID PASS
PREFIX_RULE name=R08_1_excluded_kind feature=INVALID control=VALID PASS
PREFIX_RULE name=R08_1_excluded_field feature=INVALID control=VALID PASS
PREFIX_RULE name=R08_1_excluded_reserved feature=INVALID control=VALID PASS
PREFIX_RULE name=R08_2_text_cut_by_B feature=INVALID control=VALID PASS
PREFIX_RULE name=R08_2_text_complete_before_B feature=VALID control=INVALID PASS
PREFIX_RULE name=R08_3_strict_end_selection feature=VALID control=VALID PASS
PREFIX_RULE name=R08_4_selection_only_sequence feature=VALID control=INVALID PASS
PREFIX_RULE name=R08_5_terminal_absent feature=VALID control=VALID PASS
PREFIX_RULE name=R08_5_terminal_present feature=VALID control=VALID PASS
PREFIX_RULE name=R08_5_ignore_external_writer feature=VALID control=INVALID PASS
PREFIX_RULE name=R08_6_optional_terminal_dependency feature=VALID control=INVALID PASS
PREFIX_RULE name=R08_6_optional_exit_dependency feature=VALID control=INVALID PASS
PREFIX_COVERAGE excluded_flag8_seq_not1=109 excluded_seq1_no_flag8=96 inside_flag8_seq_not1=148 inside_seq1_no_flag8=104 excluded_kind=150 excluded_field=103 excluded_reserved=140 text_complete=1 text_cut=1 terminal_present=1 terminal_absent=1 feature_removal_controls=16 masks=36824
PREFIX_REFERENCE cases=8224 verdict_differences=0 mask_differences=0
COVERAGE MALFORMED_INPUT=2 UNKNOWN_KIND=4 RESERVED_FLAG=11 FIELD_COMBINATION=91 UNFINISHED=3 TERMINAL_DUPLICATE=3 TERMINAL_NOT_LAST=2 WRITER_STATUS_UNKNOWN=3 WRITER_CLOSE_FAILED=2 WRITE_ERROR=3 RUN_INVALID_RECORD=3 ADMISSION_REFUSED=3 PROGRAM_SKIPPED=3 SETTINGS_CHANGED=3 SETTING_UNSAFE=4 TERMINAL_FAILED=3 LIFETIME_AMBIGUOUS=3 LIFETIME_STRUCTURE=6 SEQUENCE_DUPLICATE=2 SEQUENCE_REGRESSION=3 SEQUENCE_GAP=2 FIRST_FLAG=3 VALID=16 diagnostics_only=3 reused_pid=3 duplicate_diagnostics=2 opt_in=1 tie_order=3 run_70=1 run_71=17 run_73=1 run_77=16 run_78=16 run_79=2 priority_pairs=21 text_pairs=2
COVERAGE required_zero=0
PRIORITY pairs=227 triples=1464 infeasible=80 differences=0
PRIORITY_STREAMS streams=3382 records=19000 orders=2
TEXT_EXIT_STRESS streams=30 multichunk_keys=24 interleaved_phases=12 repeated_messages=12 text_multipass=12 late_exits=467 early_exits=485 exit_only_lifetimes=12 reuse_chain_64=12 doubled_exit_refusals=12 repeated_invalidations=3 unterminated_invalidations=3 differences=0
RESOURCE allocations=69 io_calls=245 exceptional_allocations=13 exact_fit=532783 wide_origins=PASS
RESOURCE PASS
MUTATION_VARIANTS contract=215 product=13
MUTANTS ids=191 alternatives=ALL product=13 survived=0 invalid=0
MULTIPASS phase_opens=[0,9,9,9,0] full_objects=PASS text_bytes=8192
LONG_SETTINGS bytes=131072 exact_blocks=PASS late_byte_conflict=PASS
SCALE_COUNTERS PASS
SELF_TEST PASS
WALL_CLOCK seconds=237.601 load_average=8.524902
LOAD_AVERAGE end=8.524902
exit=0
```

Final-gate scale measurements use T=N+1 total records, including the terminal.
Descriptor calls include own plus sorter calls and cleanup. The two short-life
shapes enter the exceptional pass for every lifetime; all measured bounds pass.
Every seconds column is accompanied by that measurement's one-minute load.

| Shape | N | Visits / bound | Comparisons / bound | Sorted / bound | Own + sorter = descriptor calls / bound | Exceptional lifetimes | Peak / bound | Seconds / load |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| reverse | 100000 | 500003 / 1600048 | 5812396 / 108801088 | 200000 / 400004 | 2251 + 214 = 2465 / 10256.1 | 0 | 8792826 / 10000000 | 0.856232 / 7.096680 |
| reverse | 1000000 | 5000003 / 16000048 | 62190335 / 1280001280 | 2000000 / 4000004 | 22245 + 1944 = 24189 / 100256.1 | 0 | 8792826 / 10000000 | 8.690693 / 6.921387 |
| diagnostics | 100000 | 500003 / 1600048 | 6040486 / 108801088 | 200000 / 400004 | 2251 + 214 = 2465 / 10256.1 | 0 | 8792826 / 10000000 | 0.87317 / 6.921387 |
| diagnostics | 1000000 | 5000003 / 16000048 | 64059214 / 1280001280 | 2000000 / 4000004 | 22245 + 1944 = 24189 / 100256.1 | 0 | 8792826 / 10000000 | 9.070124 / 6.625488 |
| dense | 100000 | 500003 / 1600048 | 5812396 / 108801088 | 200000 / 400004 | 2251 + 214 = 2465 / 10256.1 | 0 | 8792826 / 10000000 | 0.85586 / 6.625488 |
| dense | 1000000 | 5000003 / 16000048 | 62190335 / 1280001280 | 2000000 / 4000004 | 22245 + 1944 = 24189 / 100256.1 | 0 | 8792826 / 10000000 | 8.695661 / 7.215820 |
| late_exit | 100000 | 500004 / 1600048 | 6040486 / 108801088 | 200001 / 400004 | 2253 + 214 = 2467 / 10256.1 | 0 | 8792826 / 10000000 | 0.852346 / 7.038086 |
| late_exit | 1000000 | 5000004 / 16000048 | 64059214 / 1280001280 | 2000001 / 4000004 | 22247 + 1944 = 24191 / 100256.1 | 0 | 8792826 / 10000000 | 8.749755 / 6.874512 |
| duplicate_regression | 100000 | 700003 / 1600048 | 9060731 / 108801088 | 300000 / 400004 | 1930 + 321 = 2251 / 10256.1 | 1 | 8792826 / 10000000 | 1.230853 / 6.964355 |
| duplicate_regression | 1000000 | 7000003 / 16000048 | 96088822 / 1280001280 | 3000000 / 4000004 | 19066 + 2916 = 21982 / 100256.1 | 1 | 8792826 / 10000000 | 12.450184 / 6.809082 |
| regressing_lifetimes_3 | 99999 | 733328 / 1600032 | 6141660 / 108800000 | 299997 / 400000 | 2026 + 214 = 2240 / 10256.0 | 33333 | 8792826 / 10000000 | 0.879203 / 6.809082 |
| regressing_lifetimes_3 | 999999 | 7333328 / 16000032 | 65073600 / 1280000000 | 2999997 / 4000000 | 20042 + 1944 = 21986 / 100256.0 | 333333 | 8792826 / 10000000 | 8.955652 / 6.604004 |
| regressing_lifetimes_10 | 100000 | 710002 / 1600048 | 6392945 / 108801088 | 300000 / 400004 | 1958 + 214 = 2172 / 10256.1 | 10000 | 8792826 / 10000000 | 0.888741 / 6.604004 |
| regressing_lifetimes_10 | 1000000 | 7100002 / 16000048 | 67589289 / 1280001280 | 3000000 / 4000004 | 19358 + 1944 = 21302 / 100256.1 | 100000 | 8792826 / 10000000 | 8.617154 / 6.276855 |

Final scope checks (all exit 0):

```console
$ git diff 26935f2b -- src/core/pure_normalize.h | wc -l
       0
$ grep -rl '/'Users/ src/core/pure_normalize.c tests/pipeline_p4 tests/test_pipeline_p4.py | wc -l
       0
$ git status --short
 M src/core/pure_normalize.c
 M tests/pipeline_p4/README.md
 M tests/pipeline_p4/cases.py
 M tests/pipeline_p4/driver.c
 M tests/pipeline_p4/mutants.py
 M tests/test_pipeline_p4.py
$ git diff --check
```

Round cost: one implementation round, approximately 21 minutes including reading,
implementation and evidence; no gate-box hours. Token cost is unmeasured. The wrapper owns the
commit; `.codex-commit-msg` contains the requested subject and a short body.


## Integration scheduling

The product manifest is shared by unit and `--all` modes. A scale shard runs
alongside product checks; `--all` also starts a mutant shard with at most two
workers. Harness controls run once after the shards join. Shards retain private
builds, references and scratch and propagate every failure. Temporary C mutants
remove indentation only outside protected tokens to preserve GCC warning checks.

## Integration round 2 measurements (2026-12-03)

Ten-core Mac; Python 3.11.7. Unit commands used CFLAGS unset, with CC unset
(`cc`, Apple clang 17) and then `CC=/opt/homebrew/bin/gcc-16`. The full
qualification used CC unset and
`CFLAGS=' -fsanitize=address,undefined -fno-omit-frame-pointer'`.
Load is the one-minute average at command completion; these are loaded timings,
not idle estimates. Every row exited 0.

| Command | Seconds | Load average |
|---|---:|---:|
| `PYENV_VERSION=3.11.7 python3 -B tests/test_pipeline_p4.py` (cc unit) | 63.051 | 10.878 |
| `PYENV_VERSION=3.11.7 python3 -B tests/test_pipeline_p4.py` (gcc-16 unit) | 75.536 | 13.091 |
| `PYENV_VERSION=3.11.7 python3 -B tests/test_pipeline_p4.py --all --seed 202612024 --generated 4096 --checkpoint-reference contracts/pure-checkpoint-v1/reference` (core_cflags) | 240.998 | 9.169 |

Both unit runs ended with `MODE=unit MUTANTS=NOT_RUN SELF_TEST=NOT_RUN`.
The full run ended with `MODE=all MUTANTS=230/230 SELF_TEST=PASS`.
Mutant kills before/current: 230/230; self-test controls before/current:
16/16. Mutation recipes are byte-identical to `5a85fa3e`.

The registered step completed in 240.998 seconds under load (13.077 at start,
9.169 at completion), within five minutes on this ten-core host. The one-worker
mutant arm exited 0 in 215.012 seconds at load 14.104; its 230 ordered kill lines
are identical to the two-worker arm, SHA-256
`d564b4476b3a81ad65e9968a94363dcacde68cb8ba4a4a171f75816c8ab2a14d`.
