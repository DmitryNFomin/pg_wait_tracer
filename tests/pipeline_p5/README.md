# P5 round 2: incremental checkpoint byte reader

Refs #1007. Reader qualification for pure-checkpoint-v1 r4, linked with the
corrected P4 normalizer. FIRST_FLAG is a **local** rule: R08 checks it on every
pre-B record, including W-excluded records; R12 uses it in record trust. The
checkpoint reader needed no semantic change. Its five C changes only split
statements onto separate lines for gcc. The public header is byte-identical.

The final commands and measured results are recorded below. This is a byte
reader qualification, not a writer, kernel, live publication or persistence gate.

## Runner modes and qualification

Without arguments, the runner builds the clean product and driver with the caller's
CC/CFLAGS and `-Werror`, qualifies the independent reference/frozen answers, and
runs every product check at the registered seed and counts: differential and hostile
corpora, coverage, prefixes/properties/protocol where applicable, resources/failure
injection, cleanup/nonpublication, clean witness configurations, and deterministic
scale shapes with their original counters and bounds. `PRODUCT_STAGES` lists the
shared product manifest; the setup build/reference/frozen checks precede it in both
modes. `--test-mode-completeness` probes the actual dispatcher with spies in both
modes. Unit mode runs no mutants or harness self-test controls and finishes with
`MODE=unit MUTANTS=NOT_RUN SELF_TEST=NOT_RUN`.
Historical command/output records below predate this split; use `--all` with
those commands when mutation and self-test qualification is intended.

`--all` adds every contract/product mutant and every harness self-test control,
then finishes with `MODE=all MUTANTS=<killed>/<total> SELF_TEST=PASS`. Steps 26–30
assert that exact final line (including the expected counts), and run self-test
once inside `--all`. Mutation and harness qualification is gated by these check
steps and the hosted Linux full-check, not by the unit tier. The lead records a
full `--all` qualification per unit on EL8 gcc 8.5 and Ubuntu gcc 13, with normal
and supported sanitizer flags, per revision of the unit, its tests, consumed
references/witnesses or compiler/runtime image. This is a qualification record,
not a gate. Linux qualification is owed to the lead; Mac results cannot replace it.

All subprocess timeouts are 1,800-second hang detectors, not performance budgets.
No deadline counts as a mutant kill or a complexity assertion. No runner schedules
more than four busy child processes at once, including nested shards and controls.

The clean witness stage retains every adapter/product configuration and expected
answer formerly inside `mutants()`, including every-byte and special-option cases.
It also retains all 32 clean comparisons preceding the generated-feature control's
negative coverage assertion, including its four repaired first-flag probes.
The product arm uses at most two driver workers, scales one and mutants one.
Self-test starts after both shards join; linear-index, retraction-all-later,
surviving-linear and generated-feature controls run two at a time, then the short
controls run at most four at a time. `--workers 1` or `--workers 2` changes only
scheduling; output and qualification counts are independent of that choice.


## Authorization and starting state

The supplied live comment listing for issue #1007 was:

```text
7245366437 **Owner scope decision** (posted by the lead session on the owner's instruction;
7292048943 ## Owner decisions A–E for the pure-tracing MVP
7357412213 **Owner decisions of 2026-12-02 on the pure-tracing MVP** (given in the lead ses
```

The supplied owner authorization, posted as comment 7357412213, says:
“Decision 4 (Pipeline r2 plan): GO — start P0, P1, P2 now. Commit to the Revision 2
shape including the exact batch fallback B” and “Proceed with the two live-display
contract PRs.”

> CONTROLLING SCOPE DECISION: #1007 comment 7245366437 “Unseen PostgreSQL builds: ship pre-verified build-id tables”

Starting HEAD: `56e9c857f54bf04ddcd13ec81659b82f58eaed39`. The precondition
`python3 -I contracts/pure-checkpoint-v1/reference/run_all.py` exited 0:
`PASS: scenarios=137 matched=137 properties=20 violations=0`.

The dispatch excludes brief-gate and report-audit scripts, commits, pushing and
PRs. The wrapper owns the exact-brief gate and commit. Contracts, expected answers,
dependencies, registration and other units remain outside this implementation.

## Interface, retained state and limits

Feed copies only new bytes into an append-only owned spool. A pending header or
frame is buffered; CRC state advances only across new bytes. DATA enters the
ledger only after complete framing acceptance. Truncation can recover on append;
other framing stops remain latched. A checkpoint body fault consumes its physical
attempt ordinal and stops certification while subsequent DATA and FINAL remain
scannable.

Views lease immutable ledger/file ranges and survive later feeds and retraction.
Close views before their reader; close with a live view returns ARGUMENT. Strings
and source leases last until view close. ACTUAL/PRE_B/CUT preserve the original
bytes, physical order, global record ordinals and file offsets. CUT never
synthesizes an exit, terminal, horizon or scheduler record. Invalid selectors and
CUT of an unusable attempt return ARGUMENT. ACTUAL ignores the attempt argument.

