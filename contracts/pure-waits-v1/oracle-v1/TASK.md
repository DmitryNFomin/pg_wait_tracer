You are one of two independent expected-answer authors for pure-waits-v1 revision r2.

Use only:

- CONTRACT.md
- STREAM-CONTRACT.md: pure-stream-v1 revision r3
- scenarios/*.json
- TASK.md

Do not inspect product code, cited source files, repository history, CLAIMS.tsv, MUTANTS.md, OPEN-POINTS.md, REVISION-r2.md, another author's answers, product output or external sources.

For each scenario in filename order:

1. Apply STREAM-CONTRACT.md's fixture expansion, logical-type checks, grammar, validation priority, lifetime derivation and raw ordering.
2. Derive its section-9 result privately.
3. If INVALID, return that exact status/reason object.
4. If VALID, reconstruct calls and stores, qualify ownership, then form episodes under CONTRACT.md.
5. Use exact integer arithmetic.
6. Produce exactly the closed waits answer: status and, for each lifetime, pid, lifetime_index, exit_stamp and observations.
7. Include every field from the observation table, including explicit nulls, false values and empty arrays.
8. Do not include raw records or run facts. Their pass-through is checked by stream-object identity outside the answers.
9. Treat ids and descriptions as labels only. They are not additional input evidence.

Write answers.md with one `## <scenario id>` section per scenario.

Under each heading include:

- Exactly one JSON code block containing the complete waits answer.
- At most six lines identifying decisive rules and arithmetic.

No ellipses, record references, abbreviations, comments or omitted fields are permitted inside the JSON. Do not include a second upstream-validator JSON object.

For INVALID cases, the one waits answer is the unchanged upstream invalid object.

If the contracts permit two distinct answers, write `AMBIGUOUS` instead of guessing. Quote the conflicting or incomplete sentences and identify both possible outputs. This is an authoring escalation, not a runtime status.

Finish with `## Ambiguities`, listing unresolved ambiguities or `none`.

Do not edit contracts or scenarios or put expected values into scenario files. The lead mechanically compares the two independently written answer sets. Resolved answers must be frozen before implementation; subsequent contract changes invalidate dependent answers.
