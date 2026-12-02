You write the naive executable reference evaluator for the contract sites-v1 revision r4.

Use ONLY the files in this directory: CONTRACT.md, scenarios/*.json and this TASK.md. Do not read anything outside
this directory: no product code, no expected answers, no repository, no web.

Write one file, evaluate.py (Python 3 standard library only), a deliberately plain implementation that follows
CONTRACT.md section by section (comment each rule with the section it implements). It works on the synthetic
scenario graphs only (the fixture conventions of CONTRACT.md); it is not a scanner of real executables and must
not contain an instruction decoder beyond what the scenario listings supply.

1. `python3 -B evaluate.py --scenario scenarios/<file>.json` evaluates the base graph and every named variant of
   one scenario, each independently from the base graph, and prints one JSON document on standard output: an
   object whose keys are the evaluation names (`base` when the scenario has no variants, otherwise exactly the
   named variants) and whose values are the evaluation objects of CONTRACT.md section 7 (exactly its six keys,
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

Revision note for this session: evaluate.py in this directory is the evaluator written for revision r3 of the
contract (36 scenarios). CONTRACT.md here is revision r4 and scenarios/ now holds 46 files. Bring evaluate.py to
r4: re-read CONTRACT.md in full and check every rule of the evaluator against the r4 text, section by section
(do not assume a rule is unchanged because the code exists; where the code made a choice the r3 text did not
force, find the r4 sentence that decides it and follow that sentence; do not special-case any scenario by id,
filename or description). REPORT.md may use up to 45 lines and must list every rule you changed or added and
the contract sentence it rests on.
