# sites-v1 revision r4

Refs #1007.

## Scope and provenance

This is the research-and-writing revision requested by `REVISION-R4-REQUEST.md`. It changes the contract, answer-writing task, claim index and mutant inventory, adds this revision record, and adds input-only scenarios 37–46.

The 36 r3 scenario files are unchanged and must be copied byte-for-byte from `bundle-r3/scenarios/`. No replacement content for those files is supplied.

The resulting bundle has 46 scenario files and 105 evaluations: the original 54 plus 51 new evaluations. `CLAIMS.tsv` has C01–C40; `MUTANTS.md` has M01–M96. These are authored inventories, not passing-test counts.

Inputs read for this revision were the r3 contract/task/claims/mutants and scenario files, the r4 question and both adviser answers, the cited initializer/mapping/storage portions of `reference-r3/evaluate.py`, its report, the relevant historical hand-answer derivations, and the repository method and owner agreement. The r3 reference evaluator was read to identify choices requiring a decision; its behavior is not the authority for r4.

No repository files were edited during authoring. No build, gate, evaluator, network operation or product execution was run. The lead’s exact-file brief-check pass is supplied authorization, not a pass reproduced by this author.

## Decisions and distinguishing inputs

| Decision | Contract locations | New input coverage |
|---|---|---|
| No image type means neither fixed nor position-independent interpretation. Raw initializer bytes and relocation records cannot establish, select, corroborate or conflict with the local word. | §§3.2, 6, 7.2 | 37 covers absent/null `elf`, absent/null type, symbol-free reset proof and initializer-only candidate temptation; 39 supplies matching and disagreeing relocations; 40 supplies disagreeing raw bytes with and without a reset. |
| Missing image type leaves runtime addresses and load value unknown; segments still independently determine file offsets and storage. | §§3.2, 6, 7.2 | 37 requests runtime/load facts without image evidence; 38 supplies bias, table load and optional segments without a type. |
| Referenced code includes every listed instruction, plus resulting recipe and supplied binding ranges. | §§3.2, 7.4 | 41 changes an unselected unreachable instruction’s mapping and separately exposes emitted-binding and supplied-binding tails. |
| Only `R_X86_64_RELATIVE` at P with explicit addend supports the PIE initializer. Another type at P makes interpretation unavailable, including mixed records. Other offsets do not relocate P. Equal supported addends are idempotent; different supported addends conflict. A fixed-image raw interpretation requires no relocation at P. | §§3.2, 6, 7.2 | 42 supplies each of these record arrangements and a fixed-image control. |
| A supported explicit-addend relocation replaces the file value. It does not add that value, and its VA receives runtime bias only once. | §§3.2, 7.2 | 43 varies raw bytes independently of the addend and includes a disagreeing addend. |
| An unmapped retained local candidate keeps its address, loses STORAGE and has conflicting status. Unknown mapping and valid zero-fill storage are distinct. | §§3.2, 7.2, 7.5 | 44 includes wholly unmapped, partially mapped, zero-fill, file-backed and no-segment inputs. |
| Unbacked code leaves ET_EXEC load null/unproven; ET_DYN retains image-only zero unless known mappings prove unrepresentability. File-range blockers remain separate from image selection. | §§3.2, 7.2, 7.4 | 45 includes partly and wholly unbacked code for both types, complete and absent-segment controls, incompatible known deltas, and a partially backed initializer. |
| Non-null symbols accept a hexadecimal string or an object containing exactly an address string. Both mean symbol evidence at that address; explicit null removes the default. | §§6, 7.2 | 46 includes inherited, string, object, different-address object and null inputs. |

The `INITIALIZER` evidence-list change is not the whole fix. M74 specifically hides INITIALIZER from the evidence list while still using the initializer to establish the local word. Scenario 37 must distinguish that behavior through status and blocker comparisons.

Unsupported relocation interpretation is deliberately treated as unavailable proof, not an invented identity conflict. A symbol can still establish the local header independently. This is the same separation used for a missing relocation; it does not claim support for applying that relocation to an executable.

The explicit-addend convention describes this fixture representation. It does not claim that every real ELF relocation format or type has these semantics.

## Independent answers and reference evaluator

The lead decided that two fresh isolated authors will answer the entire r4 bundle and that the reference evaluator will be rewritten or corrected from r4 only. This revision follows that decision.

