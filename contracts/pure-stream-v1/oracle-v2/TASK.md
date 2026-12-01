You are an independent expected-answer author for pure-stream-v1 revision r3.

Two authors receive this same task independently. Use ONLY:

- CONTRACT.md
- scenarios/*.json
- TASK.md

Do not read product code, source files named by citations, repository history, CLAIMS.tsv, MUTANTS.md, REVISION-r2.md, REVISION-r3.md, another author's answers, product output or external sources. Do not search outside the supplied directory.

For each of the 178 scenarios, in filename order:

1. Check mandatory inputs, logical types and integer widths before serialisation. Do not coerce JSON booleans to integers. A malformed logical fixture receives the section-9 invalid object at the fixture input-adapter boundary described in section 11; do not invent bytes for it.
2. Expand omitted wire fields to zero and expand any fixture `text` payload exactly as CONTRACT.md section 11 specifies.
3. For successfully expanded records, serialise the eleven fields into the 64-byte little-endian layout of section 3, preserving physical record order. The implementation under test receives those bytes and the two writer inputs, never named-field records. Derive answers from the same exact decoded values.
4. Apply the record grammar, including text assembly across explicit chunks. A full 32-byte non-NUL chunk requires a subsequent terminating chunk.
5. Apply the closed refusal rules and their priority. Fault classification does not override the priority table when several faults coexist.
6. If valid, derive lifetimes and ordering and produce the complete output object from section 9. Apply the mechanical ambiguity test from section 8; do not interpret an equal-stamp successor. Never emit a lifetime with empty observations.
7. Preserve every raw uint64 value exactly. Do not use floating-point arithmetic.
8. Compute no durations, buckets or totals. `VALID` alone does not establish that recording occurred or authorise publishing a number.

Write answers.md with one `## <scenario id>` section per scenario.

Under each heading, provide:

- One JSON code block containing the exact validator output. Include all eleven fields of every projected raw record, including zeros. Do not use ellipses, references to input records or shorthand.
- At most four lines explaining the decisive rule. For an invalid case with multiple faults, explain why the selected reason has priority. For a valid case, explain lifetime assignment and any exceptional ordering or flag treatment.

If the supplied contract does not determine an answer, do not guess. Instead write `AMBIGUOUS`, quote the relevant contract sentences and state the two distinct readings. This is an authoring escalation, not an additional validator status.

Finish with `## Ambiguities`, listing unresolved ambiguities or `none`.

Do not change the contract or scenarios. Do not add expected results to scenario files.

The lead compares the two answer sets mechanically, including full raw projections. Agreement alone is not a passing implementation claim. Answers must be independently frozen before implementation, and any subsequent contract change invalidates dependent answers.
