# pure-stream-v1 — the frozen recorder's 64-byte record stream (Refs #1007)

Revision r2 describes the stream emitted by the frozen test build k22: its wire layout,
record grammar, process lifetimes, sequencing, whole-run validity and raw projection. It also
defines the authorised reader nice-value opt-in category, which k22 does not yet emit.
`VALID` is a statement about the supplied bytes and the two writer inputs, not qualification
of a recorder or proof of coverage, accuracy or completeness. It does not authorise publishing
a number. This increment defines no durations, accounting buckets, windows, storage format
or partial-run salvage. No product implementation of this contract exists yet.

- `CONTRACT.md`: written by the design adviser. Revision r2 (`REVISION-r2.md`) applies the
  twelve findings of an independent challenge. Both files are preserved verbatim.
- `CLAIMS.tsv` and `MUTANTS.md`: the claim inventory and required deliberately broken versions;
  these files do not establish passing implementation status.
- `scenarios/*.json`: 35 inputs, no expected values.
- `oracle-v1/`: two answer sets written independently from the contract files only, one by
  gpt-6.1-sol via codex (`answers-sol.md`) and one by Claude Sonnet (`answers-sonnet.md`), in
  directories holding no product code and no other answers. `TASK.md` is the instruction both
  received. Neither reported ambiguity. Extracting and comparing their full parsed result
  objects gives 35 of 35 identical.
- `expected.json`: those agreed result objects, extracted mechanically by
  `oracle-v1/extract_expected.py`, keyed by scenario id with keys sorted. `--check` compares
  both answer sets and this file without writing a file; missing scenarios or differences fail.
- `reference/`: the reference evaluator (`validate.py`, Python standard library), written by
  gpt-6.1-sol from the same contract and scenario inputs, with no answers in its directory.
  Its instructions and report are preserved as `TASK.md` and `REPORT.md`. Running it over
  all 35 scenarios gives 35 of 35 result objects equal to `expected.json`. It is a reference
  evaluator for differential testing, not product code. `run_all.py` performs this comparison
  without keeping generated results.
- `reference/migration-check.tsv`: the supplied migration check for 86 kept raw streams of
  frozen test build k22. Its first comment records the external-input boundary and supplied
  writer status. Those raw inputs are not included here; this is migration evidence, never
  a source of expected answers or qualification evidence.

Re-run the independent-answer comparison and reference evaluation:

```sh
cd contracts/pure-stream-v1
python3 -I oracle-v1/extract_expected.py --check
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

## Points no scenario pins (to be decided in the next revision)

An independent review found three places where CONTRACT.md leaves a choice that `reference/validate.py` makes
silently and that none of the 35 scenarios exercises, so the two answer sets never had to agree on them:

- a kind-71 ftrace setting whose text is not an integer: the evaluator answers FIELD_COMBINATION, while the
  sentence "a present ftrace setting other than "1" is unsafe" can be read as SETTING_UNSAFE;
- a kind-22 record with neither flag 128 nor flag 256: the evaluator accepts it, while the record table says
  "either 128 or 256";
- a kind-2 or kind-41 record with flag 16: the evaluator answers RESERVED_FLAG, while the text treats "flags
  exactly 0" as a field-combination rule.

Many record kinds also have no scenario at all (the kind-60 hook rules, kinds 61, 64, 68, 69, 70 and others); the
evaluator's rules for them are checked by no frozen answer. A later revision must add scenarios or deciding
sentences before an implementation is qualified against this contract.
