# Revision r2

Refs #1007.

This revision follows REVISION-REQUEST.md, the challenge's seventeen findings and the owner's decisions recorded there. It replaces the r1 draft bundle; no landed stream, waits, accounting or evidence contract is changed.

The new compact checkpoint payload is version 2 and the container header is version 1.1. R1 draft bytes are not silently reinterpreted as r2.

## Changes by finding

| Finding | Change and location |
|---:|---|
| 1 | Removed stream derivation from the writer. R07 states the prohibition; R08 and R12 assign STREAM_PREFIX_INVALID and ADDRESS_GAP to the reader. Wire codes 22/23 are reserved and never derived. Scenario 13 now supplies a CLEAN claim; 97 covers a preceding closed address gap. |
| 2 | R03 carries update/audit outcomes and before/after samples. R07 defines consistent tuples and requires both zero update return and rising audit count. R09 gives audit failure its persistent BARRIER_AUDIT_FAILED reason in addition to BARRIER_FAILED. Scenarios 105,107–109,126,136 and mutants M51/M52 cover the separation. |
| 3 | Retained the W/barrier/positions/drain/evidence ordering and zero mandatory loss/refusal baselines. R20 explicitly declares the stronger treatment of pointer_counts[0] and unavailable skip baselines. Compact sums preserve the zero-baseline predicate; skips remain individual. |
| 4 | R07 requires one CLEAN or FAILED block per attempt. R09/R11 implement NOT_COMPLETED recovery, persistent loss/audit failure and the consecutive incomplete-check object. Scenarios 96,104,110–112,122,136 cover histories; M53/M54/M56 cover failures of the policy. |
| 5 | Added positive-evidence CLEAN cases 82–84, translated from F02/F02b/F02c. R18 P12 is now a statement over checkpoint bytes, not an undefined producer-history generator. M17/M18 target actual usability, not only supplied FAILED reason equality. |
| 6 | Added all scratch cases as 81–103, plus explicit inventory-unavailable, barrier-NOT_RUN and valid tracing-inapplicable cases 104–106. HEADER_MAGIC, HEADER_SCHEMA and FINAL_SCHEMA have 101,100/129 and 99/130/131. CHECKPOINT_SCHEMA and CHECKPOINT_EVIDENCE are now reader reasons, with 87/88/103/113/124 and 81–86/114/126 respectively. |
| 7 | Closed all seven interpretation gaps. R06 separates reason-list shape from derivation; R09 makes codes explicit and reserves legacy codes; R03 removes repeated checkpoint inventories; R19 preserves reason order and defines numeric/name enums; R16 defines block as the one-based frame sequence and reasons as names. |
| 8 | Added duplicate-byte instruction and scenario 94; second magic 93; W ties/regression 87/88; two-candidate diagnostics 91; later CLEAN after contradiction 92; self-offset and predecessor-CRC faults 115/116. Existing strict-equality, rebatching and torn-boundary cases are retained. |
| 9 | R05 provides ordered framing checks, then separate checkpoint semantic processing. R06 schema faults precede R09 evidence faults. R12 specifies affected-checkpoint, semantic-category, witness and record-reason precedence. |
| 10 | CHECKPOINT_SCHEMA/CHECKPOINT_EVIDENCE no longer stop the chain. R05/R11/R12 retain their frames, latch certification and keep later data available. R14 ignores defective checkpoint values when checking later FINAL consistency. Scenarios 86,113,124 and M55/M64 cover preservation. |
| 11 | R18 P06 excludes truncation stops from append-stability; P02 removes “recorder-conforming” and distinguishes incomplete from persistent failures. P12 is byte-checkable. P15 is the every-byte/last-accepted-boundary property. Procedure-only assertions moved to MUTANTS.md. |
| 12 | R03 defines raw identity sentinels: qualified 0, mechanism NONE, zero kernel/qualification digests, actual nonzero capture/boot and artifact identities. R07 writes no checkpoints in that mode. Scenarios 42,127,137 cover raw recording and a contrary CLEAN assertion. |
| 13 | R03 specifies capture/boot UUID sources, CPU-local ring ids, kernel program ids and SHA-256 program digest construction. R07 defines writer/read-error accounting and publication completion; R14 defines final-close scope. No kernel tag is padded into a digest. |
| 14 | Removed the owner-switch sentence and corresponding open question. Defined one “mandatory counters” set excluding missing wake. R10 uses immutable missing-wake baselines; R19 fixes enum/reason mapping. TASK.md contains no scenario-specific expected result. |
| 15 | Replaced the owner boundary section with ten items of two or three sentences. It includes incomplete checks, persistent audit failure, unqualified recording, idle cadence, hidden off/on settings, semantic checkpoint faults, withdrawal after contradiction and the owner's sync-before-publication power-loss behavior. CPU online transitions no longer independently stop checking. |
| 16 | R03 retains inventories only in the descriptor and carries status plus positional evidence in checkpoints. It uses six exact wide sums, individual skips, individual missing-wake samples, settings, audit fields, errors and ring positions. It gives the size formula and 4/64/256-CPU figures with 24 programs. |
| 17 | Stream-prefix derivation is reader-only. R10 and R15 remain in scope. Audit evidence, failure classes and raw-mode identities are included. Wait/as-of/accounting semantics remain excluded. |

