# Independent answer-writing task — sites-v1 r5

You are one of two fresh isolated answer-writers. Submit one answer set. No second answer round is authorized.

## Inputs

Receive exactly these twenty files, with paths relative to the supplied sites-v1 directory:

CONTRACT.md
PREMISES-r5.md
oracle-v1/TASK-r5.md
oracle-v1/PERMITTED-r5.tsv
fixtures/premise-source-r5.txt
scenarios/17-call-boundaries.json
scenarios/31-direct-word-writers.json
scenarios/32-aliases-and-clobbers.json
scenarios/34-emulation-classes.json
scenarios/35-unrelated-write.json
scenarios/47-census-partition.json
scenarios/48-root-offsets.json
scenarios/49-typed-locations.json
scenarios/50-bulk-extents.json
scenarios/51-bulk-calls.json
scenarios/52-object-lifecycle.json
scenarios/53-member-bounds.json
scenarios/54-pointer-callers.json
scenarios/57-assumed-placement.json
scenarios/58-unowned-code.json

Also receive INPUT-MANIFEST.sha256, generated over exactly those files after final assembly. Each line contains lowercase SHA-256, two spaces and the relative path; paths are ASCII-sorted. The manifest excludes itself. Both writers receive byte-identical packets.

Validate the manifest before starting. Missing, extra or mismatched inputs are setup defects. Stop dependent work and report; do not obtain replacements independently.

Do not read product code/output, scanners, tables, binary caches, expected.json, reference evaluators, previous answers, another writer's work, design/challenge discussions, revision notes, UNITS, amendment files or other repository material. Do not search for excluded inputs.

Use hand derivations. Do not implement a scanner, evaluator or automated answer generator.

## Boundary and rules

Answer exactly the 59 keys in PERMITTED-r5.tsv: 52 new evaluations and seven selected r4 evaluations. Other evaluations present in supplied files are context only. Preservation of the remaining 98 r4 objects belongs to reconciliation.

CONTRACT.md and PREMISES-r5.md are the normative rules. This task specifies isolation, scope and delivery only; where task wording could be read as paraphrasing a semantic rule, those two files govern.

Apply graph defaults and variants under CONTRACT.md §6. Derive complete objects under §7 and PREMISES-r5.md. Do not infer semantic changes from inclusion in this limited round.

## Delivery

Return one UTF-8 answers.md in scenario-filename order and input variant order, using:

    ## <scenario-id>
    ### <evaluation-name>

For each permitted key, include one JSON code block containing its complete comparison object and accompanying hand-derivation prose. Do not combine objects, refer to another object, supply alternatives or include extra JSON examples.

The derivation must identify the instruction/graph evidence and normative clauses used for population, provenance, ranges, roles/sources, transfers, lifecycle, placement, sidecar membership, premises, obligations and blockers wherever applicable. Preserve independently decidable evidence for refused sites.

End with these sections:

- Contract ambiguities: unresolved semantic readings, or none.
- Task/input defects: setup defects, or none.
- Provenance: INPUT-MANIFEST.sha256's own hash, model/agent identity, elapsed time, token usage when available, and confirmation that only permitted inputs were used.

An unclear task instruction, inconsistent allowlist or missing input is a setup defect, not CONTRACT_AMBIGUITY. For semantic ambiguity use CONTRACT.md §7.6 and cite the competing normative readings. Do not repair inputs or rewrite rules.

The complete JSON objects govern comparison. The lead compares exact key sets and every field between the writers and then against the independent reference.

No repository edit, external acquisition, implementation, additional answer round or qualification claim is authorized.
