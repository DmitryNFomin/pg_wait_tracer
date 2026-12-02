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
