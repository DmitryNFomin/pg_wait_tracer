You write the naive executable reference reader for the contract pure-checkpoint-v1 revision r4.

Use ONLY the files in this directory: CONTRACT.md (pure-checkpoint-v1 r4), STREAM-CONTRACT.md (pure-stream-v1 r3,
the upstream contract whose 64-byte records the data blocks carry), stream_validate.py (the upstream contract's
reference validator; use it as a library wherever CONTRACT.md refers to the upstream verdict or its stamp rule;
do not change it), scenarios/*.json and this TASK.md. Do not read anything outside this directory: no product
code, no expected answers, no repository, no web.

Write one file, reader.py (Python 3 standard library only), a deliberately plain implementation that follows
CONTRACT.md rule by rule (comment each block with the rule number it implements):

1. `python3 -B reader.py --scenario scenarios/<file>.json` builds the container BYTES from the fixture exactly
   as the fixture rule of CONTRACT.md prescribes (including every truncation, corruption or duplication
   instruction), then evaluates FROM THE BYTES ONLY and prints the closed result object CONTRACT.md defines as
   one JSON document on standard output (keys sorted, integers exact, no floating point). Keep the encoder and
   the reader in separate functions so that the reader never sees the fixture.
2. `python3 -B reader.py --all scenarios` runs every scenario in numeric filename order and writes results/<id>.json.
3. `python3 -B reader.py --properties scenarios` checks the properties of CONTRACT.md's properties rule that
   are statements over any container, on every scenario's bytes: at least the every-byte-truncation property
   (the result for bytes[0:k], for every k, relates to the result at the last accepted block boundary at or
   before k exactly as the contract states) and the re-batching property where the fixture allows it; prints
   one line per property with the number of containers and prefixes checked and of violations.

Rules: never special-case a scenario by id, filename or description (they are labels, not input); never guess
where the contract is silent: stop with exit status 3 and print "AMBIGUOUS:" with the quoted sentences and the
two readings. Write REPORT.md (at most 45 lines): for each scenario the top-level status your reader gives, the
property results, and every contract sentence you judged undecided in general, whether or not a scenario
exercises it.
When done print one line: DONE and the number of scenarios evaluated.

Revision note for this session: reader.py in this directory is the reader written for revision r3. CONTRACT.md
here is revision r4, a wording revision (fixture defaults and result-field statements). Re-read CONTRACT.md in
full, check every rule of the reader and of the fixture encoder against the r4 text (do not assume a rule is
unchanged because the code exists), change what the text requires, and say in REPORT.md what you changed and
which sentence it rests on, or that nothing needed to change.
