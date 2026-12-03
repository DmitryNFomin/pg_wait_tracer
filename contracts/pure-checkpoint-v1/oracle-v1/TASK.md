# Independent answer-writing task

Revision r4. Refs #1007.

Two authors independently derive answers for the supplied pure-checkpoint-v1 r2 scenario set.

Each author receives only:

- CONTRACT.md.
- STREAM-CONTRACT.md, supplied unchanged from pure-stream-v1 r3.
- Every JSON file in scenarios/.
- This TASK.md.

Use different model families. Each author works without product code, product output, the other author's work, the earlier answer set, the challenge encoder/replay, or cited source files. Neither author consults the other until both answer sets are frozen.

## Deliverables

For every scenario, write one JSON file containing exactly the CONTRACT.md R16 result object. Preserve its scenario filename under your own answer directory. Do not add an id, explanation, wrapper or extra key.

Write AMBIGUITIES.md containing only questions that the supplied contracts do not determine. For each question, identify the exact rule and smallest witness. Do not invent a default or amend either contract.

Write METHOD.md describing:

1. Logical fixture validation and default expansion.
2. Enum, sample and record encoding.
3. Length, offset, link and checksum calculations.
4. Duplicate, corruption and truncation processing.
5. Framing and checkpoint-semantic evaluation.
6. Counter histories, failure classes and incomplete-check streaks.
7. Reader prefix checks, certificate diagnostics and cut selection.
8. Split-cursor derivation.
9. FINAL processing and unchanged S evaluation.
10. Independently hand-checked cases and arithmetic.

Keep explanations outside answer JSON.

## Required independent work

Derive the encoding-size anchors from the field table rather than copying an earlier revision's values.

Independently inspect:

- Stamp equality and the distinct process stamp rules.
- Physical order, sequence order and delayed exits.
- Positive-counter CLEAN claims.
- Program and missing-wake component cancellation.
- Recoverable and persistent attempt histories.
- Audit samples, audit outcome and update outcome.
- Multi-reason ordering and witness precedence.
- Semantic checkpoint faults followed by additional frames.
- All header, frame and FINAL fault cases.
- Truncation within each field family and exactly at boundaries.
- Fixture enum aliases, reason ordering and duplicate instructions.
- Raw descriptors and their identity fields.
- Rebatching and extraction.
- Every result field, including nulls and index conventions.

Evaluate the stated properties on independently constructed small examples where feasible. Record the construction and reasoning in METHOD.md.

No scenario-specific expected result is supplied in this task.

## Comparison and freeze

After both complete sets are frozen, compare every mandatory key, exact integer, string, null and array position. Ignore only JSON object-key order and whitespace.

If either author finds an ambiguity, the lead resolves it through a contract revision before dependent answers are frozen. An implementer must not modify the contracts, expected answers or tolerances to fit implementation behavior.

Answer agreement is necessary but does not establish writer ordering, barrier qualification or storage persistence.

## Subsequent implementation work

This section does not authorize an answer-writer to execute product work.

After the independent answers are frozen, implementation validation includes all scenario comparisons, generated properties, intended-assertion mutant evidence, retained-recording extraction checks, and the separately required writer/platform/persistence experiments.

The lead supplies STREAM-CONTRACT.md from the landed stream contract without editing it. This task does not authorize any change to that contract.
