# sites-v1 revision r3

This revision answers `REVISION-R3-REQUEST.md` from the r2 bundle and both independent r2 answer sets. It supplies the complete revised bundle, preserves `REVISION-r2.md` unchanged, and contains no new independent expected-answer set or qualification result.

The r2 answers were examined for row differences, header conclusions, sidecar treatment, qualification scope, input consistency, and ambiguity reporting. The decisions below distinguish actual disagreement, differing prose that could produce different machine answers, and previously implicit judgments.

## Decisions from the answer comparison

### D01 — Partial pointer write: value uncertainty precedes width

Two readings:

- Sol applies `POINTER_VALUE_UNPROVEN` to the resulting full pointer and retains width and instruction failures.
- Sonnet applies `UNSUPPORTED_POINTER_WIDTH`, reasoning that the four-byte zero operand is known and might not count as an unproven address-valued assignment.

Deciding sentence, CONTRACT.md §1.3:

> `POINTER_VALUE_UNPROVEN` applies whenever the resulting full 64-bit pointer value is not proven to identify either the shared word or the process-local word, including a partial pointer-variable write.

Section 4.3 supplies closed class-specific orders and explicitly states the three applicable reasons for the partial immediate write. This selects pointer-value uncertainty at scenario 07’s site 1107 without suppressing the other failures.

### D02 — Missing relocation: symbol-free header proof fails closed

Two readings:

- Sonnet identifies a choice between reset/storage alone and the initializer/relocation/reset/storage evidence set.
- Sol treats the missing initializer-relocation witness as a header qualification blocker.

Deciding sentence, §3.2:

> Without a local-word symbol, establishing the header address requires all of: a usable pointer initializer, its required relocation in a position-independent image, an independently proven reset assignment to that address, and process-local target-object storage evidence, with all addresses consistent.

The kept evidence does not establish that a startup initializer is dispensable. The contract chooses the fail-closed reading explicitly. Reset/storage can retain a candidate and establish the individual assignment’s role, but cannot complete this header proof.

### D03 — Missing evidence is not an invented startup conflict

Two readings:

- Sol describes missing-relocation as an incomplete/inconsistent initializer and an unrelocated-null discrepancy.
- Sonnet’s fail-closed reading describes missing evidence without an established conflict and notes that startup-null behavior is unspecified.

Deciding sentence, §3.2:

> A missing relocation is missing evidence, not by itself a conflict with reset code: an unrelocated null initializer and a later nonnull reset can coexist.

The missing-relocation variant is blocked as unproven, has no invented local-address conflict, and is not ambiguous. The conflicting-relocation variant still has a real disagreement between usable relocation and reset evidence.

### D04 — Site-level reset facts survive header failure

Two possible readings exposed by the header discussion:

- A failed local-word header proof could erase the reset classification or turn the assignment into a pointer refusal.
- Both writers retain the assignment from the explicit local-object and machine evidence while blocking header qualification.

Deciding sentence, §1.3:

> The process-local identity of a reset target may be established for an individual assignment by its address computation and explicit local-object storage evidence even when the initializer evidence required for header qualification is missing or conflicting.

Header status, candidate address, and assignment rows are separate outputs.

### D05 — Connected families share recording mode

Two readings:

- Cover the read arm independently while probing the uncovered write arm and shared end.
- Withdraw kernel coverage for the entire connected family, as both r2 answers ultimately do.

Deciding sentence, §1.5:

> Every store in a connected family must use the same production recording mode: complete kernel coverage, or store probes.

The contract defines connectivity and its transitive closure. Complete kernel mode still permits different route atoms on different arms, with the shared end naming their union. The rule therefore does not force identical route strings in scenario 27’s fully covered variant.

### D06 — Scenario 30 inherits the default local-word symbol

Two readings:

- Sol applies the §6 default symbol and initializer.
- Sonnet says the graph has no symbol or reset and takes an initializer-only candidate.

Deciding sentence, §3.2:

> In particular, omission of `local_word_symbol` inherits the symbol at `4000`; only explicit null removes it.

Scenario 30 does not remove that symbol. Its local-word fact uses inherited symbol evidence, corroborated by the fixed-image initializer and storage. No reset instruction is invented. Removing or mismatching the optional debug object does not erase independent synthetic defaults.

This preserves the original graph’s input semantics instead of adding a null symbol to make the initializer-only reading true.

### D07 — Header requests and unknown facts are explicit

Two output readings:

- Sol supplies default pointer/local facts for nearly every scenario and discusses unavailable remaining fields.
- Sonnet often says “none requested,” while supplying selected header facts in other sections.