The reader retains immutable baselines, last-known available samples through
null, and independent reader-failure, writer-failure and split latches. Only
semantically valid checkpoint samples update history, including NOT_COMPLETED.
Schema-valid W constrains later schema even when its evidence is invalid. Exact
two-limb arithmetic carries descriptor counter sums beyond u64.

A monotone-W candidate index finds the first contradicted candidate. A descending
prefix-minimum gap index retains the minimum global witness ordinal. Diagnostic
selection orders attempt, fault category, record ordinal, then late before
address. Surviving candidate/split searches restore earlier cursors after
invalidation.

**In-memory limit:** the record ledger uses 32 bytes per record on the qualified
arm64 ABI. At the default 1 GiB allowance its ideal metadata-only ceiling is about
33.55 million records. This is not a promised admission count: geometric
capacities, simultaneously charged old/new growth buffers, attempts, gap indices,
views, CUT indices, frame buffers and normalization consume the same allowance.
Refusal can occur substantially earlier. This design does not qualify hour-scale
recordings at any particular capture rate.

Every owned allocation uses the caller's accountant. Charges include an 8 KiB
automatic-workspace reservation, 64 KiB source cache, paths, CRC table, descriptor
arrays, ledgers and at most one pending frame, plus P4/P1 working storage. Caller
input, oracle storage and the OS file cache are outside that allocation allowance.
It is an allocation bound, not an RSS guarantee. Output callbacks stage privately;
execution failure publishes no partial result.

## Cost and instrumentation

Framing is O(bytes), checkpoint evidence O(attempts × descriptor entries), and
contradiction indexing O((N+C) log(C+1)), plus output traversal. The reader still
pays P4 batch cost once for each distinct candidate selection and demanded changed
WHOLE input: **Σ Sort(N_selection)**, including local/text scans of W-excluded
pre-B records. This is not incremental lifetime evaluation.

Prefix-cache keys include pre-B record count and the adjacent stamp interval;
whole-cache keys include accepted record count and actual FINAL writer inputs.
Partial bytes and unchanged projections do not rerun normalization.

| Counter | Required bound |
|---|---|
| CRC byte visits | ≤ 2 × fed bytes + 64 |
| Accepted record decodes | ≤ 4N; measured exactly N |
| Contradiction/search visits | ≤ 64(N+C+1) ceil(log2(C+2)); positive |
| Sample visits, fixed scale inventories | ≤ 8C × 6 descriptor entries; positive |
| Existing one-selection shapes | Exactly two normalizations; replay ≤ 8N+64 |
| Output traversal | ≤ 2N+2C+64 |
| Existing total descriptor calls | ≤ 0.1(N+C)+256 |

The interleaved shape has C=N at 1,000 and 10,000: each candidate precedes a later
trusted record whose stamp excludes it from every W selection. Its pre-B record
sum is N(N−1)/2; it requires C+1 normalization calls. That repeated cost is printed
as NORMALIZER_COST, separately from the index bound. Its replay/system-call
allowances explicitly include the pre-B sum; existing scale bounds are unchanged.
No elapsed-time assertion appears in the default gate.

## Differential and property qualification

The runner uses system CC by default, honors CC and CFLAGS, and builds temporary
copies outside the checkout with C11, Wall, Wextra, Werror and pedantic. Build,
import, crash, malformed output and infrastructure failures exit 2. Assertions and
survivors exit 1. Satisfied requirements exit 0. Comparisons preserve complete
typed objects: integers versus booleans, null versus absent, key sets, reasons and
array order. No tolerance or comparison retry is used.

All 137 frozen results match expected.json and both independent answer
directories before generated reference answers are used. Fixture 76 is
unencodable and adapter-only; 136 fixtures reach C as bytes. The immutable R19
encoder constructs input bytes only. This unit does not claim a new independent
container encoder.

Reference SHA-256 identities:

```text
reader.py          a711f3a4272c6143622574783bd1800dce3369bf0381634fd7c108b2b0e2f06e
stream_validate.py 02229107c22a310ac04591457aa507c8038ec9882bc93ed1595a527b1c04470e
```

The fixture differential covers all 165,690 byte prefixes, including empty and
complete input. Random chunks cover 3,535 snapshot points; one-byte feeds,
recoverable truncation, repeated empty projects and held views are checked.
Only exact-byte/reference-identity oracle answers are cached as expected state;
candidate results never supply expected answers. Compiler object caching stays
inside each temporary build tree.

Sixteen additional permanent cases exhaust 23,315 byte prefixes: D3a/b/c/d,
T1/T1b/T2/T2b, local faults outside W and after a candidate, max-W history,
minimum address witness, descriptor u128 carry, split restoration, the reduced
1759 shape and a single trailing byte after FINAL. Expected objects come only
from the reference.

Of the 1,024 generated slots, 256 are constant probes: repetitions of eight
named containers (D3a/b/c, local-excluded, T1/T1b, local-post and T2), rather
than 256 additional random histories. The other 768 slots retain the original
RNG draws, including container 1759 in long mode. Positive counters require the intended
rendered certificate/cut, not just a generated kind or internal fault bit.
The default 1,024-container counters are 128/32/64/32 for firstflag-excluded,
local-excluded, firstflag-post and local-post.

