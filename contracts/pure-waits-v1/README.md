# pure-waits-v1 — ordered wait observations from a valid stream (Refs #1007)

Revision r2 turns a `VALID` section-9 result of pure-stream-v1 revision r3 into
ordered wait observations per process lifetime, with the owner's decisions A–E
as rules. It defines no CPU, run-queue or sleep accounting, query windows,
aggregation or storage; those belong to later increments. No product implementation
of this contract exists yet. Agreement between answers is not a passing
implementation claim.

- `CONTRACT.md` and the 95 `scenarios/*.json` inputs were written by the design
  adviser. The supplied contract, scenarios, claim inventory (`CLAIMS.tsv`),
  required deliberately broken versions (`MUTANTS.md`), revision notes
  (`REVISION-r2.md`) and evidence limits (`OPEN-POINTS.md`) are preserved verbatim.
  Revision r2 applies the 19 findings of an independent challenge, including an
  r1 rule that contradicted decision B and a stated guarantee that was false
  against the frozen build. These files do not establish passing implementation
  status; the scenarios contain inputs only.
- `oracle-v1/` preserves the supplied task and independent answers verbatim.
  Set A (`answers-sol.md`) was written by gpt-6.1-sol via codex over all 95
  scenarios. Set B was written by three separate Claude Sonnet sessions, each
  given only the two contracts, task and scenarios and assigned one range:
  1–32 (`answers-sonnet-a.md`), 33–64 (`answers-sonnet-b.md`) and 65–95
  (`answers-sonnet-c.md`). The extractor measured 95 sections in A and 95 in the
  disjoint union B; their parsed result objects agree on all 95 scenarios.
- `expected.json` contains those answer-file objects, extracted mechanically by
  `oracle-v1/extract_expected.py`, keyed by scenario id with keys sorted. The
  extractor requires complete, disjoint set-B ranges, one JSON block per
  scenario and agreement between A and B. `--check` compares this result with
  the existing file without writing a file.
- `reference/` contains the Python standard-library reference evaluator
  (`waits.py`), written by gpt-6.1-sol in a separate session given only the two
  contracts and scenarios, with the stream contract's reference validator as a
  library and no answers in its directory. Its supplied instructions and report
  are preserved verbatim as `TASK.md` and `REPORT.md`. Its result objects equal
  `expected.json` on all 95 scenarios, as measured by `reference/run_all.py`.
  This is a reference evaluator for differential testing, not product code.
  The runner compares each scenario without keeping generated results.

`STREAM-CONTRACT.md` in the supplied task files means
`contracts/pure-stream-v1/CONTRACT.md` at revision r3. It is not copied here.
Its SHA-256 is:

```text
4bc4760064aef3165b0eb8ab608f3eed0b661573b860d72c91387f78d5f5bfbd  contracts/pure-stream-v1/CONTRACT.md
```

The supplied reference session's `stream_validate.py` was verified byte-identical
to `contracts/pure-stream-v1/reference/validate.py`. The three-line
`reference/stream_validate.py` shim loads that existing validator under the
module name used by `waits.py`, rather than retaining a second copy.

No author reported an ambiguity. Such reports are not evidence that the text is
complete: the first two contracts each had an undecided point behind such
reports. See “Known unexercised rules” in `REVISION-r2.md` and the evidence limits
in `OPEN-POINTS.md`. One open point is reserved for an owner decision: what to
show for a backend's first store-timed wait when that store is the first evidence
of its wait word. The contract currently shows “start not observed” and no
duration. The optional alternative in R15 is inactive.

Re-run the independent-answer comparison and reference evaluation:

```sh
cd contracts/pure-waits-v1
python3 -I oracle-v1/extract_expected.py --check
python3 -I reference/run_all.py
```

An implementation change may not edit anything in this directory. Changing the
contract is its own reviewed change and invalidates every result that depended
on it (`docs/REWORK_PLAN_2026-11-11.md`, section 3).

## Sources cited by CONTRACT.md are not in this repository

CONTRACT.md cites the frozen test build and decision texts by path and line
(its abbreviations `K`, `B`, `U`, `D`, `H`, `SC`). At the time of this change
those source files exist only as untracked local evidence of the proof step;
they are not in this commit or on master, so a reader of the repository cannot
follow those original citations. The cited paths and prefixes are:

- `tests/results/session-20261122-killtest/flagtest-20261123/killtest16/`
  (`K`), including `j15/k22.bpf.c` (`B`), `j15/k22.c` (`U`),
  `DECISIONS-A-E-comment.md` (`D`), and the cited `j10/`, `j15/` and `j20/` files.
- `docs/PURE_TRACING_MVP_HANDOVER_2026-11-28-v2.md` (`H`).
- `tests/results/pure-mvp/u1/bundle-r3/CONTRACT.md` (`SC`), whose repository
  counterpart is `contracts/pure-stream-v1/CONTRACT.md` at the hash above.

The decision text `D` is also issue #1007, comment 7292048943. The frozen
recorder sources are due to enter the repository with the unit that ports the
recorder; until then the contract's normative text stands on its own and the
citations are provenance only. The saved research measurements cited by
`OPEN-POINTS.md` and `REVISION-r2.md` are also external evidence, not fresh
qualification results or a source of expected answers.
