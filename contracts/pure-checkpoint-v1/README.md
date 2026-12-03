# pure-checkpoint-v1 — the recording container and delivery checkpoints (Refs #1007)

Revision r4 defines a container file that a reader writes while recording. DATA
blocks hold unchanged 64-byte records from pure-stream-v1 r3. About once per
second, including while idle, the writer appends a checkpoint block recording
whether everything with a process observation stamp strictly before W was
written ahead of that block. A checkpoint says what was delivered; it does not
say that an in-flight call has ended.

A clean check requires successful initialization, immutable valid baselines,
unchanged inventories, safe settings, a successful audited barrier, completed
drain and writes, available error evidence and no preceding persistent failure.
The six loss/refusal counter sums must remain at their zero baselines, and each
program's skip counter must equal its own baseline. Counter or ring-position
regression is a persistent fault. Ordinary pointer assignments are not loss;
missing-wake evidence has a separate effect on the scheduler split cursor.
R09 gives the complete predicate and ordered reasons.

The writer reads W, performs the qualified same-live-ring map-in-map update,
then reads producer positions and drains through them, waiting for BUSY
reservations and ordered dependency writes. The barrier requires a successful
update call and a rising loader-pid-filtered synchronize_rcu audit counter.
An empty poll alone cannot establish delivery. Live publication of a usable W
also requires a successful sync covering that checkpoint and its dependencies,
and persistence of the new file's directory entry. Bytes alone cannot reveal
whether that sync happened.

A check that did not complete, such as an unavailable counter, a failed barrier
call or a drain timeout, retains the previous boundary and records the trailing
streak and reason. A later complete check at baseline can recover. A persistent
failure, such as loss, refusal, unsafe settings, storage errors or a failed
barrier audit, prevents further certification in that recording. Reader evidence
that contradicts a checkpoint, or a malformed or inconsistent checkpoint claim,
also prevents later certification and can withdraw the affected earlier claim.
An earlier uncontradicted certificate survives.

The scheduler split has its own cursor. Newly changed or unavailable missing-wake
evidence permanently stops its advancement without stopping delivery checking.
The certified cut contains global DATA-record ordinals: process records whose
complete bytes precede the checkpoint and whose observation stamps are strictly
before W, and run records whose bytes precede it. Span records use their end
stamp; equality with W is excluded. No records are synthesized or renumbered.

For any byte prefix, the reader reports the consecutive accepted header and
frames, the stopping reason, surviving checkpoint and cut, incomplete checks,
persistent failure and certificate contradictions. Torn or rejected frames
supply no partial records, and scanning never resumes beyond them. A semantic
checkpoint fault still permits intact later DATA and FINAL evidence to be read.
The extracted stream receives its own unchanged pure-stream-v1 verdict, using
actual FINAL close evidence when present; a terminal alone cannot establish a
successful writer close. Activity is always UNKNOWN and durability is
UNOBSERVABLE from these bytes. Missing certificates mean unavailable evidence,
not zero activity. Matching setting samples cannot reveal an off/on interval
hidden between reads, and a removed complete suffix looks like an earlier
snapshot.

This increment evaluates no waits or time as of a checkpoint: that belongs to
pure-asof-v1, which has not landed. It defines no display. No product
implementation of this contract exists yet; the test loader's checkpoint record
is test-only and does not implement this container or publication protocol.
Agreement between answers is not a passing implementation claim.

- `CONTRACT.md` and the 137 `scenarios/*.json` inputs were written by the design
  adviser. The contract, scenarios, claim inventory (`CLAIMS.tsv`), required
  deliberately broken versions (`MUTANTS.md`), evidence limits (`OPEN-POINTS.md`)
  and revision notes are preserved verbatim. Revisions r2 through r4 apply
  findings of an independent challenge and of the reference reader's author;
  see `REVISION-r2.md` through `REVISION-r4.md`. Revision r5 adds one declared
  limitation approved by the owner on 2026-12-03; see `REVISION-r5.md`. `BOUNDARY-SCENARIOS.md` preserves
  the ten product-level cases approved by the owner on 2026-12-02.
- `oracle-v1/` preserves the supplied task and independent answers verbatim.
  Set A (`answers-sol/`) was written by gpt-6.1-sol via codex; set B
  (`answers-sonnet/`) by a Claude Sonnet session. Each received only the two
  contracts, task and scenarios. Each set contains 137 JSON documents and
  `METHOD.md`; set B also has `AMBIGUITIES.md`. Set A's author listed no
  ambiguities, so its empty ambiguity file is not copied. The extractor measured
  137 required scenarios, 137 answers in A and 137 in B, agreeing on all 137.
