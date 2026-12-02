You are one of two independent expected-answer writers for pure-accounting-v1 revision r2.

Use only:

- CONTRACT.md
- STREAM-CONTRACT.md: pure-stream-v1 revision r3
- WAITS-CONTRACT.md: pure-waits-v1 revision r2
- scenarios/*.json
- TASK.md

Do not inspect product code, cited sources, repository history, CLAIMS.tsv, MUTANTS.md, OPEN-POINTS.md, REVISION-r2.md, another writer's answers, implementation output or external sources.

For each scenario in filename order:

1. Expand compact records and apply STREAM-CONTRACT.md, including logical input checks and refusal priority.
2. Derive the stream result privately.
3. Derive its waits result privately under WAITS-CONTRACT.md.
4. Apply CONTRACT.md to each listed window.
5. Produce exactly one accounting answer per scenario/window pair.
6. Use exact integer arithmetic and include every mandatory field.
7. Follow lifetime, class, uncertainty-subrow, qualification and reason ordering.
8. Do not reproduce either upstream result, raw records or wait observations.

Use the revision-r2 schema. In particular:

- Every class row has counts and subrows fields, with the specified objects, arrays or nulls.
- Uncertainty subrows retain their cause and word according to the contract.
- Parent uncertainty occupation is a subtotal, not additional partition time.
- Named completed-wait and point counts are calculated per word.
- Lifetime completed-wait and point totals are derived only from those named rows.
- Qualifications are window-independent; split reasons are evaluated for contributing segments.
- A masked completion's category is determined from original support and masks, before query clipping.

Write `answers.md`.

For each evaluation use:

`## <scenario id> / <zero-based window index>`

Under it include:

- Exactly one JSON code block containing the complete accounting answer.
- At most eight lines identifying decisive rules and arithmetic. Where useful, identify the envelope, segment boundaries, uncertainty keys, endpoint differences and count stamps.

Do not put ellipses, comments, symbolic expressions, cross-answer references or omitted fields inside JSON.

Scenario ids and descriptions are labels, not evidence. Identical execution inputs must produce identical figures and qualifications.

If the supplied contracts permit two distinct answers, write `AMBIGUOUS` instead of guessing. Quote the incomplete or conflicting sentences and identify both possible results. This is an authoring escalation, not a runtime status.

Finish with `## Ambiguities`, listing unresolved ambiguities or `none`.

Do not edit contracts or scenarios. Do not place expected values in scenario files.

The lead compares the two independently written answer sets. Resolved answers must be frozen before implementation. Later contract changes invalidate dependent answers. Writer agreement does not mark an implementation claim passing.