## Deliberate departures from the challenge's wording

All ten ordered changes are adopted, with the controlling brief's decisions applied. These particulars supersede the challenge or r1 wording:

1. **The two checkpoint semantic codes are no longer stop codes.** Q:23–26 expressly requires semantic acceptance with a certification latch. They remain exercised as reader reasons; calling them scan stops would contradict that ruling.

2. **FAILED is not uniformly permanent.** Q:29–39 chooses recovery for not-completed attempts while making failed/unreadable audits persistent. Thus the original F12 permanent-failure reading and the old unconditional “after FAILED” properties are replaced.

3. **Power failure must not make replay fall behind the published screen boundary under the stated sync guarantees.** The challenge's proposed “earlier boundary than the live screen” wording is not adopted. Q:45–50 requires checkpoint sync before publication; R17 and owner boundary 6 state the corresponding behavior.

4. **CPU online changes do not independently end checking.** U:584–595 allocates and verifies one ring per possible CPU before attachment. R03 treats online flags as informational and retains failure for actual possible-CPU/binding/program changes. Scenario 36 is translated to that invariant.

5. **Full changed inventories are no longer serialized in checkpoint bodies.** Q:51–56 requires compact evidence. F07/F07b become 89/90 with inventory CHANGED; the capacity/mapping observations are writer-side causes, not alternative malformed checkpoint-array layouts. Descriptor restrictions still reject malformed descriptor inventories.

6. **Not every counter can safely be collapsed to a sum.** Scenario 29's `[5,5]` to `[4,6]` is the concrete skip counterexample. U:169–178 records individual pre-coverage skip baselines, and U:184–203 observes per-program final values. Missing-wake baselines can also be nonzero under the owner's baseline wording at Q:40–44; scenario 121 supplies the analogous cancellation case. R03 therefore keeps these components while summing the zero-baseline loss/refusal families.

7. **The missing-wake criterion is equality to the immutable baseline, not an unconditional absolute zero.** Q:40–44 names the last clean checkpoint whose missing-wake counter was still at baseline. Scenario 33 now represents an unchanged nonzero pre-recording baseline; new increments and unavailable samples retain the split-stop behavior.

8. **Current ordinary assignment counts are omitted.** They can change without affecting clean delivery and are outside the authorized compact predicate. Scenario 19 now exercises their exclusion in descriptor baselines; actual current-increment exclusion remains a writer-mutant obligation, not a claim that omitted bytes can be mutated.

9. **Barrier-call errors and failed audits have different persistence.** U:36–49 provides the actual call/audit operations; Q:27–38 supplies the required distinction. R07 does not adopt the frozen optional unobservable-audit success path at U:42–44.

## Scenario migration

R1 scenarios 01–80 remain present, translated to the new payload and policies.

Principal translations:

- 13: FAILED/STREAM_PREFIX_INVALID becomes a CLEAN claim examined by the reader.
- 15–29 and 43–46: CPU component paths become loss-sum or positional skip paths.
- 27,35,39–41: explicit NOT_COMPLETED class.
- 30–33: positional missing-wake samples and immutable baseline semantics.
- 36: possible-CPU ring coverage instead of rejection for online-state change.
- 37/38: inventory status instead of repeated inventories.
- 42: finished raw container without checkpoints.
- 41/98/136: explicit map-update error tuple rather than an unexplained barrier label.
- Torn/checksum/link fixtures retain their target-relative construction.

Scratch mapping:

| Scratch | R2 scenario |
|---|---|
| F01 | 81 |
| F02 | 82 |
| F02b | 83 |
| F02c | 84 |
| F03 | 85 |
| F04 | 86 |
| F05 | 87 |
| F05b | 88 |
| F07 | 89 |
| F07b | 90 |
| F08 | 91 |
| F08b | 92 |
| F09 | 93 |
| F10 | 94 |
| F11 | 95 |
| F12 | 96 |
| F13 | 97 |
| F15 | 98 |
| F16a | 99 |
| F16b | 100 |
| F16c | 101 |
| F17 | 102 |
| F18 | 103 |

Scenarios 104–137 add explicit coverage for unavailable inventory, omitted barrier, valid inapplicability, audit failures, incomplete streak/recovery, semantic faults with later data, remaining link fields, unavailable baselines, wide sums, split cancellation, error-evidence availability, checkpoint identities/receipts, raw identities, final relationships, reader prefix faults, witness ties and idle cadence.

The bundle supplies 137 input-only scenario files. Independent answers and implementation executions are not included.

## Real-data replay reported by the challenge

These are the challenge's section-C figures and saved replay artifacts, not a new r2 replay or a production reader test.