- `expected.json` contains exactly those agreed answer objects, extracted
  mechanically by `oracle-v1/extract_expected.py`, keyed by scenario filename
  without `.json`, with keys sorted. The extractor requires one JSON document
  per scenario in each answer set, rejects missing or extra answers and any
  disagreement, and with `--check` compares against the existing file without
  writing a file.
- `reference/` contains the Python standard-library reference reader
  (`reader.py`), written by gpt-6.1-sol in a separate session given only the two
  contracts and scenarios, with the upstream reference validator as a library
  and no answers in its directory. Its supplied instructions and report are
  preserved verbatim as `TASK.md` and `REPORT.md`. This is a reference reader for
  differential testing, not product code. `run_all.py` compares each scenario
  with `expected.json`, then runs the reader's byte properties without keeping
  generated results.

The repository checks measured agreement on all 137 scenarios and all 20
properties with zero violations. The property counts below are the reader's
printed counts: `prefixes` includes byte prefixes or metamorphic evaluations,
as applicable, rather than distinct fixture files.

```text
PASS: scenarios=137 answers_A=137 answers_B=137 agreed=137 expected=checked
PASS: scenarios=137 matched=137 properties=20 violations=0
P01 containers=136 prefixes=165690 violations=0
P02 containers=136 prefixes=164221 violations=0
P03 containers=43 prefixes=48 violations=0
P04 containers=9 prefixes=9 violations=0
P05 containers=136 prefixes=165690 violations=0
P06 containers=19 prefixes=4590 violations=0
P07 containers=1 prefixes=1 violations=0
P08 containers=130 prefixes=130 violations=0
P09 containers=111 prefixes=111 violations=0
P10 containers=2 prefixes=2 violations=0
P11 containers=5 prefixes=7 violations=0
P12 containers=14 prefixes=16 violations=0
P13 containers=13 prefixes=13 violations=0
P14 containers=124 prefixes=651 violations=0
P15 containers=136 prefixes=165690 violations=0
P16 containers=18 prefixes=18 violations=0
P17 containers=36 prefixes=36 violations=0
P18 containers=99 prefixes=133 violations=0
P19 containers=130 prefixes=130 violations=0
P20 containers=2 prefixes=2 violations=0
```

`STREAM-CONTRACT.md` in the supplied task files means
`contracts/pure-stream-v1/CONTRACT.md` at revision r3. It is not copied here.
Its SHA-256 is:

```text
4bc4760064aef3165b0eb8ab608f3eed0b661573b860d72c91387f78d5f5bfbd  contracts/pure-stream-v1/CONTRACT.md
```

The upstream reference-session file `u1/reference-r3/validate.py` was verified
byte-identical to `contracts/pure-stream-v1/reference/validate.py`.
`reference/stream_validate.py` is a byte-identical copy of that repository file;
all three have SHA-256:

```text
02229107c22a310ac04591457aa507c8038ec9882bc93ed1595a527b1c04470e
```

The reader imports this sibling module and also reads its source text to locate
validation stages. `reference/run_all.py` first checks the copy against the
upstream repository file and fails naming both paths if they differ, before
running any scenario. It runs children with `-B`, uses `--scenario` and
`--properties scenarios`, and never invokes the reader's file-writing `--all`
mode.

The eight questions in `oracle-v1/answers-sonnet/AMBIGUITIES.md` record known
loose wording. Their headings or opening labels are:

1. Q1. R12/R08 and S FIRST_FLAG.
2. Q2. R11 streak after a semantic fault.
3. Q3. R03 identity rules.
4. Q4. R12 ADDRESS_GAP for a kind 68 that precedes C, has ts<W and also end<W (scenario 97 shape).
5. Q5. R08 selection scope.
6. Q6. S section 8 lifetime assignment uses "ts" in its prose; ordering uses the observation stamp.
7. Q7. R14 FINAL "valid encodings" for the prior-sync receipt when checkpoints exist.
8. Q8. S kind 42 "Exactly 0" and kind 64 "Exactly 16".