| Property group | Product evidence |
|---|---|
| P01/P02/P03/P05/P06/P15/P18 | Complete byte histories; independent extracted S verdict; frame acceptance, monotonicity, failed-attempt stability and streak transitions |
| P04 | Rebatch unchanged records on each side of checkpoints; compare cut/W/split/S |
| P07/P12/P19 | Individual skip cancellation, positive-evidence CLEAN refusals and exact wide descriptor/current counters through C |
| P08/P09 | Ordinary assignment invariance; missing-wake change/restore without delivery-reason changes |
| P10 | Every one of 22 locally valid process kinds at exactly W, on both physical sides |
| P11 | Historical retraction, earlier surviving cuts and held-view immutability |
| P13/P14 | Missing/changed FINAL inputs; repaired-CRC sequence/self/predecessor/CRC faults and combined precedence |
| P16/P17 | Semantic faults retain DATA/FINAL; recoverable evidence resumes, persistent evidence does not |
| P20 | Qualified/raw identity separation and raw stream validation without checkpoints |

The default property run uses 1,160 frozen/generated containers and 18,804
transformed evaluations, with a complete reference comparison for each transformed
input. Descriptor stress includes 256 CPUs/rings, 4,096 programs, maximum skip,
wake, ring-position and W values, exact wide-sum bounds, and rejected over-limit
encodings. Historical stress uses 2,048 candidates and 33 retractions (37 snapshots),
ending with complete withdrawal while an earlier held view remains unchanged.
Long mode extends that history to 8,192 candidates and 129 retractions.

## Coverage controls

Fifty-one input-removal pairs independently regenerate containers after removing
a late/address witness, each loss-family CPU component and baseline, skip
increment/reset/unavailability/cancellation component, wake component, ring
target/reached regression or error counter. Both results must match the reference
and the named rendered result must change. Wake controls additionally preserve
delivery certificate/failure/cut fields. No result rows are deleted to manufacture
a zero counter.

Writer-reason coverage comes from rendered failure/streak strings.
PREVIOUS_FAILURE cannot appear in R16's first persistent failure object; its
separate rendered witness omits that required reason from a later persistent
attempt and requires CHECKPOINT_EVIDENCE, while the first failure and earlier cut
remain identical. Internal accessor masks are not used for coverage.

The no-op input-remover control must exit 1 on its named unchanged-result check.
Removing generated excluded first-flag faults must exit 1 through the actual
generated coverage gate. The linear contradiction scan must exit 1 through the
actual index bound.

## Mutants and resource controls

Every mutant has a unique anchor, successful build/import, reached marker and
intended result/interface assertion. Compilation, crash, operational refusal,
unreached edits and unrelated differences never count as kills.

| Reader range | IDs | Alternatives |
|---|---:|---:|
| M01–M32, excluding writer-only M13 | 31 | 37 |
| M33–M64, excluding M41–M47 and M54 | 24 | 45 |
| Total reader/adapter | 55 | 82 |

Round-2 alternatives are explicit in mutants.py: M33 bytes/order/omission; M34
self/previous/CRC; M40 single-byte/interpret; M49 first/last; M50 attempt/category/
witness/late-address/framing; M51 rise/before/after; M56 count/since/latest/priority
and clean/persistent/semantic resets; M57 baseline/current; M62 order/duplicates/
enum. Other round-2 IDs have one edit. M33 verifies every extracted byte, original
global ordinal, original offset and complete selection population. M38/M62 test
the R19 fixture adapter, not an invented Boolean wire encoding.

| Product ID | Machinery fault |
|---|---|
| P02/P03 | Resume a permanent framing stop / poison recoverable truncation |
| P04/P05 | Stop framing at semantic fault / poison valid counter history |
| P08/P09 | Forget old candidate / renumber certified ordinals |
| P10 | Wrong minimum contradiction witness |
| P11 | Update maximum schema-valid W only on valid evidence |
| P12 | Use last gap instead of minimum address witness |
| P13 | Drop descriptor-sum carry |

P01, P06 and P07 are removed from the product count because their edits were
textually identical to M02, M15 and M25, respectively. Those contract alternatives
remain executed. Ten product edits remain; P03 is a narrower form of M63,
and P04 duplicates M55 behavior at a different anchor. Thus eight additional
behaviors, rather than ten independent behaviors, are claimed.

Writer-only IDs M13, M41–M47 and M54 are not byte-test kills. The operation-trace
parts of M14/M16/M27/M52/M58 remain owed by P8. In particular M58's byte witness
covers the initially offline CPU with a preallocated possible-CPU ring; it does
not simulate a kernel hotplug observation.

