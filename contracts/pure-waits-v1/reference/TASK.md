You write the naive executable reference evaluator for the contract pure-waits-v1 revision r2.

Use ONLY the files in this directory: CONTRACT.md (pure-waits-v1 r2), STREAM-CONTRACT.md (pure-stream-v1 r3, the
upstream contract), stream_validate.py (the upstream contract's reference validator; use it as a library or
subprocess to obtain the upstream result object of a scenario; do not change it), scenarios/*.json and this
TASK.md. Do not read anything outside this directory: no product code, no expected answers, no repository, no web.

Write one file, waits.py (Python 3 standard library only), a deliberately plain implementation that follows
CONTRACT.md rule by rule (comment each block with the rule number it implements).

1. `python3 -B waits.py --scenario scenarios/<file>.json` obtains the upstream result for the scenario; if it is
   INVALID it prints that object unchanged; if VALID it prints the closed waits answer CONTRACT.md defines
   (status and, per lifetime, pid, lifetime_index, exit_stamp and observations with every field of the
   observation table, explicit nulls, false values and empty arrays; no raw records, no run facts) as one JSON
   document on standard output (keys sorted, integers exact, no floating point).
2. `python3 -B waits.py --all scenarios` runs every scenario in numeric filename order and writes results/<id>.json.

Rules: never special-case a scenario by id, filename or description (treat `id` and `description` as labels, not
input); never guess where the contract is silent: stop with exit status 3 and print "AMBIGUOUS:" with the quoted
sentences and the two readings. Write REPORT.md (at most 40 lines): for each scenario the status and the number
of observations per lifetime your evaluator gives, and every contract sentence you judged undecided in general,
whether or not a scenario exercises it.
When done print one line: DONE and the number of scenarios evaluated.
