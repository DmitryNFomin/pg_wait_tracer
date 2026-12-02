# Revision r3

Refs #1007.

This revision addresses findings 2 and 3 of REVIEW-RESULT.md. It contains 178 input-only scenarios: the original 35 plus 143 additions. The wire layout, output schema, closed reason list, reason priorities and all other r2 rules remain unchanged.

## Decisions from the frozen emitters

| Point | Decision | Evidence | Witnesses |
|---|---|---|---|
| Non-integer kind-71 category-1 text | Integer syntax is local grammar. Alphabetic and empty text are FIELD_COMBINATION, priority 4. Syntactically valid text other than literal `1` remains SETTING_UNSAFE, priority 15. | `tests/results/session-20261122-killtest/flagtest-20261123/killtest16/j15/k22.c:101–108` stores an integer, defaulting unreadable state to -1; `:143–145` emits it with `%d`. | 36, 37; safety and comparison witnesses 125–127, 174 |
| Kind 22 without 128 or 256 | Permitted when the remaining fields satisfy the grammar. Their absence has no reason or priority. Both together, or a wrong known-word class, remains FIELD_COMBINATION, priority 4. | `tests/results/session-20261122-killtest/flagtest-20261123/killtest16/j15/k22.bpf.c:409–415` records entry-read success and initializes other flags; `:426` retains the word; `:437–444` adds 128/256 only for a pending read. | 38; restriction witnesses 88, 89 |
| Any flag on kinds 2/41 | The allowed mask is zero. Every nonzero flag is RESERVED_FLAG, priority 3, including 16 and 8. | `tests/results/session-20261122-killtest/flagtest-20261123/killtest16/j15/k22.bpf.c:523` zero-initializes the omitted witness flags; `:559` explicitly emits switch-in flags zero. | 39–42 |

The reference evaluator was read as evidence of the review's interpretation, not used as a specification or executed to generate answers.

## Exact contract-text edits

These are all replacements and additions to CONTRACT.md; other sentences are retained.

1. Replaced `Status: contract draft r2 for U1's first increment.` with `Status: contract draft r3 for U1's first increment.` to identify this revision.
2. In the kind-22 table cell, replaced `` `BASE`; optional 4, 512, and either 128 or 256. `` with `` `BASE`; optional 4 and 512; optional 128 or 256, never both. `` This removes the mandatory-either reading while preserving mutual exclusion.
3. Added: “Kind 22 may have neither 128 nor 256: a successful entry read leaves `k_pending` clear, and those bits are added only by the pending-read exit path (`B:409–415`, `B:426`, `B:437–444`).” This records the emitter rationale.
4. Added: “Their joint absence is not a fault and has no refusal reason or priority; a wrong known-word class or both bits together is `FIELD_COMBINATION` at priority 4.” This makes classification explicit.
5. Added: “Kinds 2 and 41 have an allowed-bit mask of zero: any nonzero flag, including 16 or 8, is `RESERVED_FLAG` at priority 3, not merely `FIELD_COMBINATION`.” This resolves mask versus combination classification.
6. Added: “Their emitters construct flags as zero (`B:523`, `B:559`); the general priority table still applies when another fault coexists.” This gives provenance and preserves global priority.
7. Replaced “A present ftrace setting other than `"1"` is unsafe.” with the following four sentences, separating syntax from safety without changing the existing literal-safe-value rule:
   - “For category 1, the complete assembled text must match the ASCII grammar `[+-]?[0-9]+`, without whitespace: an optional sign followed by one or more decimal digits.”
   - “A non-integer value, including empty text, is `FIELD_COMBINATION` at priority 4, before setting-change or safety checks.”
   - “The frozen loader converts its integer state to text with `%d`, using -1 for an unreadable value, so it cannot emit alphabetic or empty ftrace text (`U:101–108`, `U:143–145`).”
   - “A syntactically valid ftrace setting other than the exact bytes `"1"` is `SETTING_UNSAFE` at priority 15; do not trim or numerically normalise it.”

The lexical integer rule does not convert the payload to a number or add an integer-width restriction to text. The existing safety comparison remains byte-exact.

## Sections 5–8 coverage audit

The review named record kinds that already appeared in some r2 inputs but whose restrictions were not independently challenged. The additions below target those restrictions as well as entirely absent cases. Numeric references identify complete scenario files, not scenario templates.

