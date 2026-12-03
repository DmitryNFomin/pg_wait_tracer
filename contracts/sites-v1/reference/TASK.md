You write the naive executable reference evaluator for the contract sites-v1 revision r5.

Use ONLY the files in this directory: CONTRACT.md, PREMISES-r5.md, fixtures/premise-source-r5.txt, scenarios/*.json and this TASK.md. Do not read anything outside
this directory: no product code, no expected answers, no repository, no web.

Write one file, evaluate.py (Python 3 standard library only), a deliberately plain implementation that follows
CONTRACT.md section by section (comment each rule with the section it implements). It works on the synthetic
scenario graphs only (the fixture conventions of CONTRACT.md); it is not a scanner of real executables and must
not contain an instruction decoder beyond what the scenario listings supply.

1. `python3 -B evaluate.py --scenario scenarios/<file>.json` evaluates the base graph and every named variant of
   one scenario, each independently from the base graph, and prints one JSON document on standard output: an
   object whose keys are the evaluation names (`base` when the scenario has no variants, otherwise exactly the
   named variants) and whose values are the evaluation objects of CONTRACT.md section 7 (its keys as CONTRACT.md section 7 defines them,
   its closed vocabularies and its ordering rules; JSON keys sorted on output).
2. `python3 -B evaluate.py --all scenarios` runs every scenario in filename order and writes results/<id>.json.

Rules: derive every field from the scenario's listing and supplied facts by the contract's rules; never
special-case a scenario by its id, filename or description; never guess where the contract is silent: stop with
exit status 3 and print "AMBIGUOUS:" with the quoted sentences and the two readings. A scenario without variants has exactly one evaluation, named `base`. A scenario with variants has exactly one
evaluation per named variant, in listed order, each applied independently to the base graph, and no separate
`base` evaluation; a variant whose changes object is empty is the unchanged graph under that variant's name.
Write REPORT.md (at most 30 lines): for each scenario the number of evaluations and of rows your evaluator
gives, and every contract sentence you judged ambiguous in general, whether or not a scenario exercises it.
When done print one line: DONE and the number of scenarios and evaluations evaluated.

Revision note for this session: evaluate.py in this directory is the evaluator written for revision r4 of the
contract (46 scenarios, 105 evaluations). CONTRACT.md here is revision r5 together with its closed premise schema
PREMISES-r5.md, and scenarios/ now holds 56 files (157 evaluations). Bring evaluate.py to r5: re-read CONTRACT.md
and PREMISES-r5.md in full and check every rule of the evaluator against the r5 text, section by section (do not
assume a rule is unchanged because the code exists; where the code made a choice the text does not force, find
the r5 sentence that decides it and follow it). In particular: the evaluation object carries the key `census`
if and only if the scenario requests the census check, so every r4 scenario's object keeps exactly its r4 keys;
new premise records are read only through the closed structured forms of PREMISES-r5.md (reject unknown keys,
unknown tags, wrong types, duplicate identities, bad variant patch paths and dangling references; never derive
meaning from English prose fields or descriptions); a requested RUNTIME (watchpoint) verdict is not evaluated in
this round: validate its record syntax and stop that evaluation with an explicit unsupported-assessment error,
never a manufactured passing or failing object (no scenario of this corpus requests one). Never special-case a
scenario by id, filename, description or variant name. REPORT.md may use up to 60 lines and must list every rule
you changed or added and the r5 sentence it rests on, every sentence you judged ambiguous, and a line
`REFERENCE r5 scenarios=<n> evaluations=<n> valid_objects=<n> malformed_rejected=<PASS|FAIL>
structured_premises=<PASS|FAIL> unrequested_census_key=<ABSENT|PRESENT> runtime_verdicts=DEFERRED`, where
malformed_rejected is shown by at least ten malformed copies of new scenario records that you construct in a
temporary directory outside this one (one per rejection class) and run through the evaluator.
