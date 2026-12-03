# sites-v1 — wait-store sites, placement and table grammar (Refs #1007)

Revision r4 defines the wait-store sites, pointer assignments and latch controls that
the site inventory must identify, the placement rule for their probes, and version 2
of the table grammar. The bundle contains 46 hand-checkable synthetic instruction
graphs with 105 evaluations. It contains no scanner, no real-binary expected row and
no qualified table. Agreement of answers is not a passing implementation claim.
The real-binary tiers and the package fetch script follow in later units;
`MANIFEST.json` only records the package identities for those tiers.

- `CONTRACT.md` and `scenarios/` were written by the design adviser in four revisions.
  The contract, scenarios, claim inventory (`CLAIMS.tsv`), required deliberately broken
  versions (`MUTANTS.md`), manifest and revision notes are preserved verbatim from the
  supplied r4 bundle. The lead changed `MANIFEST.json`'s revision label from r3 to r4
  and nothing else in the bundle.
- `REVISION-r2.md` records r2 after an independent challenge. Revision r3 followed
  the first answer round, which showed that the answers could not be compared
  mechanically and that two points had been read differently; see `REVISION-r3.md`.
  Revision r4 followed a reference comparison reported as 51 of 54 evaluations equal
  (against the r3 evaluator, which is not in this repository):
  the evaluator exposed a default the text did not decide when no image type was
  supplied, on which both answer authors had happened to take the same reading.
  Both advisers then named further undecided sentences; see `REVISION-r4.md`.
- `oracle-v1/` preserves the r4 task and two independent answer sets. Set A
  (`answers-sol.md`) was written by gpt-6.1-sol via codex and set B
  (`answers-sonnet.md`) by Claude Sonnet. Each received only the contract, task and
  scenarios, in a directory holding no product code and no other answers. Their
  parsed objects agree on all 105 evaluations of the 46 scenarios, as measured by
  `oracle-v1/extract_expected.py --check`.
- `expected.json` contains only the agreed r4 answer-file objects, mechanically
  extracted by `oracle-v1/extract_expected.py`, keyed by `<scenario id>/<evaluation>`
  with keys sorted. The extractor requires exactly one JSON block per evaluation,
  the evaluations defined by each graph, and agreement between both answer sets.
  `--check` compares with the existing file without writing a file.
- `oracle-v1/history-r3/` preserves the previous answer round and its scenario 22
  tie-break. Over scenarios 01–36, `--history` measures 53 of 54 r3 sol/sonnet objects
  identical. The 22/base tie-break equals sol and differs from sonnet. All 54 r3 sol
  objects equal their r4 `expected.json` entries. These historical answers are not
  used to generate `expected.json`.
- `reference/` contains the Python standard-library reference evaluator
  (`evaluate.py`), brought to r4 by gpt-6.1-sol from the contract and scenarios only,
  starting from its own r3 evaluator, with no answers in its directory. This is the
  same model as answer set A, in a separate session. Its supplied task and report
  are preserved verbatim as `TASK.md` and `REPORT.md`. Its result objects equal
  `expected.json` on all 105 evaluations of the 46 graphs, as measured by
  `reference/run_all.py`. The runner compares each evaluation without keeping
  generated results. This is a reference evaluator for differential testing.
- `fixtures/` preserves the four kept version-1 tables named in CONTRACT.md §4.4.
  CONTRACT.md cites them by their original evidence paths; the copies here are the
  same bytes. `fixtures/SHA256SUMS` records their computed SHA-256 values. Keeping
  these migration inputs does not qualify them under version 2.

No author and no evaluator report named an ambiguity in r3 while a real undecided
point existed. Such reports are not evidence that the text is complete. The section
“Known unexercised rules” in `REVISION-r4.md` lists rules these graphs do not exercise;
those obligations remain for later work. No claim or mutant is marked passing here.

Re-run the independent-answer comparison and reference evaluation:

```sh
cd contracts/sites-v1
python3 -I oracle-v1/extract_expected.py --check
python3 -I reference/run_all.py
```

Re-run the historical measurements without writing anything:

```sh
python3 -I oracle-v1/extract_expected.py --history
```

An implementation change may not edit anything in this directory. Changing the
contract is its own reviewed change and invalidates every result that depended on it
(`docs/REWORK_PLAN_2026-11-11.md`, section 3).

## Sources cited by CONTRACT.md are not in this repository

CONTRACT.md cites the kept tables by their original evidence paths and refers to
the stricter `K16/F` census. Its abbreviation `K16` means
`tests/results/session-20261122-killtest/flagtest-20261123/killtest16`.
The cited path prefixes are:

```text
tests/results/session-20261122-killtest/flagtest-20261123/killtest16/j15/builds/
tests/results/session-20261122-killtest/flagtest-20261123/killtest16/j12/builds/
tests/results/session-20261122-killtest/flagtest-20261123/killtest16/F
```

