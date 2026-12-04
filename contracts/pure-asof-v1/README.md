# pure-asof-v1 — what a recording certifies as of a checkpoint (Refs #1007)

Revision r4 defines final, pending and withheld observations and time figures
for each recording snapshot, checkpoint selector and query window. A checkpoint
certifies delivery before its boundary; it cannot establish that an in-flight
call has ended. The interface preserves unknown evidence, historical refusals,
and warnings on a successful actual finish. It defines no product display.

The owner authorised the two live-display contract PRs in issue #1007,
comment 7357412213. Comment 7374098306, item 4, records the controlling r4 decision:

> As-of decisions 9 & 10 (Report 6): Option N (null witness when detected only by preservation comparison) and limited answer round (19 affected witness fields + 3–5 new two-process scenarios, documented in the README). On Q11 (merged accounting sentence 1): README/briefs + two witnesses in the test rig is enough; no contract PR needed.

The broader CONTROLLING SCOPE DECISION is comment 7245366437:
“Unseen PostgreSQL builds: ship pre-verified build-id tables”. The merged
accounting contract's sentence on first-store anchors is unchanged by this unit;
the owner said no contract change was needed.

## Limited answer round and provenance

Limited answer round: 636 objects were answered under r3 text and not re-derived. The reconsidered 19 are original-corpus witness fields per answer set, representing 9 snapshot-wide values from 8 comparisons, 1 changed; they are not a count of new-scenario diagnostics.

These counts were measured from each frozen base and its overlay. Each base
has 655 objects. The two measured value changes per answer set are
`69-anchored-extent-over-final-wait/1/1.witness_record` and
`69-anchored-extent-over-final-wait/1/2.witness_record`, both from 5 to null.
The permission set has 19 fields regardless of how many values changed.

The five additions are `84-store-then-extent`, `85-extent-then-call`,
`86-one-checkpoint-tail`, `87-three-cleans-finish` and `88-call-then-extent`.
Their measured object counts are respectively 6, 6, 18, 56 and 6. Each uses
exactly pids 7 and 8. Together they add 92 objects: 29 O observations and 63 Q
figures. The complete corpus has 88 scenarios and 747 objects: 230 O and 517 Q.
The original 83 inputs are unchanged.

The contract and revision documents were written by the design adviser, with
challenges by a second adviser. `CLAIMS.tsv`, `MUTANTS.md`, `OPEN-POINTS.md`, the
boundary handout, scenarios and revision documents are preserved verbatim from
the supplied r4 bundle. Claims and mutant rows retain their supplied NOT_RUN
status; the executed checks below do not qualify every row.

Base answer set A (`oracle-v1/base-r3/sol/`) was written by gpt-6.1-sol via
codex; base set B (`oracle-v1/base-r3/sonnet/`) by a Claude Sonnet session, both
under revision r3. Overlay answer sets (`oracle-v1/overlay-r4/`) were written
by a FRESH codex session and a FRESH Sonnet session. Each received only the five
contracts, 88 inputs, the permitted list without values, and the task. They
received no prior answers, reference results or product output. Their own
evaluators, `answer-r4.py` and `eval_private.py`, are preserved for provenance;
the landing checks do not execute them. The first codex answerer session stopped
on a task-file sentence about the manifest and was restarted fresh after one
clarification line. The final paragraph of the byte-identical `TASK-r4.md`
records that clarification for both answerers. `TASK-r3.md` is historical provenance,
not an active r4 assignment.

The reference evaluator was written by a separate codex session without answers,
using the supplied r3 evaluator and fixed upstream libraries. `reference/asof.py`,
`TASK.md` and `REPORT.md` are byte-identical supplied files. The report describes
its author's run; the measurements below are from the repository checkers. The
landing author wrote the extraction, runner and independent witness check.

Provenance notice: `REVISION-r3.md:89`,
`oracle-v1/base-r3/sol/DERIVATIONS.md:60`,
`oracle-v1/base-r3/sonnet/DERIVATIONS.md:19–20` and
`oracle-v1/base-r3/sonnet/QUESTIONS.md:5–11` describe the superseded witness rule,
not r4 derivations. Sonnet Q1 is settled by Option N. Sonnet Q2–Q4 remain
qualification issues; Q5's missing-revision dependency is removed by the
self-contained `TASK-r4.md`. Both bases' derivations and questions remain
unchanged, including Sol's original scope assertions. Historical revision notes
and assembly-time statements about pending work do not establish current execution.