| Section | Rule or uncovered branch | Added scenarios |
|---|---|---|
| 5, 5.1, 5.3 | Positive process pid, positive ordinary sequence, zero diagnostic sequence, required ordinary flag 16 | 74–76, 79 |
| 5.1 | Point pre/sleep equality, equal point stamps, zero marker words, exit-state domain | 80–84 |
| 5.1 | Positive span start and ordered endpoints | 85, 86 |
| 5.1 | Known epoll word nonzero, known file class, mutually exclusive word flags | 87–89 |
| 5.1 | Required stop flags 32/2048; required unresolved-end flag; caller-match word class | 90–93 |
| 5.1 | Kind-62 zero word, kind-63 non-I/O word, kind-67 syscall domain | 94–96 |
| 5.1 | Refusal sequence, reason and unused-field restrictions; missing-first classification | 97–99, 136 |
| 5.1 | Stop equality for each of 53, 54, reason-3 61 and reason-3 68 | 103–106 |
| 5.1, 8 | Exit equality for reason-2 kinds 61 and 68 | 57, 107, 108 |
| 5.1 | Flags deliberately omitted by stop/nonwait/unresolved emitters | 166–169 |
| 5.2 | All six hook/stage pairs; hook-6 stack address; retained syscalls; birth versus ordinal interpretation; natural eligible failure; legal injected end-store | 43 |
| 5.2 | Invalid pair; bit-18 pair restriction and dependency on bit 17 | 44–46 |
| 5.2 | Reserved val bit 16 and bits 20–31; negative helper result; ownership domain | 47–49, 138 |
| 5.2 | Stored-syscall domain and hook-specific syscall restrictions | 50, 51, 139 |
| 5.2 | Hook ordinal scope; equal and nonzero word-read addresses; positive eligibility ordinal | 52–54, 140 |
| 5.2 | Injected errno and exclusion of task-birth interpretation | 55, 56 |
| 5.2 | Exit retries do not emit another kind 60 | 170 |
| 5.1, 5.3 | Legal exit/stop extent variants, pointer states 0/2, opaque pointer token | 57 |
| 5.1 | Kind-61 reason domain and zero slp1 | 58, 59 |
| 5.1 | Kind-68 reason domain, closing point snapshot and zero stop accounting | 60–62 |
| 5.3 | Kind-64 state domain, zero sleep fields, required flag 16 | 63, 64, 141 |
| 5.3 | Zero diagnostic accounting, scheduler val and equal stamps | 100–102 |
| 5.3 | Disabled-rule kinds remain unlisted | 142 |
| 6 | Zero run pid and sequence; unused payload fields | 77, 78, 111 |
| 6 | Kind-69 zero delta, positive wrapped subtraction, wrong delta and unterminated name | 65–68; ordinary positive evidence remains in 18 |
| 6 | Exact kind-70 payload | 69; nonfatal preservation remains in 20 |
| 6 | Positive reserved thread slot and out-of-range producer id | 70, 71; permitted counters and reserved zero slots remain in 21 |
| 6, 7 | Thread and pending stop-stamp equalities | 109, 110 |
| 6 | Terminal stamp equality, completion ordering, result domain and result/flag relationship | 112–115, 177 |
| 6 | Removed run kinds, zero text ts, zero invalidation category and zero pending payload | 143–146 |
| 6.1 | Multichunk payload byte order, interleaved categories, repeated completed messages | 118 |
| 6.1 | Orphan, skipped, restarted, unterminated and repeated chunk offsets; trailing bytes after NUL | 119–123, 171 |
| 6, 6.1 | Exact phase combination and concurrent phase-specific assembly | 124, 172 |
| 6.1 | Multiple distinct completed kind-72 messages in one phase | 173 |
| 6.2 | Unsafe integer ftrace, ftrace change, same-phase conflict and no numeric normalisation | 125–127, 174 |
| 6.2 | Uname changes are informational; missing phases are not invented; identical same-phase settings may repeat | 118 |
| 6.3 | Unknown category and duplicate opt-in | 72, 73 |
| 6.3 | Opt-in before every process record, before pending, start phase only and exact payload | 128–131 |
| 7 | Terminal write-error count independently matters; unknown close independently matters | 116, 117 |
| 7 | Missing or duplicated terminal does not supply an arbitrary boundary; optional evidence remains optional | 137, 147, 176 |
| 7 | Competing-fault priority, including grammar before run invalidation and lifetime checks | 148–165, 175; 126 covers changed before unsafe, and 16 retains invalidation before refusal |
| 8 | Equal-stamp ending-lifetime assignment, pid-local ambiguity, sequenced-first ties, sequence tie order, physical diagnostic tie order and diagnostic-only lifetime | 132 |
| 8 | Exit must be final; spans cannot cross exit; span ordering uses closure | 133–135 |
| 8 | First-flag rule restarts after pid reuse | 178 |

Existing r2 witnesses continue to cover raw field preservation, unknown-word placeholders, termination-bound equality, sequence gaps and duplicates, ordinary regression, physical delivery reordering, ambiguity rejection, first-flag placement, no synthetic exits, no empty trailing lifetimes, and no partial salvage.

The priority audit does not invent impossible competing faults: absence of a terminal cannot coexist with duplicate terminals, and the single-terminal position rule does not apply when terminals are duplicated. Cases 137 and 176 exercise those dependency boundaries.

Kind-72 messages remain whole-run invalidation evidence. Scenario 173 can distinguish acceptance of multiple grammatical messages from an erroneous local rejection; the closed INVALID output cannot expose their assembled contents. No claim is made that this output can inspect an internal message collection.

## Other file changes

- CLAIMS.tsv changes only its draft revision label and appends C33–C50. Original claim rows remain unchanged.
- MUTANTS.md retains its original content and appends the r3 witness table and its explanatory paragraph. Alternative faults in one appended row are separate required mutation variants, not a requirement to combine faults in one implementation.
- TASK.md changes its opening revision from r2 to r3, adds REVISION-r3.md to the excluded reading list, and replaces “For each scenario, in filename order:” with “For each of the 178 scenarios, in filename order:”.
- Scenarios 36–178 are new, input-only files.
- Scenarios 01–35 and REVISION-r2.md are retained unchanged.

## Compatibility and authoring boundary

The r2 answers for scenarios 01–35 remain exactly what the r3 text requires; no exception is identified. Those inputs contain no non-integer ftrace setting, no kind 22 lacking both 128 and 256, and no flagged kind 2 or 41. The clarified decisions therefore change none of their result objects, including raw projections and selected reasons.

This is a contract-text compatibility conclusion, not an executed comparison or a passing-status assertion. No gates, builds, evaluator runs or mutation runs were performed for this revision. No independent expected answers are included. The answer-writers must derive and freeze the complete r3 answer set under TASK.md.