At the time of this change those original evidence trees are untracked local
evidence of the proof step; they are not in this commit, so a reader of the
repository cannot follow those original paths. The four table files are included
here under `fixtures/` with the same basenames and bytes. The surrounding census,
challenge and execution evidence is not included. The contract's normative text
stands on its own and the external citations are provenance only.
The same holds for `tests/results/pure-mvp/u2/binaries-MANIFEST.json`, which `MANIFEST.json` names as
its source, and for the request files the revision notes mention.

`CONTRACT.md` is kept as its author wrote it for the answer-writers. Its status line ("No expected
answers or qualification results accompany this bundle") and its sentence that the answer round must be
repeated against r4 describe the moment of writing: that round has since been run, and its answers and
`expected.json` are in this directory. Qualification results still do not exist.


## Revision r5

Refs #1007. Revision r5 adds a typed-identity census of every executable write
and transfer effect, including loops, bulk operations and startup writes. It
follows the wait-event pointer and typed PGPROC relationships, retains uncertain
rooted effects as obligations, and partitions the complete write population into
counted dispositions. `PREMISES-r5.md` supplies the closed evidence records and
canonical comparison form. There are now 56 graphs and 157 evaluations; the 46
r4 graph files remain byte-identical.

Every census prints A1 (no stray or type-punned writes), A2 (member-array bounds)
and FRAME_STACK with their exact affected-site sets and counts, including zero.
Each applied A3 lifecycle declaration is printed separately with its one writer
and count 1. Stored-root copies and reconciled residual locations remain visible
as additional A1 dependencies without inflating its write count. The counts are
per evaluation, not a single corpus-wide premise: for example, `47/mixed-writes`
has A1=1, A2=0, frame=0; `47/frame-stack-effects` has A1=2, A2=0, frame=3;
`53/index-entry-register` has A1=0, A2=1, frame=0; and
`52/source-cited-declaration` has A1=0, A2=0, frame=0 and A3@100d=1.
Here the numeric prefixes abbreviate the corresponding graph ids.

Lifecycle declarations and location reconciliations use source identities and
normalized token hashes of the write statement and citation/ordering anchors.
They do not depend on a whole-function hash or a machine address. Each build
matches them automatically to its source, debug records and machine effects.
The writer set W compares source operations, object ranges, effects and
declarations, ignoring addresses, machine multiplicity and assumed/frame/unrelated
counts. A routine minor release of the same PostgreSQL major and distributor,
with equal W, valid declaration/reconciliation matches and unchanged kernel and
collection mechanism, needs neither a person nor another box run. Every build
still runs the static census and matching inside the less-than-24-hour table job.
A missing or ambiguous match, changed declared statement/anchor, changed pointer-
assigning function set, new whole-object writer or new typed overlap names a
static refusal. Human work follows a named refusal or failed required check.
A new major or kernel identity, changed or unestablished W, changed pointer-
assigning function set, or newly discovered direct overlap/whole-object writer
requires a fresh full watchpoint run. Kernel errata within the same release line
require automated register-smoke, same-value and inheritance controls; their
failure invalidates reuse. A reuse certificate binds the old evidence and both
builds, retains all printed premises, and never calls old samples observations
of the new binary.

The watchpoint check is a runtime prerequisite deferred to a later unit.
The ten watchpoint cases and three external-code cases listed in `REVISION-r5.md`
are **13 runtime cases not evaluated here**. The static reference validates runtime
input syntax but refuses a requested runtime verdict with an unsupported-assessment
error. The later implementer unit owns the verifier, collector and synthetic
runtime tests, and the Linux unit owns collection and execution. Static agreement
here does not qualify a real binary. The first reuse certificate also needs a
completed watchpoint run and a second matching minor build.

The owner's decisions are preserved in `REVISION-r5.md`, from the two comments:

> Sites guarantee wording: (a) — follow my_wait_event_info and every typed PGPROC access (including loops and memset-style startup calls), print the explicit no-stray/type-punned-write assumption with its count, and back it with the runtime watchpoint check per kernel (if virtualized gate boxes lack debug registers, run the watchpoint check on the dedicated qualification box).

> sites-v1 r5 is thorough, so keep it strictly time-boxed to the lead's planned scope (one limited-round contract revision + one implementer round + the watchpoint run), and make sure it doesn't turn daily minor-release site-table updates (<24 h CI) into a heavy manual process.

> (a) — Approved: carry the three additional printed premises (array bounds, stack frame, declared lifecycle) alongside A1, each printed with its exact count and corroborated by the watchpoint check as drafted. Proceed with sites-v1 r5 (using the limited answer round as with as-of), and keep it bounded so sites doesn't grow into a bottleneck on the core MVP path or break the automated <24 h minor-release table workflow.

The design adviser, gpt-6-astra, wrote r5 in a revision round and a completion
round after an independent challenge by Claude Fable. The supplied bundle was
assembled mechanically. The landed contract, claims, mutants, manifest, premises,
revision note, task, permitted list and new scenarios retain their supplied bytes.
The reference was brought to r5 by gpt-6.1-sol via codex from the contract,
premises and scenarios only, with no answers in its directory. Its supplied
`TASK.md` and `REPORT.md` are preserved. `reference/run_all.py` is unchanged.
The sole edit to the supplied evaluator locates the fixture in the contract root:

```diff
-    data = (Path(__file__).resolve().parent / 'fixtures/premise-source-r5.txt').read_bytes()
+    data = (Path(__file__).resolve().parent.parent / 'fixtures/premise-source-r5.txt').read_bytes()
```

The limited answer round adds a second layer under `oracle-v1/overlay-r5/`.
The base task, sol and Sonnet answer files, r3 history and revision notes r2–r4
remain unchanged. The r5 sol answers were written by hand by gpt-6.1-sol via
codex in a fresh session; the r5 Sonnet answers were written by hand by Claude
Sonnet in a fresh agent. Each worked in isolation with the same twenty-file
packet and its self-excluding SHA-256 manifest, without product output,
reference output or the other answers. Composition verifies every manifest line
against the landed files before using either answer set.

`PERMITTED-r5.tsv` lists 59 evaluations in order: 52 new and seven re-derived r4
objects. Both answer sets parse to exactly those keys, without duplicates, and
agree on 57 of 59 complete objects. The two remaining decisions are recorded in
`RECONCILIATION.tsv`: `35-unrelated-write/unproven-destination-with-nop` and
`57-assumed-placement/no-census-request`, both choosing sol. The exact deciding
sentence, occurring once in the contract, is:

> Without a census request retain r4 classification/placement behavior; without a watchpoint request impose no runtime-evidence blocker.

Neither evaluation requests census. Sol retains the r4 refusal, sidecar records
and blocker for the unproven write at 100d; Sonnet applied the census-only rule
and omitted them. The sentence decides the cases; the decision uses neither a
majority nor the reference. For the seven re-derived r4 evaluations, both writers
match the base on six and sol matches it on the seventh. The other 98 r4 objects
are carried unchanged. Composition also requires every selected re-derived
object to equal the base, so all 105 r4 objects remain unchanged, with 52 new
objects yielding 157 total and `r4_changed=0`.

The external lead reconciliation record described the same 57 agreements and
two decisions, then compared the selected 59 objects and the other 98 retained
r4 objects with the independent reference, reporting zero differences. It
recorded two task-wording defects reported by Sonnet (diagnostic O rows unstated
and hyphen versus en dash in R1–R3); neither changed an answer. Our landed runner
measures all 157 objects equal to the reference, with zero differences. These
measurements corroborate the record; they do not supply expected values.
The preserved r3 history still measures 53/54 writer agreements, its scenario-22
tie-break equals sol only, and all 54 r3 sol objects equal the retained r4 layer.

`expected.json` now contains the sorted composition of the base answer objects
and the selected overlay objects. Base `--check` compares all 105 r4 objects in
either a complete base file or a complete composed file; `--history` retains its
r3 measurements. `--compose` performs the additional manifest, ordered key-set,
agreement, reconciliation and r4-preservation checks before writing. With
`--check` it compares every composed object and writes nothing. Re-run from the
repository root:

```sh
cd contracts/sites-v1
python3 -I oracle-v1/extract_expected.py --check
python3 -I oracle-v1/extract_expected.py --compose --check
python3 -I oracle-v1/extract_expected.py --history
python3 -I reference/run_all.py
(cd fixtures && shasum -a 256 -c SHA256SUMS)
```

To regenerate the composition from the preserved answer layers, use
`python3 -I oracle-v1/extract_expected.py --compose` in the same directory.

The original README above describes r4 at its landing; this section records the
r5 additions and supersedes its description of `expected.json` and the current
reference. The normative contract's pre-answer status refers to authoring time.
The external r5 authoring and reconciliation archive is
`tests/results/pure-mvp/u2/r5/` (including `bundle-r5b/`, `answers-r5/`,
`reference-r5/` and `RECONCILE-r5-step1.md`); its source documents, assembly
report, amendment drafts and `UNITS-r5.md` are not part of this repository landing.
The isolated packet provenance is `pgwt-cache/oracle/sites-v1-r5/`, outside the
repository. Those paths and the older evidence paths listed above identify
provenance, not dependencies needed to reproduce this static comparison.
The synthetic source fixture is included as `fixtures/premise-source-r5.txt`
and its SHA-256 is appended to the four preserved fixture hash lines. Matching
production source packages, watchpoint artifacts and real-binary qualification
remain external work; no such qualification is claimed here.