## Frozen layers and upstream dependencies

`oracle-v1/base-r3/{sol,sonnet}/` contains the complete delivered r3 directories:
83 answer files, 83 observation files, derivations, questions and the original
manifest per set. All 166 original output hashes per set were verified before
acceptance. `BASE-SHA256.tsv` covers all 338 base files, including every metadata
file. Its own hash and both original manifest hashes are pinned in the extractor:

```text
628353ec395587dc26810770a9d8a8156e474cc0c0e38eca892ea84fc477cd85  base-r3/sol/MANIFEST.tsv
cd17542fcae86142ed1542aaf219fe97417badcee3d5912bdaa6addab77d2999  base-r3/sonnet/MANIFEST.tsv
12e21b26a5e65e2165569f4816b40969bfb36e044798c2210938bd50e924265c  BASE-SHA256.tsv
```

Each overlay has 19 witness values, five new observation files and five new
answer files, derivations, questions, manifest and its author's evaluator. All
14 returned-file hashes per set matched its supplied manifest at landing.
Overlay manifests remain provenance; the extractor does not use them to grant
permissions or define trusted hashes.

Composition is in memory, separately for each set. Only the exact 19
`(scenario,key,witness_record)` triples can update base values. New objects must
have complete identities and R11 closed schemas. The extractor pins all input
bytes, upstream contracts and task files, rejects changed base bytes, unknown
fields, wrong types, duplicates, omissions, extras or disagreements, and writes
`expected.json` only from the agreed composed answer objects, with sorted keys
`<scenario id>/<key>`. `--check` verifies that frozen extraction without writing.
No base file is rewritten. Equal numeric values with different JSON types are
not silently coerced.

The four names in supplied task files refer to existing repository contracts;
they are not copied here. SHA-256 values computed at landing are:

```text
4bc4760064aef3165b0eb8ab608f3eed0b661573b860d72c91387f78d5f5bfbd  contracts/pure-stream-v1/CONTRACT.md (STREAM-CONTRACT.md, r3)
08c1e72c49e7e53fcee1725ee179d501382ef1e80d5502de68e8953b090b570f  contracts/pure-waits-v1/CONTRACT.md (WAITS-CONTRACT.md, r2)
8e1a9c29fc80834b10885e1acd21f1a8c1bde961720a42e79c6e786b60b476b8  contracts/pure-accounting-v1/CONTRACT.md (ACCOUNTING-CONTRACT.md, r2)
293a145191797733cd4c8115b898c5ae3ccaf93bbfdc5d0d4ef9cbc3f3105865  contracts/pure-checkpoint-v1/CONTRACT.md (CHECKPOINT-CONTRACT.md, r4)
89eb5b6e37037012b4255309a9149e982aee461774afd65a38a815dd19771d10  contracts/pure-checkpoint-v1/CONTRACT.md (CHECKPOINT-CONTRACT.md, r5; answer-neutral)
```

pure-checkpoint-v1 r5: one declared limitation; no rule, scenario or answer change; REVISION-r5.md.
The frozen manifests retain the answered-against r4 hash. The extractor accepts
the current upstream bytes only at that hash or the explicitly listed r5 hash;
every other hash still fails the original upstream contract check.

The four upstream reference files were also byte-identical to the supplied
reference-session libraries. The shims `stream_validate.py`, `waits.py`,
`accounting.py` and `checkpoint_reader.py` load those repository references under
their required module names. `run_all.py` pins all four upstream reference hashes.

## Re-run and measured checks

Use Python 3.11 (standard library only). The landing used `PYENV_VERSION=3.11.7`:

```sh
cd contracts/pure-asof-v1
PYENV_VERSION=3.11.7 python3 -I -B oracle-v1/extract_expected.py --check
PYENV_VERSION=3.11.7 python3 -I -B reference/run_all.py
```