These questions changed no supplied answer: both answer sets and the reference
reader agree. No revision followed these reports. The absence of further
reports is not evidence that the text is complete. See
[“Known unexercised rules”](REVISION-r2.md#known-unexercised-rules) and
[OPEN-POINTS.md](OPEN-POINTS.md). Statements in the copied r2 notes that answers
and qualification remain outstanding predate the answer round and the external
barrier evidence recorded below; their implementation and evidence limits still
apply. The supplied reference report describes its author's own run; the
repository runner's measured results are recorded here separately.

Re-run the independent-answer comparison and reference evaluation:

```sh
cd contracts/pure-checkpoint-v1
python3 -I -B oracle-v1/extract_expected.py --check
python3 -I -B reference/run_all.py
```

An implementation change may not edit anything in this directory. Changing the
contract is its own reviewed change and invalidates every result that depended
on it (`docs/REWORK_PLAN_2026-11-11.md`, section 3).

## Barrier evidence outside the repository

The barrier rule rests on measurements with a test loader kept outside the
repository. These are test-loader measurements, not product measurements. The
following files are named relative to the kill-test directory. Their widened-race
tables count checkpoints with late process records under the strict `< W` rule,
not the number of individual late records. Each load/arm has five runs; the
barrier arm had no late-record checkpoints, while every no-barrier run had some:

- EL8 4.18, `killtest16/j23/RESULT.md`: “J23: K5 HOLDS; K6 HOLDS.”
  Widened-race select1: barrier 0/3003 checkpoints, no barrier 2597/2999;
  tpcb: barrier 0/2996, no barrier 2528/2996. The result reports 24 checked
  barrier streams and 12/12 small streams VALID; it gives no K7 audit verdict.
- Oracle UEK 6.12, `killtest16/j24/RESULT.md`: “J24: K5 HOLDS; K6 HOLDS; K7 HOLDS.”
  Widened-race select1: barrier 0/2993 checkpoints, no barrier 2769/2997;
  tpcb: barrier 0/2995, no barrier 2688/2997. The dedicated audit had 301
  lines, all PASS with synchronize_rcu_calls=1; all barrier-arm logs had
  12,725 audit lines, all PASS with synchronize_rcu_calls=1.
- Ubuntu 6.8, `killtest16/j25/RESULT.md`: “J25: K5 HOLDS; K6 HOLDS; K7 KILLED.”
  Widened-race select1: barrier 0/2999 checkpoints, no barrier 2215/2999;
  tpcb: barrier 0/2998, no barrier 2113/2997. The compatible dedicated audit
  had 300 checkpoints, with minimum synchronize_rcu_calls=1.

Ubuntu's “K7 KILLED” retains the initial failure. As `killtest16/j25/RESULT.md`
and `killtest16/j25/CHANGES.md` state, the unchanged TEST loader crashed inside
libbpf 1.3 in its test-only inner-template ring-size override before the first
audit (recorder exit -11, fault address 0x98). The compatibility change replaces
that one set_max_entries call with an equality check: the template already
specifies the requested 33554432-byte ring size, and a mismatch is refused.
The frozen recorder C/BPF/object, checkpoint order and scoring are unchanged.
The later compatible result does not erase the first attempt's recorded failure.

`killtest16/j25/evidence/audit-summary.json` reports 300 dedicated checkpoints,
300 paired barrier checkpoints and minimum_calls=1. Its 31 barrier-run entries
(including the dedicated run) total 13,047 checkpoints, all 13,047 paired, with
at least one synchronize_rcu call at every barrier checkpoint.

The owner accepted the Ubuntu gate as passed on 2026-12-02 and recorded the crash against the test loader's override.

## Sources cited by CONTRACT.md are not in this repository

CONTRACT.md cites the frozen test build, measurements and decision texts by path
and line (its abbreviations `S`, `K`, `B`, `U`, `J`, `Q`, `F`). At the time of this
change those external source files exist only as untracked local evidence of the
proof step; they are not in this commit or on master, so a reader of the repository
cannot follow those original citations. The cited paths and prefixes are:

- `tests/results/session-20261122-killtest/flagtest-20261123/killtest16/`
  (`K`), including `j15/k22.bpf.c` (`B`), `j15/k22.c` (`U`) and `j21/k22c.c` (`J`).
- `tests/results/pure-mvp/u1d/ckpt/REVISION-REQUEST.md` (`Q`),
  `REVISION-R3-REQUEST.md`, `REVISION-R4-REQUEST.md` and
  `CONTRACT-CHALLENGE-fable.md` (`F`) in that same directory.
- `contracts/pure-stream-v1/CONTRACT.md` (`S`), whose repository counterpart
  is present at the revision and hash above and was supplied as
  `STREAM-CONTRACT.md`.

The quoted controlling decision is issue #1007, comment 7245366437. The owner
accepted the Ubuntu gate and authorised proceeding in comment 7357412213.
The frozen recorder sources are due to enter the repository with the unit that
ports the recorder; until then the contract's normative text stands on its own
and the citations are provenance only. The barrier results above and the research
replay cited by `REVISION-r2.md` and `OPEN-POINTS.md` are also external evidence,
not qualification of a product implementation or a source of expected answers.