Preserve the r3 bundle, both r3 answer sets and scenario-22 tie-break as historical artifacts. Do not edit historical answer objects or relabel their authorship as r4. The lead’s reported r3 comparison was agreement on 53 of 54 objects before the scenario-22 binding-byte reconciliation; the reported r3 evaluator comparison was 51 of 54 against the reconciled answers.

The expected impact on the reconciled r3 hand-answer objects is none. That is a clause-and-input impact assessment, not a measured r4 result. All r4 answers, evaluator agreement, mutant outcomes and dependent qualification remain pending until the new independent work is completed.

The old evaluator’s extra INITIALIZER category in 08/base, 09/base and 31/base must change under r4. Those are corrections to the old evaluator’s objects, not changes to the reconciled hand-answer objects, which already omitted that category.

The authoring package for each fresh answer-writer must contain only r4 `CONTRACT.md`, `TASK.md` and the complete scenario directory. Do not include this revision history, the adviser answers, old answers, or old evaluator. Record the exact supplied package and preserve each new answer artifact before reconciliation.

## Impact on each of the 54 r3 evaluations

“Changes?” compares the complete reconciled r3 hand-answer object with the object required by r4. Every entry is a predicted “No”; no r4 rerun is claimed.

Reasons:

- A: The evaluation does not request the changed header/mapping derivations, supplies no newly conflicting usable facts, and its site/row/sidecar rules are unchanged.
- B: The historical hand answer already treats absent image type as unusable initializer evidence. Its symbol/reset/storage proof is preserved.
- C: Explicit ET_DYN and the existing relative-relocation or missing-relocation input retain their existing interpretation. No segment evidence was supplied.
- D: Explicit ET_EXEC, no initializer relocation, one complete compatible code mapping, the inherited symbol and valid zero-fill local storage retain their interpretation. Existing identity/debug/binding/load defects remain separate.
- E: The scenario-22 binding reconciliation is independent of every r4 change.

| Scenario | Evaluation | Changes? | Reason |
|---|---|---|---|
| 01-immediate-start | base | No | A |
| 02-immediate-end | base | No | A |
| 03-register-zero | base | No | A |
| 04-register-constant | base | No | A |
| 05-immediate-widths | base | No | A |
| 06-join-clobber | base | No | A |
| 07-pointer-and-pointee | base | No | A |
| 08-helper-names-and-calls | base | No | B |
| 09-inline-reset | base | No | B |
| 10-pointer-register-and-entry | base | No | A |
| 11-alternate-entry | base | No | A |
| 12-bounded-jump-table | base | No | A |
| 13-unbounded-jump-table | base | No | A |
| 14-second-store | base | No | A |
| 15-interior-byte-target | base | No | A |
| 16-unresolved-cold-jump | base | No | A |
| 17-call-boundaries | base | No | A |
| 18-terminating-branch | base | No | A |
| 19-trap-boundary | base | No | A |
| 20-function-boundary | base | No | A |
| 21-unreachable-padding | base | No | A |
| 22-shared-and-duplicated | base | No | E |
| 23-register-on-store | dynamic | No | A |
| 23-register-on-store | known-zero | No | A |
| 23-register-on-store | known-event | No | A |
| 24-latch-r15 | base | No | A |
| 25-latch-rbx | base | No | A |
| 26-read-coverage | complete-wrapper | No | A |
| 26-read-coverage | normal-no-syscall-path | No | A |
| 27-shared-read-write-end | read-hooks | No | A |
| 27-shared-read-write-end | read-and-write-hooks | No | A |
| 28-uring-and-event-class | uring-enabled | No | A |
| 28-uring-and-event-class | uring-disabled | No | A |
| 28-uring-and-event-class | other-event-class | No | A |
| 29-local-word-without-symbol | matching-relocation | No | C |
| 29-local-word-without-symbol | conflicting-relocation | No | C |
| 29-local-word-without-symbol | missing-relocation | No | C |
| 30-identity-debug-and-binding | matching | No | D |
| 30-identity-debug-and-binding | wrong-table-id | No | D |
| 30-identity-debug-and-binding | wrong-debug-id | No | D |
| 30-identity-debug-and-binding | no-debug | No | D |
| 30-identity-debug-and-binding | missing-origin | No | D |
| 30-identity-debug-and-binding | wrong-binding | No | D |
| 30-identity-debug-and-binding | wrong-load | No | D |
| 31-direct-word-writers | base | No | B |
| 32-aliases-and-clobbers | base | No | A |
| 33-later-target | base | No | A |
| 34-emulation-classes | nop-push-pop-ret | No | A |
| 34-emulation-classes | nop-pop-ret | No | A |
| 34-emulation-classes | nop-ret | No | A |
| 35-unrelated-write | proven-unrelated | No | A |
| 35-unrelated-write | proven-unrelated-with-nop | No | A |
| 35-unrelated-write | unproven-destination-with-nop | No | A |
| 36-trap-successor | base | No | A |