The runner compares exact identities, key sets and every field of all 747
objects. It fails on evaluator errors, ambiguity, mismatches or property
violations, and requires every P01–P20 and P12_WARNING line exactly once. Children
run with `-B` in temporary directories outside the clone; generated reports and
answers are removed with those directories. The two checking commands leave no
files in the repository.

The separate `reference/witness_check.py` reconstructs accepted prefixes, DATA
ordinals, selected process records, S lifetimes, horizons, hook-4 anchors, A R11
pairs, eligibility stops, preservation and first-comparison/K precedence from
scenario bytes and fixed S/W/A/K definitions. It does not import asof or use
its retrospective, diagnostic or projection routines. Returned diagnostic fields
are assertions, never applicability inputs. It checks every independently
selected R06-bearing O, including historical successes, refusals and successful
finishes. Preservation-only failure must retain the diagnostic, history stop
and finished warning despite null witness, including final-tail null/null.

Measured results (revision r4 expected 40 N_WITNESS checks; measured 40):

```text
PASS: scenarios=88 objects=747 permitted_fields_applied=19 values_changed_against_base=2 answer_sets=2 expected=checked
N_WITNESS_DIRECT checks=23 violations=0
N_WITNESS_PRESERVATION_ONLY checks=17 final_tail_null_null=2 violations=0
N_WITNESS checks=40 violations=0
P01 checks=747 violations=0
P02 checks=394 violations=0
P03 checks=228 violations=0
P04 checks=94 violations=0
P05 checks=1812 violations=0
P06 checks=113 violations=0
P07 checks=209 violations=0
P08 checks=394 violations=0
P09 checks=153 violations=0
P10 checks=0 violations=0
P11 checks=747 violations=0
P12 checks=618 violations=0
P13 checks=9 violations=0
P14 checks=61 violations=0
P15 checks=599 violations=0
P16 checks=11 violations=0
P17 checks=747 violations=0
P18 checks=260 violations=0
P19 checks=731 violations=0
P20 checks=1507 violations=0
P12_WARNING checks=23 violations=0
REBATCH checks=92 violations=0
M88 caught=1 N_WITNESS: 84-store-then-extent/1/1: witness 3 must be minimum direct ordinal 4
M99 caught=1 N_WITNESS: 86-one-checkpoint-tail/3/1: witness 3 must be minimum direct ordinal None
M100 caught=1 N_WITNESS: 84-store-then-extent/1/1: witness None must be minimum direct ordinal 4
M101 caught=1 N_WITNESS: 86-one-checkpoint-tail/3/1: missing RETROACTIVE_EVIDENCE diagnostic
M102_HIGH caught=1 N_WITNESS: 88-call-then-extent/1/1: witness 6 must be minimum direct ordinal 5
M102_FIRST_LIFETIME caught=1 N_WITNESS: 88-call-then-extent/1/1: witness 6 must be minimum direct ordinal 5
PASS: scenarios=88 objects=747 matched=747 properties=21 violations=0
```

P10 has zero checks: the supplied evaluator's property mode has no paired
rebatching fixtures. The separate REBATCH line covers every one of the 92 new
objects with singleton DATA rebatching and remapped snapshot cuts. It does not
establish general rebatching or an independent incremental implementation.
P09 uses K's buffer-and-recompute adapter. The ordinary properties are blind to
some incorrect witness selections, which is why N_WITNESS and the separating
mutation checks are mandatory.

The mutation worker compiles each changed evaluator in memory, evaluates the
supplied corpus, then requires rejection at the independent witness assertion.
M88 and M100 reach simultaneous direct/preservation failure in scenario 84;
M99 and M101 reach preservation-only final-tail failure in scenario 86. Both
M102 variants reach scenario 88 and return 6 instead of minimum direct ordinal 5.
This is reference mutation evidence for those executed assertions only.

## Disposable-copy bypass demonstrations

A complete copy of this contract and its four upstream contract directories was
made outside the clone. The extraction `--check` and full runner commands above
both passed there (exit 0) before any probe. Each probe used a fresh disposable
copy of that passing baseline. The first five ran
`python3 -I -B oracle-v1/extract_expected.py --check`; the last two ran
`python3 -I -B reference/run_all.py`. The changes and actual failure lines are
listed below, with disposable directory prefixes omitted. All copies were
removed afterwards.