- J21+J22: 17 streams and 1,245 checkpoints.
- The 15 barrier streams: 1,006 of 1,006 logically classified CLEAN; split cursor at the last W in each.
- Forced-loss stream: 0 CLEAN of 120. The first checkpoint already had cnt[0]=3141 and was classified RECORD_LOSS plus STREAM_PREFIX_INVALID under r1; the other 119 additionally had PREVIOUS_FAILURE.
- There was no measured clean-checkpoint-then-loss instance in that replay, n=0.
- No-barrier mutant: 119 FAILED with BARRIER_FAILED/NOT_RUN under the replay's r1 interpretation.
- No invalid certificates in those J21+J22 conversions: zero records with stamp<W after B and zero kind 68.
- Two real process records had stamp exactly W, both before B: j22 select1-c8-b100 r1 checkpoint 53 and r2 checkpoint 66.
- Before-B records excluded by stamp: reported mean 726 and maximum 1,819 per clean checkpoint.
- J23 extra replay: 398 of 398 barrier checkpoints logically CLEAN.
- In the two widened-race no-barrier streams, 170 of 201 checkpoints had late records, with 275 checkpoint/record pairs.
- The challenge's r1 encoder reported D=630, H=658, checkpoint payload/frame 499/543 and the CRC test vector. R2 retains the descriptor/header size but changes the default checkpoint payload/frame to 352/396.

The challenge's first forced-loss checkpoint left 136,089 of 15,424,137 records before the r1 semantic chain stop when a counters-only writer supplied RECORD_LOSS. Moving stream checks out of the writer and making checkpoint semantic faults non-stopping directly addresses that failure.

Replay limitations:

- Logical conversion only: no encoded container bytes and no production container reader.
- STREAM_PREFIX_INVALID was approximated from per-lifetime stamp/sequence chain breaks, not a complete S validator.
- The five J21 streams had no S verdict.
- EL8 4.18 and four vCPUs only.
- The loader did not record tracing_on; the replay assumed tracing_applicable=0. Under r1's default applicability, none of those 1,245 attempts supplied all required settings.
- Missing evidence included per-CPU components, online flags, ring identities/capacities, program digests, six artifact identities, reader/writer baselines, separate barrier/read-failure outcomes, absolute step stamps and prior-sync receipts.
- Audit counts appeared in the measured evidence but were absent from the r1 contract; r2 now requires the relevant samples.
- The replay compared the uname string, which S treats as informational; that extra comparison is not part of this contract.
- R2 changes the writer reason list, recoverability classes, identities and layout. The historical classifications are not regenerated r2 expected answers.
- The absent clean-then-loss case, audit failure recovery distinction, compact-field encoding and power-loss publication protocol require their own tests.

Additional saved J23 report, also not r2 qualification: `K/j23/RESULT.md` reports a widened-race pooled mean of 49.095 microseconds. Its two select1 mutant runs had strict violations in 1,018/1,198 checkpoints, and two tpcb mutant runs in 1,008/1,199; corresponding barrier runs had 0/2,401. The report still labels K5 UNVERIFIED and describes incomplete matrix coverage. These stronger figures do not replace the challenge's smaller replay figures or qualify the other kernels.

## Authoring scope

This round read the request, method/owner rules, r1 bundle, challenge, scratch fixtures, encoder/replay source, saved replay summaries, landed stream contract and cited frozen-loader/BPF evidence. It produced this replacement bundle as text.

No repository files were edited. No build, SSH operation, gate, product reader, independent-answer comparison, replay execution or mutant execution was performed. No claim status is promoted by this document.

## Known unexercised rules

All claims remain NOT_RUN until their specified tests run.

The supplied fixtures give direct witnesses for the previously absent header/final stop codes and checkpoint semantic reasons, but they are not an exhaustive primitive-schema suite. Remaining generated-case work includes every width boundary, every unsupported enum, every missing logical field, all malformed array lengths/orderings, all identity combinations, all simultaneous fault permutations and all DATA size limits.

Strict equality and stamp properties still require generation across every process kind. Long text-chunk interleavings, terminal-dependent relationships and all lifetime ambiguity combinations require S-aware generation beyond these examples.

Inventory CHANGED fixtures exercise the encoded status. They do not prove the writer detected an actual ring-capacity, possible-CPU, program-binding or map-identity change. Real hotplug and identity-change instrumentation remains required.

The individual missing-wake cancellation case and wide-sum example do not exhaust native-counter rollover or every reset history. A hidden increment/reset between samples and a complete native-counter wrap are not detectable merely by retaining sampled components.

Actual audit attribution, BUSY handling, dependency writes, error classification, one-block-per-attempt behavior, idle scheduling, release before sync, sync before publication, directory persistence, final-close receipts and crash/power-loss outcomes require writer or machine evidence.

The reported replay provides no clean-then-loss measurement and no full r2 byte-reader run. It cannot establish the incomplete-check streak behavior, persistent audit failure policy, new compact encoding or new publication guarantee.

No byte-only scenario can positively detect an off/on tracing interval with identical observations, uncounted hook loss, a removed complete suffix, fabricated evidence with recomputed integrity fields or storage that violates successful-sync guarantees.