Twenty-one self-test controls exercise the actual loader, comparator, mutation
decision and gates: clean; no-op; wrong expected field; empty corpus; missing/
duplicate anchors; build failure; crash; unreachable/unrelated edit; disabled
charging; partial output; malformed metadata; CRC/chain edits; small-cache system
calls; linear index; quadratic retraction and surviving-candidate scans;
no-op input removal; removed generated feature.

Resource checks inject each reachable allocation refusal and I/O/render failure,
short transfers, EINTR and zero transfers. Exact fit and one byte below are
checked. Cleanup must restore accounting, descriptors and owned files, and
execution failures must publish no staged result.

## What this reader does not qualify

- Writer scheduling, barriers/audit attribution, dependency writes or drain exclusion.
- Checkpoint/directory sync, live publication, power-loss guarantees or post-close appender lifecycle.
- Kernel/build/table authenticity, actual hotplug, hidden counter wraps/resets, off/on tracing between equal observations, or physical completeness.
- Wait reconstruction, scheduler figures, as-of eligibility/preservation, the coordinator, live throughput or hour-scale memory/latency.
- Linux execution, remote machines, retained real-capture replay, integration registration or the rest of P4's qualification.
- Writer operation-trace components listed above.

## Registered execution and contradiction-heavy scale

The registered qualification command is `python3 -B tests/test_pipeline_p5.py
--all --seed 202612025 --generated 1024`. Unit mode omits only mutant and harness
qualification; all clean product checks remain. Scale and mutant shards run
alongside the semantic/property arm within the four-child allocation documented
above. CC/CFLAGS and checkpoint locations are forwarded; output remains ordered
and every failure propagates. Harness controls run once after shards join.

The new contradiction-heavy shape has N=C=10,000. All candidates precede
10,000 trusted late records, each contradicting candidate 1. The driver also
projects the unchanged final state 10,000 times, checking the public retraction
facts of each view without rendering the same 10,000 invalidated IDs repeatedly.
The complete final object is compared, with the expected construction first
qualified against the independent reference at N=C=4. All index visits use the
existing product counter and its unchanged `64(N+C+1)ceil(log2(C+2))` bound;
normalization must still run exactly twice. Two self-test edits reproduce the
review: scan every later candidate on each contradiction, or scan every
candidate in `surviving`. Both must fail that index bound with status 1.
No product hook was added.

## Commands and measured evidence

Evidence from this implementation follows. Timings always include load averages;
time is reported, not asserted. All temporary builds, mutation copies and scratch
files are outside the checkout.

<!-- measured evidence -->

### Fresh qualification before edits

```console
env CFLAGS='-fsanitize=address,undefined -fno-omit-frame-pointer' python3 -B tests/test_pipeline_p5.py --all --round 1 --seed 202612025 --generated 1024
# exit 0
CHECKPOINT expected=137/137 reference=137/137
PREFIX fixtures=136 coverage=EVERY_BYTE differences=0 prefixes=165690
CHUNKS fixtures=136 random_snapshots=3535 empty_projects=PASS held_views=PASS
GENERATED total=1024 differences=0
COVERAGE required_zero=0
PROTOCOL stage=K evaluate/reset/append/project/close=PASS mandatory_checks=PASS
RESOURCE allocations=194 io_calls=113 exact_fit=491146
RESOURCE PASS
MUTATION_VARIANTS contract=37 product=10
MUTANTS ids=31 alternatives=ALL product=10 survived=0 invalid=0
SCALE_COUNTERS PASS
SELF_TEST PASS
WALL_CLOCK seconds=188.949 load_average=(5.18994140625, 5.25732421875, 8.396484375)
```

### Fresh specification long command before edits

```console
python3 -B tests/test_pipeline_p5.py --long --round 1 --seed 202612025 --generated 16384
# exit 0
CHECKPOINT expected=137/137 reference=137/137
PREFIX fixtures=136 coverage=EVERY_BYTE differences=0 prefixes=165690
CHUNKS fixtures=136 random_snapshots=3535 empty_projects=PASS held_views=PASS
GENERATED total=16384 differences=0
GENERATED_PREFIX coverage=EVERY_BYTE differences=0
COVERAGE required_zero=0
PROTOCOL stage=K evaluate/reset/append/project/close=PASS mandatory_checks=PASS
RESOURCE allocations=194 io_calls=113 exact_fit=491146
RESOURCE PASS
MUTATION_VARIANTS contract=37 product=10
MUTANTS ids=31 alternatives=ALL product=10 survived=0 invalid=0
SCALE_COUNTERS PASS
SELF_TEST PASS
WALL_CLOCK seconds=2862.402 load_average=(4.9033203125, 4.771484375, 5.4052734375)
```

The unchanged input generator for that long command defined 29,800,917 byte prefixes.
The input-count pass took 7.348 seconds at load (5.143, 5.523, 6.406).

### Final ASan/UBSan gate