## New evaluation inventory

| Scenario | Evaluations |
|---|---:|
| 37-typeless-reset | 5 |
| 38-typeless-runtime-and-mapping | 2 |
| 39-typeless-relocation | 4 |
| 40-typeless-disagreeing-bytes | 2 |
| 41-referenced-code-ranges | 5 |
| 42-initializer-relocation-types | 8 |
| 43-relative-addend-and-file-bytes | 4 |
| 44-local-word-storage | 5 |
| 45-unbacked-code-load | 11 |
| 46-local-word-symbol-shapes | 5 |
| Total new | 51 |

## Known unexercised rules

Here “exercised” means that a supplied input reaches the rule and can distinguish at least one relevant wrong behavior. It does not mean an evaluator, implementation or mutant has passed. The following known gaps remain; this bundle does not claim exhaustive qualification.

### Inventory, dataflow and pointer recipes

- Non-MOV wait-word and direct-word instructions have unsupported-instruction rules but no distinguishing scenario.
- Direct partial-register corruption of a pointer, exact partial-register effects, and value facts across partial-register writes lack dedicated inputs. Scenario 32 exercises overlapping stack storage, not every partial-register rule.
- A join with conflicting pointer identities, a join preserving identical pointer/value facts on every predecessor, and simultaneous destination uncertainty plus unknown supported-width value lack dedicated inputs.
- The mutable-pointer rule is stated, but there is no dedicated mutation case that substitutes the initializer for every later pointer load across a changing lifecycle.
- The supported pointer extractors `cx` and `dx` lack dedicated positive inputs. The graph set exercises `di`, `ax` and `si`.
- Full-width immediate pointer assignments, assignment encodings longer than eight bytes, and partial pointer writes outside the low four-byte case lack dedicated inputs.
- Pointer continuation rejection for a trap, a second inventory writer, a direct call target, a jump-table target, a fragment boundary, and unresolved indirect control in the owning function lacks dedicated pointer-specific inputs.
- Pointer continuations that are calls or jumps lack a dedicated synthetic positive input; existing synthetic pointer cases establish the return case. Moving a pointer probe beyond a source-register clobber and substituting an on-assignment probe also lack dedicated inputs.
- Direct writers with an unproven pointer/lifecycle relationship lack a distinguishing input for `DIRECT_WRITER_UNPROVEN`.
- An active unsupported-width overlapping direct writer, an active direct writer with unknown value, an active register direct writer requiring on-store placement, and a non-MOV direct writer lack dedicated inputs. The wider overlapping writer in scenario 31 is lifecycle-excluded before width checks.
- Unknown or missing function ownership and genuinely missing instruction boundaries lack whole-inventory refusal inputs.

### Placement and decoding

- Searching beyond twelve instructions to the first eligible emulated instruction lacks a distinguishing input.
- The `41`-prefixed PUSH, near conditional-branch encoding, and direct unconditional-branch emulation classes lack dedicated distinguishing placement inputs.
- A resolved indirect jump as an eligible immediate-next probe lacks a dedicated input.
- A gap or undecoded instruction immediately after a store, an explicit pointer-assignment barrier after a wait store, and a direct-call target entering the placement interval lack dedicated inputs.
- Immediate traps `int3`, `hlt` and `int` are not individually exercised; `ud2` is.
- Encoded-target disagreement, mnemonic/operand disagreement with bytes, conflicting overlapping instruction bytes, and contradictory function ownership have conflict codes but no dedicated inputs.
- Store-authenticity execution, pre-execution fault/termination, and retention of costly hot sites require execution evidence; static graph rows cannot establish them.

### Latch and kernel coverage

