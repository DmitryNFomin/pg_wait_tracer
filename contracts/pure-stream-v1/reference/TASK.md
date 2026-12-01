You write the executable reference evaluator for the contract pure-stream-v1 revision r3.

Use ONLY the files in this directory: CONTRACT.md, scenarios/*.json and this TASK.md. Do not read anything outside
this directory: no product code, no expected answers, no repository, no web.

Write one file, validate.py (Python 3 standard library only), a deliberately plain implementation that follows
CONTRACT.md section by section (comment each rule with the section it implements):

1. `python3 -B validate.py --scenario scenarios/<file>.json` reads one scenario, performs the fixture input checks
   and the expansion of CONTRACT.md section 11, serialises every record into the 64-byte layout of section 3,
   then validates FROM THE BYTES and the two writer inputs only, and prints the validator's output object of
   section 9 as one JSON document on standard output (keys sorted, integers exact, no floating point).
2. `python3 -B validate.py --stream <file> --close-status <value> --write-errors <n>` reads a raw stream file that
   is a concatenation of 64-byte records and prints the same output object. `--summary` prints instead one line:
   the status, the reason if invalid, the number of records, of lifetimes and of records per kind.
3. `python3 -B validate.py --all scenarios` runs every scenario in filename order and writes results/<id>.json.

Rules: where two faults coexist apply the priority order of the contract; never guess where the contract is
silent: stop with exit status 3 and print "AMBIGUOUS:" with the quoted sentences and the two readings. Write
REPORT.md (at most 20 lines): for each scenario the status and reason your evaluator gives, and every contract
sentence you judged ambiguous in general, whether or not a scenario exercises it.
When done print one line: DONE and the number of scenarios evaluated.

Revision note for this session: validate.py in this directory is the evaluator written for revision r2 of the
contract (35 scenarios). CONTRACT.md here is revision r3 and scenarios/ now holds 178 files. Bring validate.py
to r3: re-read CONTRACT.md in full and check every rule of the evaluator against the r3 text, section by section
(do not assume a rule is unchanged because the code exists; do not special-case any scenario by id, filename or
description). REPORT.md may use up to 40 lines and must list every rule you changed or added and the contract
sentence it rests on.