```console
env CFLAGS='-fsanitize=address,undefined -fno-omit-frame-pointer' python3 -B tests/test_pipeline_p5.py --all --seed 202612025 --generated 1024
# exit 0
CHECKPOINT expected=137/137 reference=137/137
TARGETED cases=16 coverage=EVERY_BYTE prefixes=23315 differences=0
PREFIX fixtures=136 coverage=EVERY_BYTE differences=0 prefixes=165690
CHUNKS fixtures=136 random_snapshots=3535 empty_projects=PASS held_views=PASS
GENERATED total=1024 differences=0
COVERAGE generated:firstflag-excluded=128
COVERAGE generated:local-excluded=32
COVERAGE generated:firstflag-post=64
COVERAGE generated:local-post=32
COVERAGE generated:firstflag-excluded=128
COVERAGE generated:firstflag-post=64
COVERAGE generated:local-excluded=32
COVERAGE generated:local-post=32
COVERAGE required_zero=0
PROPERTIES P01-P20 violations=0
PROTOCOL stage=K evaluate/reset/append/project/close=PASS mandatory_checks=PASS
RESOURCE allocations=194 io_calls=113 exact_fit=491146
RESOURCE PASS
MUTATION_VARIANTS contract=82 product=10
MUTANTS ids=55 alternatives=ALL product=10 survived=0 invalid=0
SCALE_COUNTERS PASS
SELF_TEST PASS
WALL_CLOCK seconds=296.760 load_average=(4.73193359375, 4.52490234375, 4.37109375)
```

### Final gcc gate (without sanitizer CFLAGS)

```console
env CC=/opt/homebrew/bin/gcc-16 python3 -B tests/test_pipeline_p5.py --all --seed 202612025 --generated 1024
# exit 0
CHECKPOINT expected=137/137 reference=137/137
TARGETED cases=16 coverage=EVERY_BYTE prefixes=23315 differences=0
PREFIX fixtures=136 coverage=EVERY_BYTE differences=0 prefixes=165690
CHUNKS fixtures=136 random_snapshots=3535 empty_projects=PASS held_views=PASS
GENERATED total=1024 differences=0
COVERAGE generated:firstflag-excluded=128
COVERAGE generated:local-excluded=32
COVERAGE generated:firstflag-post=64
COVERAGE generated:local-post=32
COVERAGE generated:firstflag-excluded=128
COVERAGE generated:firstflag-post=64
COVERAGE generated:local-excluded=32
COVERAGE generated:local-post=32
COVERAGE required_zero=0
PROPERTIES P01-P20 violations=0
PROTOCOL stage=K evaluate/reset/append/project/close=PASS mandatory_checks=PASS
RESOURCE allocations=194 io_calls=113 exact_fit=491410
RESOURCE PASS
MUTATION_VARIANTS contract=82 product=10
MUTANTS ids=55 alternatives=ALL product=10 survived=0 invalid=0
SCALE_COUNTERS PASS
SELF_TEST PASS
WALL_CLOCK seconds=159.192 load_average=(4.8037109375, 4.7109375, 4.486328125)
```

Both final gates ran on arm64 macOS, with 10 reported logical CPUs.
That implementation run took 296.760 seconds; the independent review took
317.7 seconds at load 5.6 to 4.2. These are load-dependent measurements.

### Product properties, descriptor bounds and history

```console
Same final sanitizer command above
# exit 0
PROPERTY_TRANSFORMS containers=1160 evaluations=18804 differences=0
DESCRIPTOR_MAXIMA cpus=256 rings=256 programs=4096 cases=6 differences=0 seconds=0.915 load_average=(4.63037109375, 4.4697265625, 4.330078125)
LONG_HISTORY candidates=2048 retractions=33 snapshots=37 held_view=PASS differences=0 index=1720<=1598976 seconds=2.531 load_average=(4.63037109375, 4.4697265625, 4.330078125)
P01 containers=1160 prefixes=197360 violations=0
P02 containers=1160 prefixes=185679 violations=0
P03 containers=125 prefixes=130 violations=0
P04 containers=474 prefixes=474 violations=0
P05 containers=1160 prefixes=197360 violations=0
P06 containers=132 prefixes=5630 violations=0
P07 containers=1 prefixes=1 violations=0
P08 containers=1154 prefixes=1154 violations=0
P09 containers=1011 prefixes=1011 violations=0
P10 containers=47 prefixes=47 violations=0
P11 containers=21 prefixes=35 violations=0
P12 containers=9 prefixes=9 violations=0
P13 containers=260 prefixes=260 violations=0
P14 containers=15815 prefixes=15815 violations=0
P15 containers=1160 prefixes=197360 violations=0
P16 containers=525 prefixes=725 violations=0
P17 containers=8 prefixes=8 violations=0
P18 containers=1111 prefixes=3168 violations=0
P19 containers=15 prefixes=15 violations=0
P20 containers=2 prefixes=2 violations=0
```

### Measured contradiction index and repeated normalizer work

