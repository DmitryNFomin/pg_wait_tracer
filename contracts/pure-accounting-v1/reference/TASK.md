You write the naive executable reference evaluator for the contract pure-accounting-v1 revision r2.

Use ONLY the files in this directory: CONTRACT.md (pure-accounting-v1 r2), STREAM-CONTRACT.md (pure-stream-v1 r3)
and WAITS-CONTRACT.md (pure-waits-v1 r2), the two upstream contracts' reference evaluators stream_validate.py and
waits.py (use them as libraries to obtain the stream result and the waits result of a scenario; waits.py imports
stream_validate; do not change either file), scenarios/*.json and this TASK.md. Do not read anything outside
this directory: no product code, no expected answers, no repository, no web.

Write one file, accounting.py (Python 3 standard library only), a deliberately plain implementation that follows
CONTRACT.md rule by rule (comment each block with the rule number it implements). Prefer the slow obvious method
(for example, classify segment by segment between consecutive stamps) over a clever one.

1. `python3 -B accounting.py --scenario scenarios/<file>.json` prints one JSON document on standard output: an
   object whose keys are the zero-based window indices as decimal strings, in the order of the scenario's
   `windows` list, and whose values are the accounting answers CONTRACT.md defines for that window (every
   mandatory field, explicit nulls and empty arrays, the contract's orderings; no upstream result, no raw
   records, no wait observations); keys sorted on output, integers exact, no floating point.
2. `python3 -B accounting.py --all scenarios` runs every scenario in numeric filename order and writes
   results/<id>.json.

Rules: never special-case a scenario by id, filename or description (they are labels, not input); never guess
where the contract is silent: stop with exit status 3 and print "AMBIGUOUS:" with the quoted sentences and the
two readings. Write REPORT.md (at most 45 lines): for each scenario the number of windows and the status of each
answer, and every contract sentence you judged undecided in general, whether or not a scenario exercises it.
When done print one line: DONE and the number of scenarios and of evaluations.
