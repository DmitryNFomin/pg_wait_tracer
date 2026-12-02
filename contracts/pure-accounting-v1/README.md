# pure-accounting-v1 — time classes, measured scheduler split and counts (Refs #1007)

Revision r2 accounts for recorded evidence per process lifetime and query window.
It partitions time into disjoint classes: named wait, kernel call with unknown
word, time whose end or owner is not established, outside any wait, and uncovered
time. Uncertain time retains its cause and wait word when established. It gives
on-CPU, run-queue and asleep figures from the recorder's cumulative totals, with
the basis `measured`, and observed counts. A figure that cannot be given is
withheld with a reason, never shown as zero. Scheduler figures are measured, not
exact; the contract invents no error bound.

This increment defines no storage, publication while recording, aggregation
across backends or display. No product implementation of this contract exists
yet. Agreement between answers is not a passing implementation claim.

- `CONTRACT.md` and the 90 `scenarios/*.json` inputs were written by the design
  adviser. The supplied contract, scenarios, claim inventory (`CLAIMS.tsv`),
  required deliberately broken versions (`MUTANTS.md`), revision notes
  (`REVISION-r2.md`) and evidence limits (`OPEN-POINTS.md`) are preserved verbatim.
  They describe the bundle as its author supplied it: the statements in `OPEN-POINTS.md` section 10 and in
  the authoring notes of `REVISION-r2.md` that the bundle contains no expected answers and that no repository
  file was edited predate `oracle-v1/`, `expected.json` and `reference/`, which were added afterwards.
  Revision r2 applies the findings of an independent challenge. That challenge
  also measured the draft's rules on 86 kept recordings of the frozen test build
  using one unreviewed implementation. The figures and their limits are in
  [“Measured on kept recordings”](REVISION-r2.md#measured-on-kept-recordings)
  and [OPEN-POINTS.md](OPEN-POINTS.md); they are supplied measurements of r1,
  not an r2 qualification. These files do not establish passing implementation
  status; the scenarios contain inputs only.
- `oracle-v1/` preserves the supplied task and independent answers verbatim.
  Set A (`answers-sol.md`) was written by gpt-6.1-sol via codex over all
  evaluations. Set B was written by three separate Claude Sonnet sessions, each
  given only the three contracts, task and scenarios and assigned one range:
  1–30 (`answers-sonnet-a.md`), 31–60 (`answers-sonnet-b.md`) and 61–90
  (`answers-sonnet-c.md`). The extractor measured 212 sections in A and 212 in
  the disjoint union B; their parsed result objects agree on all 212 evaluations
  across 90 scenarios.
- `expected.json` contains those answer-file objects, extracted mechanically by
  `oracle-v1/extract_expected.py`, keyed by full scenario filename id and
  zero-based window index (`<filename stem>/<window index>`), with keys sorted.
  The numeric prefix of each scenario filename identifies its answer sections;
  each entry of its `windows` list requires an answer. The extractor requires
  complete, disjoint set-B ranges, one JSON block per evaluation and agreement
  between A and B. `--check` compares this result with the existing file without
  writing a file.
- `reference/` contains the Python standard-library reference evaluator
  (`accounting.py`), written by gpt-6.1-sol in a separate session given only the
  three contracts and scenarios, with the two upstream reference evaluators as
  libraries and no answers in its directory. Its supplied instructions and
  report are preserved verbatim as `TASK.md` and `REPORT.md`. Its result objects
  equal `expected.json` on all 212 evaluations across 90 scenarios, as measured
  by `reference/run_all.py`. This is a reference evaluator for differential
  testing, not product code. The runner compares each window of each scenario
  without keeping generated results.

`STREAM-CONTRACT.md` and `WAITS-CONTRACT.md` in the supplied task files mean
`contracts/pure-stream-v1/CONTRACT.md` at revision r3 and
`contracts/pure-waits-v1/CONTRACT.md` at revision r2, respectively. Neither is
copied here. Their SHA-256 values are:

```text
4bc4760064aef3165b0eb8ab608f3eed0b661573b860d72c91387f78d5f5bfbd  contracts/pure-stream-v1/CONTRACT.md
08c1e72c49e7e53fcee1725ee179d501382ef1e80d5502de68e8953b090b570f  contracts/pure-waits-v1/CONTRACT.md
```

The upstream reference-session files `u1/reference-r3/validate.py` and
`u1b/reference-r2/waits.py` were verified byte-identical to
`contracts/pure-stream-v1/reference/validate.py` and
`contracts/pure-waits-v1/reference/waits.py`, respectively. The short
`reference/stream_validate.py` and `reference/waits.py` shims load those existing
evaluators under the module names used by `accounting.py`, retaining their
shared stream validator rather than copying either library.

No author reported an ambiguity in the contract rules. Such reports are not
evidence that the text is complete. The reference report separately records two
CLI task ambiguities outside the supplied fixtures. See
[“Known unexercised rules”](REVISION-r2.md#known-unexercised-rules) and
[OPEN-POINTS.md](OPEN-POINTS.md). How time in a wait still open at the stop is
displayed is reserved for an owner decision: one unnamed bucket, or under the
wait's name marked “open at stop, end unknown”. Both displays are derivable from
the output without a contract change; neither makes that support a completed
wait duration.

Re-run the independent-answer comparison and reference evaluation:

```sh
cd contracts/pure-accounting-v1
python3 -I oracle-v1/extract_expected.py --check
python3 -I reference/run_all.py
```

An implementation change may not edit anything in this directory. Changing the
contract is its own reviewed change and invalidates every result that depended
on it (`docs/REWORK_PLAN_2026-11-11.md`, section 3).

## Sources cited by CONTRACT.md are not in this repository

CONTRACT.md cites the frozen test build, measurements and decision texts by path
and line (its abbreviations `K`, `B`, `U`, `J`, `D`, `H`, `W`, `S`). At the time
of this change those external source files exist only as untracked local
evidence of the proof step; they are not in this commit or on master, so a reader
of the repository cannot follow those original citations. The cited paths and
prefixes are:

- `tests/results/session-20261122-killtest/flagtest-20261123/killtest16/`
  (`K`), including `j15/k22.bpf.c` (`B`), `j15/k22.c` (`U`),
  `j12/rq-diag/RESULT.md` (`J`) and `DECISIONS-A-E-comment.md` (`D`).
- `docs/PURE_TRACING_MVP_HANDOVER_2026-11-28-v2.md` (`H`).
- `tests/results/pure-mvp/u1b/bundle-r2/CONTRACT.md` (`W`), whose repository
  counterpart is `contracts/pure-waits-v1/CONTRACT.md` at the hash above.
- `tests/results/pure-mvp/u1/bundle-r3/CONTRACT.md` (`S`), whose repository
  counterpart is `contracts/pure-stream-v1/CONTRACT.md` at the hash above.

The decision text `D` is also issue #1007, comment 7292048943. The frozen
recorder sources are due to enter the repository with the unit that ports the
recorder; until then the contract's normative text stands on its own and the
citations are provenance only. The saved research measurements cited by
`OPEN-POINTS.md` and `REVISION-r2.md`, including the external
`tests/results/pure-mvp/u1c/fable-scratch/` evidence and its 86 raw recordings,
are also external evidence, not fresh qualification results or a source of
expected answers.