```console
Same final sanitizer command above
# exit 0
SCALE interleaved N=1000 C=1000 crc=560654<=1009380 decodes=1000<=4000 index=8032<=1280640 samples=18018<=48000 own_calls=4258 normalize_calls=19041 sort_calls=0 total_calls=23299<=50406 normalizations=1001 replay=1500500 output=1998 p4_visits=504501 p4_comparisons=35166 p4_sorted=2000 peak=9034314
NORMALIZER_COST shape=interleaved pre_B_records_sum=499500 calls=1001 visits=504501 comparisons=35166 sorted=2000 source_replay=1500500 normalizer_io=19041 sort_io=0
SCALE_TIME shape=interleaved N=1000 C=1000 seconds=0.879 load_average=(4.37451171875, 4.38427734375, 4.31201171875)
SCALE interleaved N=10000 C=10000 crc=5600654<=10081380 decodes=10000<=40000 index=113696<=17920896 samples=180018<=480000 own_calls=389618 normalize_calls=190181 sort_calls=0 total_calls=579799<=5.00176e+06 normalizations=10001 replay=150005000 output=19998 p4_visits=50045001 p4_comparisons=488920 p4_sorted=20000 peak=11369034
NORMALIZER_COST shape=interleaved pre_B_records_sum=49995000 calls=10001 visits=50045001 comparisons=488920 sorted=20000 source_replay=150005000 normalizer_io=190181 sort_io=0
SCALE_TIME shape=interleaved N=10000 C=10000 seconds=14.278 load_average=(4.83251953125, 4.47998046875, 4.34716796875)
```

### Standalone self-test and failing control lines

```console
python3 -B tests/test_pipeline_p5.py --self-test
# exit 0
CONTROL linear-index SCALE interleaved N=10000 C=10000 crc=5600654<=10081380 decodes=10000<=40000 index=50005052<=17920896 samples=180018<=480000 own_calls=389618 normalize_calls=190181 sort_calls=0 total_calls=579799<=5.00176e+06 normalizations=10001 replay=150005000 output=19998 p4_visits=50045001 p4_comparisons=488920 p4_sorted=20000 peak=11369118
CONTROL linear-index FAIL interleaved SCALE_COUNTERS contradiction index bound
CONTROL linear-index exit=1 PASS
CONTROL removal-late FAIL INPUT_REMOVAL late named result did not change: certificate.reason
CONTROL removal-late exit=1 PASS
CONTROL generated-feature FAIL COVERAGE zero=generated:firstflag-excluded
CONTROL generated-feature exit=1 PASS
SELF_TEST PASS
WALL_CLOCK seconds=41.912 load_average=(5.64208984375, 5.392578125, 4.861328125)
```

The three child commands are `python3 -B tests/test_pipeline_p5.py --control`
followed by `linear-index`, `removal-late` or `generated-feature`. Their expected exit status is 1.
The standalone self-test requires those statuses and their specific failing assertions.

### Old against new, once

```console
python3 -B tests/test_pipeline_p5.py --compare-old a313a62f --seed 202612025 --generated 1024
# exit 0
OLD_NEW frozen containers=136 prefixes=165690 rendered_bytes=80032233 differences=0 execution_differences=0 seconds=3.303 load_average=(4.501953125, 4.85693359375, 4.4189453125)
OLD_NEW generated containers=1024 prefixes=1760844 rendered_bytes=887570037 differences=0 execution_differences=0 seconds=35.315 load_average=(4.93798828125, 4.93212890625, 4.462890625)
OLD_NEW reader_statement_token_changes=0 public_header_bytes=IDENTICAL normalizer=CORRECTED driver=CURRENT PASS
WALL_CLOCK seconds=40.540 load_average=(4.93798828125, 4.93212890625, 4.462890625)
```

Both builds used the corrected normalizer and current driver. The comparison covers
967,602,270 literal rendered bytes per build across 1,926,534 prefixes. It is migration
evidence, not a source of expected answers. No reader statement changed.

### Strict compiler matrix