1. Append one newline byte to base set A's
   `observations/08-earlier-checkpoint-200.jsonl`.
2. Add `status: "OK"` to a permitted object's overlay witness row.
3. Change the first overlay witness key to the unpermitted `0/1`.
4. Remove the first Q object for new scenario 84 from set A.
5. Change only set A's first overlay witness value from 3 to 4.
6. Change expected scenario 69's `1/1.witness_record` from null to 0.
7. Replace the copied reference's witness selector with the lowest newly
   selected process-record ordinal. This is caught at N_WITNESS before the
   expected-answer comparison, including the preservation-only case.

```text
BYPASS 1 whitespace-only base byte change: exit=1 FAIL: base-r3/sol/observations/08-earlier-checkpoint-200.jsonl: pinned base hash mismatch
BYPASS 2 overlay non-witness field at permitted object: exit=1 FAIL: oracle-v1/overlay-r4/sol/witness-values.jsonl/08-earlier-checkpoint-200/1/1: missing fields []; unknown fields ['status']
BYPASS 3 overlay unpermitted triple: exit=1 FAIL: oracle-v1/overlay-r4/sol/witness-values.jsonl/08-earlier-checkpoint-200/0/1: triple not permitted
BYPASS 4 missing new-scenario object: exit=1 FAIL: oracle-v1/overlay-r4/sol: incomplete new answers; missing identities ['84-store-then-extent/0/1/0']; extra identities []
BYPASS 5 one-set witness disagreement: exit=1 FAIL: 08-earlier-checkpoint-200/1/1: composed answer sets disagree
BYPASS 6 changed expected.json value: exit=1 FAIL: expected.json/69-anchored-extent-over-final-wait/1/1: reference result differs
BYPASS 7 lowest-newly-selected witness mutant: exit=1 FAIL: witness_check.py: evaluator exit=1:  FAIL: N_WITNESS: 69-anchored-extent-over-final-wait/1/1: witness 5 must be minimum direct ordinal None
```

The contract's SHA-256, independently compared with the supplied bundle, is
`fac3f8fb5b2e370bba727ae58b29e24c5d0ad25975ddc404d2da4b12f1cb979f`.
All 470 copied artifact files were compared byte-for-byte with their deliveries,
including the unchanged original 83 scenarios. The final directory contains
480 files: 11 at its root, 88 scenarios, 372 under oracle-v1 and 9 in reference.
Each base set has 169 files (83 O files, 83 Q files and 3 metadata files); each
overlay has 15 (5 O files, 5 Q files and 5 files at its root).

Agreement establishes that these delivered answer sets and this reference
produce the same objects on this corpus, within the limited round's provenance.
It does not show that the carried 636 objects were re-derived under r4, that all
contract sentences were exercised, that a production implementation satisfies
them, or that recorder, barrier, publication or persistence behavior is qualified.
The original 19 witness fields were independently reconsidered; numerical
accounting answers outside them were carried from r3.

See OPEN-POINTS.md, including the unexercised K/R06 tie with null R06 witness,
selector/refusal precedence, consumer diagnostic-existence checks, replay,
broader fault combinations, unequal-half admission, unavailable warning W,
safe scheduler restoration, stop ordering, kernel barriers and persistence.
A separate integration unit must update reference/answer pins, resolve fixed
witness expectations independently, remove witness exclusions and compare those
fields exactly. P7 must keep direct ordinals and preservation failure separate.
No sixth scenario or accounting-contract revision is introduced here.

Revision r4's governing landing instructions require the extra independent,
rebatching and mutation checks above; its retained 90-minute landing limit takes
precedence over the brief's 150-minute limit. No measured corpus count differed
from revision r4. The post-commit contract guard belongs to the lead; no push or
PR is part of this unit.

An implementation change may not edit this directory. A contract change is its
own reviewed change and invalidates every result that depended on it
(`docs/REWORK_PLAN_2026-11-11.md`, section 3). Refs #1007.
