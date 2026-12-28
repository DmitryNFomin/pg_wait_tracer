# P6 round 2, slice A4b: the retained-AM override tools, version 1 (preserved copy)

This directory is a preservation copy on the branch `preserve/p6-r2-a4b-retained-v1`. It is not part of master
and nothing on master runs it. It exists so that the three scratch tools used to prepare and prove slice A4b
(issue #1007) have a durable, hash-pinned home outside one machine. Design ruling: boundary design B v2,
amendment 4 revision 1, rulings N3 and N4 (Astra, challenged by Fable, 2026-12-28).

## Files

| file | sha256 | written by | what it does |
|---|---|---|---|
| `gen_retained_am_overrides.py` | df144ec6c03e5d5aae4db2df10351f0767dd6f4637e611f1989c74ddc2177458 | Codex, one round, 2026-12-28 | Generates the `__inventory__` override entries of `tests/pipeline_p6/boundary_translations.json` for the 169 `P6.retained-AM` recipes from what the candidate's own retained suite applies. Refuses on any edit it cannot map. |
| `check_retained_equal.py` | c8f3d50b7406e3e9eaecf95a84bddc17c7aa37de659789e178f49cab2d5f52ef | a Sonnet agent, 2026-12-28, without seeing the generator | Independent check: for each of the 169 keys, builds the frozen applicator with the overrides (leg F) and the candidate's own applicator (leg K) and compares every compiler input file byte for byte, and the compile commands. |
| `trace_m61_m62.py` | fb2fe2f1502252808f2ea28399477047df1c36cdc990393dcf071dc49166af22 | a Sonnet agent, 2026-12-28 | Prints one line per accounting preparation call (lifetime index, marker hits, the fault's statics before and after) for the two stateful faults M61 and M62 on witnesses 61 and 62, in the two frozen harnesses. |

A change to any file is a new version directory with new hashes and a new review. Later slices (L, R, E1)
verify the hashes before reuse.

## What the tools need

- The frozen reference bundle of the boundary check (called ROOT), sha256
  0128614283b791f36b48e144a528d888ac34d10eb7482d389f49aff8feecbeb4. It exists only on the lead's Mac
  (`~/pgwt-cache/p6-r2-g1b-root`); preserving these tools does not preserve ROOT.
- Python 3.11.7 and Apple clang 17 were used for every result below. gcc was not used.
- The checker and the trace tool carry absolute paths of the lead's Mac as defaults (ROOT and the repository's
  git directory). They are kept as they were run, because the hashes above are the ones the evidence names.

## Invocation

```
gen_retained_am_overrides.py --rev REV --repo <git directory that has REV> --root ROOT --out FILE [--existing FILE] [--report TSV]
check_retained_equal.py --rev REV [--translations FILE] [--only SUBSTR] [--label L]
trace_m61_m62.py --source <pure_accounting.c> --fault M61|M62|none --witness 61-pid-reuse-delivery|62-pid-reuse-state \
                 --harness a_reach|consumer --route batch|external --out FILE [--recipes <mutants.py>] [--candidate REV]
```

The generator reads only the commit named by `--rev` and requires the committed translations file to be
serialised as `json.dumps(value, indent=2) + '\n'` with sorted `__inventory__` keys.

## Results recorded with these exact files (lead's Mac, 2026-12-28)

| tree | generator | checker | frozen build pass at stage A4b |
|---|---|---|---|
| A3b, commit fa655f20 (tree cdee2bbd) | 83 keys written; output sha256 3f2ea6fc86888bf57ec62c5e2ea6fc4b7f7f127a977cd4ed4c6e363aabf85ccb; a rerun with `--existing` is byte-identical | F built 169, K built 169, EQUAL 169 | AM 169 of 169, WM 138 of 138 |
| A4a, commit 8702787e (tree f10294ca) | 89 keys written (93 changed nodes: 90 anchors, 3 replacement-only); output sha256 02103aa196457e43144e236dac595c9c241e6d4f966dc22403989b1c760c9b0c | F built 169, K built 169, EQUAL 169 | AM 169 of 169, WM 138 of 138 |

- Control (A3b tree): with the generated entry of `M87.require-W-for-raw-conflict` removed, the checker reports
  that key built on both legs and UNEQUAL. One key; not a run over all 169.
- Generator refusal controls (Codex's round): an irreproducible existing entry, a non-unique changed anchor and
  a wrong recorded call count each exit 1 with a named refusal.
- Trace tool: the eight oracle traces (commit ecdcb154) are byte-identical across two runs each; on A4a's
  commit with its own recipes, all eight batch traces equal the oracle's; on its external route the two faults
  are not reached (zero marker hits), which is the state before A4b.

Not measured with these tools: gcc; execution of any retained-AM mutant through the frozen path (stage E1);
the M87 control on a tree other than A3b's.

## Review

The tools are reviewed together with slice A4b in that slice's one final review; no author reviews its own
tool. This copy was made before that review.