```console
Each printed command below was executed; every EXIT_STATUS is 0.
# exit 0
clang -std=c11 -Wall -Wextra -Werror -pedantic -O0 -Isrc/core -c src/core/pure_checkpoint.c -o /var/folders/tf/4mlc41nx3zsbx0v4x8wy4hl00000gn/T/p5-compilers-f6ntha1y/unit.o
EXIT_STATUS=0
clang -std=c11 -Wall -Wextra -Werror -pedantic -O0 -Isrc/core -c tests/pipeline_p5/driver.c -o /var/folders/tf/4mlc41nx3zsbx0v4x8wy4hl00000gn/T/p5-compilers-f6ntha1y/unit.o
EXIT_STATUS=0
clang -std=c11 -Wall -Wextra -Werror -pedantic -O2 -Isrc/core -c src/core/pure_checkpoint.c -o /var/folders/tf/4mlc41nx3zsbx0v4x8wy4hl00000gn/T/p5-compilers-f6ntha1y/unit.o
EXIT_STATUS=0
clang -std=c11 -Wall -Wextra -Werror -pedantic -O2 -Isrc/core -c tests/pipeline_p5/driver.c -o /var/folders/tf/4mlc41nx3zsbx0v4x8wy4hl00000gn/T/p5-compilers-f6ntha1y/unit.o
EXIT_STATUS=0
clang -std=c11 -Wall -Wextra -Werror -pedantic -O3 -Isrc/core -c src/core/pure_checkpoint.c -o /var/folders/tf/4mlc41nx3zsbx0v4x8wy4hl00000gn/T/p5-compilers-f6ntha1y/unit.o
EXIT_STATUS=0
clang -std=c11 -Wall -Wextra -Werror -pedantic -O3 -Isrc/core -c tests/pipeline_p5/driver.c -o /var/folders/tf/4mlc41nx3zsbx0v4x8wy4hl00000gn/T/p5-compilers-f6ntha1y/unit.o
EXIT_STATUS=0
/opt/homebrew/bin/gcc-16 -std=c11 -Wall -Wextra -Werror -pedantic -O0 -Isrc/core -c src/core/pure_checkpoint.c -o /var/folders/tf/4mlc41nx3zsbx0v4x8wy4hl00000gn/T/p5-compilers-f6ntha1y/unit.o
EXIT_STATUS=0
/opt/homebrew/bin/gcc-16 -std=c11 -Wall -Wextra -Werror -pedantic -O0 -Isrc/core -c tests/pipeline_p5/driver.c -o /var/folders/tf/4mlc41nx3zsbx0v4x8wy4hl00000gn/T/p5-compilers-f6ntha1y/unit.o
EXIT_STATUS=0
/opt/homebrew/bin/gcc-16 -std=c11 -Wall -Wextra -Werror -pedantic -O2 -Isrc/core -c src/core/pure_checkpoint.c -o /var/folders/tf/4mlc41nx3zsbx0v4x8wy4hl00000gn/T/p5-compilers-f6ntha1y/unit.o
EXIT_STATUS=0
/opt/homebrew/bin/gcc-16 -std=c11 -Wall -Wextra -Werror -pedantic -O2 -Isrc/core -c tests/pipeline_p5/driver.c -o /var/folders/tf/4mlc41nx3zsbx0v4x8wy4hl00000gn/T/p5-compilers-f6ntha1y/unit.o
EXIT_STATUS=0
/opt/homebrew/bin/gcc-16 -std=c11 -Wall -Wextra -Werror -pedantic -O3 -Isrc/core -c src/core/pure_checkpoint.c -o /var/folders/tf/4mlc41nx3zsbx0v4x8wy4hl00000gn/T/p5-compilers-f6ntha1y/unit.o
EXIT_STATUS=0
/opt/homebrew/bin/gcc-16 -std=c11 -Wall -Wextra -Werror -pedantic -O3 -Isrc/core -c tests/pipeline_p5/driver.c -o /var/folders/tf/4mlc41nx3zsbx0v4x8wy4hl00000gn/T/p5-compilers-f6ntha1y/unit.o
EXIT_STATUS=0
BUILD_MATRIX compilers=2 optimizations=3 translation_units=2 adapter=INCLUDED warnings=0
WALL_CLOCK seconds=3.108 load_average=(4.76806640625, 4.54052734375, 4.3828125)
```

Apple clang 17.0.0 and Homebrew gcc 16.2.0 were used. The driver translation unit
includes adapter.c; that included implementation is not a standalone executable.
An intermediate gcc run exposed misleading indentation in the intentionally
unreachable self-test edit. Bracing its false body corrected the control; the final
gcc gate above passed all controls and mutants.

### Unchanged reference suite

```console
python3 -I contracts/pure-checkpoint-v1/reference/run_all.py
# exit 0
P18 containers=99 prefixes=133 violations=0
P19 containers=130 prefixes=130 violations=0
P20 containers=2 prefixes=2 violations=0
PASS: scenarios=137 matched=137 properties=20 violations=0
```

### Updated round-2 long command