Deciding sentence, §7.2:

> `header` is null when `requested_header` is absent or empty.

Otherwise exactly the requested keys must appear, with defined null/status values. Input-only `requested_header` lists identify which facts to derive; they contain field names, not expected values.

### D08 — Qualification blockers are scoped

Two output readings:

- Sol repeatedly includes missing whole-build debug, identity, hashes, mapping, and completeness as outstanding qualification evidence.
- Sonnet usually limits blockers to the listed sites or requested assessment.

Deciding sentence, §7.4:

> Do not add missing whole-build identities, debug, package hashes, supplementary files, loader-minimum rows, or complete inventories to an ordinary scoped placement exercise.

Additional checks are selected by closed `requested_checks` tokens. Whole-build requirements remain in §3.1 and later tiers. An empty scoped blocker list is not permission to attach or a complete-build qualification result.

### D09 — Unresolved control, unknown calls, and execution evidence remain visible without becoming arbitrary static blockers

Two output readings:

- Sonnet labels unresolved jumps and on-store authenticity as qualification blockers.
- Sol distinguishes supported conservative placement from broader completeness and execution obligations, and additionally discusses unknown call effects.

Deciding sentence, §7.4:

> Unresolved indirect control flow handled by supported conservative placement, unknown external call effects outside the requested interprocedural scope, and future on-store execution evidence are sidecar obligations, not additional static T1 blockers.

Mandatory closed sidecar codes preserve all three kinds of obligation. This prevents either omission or inconsistent inflation of the scoped blocker list.

### D10 — A failed kernel proposal is not an unresolved blocker after supported fallback

Two output readings:

- Some prose lists failed proposed kernel coverage under blockers before explaining that fallback handles it.
- Other prose says there are no requested blockers after the family’s store route is complete.

Deciding sentence, §7.3:

> A complete store fallback does not leave a route blocker.

The cause is serialized for every affected family store with closed `route` codes. Required store refusals remain blockers.

### D11 — Determined input conflicts are not contract ambiguities

Two output readings:

- Sol includes identity, binding, load, and local-evidence conflicts in per-evaluation “Ambiguities” and its final conflict list.
- Sonnet usually distinguishes a determined conflict from ambiguity, although its final section mixes them.

Deciding sentence, §7.6:

> `ambiguous` is false when the contract determines a refusal, a missing-evidence result, or a conflict result.

Closed `input_conflicts` and `blockers` arrays carry those results. True ambiguity alone sets the boolean and requires two readings in prose.

### D12 — Correct derived facts survive wrong supplied recipes

Two compatible but mechanically underspecified treatments:

- The writers retain executable-derived rows while rejecting supplied identities, binding bytes, and load.
- A comparison object could instead serialize the defective supplied values as the derived answer or erase candidate rows because attachment fails.

Deciding sentence, §7.5:

> A wrong supplied table identity, binding, or load does not rewrite the executable-derived row fragment.

Section 3.2 separately requires deriving the correct load independently of `elf.table_load`. The object can therefore compare the derived header while also recording both failures of a supplied load value.

### D13 — File-backed reads and memory-only object storage differ

Two formulations in the answers:

- Both identify the local word in scenario 30’s memory-only segment tail.
- “Validate the entire requested byte range against file-backed segment bounds” could be extended to reject that object or to treat default zero storage as extra file bytes.

Deciding sentence, §3.2:

> A local object within `p_memsz` but beyond `p_filesz` may be valid zero-initialized storage.

The same section states that it is not readable file data. Header queries expose storage class and relevant file offsets. Different code/data segment deltas remain permissible because the frozen subtraction constraint applies to referenced code ranges.

### D14 — Additional refusal applicability is closed

Two treatments in the answers:

- Sol describes the byte/word writes’ resulting four-byte values as additionally unproven.
- Sonnet reports the unsupported widths without an additional value refusal.

Deciding sentence, §1.2:

> It is not an additional refusal merely because an unsupported-width write leaves some of the four-byte word unknown.

The preceding sentence limits `VALUE_UNPROVEN` to supported-width, supported-instruction candidates. Section 1.3 separately distinguishes an immediate pointer-instruction failure from a nonexistent register-extractor failure. Section 4.3 excludes hypothetical unused fallback failures. These rules make the complete sidecar reason set reproducible.

### D15 — Sidecar membership cannot depend on prose style

Two output treatments:

- Both writers retain scenario 31’s overlapping initialization writes, but other exclusion, call, unresolved-control, and route facts appear with different prominence and headings.
- Comparing only primary rows would accept omitted mandatory sidecar facts.

