You write the naive executable reference evaluator for the contract pure-asof-v1 (revision r4).

Use ONLY the files in this directory: CONTRACT.md (pure-asof-v1), the four contracts it layers on
(STREAM-CONTRACT.md = pure-stream-v1 r3, WAITS-CONTRACT.md = pure-waits-v1 r2, ACCOUNTING-CONTRACT.md =
pure-accounting-v1 r2, CHECKPOINT-CONTRACT.md = pure-checkpoint-v1 r4), their reference evaluators
stream_validate.py, waits.py, accounting.py and checkpoint_reader.py (use them as libraries; waits.py imports
stream_validate, accounting.py imports stream_validate and waits; do not change any of them; if
checkpoint_reader.py imports a module under another name, add a one-line alias module and say so),
scenarios/*.json and this TASK.md. Do not read anything outside this directory: no product code, no expected
answers, no repository, no web.

Write one file, asof.py (Python 3 standard library only), a deliberately plain implementation that follows
CONTRACT.md rule by rule (comment each block with the rule number it implements): build the derived stream
exactly as the contract prescribes, obtain the upstream results from the four reference evaluators, apply the
contract's numbered overrides, and produce the output objects.

1. `python3 -B asof.py --scenario scenarios/<file>.json` prints one JSON document on standard output: an object
   with one member per evaluation the scenario defines under CONTRACT.md's output enumeration (R02). The member
   key is the canonical evaluation key string that CONTRACT.md's output enumeration rule defines. The member value is the result object of CONTRACT.md's field table (keys sorted on output, integers
   exact, no floating point).
2. `python3 -B asof.py --all scenarios` runs every scenario in numeric filename order and writes results/<id>.json.
3. `python3 -B asof.py --properties scenarios` checks, on every scenario, each property of CONTRACT.md's
   properties rule that is a statement over the scenario's own evaluations (at least: the differential oracle;
   outside-wait does not contain pending support; final values at an earlier checkpoint equal those at a later
   one on the earlier final part; the named totals only grow; no scheduler figure for a segment ending at or
   after the split-checked stamp); prints one line per property with the number of checks and of violations.

Never special-case scenario labels. On contract or task ambiguity, exit 3, print AMBIGUOUS with conflicting sentences, readings and affected fields, and record them in REPORT.md; do not silently select a fail-closed interpretation. REPORT.md records scenario/status counts, every property denominator, changed rules and unresolved sentences, within 60 lines.
When done print one line: DONE and the number of scenarios and evaluations evaluated.

Revise the supplied r3 evaluator against the complete r4 contract and 88 inputs, rule by rule. Implement direct-test minimum selection and preservation-only null witnesses. Preserve detection, precedence, histories and finished warnings. Receive no independent answers or measured expected results. Report each changed rule with its controlling sentence.

Evaluator changes the revision prescribes (line numbers are those of the supplied asof.py): lines 508-535 must record a preservation failure independently of witness attribution, removing the causal/fallback construction; preserve both direct tests and take their global minimum. Line 486 becomes `# R06: the two direct tests supply ordinals; preservation independently establishes failure.` Line 539 becomes `# R06: preservation-only failure has a null witness, even with newly selected process records.` The report entry at line 1659 becomes `R06 r4: preservation supplies no ordinal; select the minimum direct-test ordinal across all lifetimes or null. Failure existence is independent of witness nullability. K wins diagnostic ties; final-tail-only diagnostics may have null checkpoint and witness.` Lines 2, 1631 and 1645 change the current evaluator revision from r3 to r4; replace the stale task-reading entry at line 1665 with `The supplied contracts fix S r3, W r2, A r2 and K r4; the r4 task controls this run.` Regenerate REPORT.md from actual r4 execution; do not carry old results as current.