```console
python3 -B tests/test_pipeline_p5.py --long --round 2 --seed 202612025 --generated 16384
# exit 0
CHECKPOINT expected=137/137 reference=137/137
TARGETED cases=16 coverage=EVERY_BYTE prefixes=23315 differences=0
PREFIX fixtures=136 coverage=EVERY_BYTE differences=0 prefixes=165690
CHUNKS fixtures=136 random_snapshots=3535 empty_projects=PASS held_views=PASS
GENERATED total=16384 differences=0
GENERATED_PREFIX coverage=EVERY_BYTE differences=0 prefixes=28121889
COVERAGE generated:firstflag-excluded=2048
COVERAGE generated:local-excluded=512
COVERAGE generated:firstflag-post=1024
COVERAGE generated:local-post=512
COVERAGE generated:firstflag-excluded=2048
COVERAGE generated:firstflag-post=1024
COVERAGE generated:local-excluded=512
COVERAGE generated:local-post=512
COVERAGE required_zero=0
PROPERTY_TRANSFORMS containers=16520 evaluations=276745 differences=0
DESCRIPTOR_MAXIMA cpus=256 rings=256 programs=4096 cases=6 differences=0 seconds=0.516 load_average=(4.5732421875, 4.85205078125, 4.86083984375)
LONG_HISTORY candidates=8192 retractions=129 snapshots=133 held_view=PASS differences=0 index=7914<=7456512 seconds=53.981 load_average=(3.498046875, 4.5068359375, 4.73046875)
P01 containers=16520 prefixes=28287579 violations=0
P02 containers=16520 prefixes=23750679 violations=0
P03 containers=1262 prefixes=1267 violations=0
P04 containers=7476 prefixes=7476 violations=0
P05 containers=16520 prefixes=28287579 violations=0
P06 containers=1887 prefixes=596370 violations=0
P07 containers=1 prefixes=1 violations=0
P08 containers=16514 prefixes=16514 violations=0
P09 containers=14416 prefixes=14416 violations=0
P10 containers=58 prefixes=58 violations=0
P11 containers=199 prefixes=355 violations=0
P12 containers=9 prefixes=9 violations=0
P13 containers=3684 prefixes=3684 violations=0
P14 containers=234565 prefixes=234565 violations=0
P15 containers=16520 prefixes=28287579 violations=0
P16 containers=8050 prefixes=11204 violations=0
P17 containers=8 prefixes=8 violations=0
P18 containers=15767 prefixes=46918 violations=0
P19 containers=15 prefixes=15 violations=0
P20 containers=2 prefixes=2 violations=0
PROPERTIES P01-P20 violations=0
PROTOCOL stage=K evaluate/reset/append/project/close=PASS mandatory_checks=PASS
RESOURCE allocations=194 io_calls=113 exact_fit=491146
RESOURCE PASS
MUTATION_VARIANTS contract=82 product=10
MUTANTS ids=55 alternatives=ALL product=10 survived=0 invalid=0
SCALE_COUNTERS PASS
SELF_TEST PASS
WALL_CLOCK seconds=2906.140 load_average=(4.447265625, 4.54150390625, 4.71435546875)
```

### Final scope and cost

```console
git status --short
# exit 0
 M src/core/pure_checkpoint.c
 M tests/pipeline_p5/README.md
 M tests/pipeline_p5/adapter.c
 M tests/pipeline_p5/cases.py
 M tests/pipeline_p5/driver.c
 M tests/pipeline_p5/mutants.py
 M tests/test_pipeline_p5.py
?? tests/pipeline_p5/features.py
?? tests/pipeline_p5/properties.py
git diff --check
# exit 0, no diagnostics
```

Requested home-directory literal check: exit 0; printed count 0.
SEARCHED: pure_checkpoint.c, tests/pipeline_p5 and test_pipeline_p5.py.
NOT SEARCHED: unrelated repository files for this literal check.

Implementation rounds used in this dispatch: 1. Wall-clock at 2026-12-03 08:03:49 UTC: 167.81 minutes; load_average=(3.4228515625, 3.80615234375, 4.267578125). Authorized limit: 300 minutes. All numbered items are complete.

## Integration round 2 measurements (2026-12-03)

Ten-core Mac; Python 3.11.7. Unit commands used CFLAGS unset, with CC unset
(`cc`, Apple clang 17) and then `CC=/opt/homebrew/bin/gcc-16`. The full
qualification used CC unset and
`CFLAGS=' -fsanitize=address,undefined -fno-omit-frame-pointer'`.
Load is the one-minute average at command completion; these are loaded timings,
not idle estimates. Every row exited 0.

| Command | Seconds | Load average |
|---|---:|---:|
| `PYENV_VERSION=3.11.7 python3 -B tests/test_pipeline_p5.py` (cc unit) | 84.470 | 11.242 |
| `PYENV_VERSION=3.11.7 python3 -B tests/test_pipeline_p5.py` (gcc-16 unit) | 91.761 | 11.728 |
| `PYENV_VERSION=3.11.7 python3 -B tests/test_pipeline_p5.py --all --seed 202612025 --generated 1024` (core_cflags) | 254.957 | 9.008 |

Both unit runs ended with `MODE=unit MUTANTS=NOT_RUN SELF_TEST=NOT_RUN`.
The full run ended with `MODE=all MUTANTS=92/92 SELF_TEST=PASS`.
Mutant kills before/current: 92/92; self-test controls before/current:
21/21. Mutation recipes are byte-identical to `5a85fa3e`.

These unit timings include the 32 clean-reader comparisons from the
generated-feature control, including its four repaired first-flag probes.

The exact registered step-30 command (including its final-line assertion) also
exited 0 under 20 concurrent `yes > /dev/null` processes, twice this host's
10 CPUs. Command duration: 349.151 seconds; load average reached
87.951 (one-minute), 52.898 (five-minute), 32.583 (fifteen-minute).
The final one-minute load was 61.529. Summary:
`MODE=all MUTANTS=92/92 SELF_TEST=PASS`; all 21 controls passed, including the
linear-index, retraction-all-later, surviving-linear and generated-feature
controls. All 20 synthetic load processes were stopped in the controller's
finally block and reaped (SIGTERM status -15). No timeout or retry occurred.
