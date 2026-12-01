# pure-stream-v1 — the frozen recorder's 64-byte record stream (Refs #1007)

Revision r3 describes the stream emitted by the frozen test build k22: its wire layout,
record grammar, process lifetimes, sequencing, whole-run validity and raw projection. It also
defines the authorised reader nice-value opt-in category, which k22 does not yet emit.
`VALID` is a statement about the supplied bytes and the two writer inputs, not qualification
of a recorder or proof of coverage, accuracy or completeness. It does not authorise publishing
a number. This increment defines no durations, accounting buckets, windows, storage format
or partial-run salvage. No product implementation of this contract exists yet.

- `CONTRACT.md` and the 143 new `scenarios/*.json` inputs were written by the design adviser.
  The supplied contract, claim inventory (`CLAIMS.tsv`), required deliberately broken versions
  (`MUTANTS.md`) and revision notes (`REVISION-r3.md`) are preserved verbatim. These files
  do not establish passing implementation status. There are 178 scenario inputs, with no
  expected values; the original 35 scenario files are unchanged.
- `oracle-v1/` preserves the r2 answer round unchanged: independent answers by gpt-6.1-sol
  via codex and Claude Sonnet, their task and their extractor.
  Its `extract_expected.py` was written for the 35 scenarios of r2: run against this directory it reports
  the 143 newer scenarios as missing from the r2 answers and fails. It is kept as history; use `oracle-v2/`.
- `oracle-v2/` preserves the r3 task and independent answers. Set A (`answers-sol.md`) was
  written by gpt-6.1-sol via codex over all 178 scenarios. Set B was written by three
  separate Claude Sonnet sessions, each given only the contract, task and scenarios and
  assigned one range: 1–65 (`answers-sonnet-a.md`), 66–121 (`answers-sonnet-b.md`) and
  122–178 (`answers-sonnet-c.md`). Both sides used helper scripts of their own.
  Their parsed objects were identical on 177 of 178 scenarios. In scenario 28, set B
  ordered one process's observations differently. A further isolated Claude Sonnet session
  derived scenario 28 alone (`answers-tiebreak-28.md`); its object equals set A's and the
  r2 answer. No author reported an ambiguity. The independent review of r2 showed that
  such reports are not evidence that the text is complete.
- `expected.json` contains the answer-file objects, extracted mechanically by
  `oracle-v2/extract_expected.py`, keyed by scenario id with keys sorted. The extractor
  requires complete, disjoint set-B ranges, one JSON block per scenario, agreement except
  for scenario 28, and a tie-break equal to A and different from B. `--check` compares this
  result with the existing file without writing a file. All 35 r2 entries remain equal
  as parsed JSON to their counterparts in r3.
- `reference/` contains the Python standard-library reference evaluator (`validate.py`),
  brought to r3 by gpt-6.1-sol from the contract and scenarios only, starting from its own
  r2 evaluator. Its supplied instructions and report are preserved as `TASK.md` and
  `REPORT.md`. Its result objects equal `expected.json` on all 178 scenarios. It is a
  reference evaluator for differential testing, not product code. `run_all.py` performs
  this comparison without keeping generated results.
- `reference/migration-check.tsv` was re-run with the r3 evaluator over 86 kept raw streams
  of frozen test build k22. Its first comment records the external-input boundary and
  supplied writer status. Those raw inputs are not included here; this is migration
  evidence, never a source of expected answers or qualification evidence.

Re-run the independent-answer comparison and reference evaluation:

```sh
cd contracts/pure-stream-v1
python3 -I oracle-v2/extract_expected.py --check
python3 -I reference/run_all.py
```

An implementation change may not edit anything in this directory. Changing the contract is
its own reviewed change and invalidates every result that depended on it
(`docs/REWORK_PLAN_2026-11-11.md`, section 3).

## Sources cited by CONTRACT.md are not in this repository

CONTRACT.md cites the frozen test build and the decision texts by path and line (its abbreviations `B`, `U`,
`L15`, `L10`, `L6`, `LG`, `H`, `D`). At the time of this change those files exist only as untracked local
evidence of the proof step; they are not in this commit or on master, so a reader of the repository cannot follow
the citations. The same holds for the 86 raw streams behind `reference/migration-check.tsv`. The files as cited
have these SHA-256 values:

```text
9593516deda457403b3feec5ab8c732056252da884225ddf91a268e36bce4d10  tests/results/session-20261122-killtest/flagtest-20261123/killtest16/j15/k22.bpf.c
4e460d39196e77f549255d4a805dfb2fe0b845937266574ca10529286952d782  tests/results/session-20261122-killtest/flagtest-20261123/killtest16/j15/k22.c
6cbc650f6e635d2d5f4173da62f912737ad28738ab6e98717ae45c4c6fe57643  tests/results/session-20261122-killtest/flagtest-20261123/killtest16/j15/LAYOUT.txt
858f2b2cbb12df9907fbcb12b5851feeb787e846804bf6b7925bd293d2cfd263  tests/results/session-20261122-killtest/flagtest-20261123/killtest16/j10/LAYOUT.txt
ab11058e4e91a13d671e8b5308461101985cc218aee0d7b8bbcdd8971a461342  tests/results/session-20261122-killtest/flagtest-20261123/killtest16/j6/LAYOUT.txt
fee5ac86b5878213d98a5b3dd759d1c5a42df424a21d8e57b7e8f309fb57c624  tests/results/session-20261122-killtest/flagtest-20261123/killtest16/g/LAYOUT.txt
2af0e3e71d807a82a2f6d43212c456479674deb7c75620dc7775795033437e60  docs/PURE_TRACING_MVP_HANDOVER_2026-11-28-v2.md
a29bad3878dcbd4791f8ebf0d0362fb4b1c92f5ccd7f7628f120cb94e55cbe7f  tests/results/session-20261122-killtest/flagtest-20261123/killtest16/DECISIONS-A-E-comment.md
```

The decision text `D` is also issue
#1007, comment 7292048943. The frozen recorder sources are due to enter the repository with the unit that ports
the recorder; until then the contract's normative text stands on its own and the citations are provenance only.

## Revision history

- r2: 35 cases; the change that added this contract. `REVISION-r2.md` and `oracle-v1/`
  retain that history.
- r3: decides the three points the independent review of r2 found unpinned and adds 143
  cases for record kinds and rules that had no case, for 178 cases total. See `REVISION-r3.md`.
