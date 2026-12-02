# Independent answer-writing task: sites-v1 r4

You are one of two fresh independent answer-writers. Both receive the same task and work separately.

Use only:

- `CONTRACT.md`
- `scenarios/*.json`
- This `TASK.md`

Do not read product code, scanners, kept census files, recorder tables, the design/challenge, the manifest, revision histories, another writer’s answers, earlier answer sets, earlier reference evaluators, or any repository outside this supplied directory. Do not search for those materials.

Write hand derivations. Do not implement a scanner or reference enumerator. A later independent reference evaluator is separate work.

The input set contains 46 scenarios, numbered 01–46, and 105 evaluations: 54 evaluations in unchanged scenarios 01–36 and 51 evaluations in scenarios 37–46. Evaluate each graph without variants once under `### base`. For a graph with variants, evaluate exactly every named variant, independently from the base, in listed order. An empty changes object retains its named variant heading; do not add a duplicate base evaluation. Multiple sites within one graph belong to one evaluation.

Output `answers.md` with sections in filename order:

```text
## <scenario-id>
### <variant-name-or-base>
```

Every evaluation must have exactly one JSON code block containing exactly one complete object conforming to CONTRACT.md §7:

```text
rows
header
sidecar
blockers
input_conflicts
ambiguous
```

Do not put the object in a shared scenario-level section. Do not combine variants, omit unchanged fields, refer to another object, place multiple objects in one block, or use additional JSON blocks for examples. Every variant requires its own complete object.

Use hand-derivation prose before and/or after that block. The JSON is the authoritative comparison result; prose supplies evidence rather than competing verdicts.

For every evaluation:

1. Check instruction lengths, encoded direct targets, function ranges, and supplied facts. Report conflicts with the closed codes and explain the evidence. Do not repair the fixture.
2. Identify physical wait-store candidates, pointer assignments, and requested latch controls. Enumerate direct writes of every overlapping width, including sidecar-only writes.
3. Derive destination, role, value source, register, and exact constant or dynamic domain. Show decisive definitions, joins, clobbers, and partial-write effects.
4. Explain supplied helper/caller, inline, shared-source, empty-range, and duplicated-instruction relationships.
5. Form connected start/end families. Assess complete kernel coverage against enabled hooks and path evidence. If any path fails, withdraw kernel mode for the entire family and assess store probes for every member.
6. Apply placement outcomes in order. Identify the first eligible byte-defined emulated instruction, or explain its absence; then assess the immediate successor; then supported on-store recording.
7. For pointer assignments, assess the fixed immediate continuation and supported extractor. A return, call or jump is not forbidden merely by its class.
8. For direct writers, determine the pointer/lifecycle relationship before width and placement refusals. Preserve excluded overlapping initializations in the sidecar.
9. Derive exactly the requested header facts. Apply defaults before variants. Omission of `local_word_symbol` retains the synthetic symbol; null removes it. Interpret either permitted explicit symbol shape under §6.
10. Emit sorted canonical rows and all mandatory sidecar records. Diagnostic rows are supplied only when explicitly requested.
11. Apply the closed blocker and conflict vocabularies with the requested scope. Do not import generic whole-build prerequisites into every scoped exercise.
12. Explain any genuine contract ambiguity, quote the undeciding clause, and give both readings in prose. A determined refusal, conflict, or missing-evidence result has `ambiguous: false`.

For each physical candidate, the prose must state:

```text
address
instruction length and bytes
destination: pointer-variable | wait-word | direct-word | uncertain
role: wait_start | wait_end | wait_unknown | pointer_set | pointer_reset | wes1 | wes2 | wes3 | unresolved
value source: immediate | register | not-applicable
value/register and proven domain
source-instance relationships, if supplied
```

For latch controls, explain that the instruction is a control rather than a memory writer. For direct writers, state the entire written range, overlap with the underlying word, and evidence relating that word to the pointer at the write.

For refused candidates, preserve independently decidable placement facts in prose and all independently applicable refusal codes in the JSON sidecar. Applicability precedes refusal ordering. Unsupported wait width does not automatically add `VALUE_UNPROVEN`; a partial pointer write can have `POINTER_VALUE_UNPROVEN` before its width refusal.

Distinguish candidate local-word addresses from established header facts. Without a symbol, a missing required PIE relocation blocks the header proof even when reset code and storage establish the assignment’s local target. Without an image type, neither raw initializer bytes nor supplied relocation records are usable for that proof or candidate selection.

For initializer exercises, identify the supplied image type, the availability and backing of all eight bytes, the records at the pointer offset, and their supported interpretation. Separate uninterpretable evidence from conflicting usable evidence. For an explicit-addend relative relocation, do not add the raw file value to the addend.

For mapping exercises, enumerate all referenced code ranges under §3.2, including every listed instruction and full binding ranges. Assess the entire four-byte local object and eight-byte initializer independently. Derive load value and status separately from runtime bias and from any supplied table load. Preserve conditional row fragments when the requested mapping assessment blocks qualification.

Derive correct header and binding facts from executable evidence. Wrong supplied table/debug identities, bindings, or load values become conflicts and blockers; they do not silently replace those derived facts.

A fragment is not a complete attachable table. Do not fabricate a header line, pointer helper, hook route, source origin, or byte sequence to satisfy complete-table requirements.

End with `## Ambiguities`, listing only genuinely unresolved contract readings, or `none`. Input conflicts already belong to each evaluation’s object and derivation; do not relabel them ambiguities.

The lead compares objects keyed by `(scenario-id, variant-name)`, including the exact evaluation-key set. All six fields are compared; row counts alone are insufficient. Prose witnesses remain available for review. Differences require contract or input clarification before expected answers are frozen. Agreement alone is not a qualification result.

This is a new answer round against r4. Earlier answers are not inputs and must not be copied or relabeled. This task supplies expected answers only. It does not authorize implementation, edits to the contract/scenarios, real-binary acquisition, migration-fixture evaluation, or a new review round.