- Mixed supported timeout registers within one table, an unsupported timeout register, missing timeout-register proof, and an actual selected latch-control proof failure lack dedicated inputs.
- Returned-event latch paths and signed timeout boundary behavior beyond the reduced retry loops lack dedicated inputs.
- Withdrawing kernel mode because required latch controls are absent, and a resulting family containing both supported and refused store recipes, lack dedicated inputs.
- Connected-family transitivity beyond the existing shared-end family lacks a distinguishing input.
- Individual missing entry/exit hooks within an enabled route atom are not represented by the current atom-level hook fixtures.
- Unproven syscall alternatives behind a library name lack a dedicated route input.
- Kernel-call duration boundaries, no-kernel-wait point-event execution, abnormal termination before kernel entry, read-failure records, and missing kernel exit require later execution tests.
- Invalid production hook combinations and explicit diagnostic-only `none` lack dedicated negative/diagnostic graph inputs.

### Header, identity and mapping

- Multiple independently proven reset addresses competing for candidate selection, and symbol-versus-reset disagreement independently of initializer disagreement, lack dedicated inputs.
- Wholly unavailable initializer bytes, as distinct from present but unbacked bytes, lack a dedicated input.
- Missing process-local object evidence for an otherwise interpreted initializer target lacks a dedicated input.
- Omitted/null relocation-list equivalence and absent/null/empty segment-list equivalence are specified, but not every spelling has a dedicated equivalent-input variant.
- Missing ET_DYN runtime bias has no dedicated requested-runtime-address input.
- Unknown image type combined with positively nonuniform supplied code deltas lacks a dedicated input.
- Overlapping segment mappings, a requested range spanning distinct segments, mixed file/zero-fill bytes within one local object, and an empty referenced-code set lack dedicated mapping inputs.
- The exclusion of unlisted function padding and summary-only external targets from code ranges lacks a dedicated mapping contrast.
- Mapping of `O` bindings and pointer continuation ranges is specified, but the new range-tail adversaries use ordinary `H` and supplied bindings.
- Missing executable identity under a requested identity check, descriptive debug-status disagreement with explicit IDs, and contradictory debug-presence facts lack dedicated inputs.
- `runtime_local_word` is explicitly independent of establishment status; existing conflicting-relocation inputs exercise that separation, but an unmapped candidate with requested runtime address has no dedicated input.
- Malformed symbol shapes are outside the accepted graph interchange and have no input-rejection fixtures here. Noncanonical accepted hexadecimal symbol spellings also lack a dedicated normalization input.
- Other real ELF relocation formats, implicit-addend relocations, symbol-resolving relocation semantics, negative addends, address overflow and relocation writes overlapping only part of P are not qualified by the explicit-addend fixtures. The stated supported-type rule must not be advertised as support for those cases.

### Wire grammar, comparison and later tiers

- Complete header serialization, loader minimum/maximum counts, line-buffer boundaries, mandatory LF, invalid constants, missing/truncated bindings, duplicate primary identities, unknown kinds/flags and unknown legacy bits require the later table checker and its prescribed corruptions. T1 row fragments are not those parser tests.
- Diagnostic `O`/`witness` placement, binding, ordering and non-substitution for production coverage lack a dedicated diagnostic graph.
- No single scenario proves all pairwise refusal-precedence combinations or all combinations of simultaneous input conflicts.
- Empty `requested_header`, every null header fact, invalid output vocabularies, missing object fields, evaluation-key mutations and sorting/deduplication corruption require schema/comparator tests. Their specification is not evidence that those mutations have been caught.
- Bidirectional source-instance completeness for real debug data, moved stores, missing DIE explanations, supplementary debug dependencies and newly encountered build qualification require later tiers.
- Full sidecar serialization keyed by executable identity and exact table hash, complete migration reconciliation, all four kept-table parses and legacy-mode mappings, the `copy_file` tail-dispatch proof, and the Ubuntu 18 inferred-versus-proven distinction require their named later work.
- Cache/package/extraction-hash failures, no-skip enforcement, independent real-binary decoding, frozen T3 random selection, held-out acquisition after implementation freeze and the prohibition on manual held-out recipe facts are later-tier obligations.
- Customer-host attachment of an already qualified exact-build table without debug data, and refusal of unknown or mismatched builds, require loader/attachment tests.

These gaps remain visible obligations. No claim or mutant is marked passing by this revision, and “no ambiguities” in a historical report is not evidence that these rules have been exercised.