Deciding sentence, §7.3:

> These entries form a closed comparison projection, not the full production sidecar.

The numbered membership rules make direct-writer dispositions, all applicable refusal reasons, unrelated writes, helper calls, unresolved controls, route withdrawals, and execution obligations mandatory. Role and source-form records also expose semantic differences hidden by identical primary rows. Detailed byte ranges and dataflow witnesses remain in prose.

### D16 — Evaluation boundaries are part of the answer

Two output readings:

- Sol supplies each scenario-30 variant independently.
- Sonnet supplies shared candidate/header/row prose above variant-specific subsections.

Deciding sentence, §6:

> For a graph with variants, evaluate exactly the listed names, in listed order; do not add another base evaluation.

TASK.md requires exactly one complete JSON block beneath every evaluation heading, including `### base` for graphs without variants. No shared row block substitutes for a variant object. Multiple sites in a graph do not create extra evaluations.

### D17 — Adjacent function fallthrough does not alter placement ownership

Two prose treatments:

- Sol uses the supplied boundary as decisive placement evidence.
- Sonnet additionally notes that the first function has no terminator and falls into the next function.

Deciding sentence, §6:

> A supplied function boundary remains a placement boundary even if adjacent instructions admit machine fallthrough.

That note creates neither a new input conflict nor permission to cross the boundary.

### D18 — Exact partial-write effects do not restore pointer identity

Two levels of description:

- Sol derives the byte cleared in the spilled pointer.
- Sonnet describes the exact effect as unestablished while reaching the same destination refusal.

Deciding sentence, §1.2:

> Establishing an exact partial-write effect does not establish that the resulting pointer still equals its original value.

The byte effect may be derived from the instruction, but equality requires evidence about the overwritten byte. The sidecar role remains unresolved when destination identity is unproven; conditional value facts remain in prose.

### D19 — Unusable debug and a missing origin are distinct failures

Two possible serializations behind the prose:

- Report absent/mismatched debug and additionally report every unavailable inline origin as missing.
- Report the debug failure; assess a missing-origin discrepancy only within usable matching debug.

Deciding sentence, §3.1:

> When debug is absent or mismatched, do not additionally report a missing-origin defect merely because the unusable debug cannot supply an origin.

Scenario 30’s no-debug, wrong-debug-id, and missing-origin variants therefore exercise separate obligations.

## Scenario changes and preserved adversarial evidence

No instruction tuple, instruction address, instruction byte string, transfer, function range, relocation, data byte, register fact, or syscall path was changed.

Scenario 15 is unchanged. Its interior-byte target is the stated subject of the scenario, so the conflict is intentional rather than an accidental malformed fixture. The contract now gives it a closed conflict code and determined refusal treatment.

Scenario 30’s `wrong-debug-id` variant additionally changes `debug.status` to `mismatching`. The old inherited `matching` string was stale redundant metadata: the variant intentionally substitutes a different debug identity, and its purpose is to test that identity mismatch. Leaving the status unchanged introduced a second contradiction unrelated to that purpose. The debug/executable identity disagreement remains intentional and must still be reported.

Input-only query metadata was added:

- Scenarios 08, 09 and 31 request pointer/local header facts.
- Scenarios 24 and 25 request latch and hook facts.
- Scenarios 26–28 request enabled-hook facts.
- Scenario 29 requests local-address, image-selection, and runtime facts, with the `local-word` check.
- Scenario 30 requests identity, local/header, mapping and storage facts, with identity, debug-coverage, mapping and binding checks.

These additions specify questions, not answers. No expected row, expected status, expected blocker, expected conflict, or expected address was added to a scenario.

## Bundle consistency and independent work

`MANIFEST.json` changes only its revision label; package identities and acquisition requirements remain those supplied in r2. No acquisition or cache verification is claimed.

`CLAIMS.tsv` and `MUTANTS.md` now cover family routing, symbol/default provenance, missing-relocation behavior, scoped blocker/conflict semantics, complete sidecar sets, role/source comparison, and exact evaluation-object structure.

`REVISION-r2.md` is retained unchanged as history. Independent writers must use the r3 contract and task without reading either revision history or either prior answer set.

The r2 answers are evidence for this contract revision, not frozen r3 expected answers. Fresh independent r3 answers must be compared and frozen before implementation. This printed revision does not claim that any mutant ran, any qualification tier passed, or any table is attachable.

The revision work consisted of repository reads and this printed bundle. No builds, gates, network acquisition, repository edits, or product changes were performed.
