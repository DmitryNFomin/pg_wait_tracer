# pure-checkpoint-v1

Revision r5, draft for qualification. Refs #1007.

This contract defines a standalone container, checkpoint evidence, recovery of the validated byte prefix, and final writer evidence. It leaves pure-stream-v1 r3 unchanged. Wait reconstruction, accounting, per-lifetime horizons, pending work, windows and display calculations belong to pure-asof-v1.

## Authority and sources

The controlling request is `tests/results/pure-mvp/u1d/ckpt/REVISION-REQUEST.md`. Its rulings supersede r1, including the owner's decisions on recoverable incomplete checks, missing-wake evidence, strict stamp comparison and publication after sync.

Revision r3 clarifies output representation under `tests/results/pure-mvp/u1d/ckpt/REVISION-R3-REQUEST.md`; all other r2 rules remain unchanged.

Revision r4 resolves the logged wording questions under `tests/results/pure-mvp/u1d/ckpt/REVISION-R4-REQUEST.md`; no rule, scenario or r3 answer object changes.

Source abbreviations:

- S: `contracts/pure-stream-v1/CONTRACT.md`, r3, read from `origin/master`; supplied to answer-writers unchanged as `STREAM-CONTRACT.md`.
- K: `tests/results/session-20261122-killtest/flagtest-20261123/killtest16`.
- B: `K/j15/k22.bpf.c`.
- U: `K/j15/k22.c`.
- J: `K/j21/k22c.c`.
- Q: `tests/results/pure-mvp/u1d/ckpt/REVISION-REQUEST.md`.
- F: `tests/results/pure-mvp/u1d/ckpt/CONTRACT-CHALLENGE-fable.md`.

The supplied authorization quotes:

> CONTROLLING SCOPE DECISION: #1007 comment 7245366437 “Unseen PostgreSQL builds: ship pre-verified build-id tables”

The owner selected approximately 1 Hz checkpoints, gated on Ubuntu 6.8 and OL9/UEK 6.12 barrier verification. This document does not assert that qualification has passed.

## R01 — Interface and terms

The reader receives one finite byte string. It receives no process-liveness signal, external sync result, current time or previous answer. It returns exactly the R16 object.

A validated prefix consists of the accepted header and consecutive accepted frames under R05. Frame acceptance does not assert that a checkpoint's body is semantically valid.

An attempt is one writer checkpoint operation, identified in the file by its physical checkpoint ordinal. CLEAN and FAILED both consume an ordinal. A claim is any frame whose type is CLEAN, including a semantically defective CLEAN.

Physical checkpoint ordinals are one-based counts of accepted CLEAN and FAILED frames, including semantically defective frames; the header, DATA, FINAL and rejected frames do not consume them.

A candidate is a CLEAN claim that passes R06 and R09. A usable checkpoint is a candidate not excluded by the permanent writer failure rule or the reader invalidation rule.

B is the first byte of a checkpoint frame. E is the first byte after that frame's checksum. Record membership uses B, not E.

A global record ordinal is the zero-based index of a DATA record in physical concatenation order across all DATA frames accepted under R05, counting every contained record regardless of kind or S validity and counting no records from torn or rejected frames.

“Not completed” means the attempt could not establish the required evidence, without observed persistent failure. It is not a clean check. It does not erase the baseline or prohibit a later clean check.

“Persistent” means loss, refusal, observed unsafe configuration, evidence discontinuity, storage/data-path error, failed barrier audit, or another explicitly persistent reason under R09.

All arithmetic is exact. There is no tolerance, saturation, implicit wrap, inferred zero or automatic repair.

## R02 — Primitive encodings and limits

Integers are unsigned little-endian u8, u16, u32, u64 or u128. No structure has padding.

A `sample` is `available:u8,value:u64`, occupying nine bytes. A `wide_sample` is `available:u8,value:u128`, occupying seventeen bytes. Available is 0 or 1; unavailable requires value zero. Fixtures represent either sample as an integer or null.

Wide samples prevent overflow while summing up to 256 u64 components. A known loss sum cannot exceed `cpu_count * (2^64-1)`.

Stamps are CLOCK_MONOTONIC nanoseconds in the descriptor's boot identity. Offsets and positions count bytes. Ring positions are absolute, not modulo capacity.

Limits:

- Header length: 28 through 1,048,576 bytes.
- Frame length: 44 through 16,777,216 bytes.
- CPUs and rings: 1 through 256 each.
- Programs: 1 through 4096.
- DATA records: 1 through 65,536 per frame.
- CPU ids: 0 through 255.
- Ring and program ids: positive u32.
- All encoded integers must fit their widths.

Validate counts, additions and multiplications before allocation or indexing.

Settings, in order, are:

1. `kernel.ftrace_enabled`, safe only at 1.
2. Live preemption classification: 0 NONE, 1 VOLUNTARY, 2 FULL, 3 UNRECOGNIZED; safe only at 0 or 1.
3. `tracing_on`, safe only at 1 when applicable.

An unreadable setting is null. A known preemption sample outside 0–3 is a schema fault. When `tracing_applicable=0`, the descriptor and checkpoint tracing_on samples must be null. Non-applicability requires qualification evidence; it is not inferred from a failed read.

## R03 — Field table and identity construction

Offsets are relative to the named structure. Repeated entries concatenate in descriptor order.

| Structure | Offset | Field |
|---|---:|---|
| Header | 0 | Magic bytes `50 47 57 54 43 50 31 0a`, ASCII `PGWTCP1\n` |
| Header | 8 | `major:u16=1`, `minor:u16=1` |
| Header | 12 | `header_length:u32=H` |
| Header | 16 | `descriptor_length:u32=D`, where H=28+D |
| Header | 20 | `reserved:u32=0` |
| Header | 24 | Descriptor, D bytes |
| Header | H-4 | CRC:u32 over `[0,H-4)` |
| Descriptor | 0 | `capture_id:bytes16`, `boot_id:bytes16` |
| Descriptor | 32 | Six bytes32 digests: `recorder,loader,postgres,sites,kernel,qualification` |
| Descriptor | 224 | `clock:u32=1` |
| Descriptor | 228 | `anchor_mono:u64`, `anchor_realtime:u64` |
| Descriptor | 244 | `qualified:u8`, 0 or 1 |
| Descriptor | 245 | `mechanism:u8`: 0 NONE, 1 MAP_IN_MAP |
| Descriptor | 246 | `tracing_applicable:u8`, 0 or 1 |
| Descriptor | 247 | `initialization:u8`, 0 incomplete/failed, 1 successful |
| Descriptor | 248 | `reader_baseline:u64` |
| Descriptor | 256 | `writer_baseline:sample` |
| Descriptor | 265 | Three setting samples |
| Descriptor | 292 | `cpu_count:u32`, `ring_count:u32`, `program_count:u32` |
| Descriptor | 304 | CPU entries, ring entries, program entries |
| CPU entry | 0 | `id:u32`, `online:u8` |
| CPU entry | 5 | Nine counter samples; total entry size 86 |
| Descriptor ring | 0 | `id:u32,cpu:u32,capacity:u64,producer:u64,consumer:u64`; size 32 |
| Program entry | 0 | `id:u32,digest:bytes32,skip:sample`; size 45 |
| Frame | 0 | `length:u32=L`, including header, payload and CRC |
| Frame | 4 | `type:u16`: 1 DATA, 2 CLEAN, 3 FAILED, 4 FINAL |
| Frame | 6 | `payload_version:u16`: 1 for DATA/FINAL, 2 for CLEAN/FAILED |
| Frame | 8 | `sequence:u64`, starting at 1 |
| Frame | 16 | `self_offset:u64` |
| Frame | 24 | `previous_offset:u64`, zero for the first frame |
| Frame | 32 | `previous_crc:u32`, header CRC for the first frame |
| Frame | 36 | `reserved:u32=0` |
| Frame | 40 | Payload, L-44 bytes |
| Frame | L-4 | CRC:u32 over the frame's `[0,L-4)` |
| DATA payload | 0 | Unchanged consecutive S records, each 64 bytes |
| Checkpoint payload | 0 | `checkpoint:u64,W:u64,B:u64,previous_checkpoint:u64` |
| Checkpoint payload | 32 | `barrier_begin:u64,barrier_end:u64` |
| Checkpoint payload | 48 | `positions_begin:u64,positions_end:u64` |
| Checkpoint payload | 64 | `drain_end:u64,evidence_begin:u64,evidence_end:u64` |
| Checkpoint payload | 88 | `barrier:u8`: 0 OK, 1 ERROR, 2 NOT_RUN |
| Checkpoint payload | 89 | `update:u8`: 0 OK, 1 ERROR, 2 NOT_RUN |
| Checkpoint payload | 90 | `audit:u8`: 0 OK, 1 ERROR, 2 NOT_RUN |
| Checkpoint payload | 91 | `inventory:u8`: 0 OK, 1 UNAVAILABLE, 2 CHANGED |
| Checkpoint payload | 92 | `class:u8`: 0 CLEAN, 1 NOT_COMPLETED, 2 PERSISTENT |
| Checkpoint payload | 93 | `reader_errors:sample` |
| Checkpoint payload | 102 | `writer_errors:sample` |
| Checkpoint payload | 111 | Three setting samples |
| Checkpoint payload | 138 | `audit_before:sample` |
| Checkpoint payload | 147 | `audit_after:sample` |
| Checkpoint payload | 156 | `loss`: six wide samples, 102 bytes |
| Checkpoint payload | 258 | `prior_sync`, 18 bytes |
| Checkpoint payload | 276 | `reason_count:u32=N` |
| Checkpoint payload | 280 | `missing_wake`: one sample per descriptor CPU |
| Following missing_wake | — | `skips`: one sample per descriptor program |
| Following skips | — | `rings`: target/reached sample pair per descriptor ring |
| Following rings | — | N reason codes, each u16 |
| Prior-sync receipt | 0 | `checkpoint:u64`, referenced frame offset |
| Prior-sync receipt | 8 | `status:u8`: 0 NONE, 1 OK, 2 ERROR |
| Prior-sync receipt | 9 | `duration_ns:sample`; total size 18 |
| FINAL payload | 0 | `close_status:u8`: 0 UNKNOWN, 1 OK, 2 ERROR |
| FINAL payload | 1 | `write_errors:sample` |
| FINAL payload | 10 | `data_end:u64` |
| FINAL payload | 18 | `record_count:u64` |
| FINAL payload | 26 | `stream_crc:u32` |
| FINAL payload | 30 | `prior_sync`; total FINAL payload size 48 |

The descriptor's nine CPU counters are:

`cnt[0],cnt[1],cnt[3],cnt[4],pointer_counts[0],pointer_counts[1],pointer_counts[2],pointer_counts[3],pointer_counts[4]`.

The checkpoint's six loss sums are, in order:

`cnt[0],cnt[1],cnt[4],pointer_counts[0],pointer_counts[3],pointer_counts[4]`.

Each sum covers every descriptor CPU. If any component cannot be read, that sum is null. Sum using exact arithmetic, not u64 addition.

CPU entries sort by id, rings by id and programs by id; duplicate ids are forbidden. There is exactly one ring per possible CPU. A ring cannot reference an unlisted CPU. Capacity is a power of two and at least 4096. Initial producer and consumer positions are equal and eight-byte aligned.

The descriptor online flag records initial state only. CPU online/offline transitions do not change inventory identity or prevent certification: rings already cover every possible CPU. A change to the possible-CPU set, ring binding/capacity or attached program identity is an inventory change.

The complete inventories occur only in the descriptor. Checkpoint arrays are positional references to those immutable entries. `inventory` records whether their continued identity was established. CHANGED does not carry a replacement inventory and never rebases a capture.

Identity construction:

- `capture_id` is a newly generated nonzero UUID for this recording, encoded as its sixteen canonical UUID bytes. Restart uses another id.
- `boot_id` is the UUID from `/proc/sys/kernel/random/boot_id`, parsed into canonical UUID bytes.
- Recorder, loader, PostgreSQL and site-table digests are SHA-256 over the exact respective artifact bytes.
- With `qualified=1`, kernel and qualification are SHA-256 over the exact approved kernel-manifest and barrier-dossier artifacts; all six digests are nonzero and mechanism is MAP_IN_MAP.
- With `qualified=0`, kernel and qualification are exactly 32 zero bytes each, meaning no approved manifest/dossier is asserted; mechanism is NONE. The other four digests and both UUIDs remain nonzero. This is a valid raw-recording descriptor.
- A ring id is `cpu_id+1`; it identifies the retained ring binding for that CPU within this capture.
- A program id is the loaded program's `bpf_prog_info.id`.
- A program digest is SHA-256 over ASCII `PGWT-PROGRAM-v1` followed by NUL, the 32-byte recorder digest, then the ELF section and program name, each encoded as `u32 byte_length` followed by its exact UTF-8 bytes. The loader retains those names from the loaded object. This is not a padded eight-byte kernel tag.

The descriptor can represent unsuccessful initialization and unavailable baselines. Those observations prevent clean checkpoints through R09, rather than making the descriptor unencodable.

Per-program skips remain individual because their baselines may be nonzero: baseline `[5,5]` and current `[4,6]` have equal sums but contain both reset and new skips. Missing-wake samples likewise remain individual so a nonzero pre-recording baseline cannot conceal a changed component through cancellation.

The six loss/refusal baselines must all be zero for clean certification. With nonnegative components and nonwrapping summation, their sum is zero exactly when every component is zero. Summing these six families separately therefore cannot hide a currently observed positive loss/refusal component.

A clean checkpoint frame occupies:

`324 + 9*CPU_count + 9*program_count + 18*ring_count` bytes.

With one ring per CPU and 24 programs:

| CPUs | CLEAN frame bytes | Bytes/day at exactly 1 Hz |
|---:|---:|---:|
| 4 | 648 | 55,987,200 |
| 64 | 2,268 | 195,955,200 |
| 256 | 7,452 | 643,852,800 |

Each failure reason adds two bytes. These figures exclude the descriptor, DATA and FINAL.

## R04 — Integrity and chain

CRC is CRC-32/ISO-HDLC: reflected polynomial `0xedb88320`, initial register `0xffffffff`, final XOR `0xffffffff`. ASCII `123456789` has CRC `0xcbf43926`.

Every frame links to the immediately preceding physical frame. Sequence, self offset, predecessor offset and predecessor CRC must match. The first frame begins at H and links to the header CRC with previous offset zero.

A second header does not restart the file. At a frame boundary its magic is interpreted as frame-header bytes; the resulting oversized length is BLOCK_LENGTH.

Checksums detect corruption subject to collisions. They neither authenticate the writer nor prove qualification, persistence or absence of a removed complete suffix.

## R05 — Scan and precedence

Header checks, in this order:

1. Fewer than 24 bytes: HEADER_TRUNCATED.
2. Wrong magic: HEADER_MAGIC.
3. Unsupported major/minor: HEADER_VERSION.
4. Invalid H/D relation, bounds or reserved word: HEADER_SCHEMA.
5. Fewer than H bytes: HEADER_TRUNCATED.
6. Wrong CRC: HEADER_CRC.
7. Invalid descriptor encoding, identities, enum, ordering or structural restrictions: HEADER_SCHEMA.

A rejected header leaves accepted end and frame count zero. An accepted header advances end to H.

At each subsequent frame boundary:

1. Exactly EOF: EOF.
2. Any bytes after an accepted FINAL: TRAILING_BYTES.
3. Fewer than 40 bytes: BLOCK_TRUNCATED.
4. L outside the frame limits: BLOCK_LENGTH.
5. Fewer than L bytes: BLOCK_TRUNCATED.
6. Wrong CRC: BLOCK_CRC.
7. Unknown type, unsupported type/version combination, nonzero reserved word, or invalid DATA payload size: BLOCK_SCHEMA.
8. Wrong frame sequence: BLOCK_SEQUENCE.
9. Wrong self offset, predecessor offset or predecessor CRC: BLOCK_LINK.
10. For FINAL, invalid payload encoding, size or R14 relationship: FINAL_SCHEMA.
11. Otherwise accept the frame and advance end and count.

DATA must contain a positive whole number of 64-byte records within the stated count limit. S grammar errors do not make a DATA frame fail framing.

For CLEAN/FAILED, accept framing before evaluating the body. Any body decoding or R06 fault produces reader reason CHECKPOINT_SCHEMA. If R06 passes but the type, class, barrier assertions or reason list disagree with R09, produce CHECKPOINT_EVIDENCE. Neither is a scan stop.

CHECKPOINT_SCHEMA takes precedence over CHECKPOINT_EVIDENCE. A semantic checkpoint fault permanently prevents that checkpoint and later checkpoints from being usable, while retaining subsequent intact DATA and FINAL frames.

Do not scan forward after a framing stop. No partial or rejected DATA frame contributes records. A malformed checkpoint body still consumes its physical checkpoint ordinal and is the predecessor checkpoint for subsequent offset references.

## R06 — Checkpoint schema

Checkpoint arrays have exactly the lengths fixed by the descriptor. There are no checkpoint inventory ids, capacities or independent array counts to reinterpret.

Require all sample encodings, widths and enums to be valid. Reason codes must belong to R09's wire vocabulary and appear in strictly increasing numeric order. CLEAN has an empty reason list; FAILED has a nonempty one.

The wire checkpoint ordinal must equal the number of accepted checkpoint frames through this frame. B equals the actual frame offset. `previous_checkpoint` is zero for the first attempt and otherwise the actual offset of the immediately preceding accepted checkpoint frame.

W is positive and greater than every earlier schema-valid checkpoint W. Require:

`W <= barrier_begin <= barrier_end <= positions_begin <= positions_end <= drain_end <= evidence_begin <= evidence_end`.

A skipped operation can have a zero-length interval at the preceding operation's end. Its samples and outcome must still describe the skipped operation.

The first prior-sync receipt is exactly offset 0, status NONE, duration null. Every later checkpoint references the preceding checkpoint frame and has status OK or ERROR with a known duration. Receipt status is about the preceding sync, never this frame's future sync.

Current tracing_on must be null when inapplicable. A known preemption sample must be 0–3. Each known loss sum is bounded as R02 specifies.

Type/class consistency and whether supplied reasons are derivable are R09 evidence checks, not schema checks. Reserved reason codes 22–24 are syntactically recognized but are never derivable writer reasons in r2.

A semantic fault's failure object uses the physical checkpoint ordinal. CHECKPOINT_SCHEMA reports `W_attempt:null`; CHECKPOINT_EVIDENCE reports the schema-valid W. Untrusted values from a schema-faulty body do not enter counter history, split history or FINAL consistency checks.

## R07 — Writer procedure and publication

The writer does not parse the stream to decide CLEAN or FAILED. It derives no stream-prefix, lifetime, sequence or address-gap-record verdict.

Before opening coverage, establish the immutable identities, complete inventories, ring bindings, counter baselines, safe initial settings, successful attachment/seeding and clock anchor. Baselines are never replaced during the recording.

On an unqualified kernel, write the raw container without checkpoint attempts. Finish it using R14 when possible.

For a qualified recording, schedule attempts approximately once per second, including when there are no process records. Attempts do not overlap. If an attempt overruns the interval, finish it before starting another; do not manufacture historical W values or omit an attempted failure.

Every attempt ends in exactly one block, CLEAN or FAILED. In particular, a failed counter read, setting read, map-update call or drain timeout must be represented by its FAILED block rather than silently skipped.

For each attempt:

1. Finish the preceding checkpoint's sync attempt and retain its actual receipt.
2. Read a positive, strictly increasing CLOCK_MONOTONIC W. Successful acquisition of W starts the numbered attempt. Failure to acquire a valid clock stamp stops checkpoint scheduling; it is not permission to invent W.
3. Read the audit counter, perform the qualified same-live-ring map-in-map update, and read the audit counter after the call as specified below.
4. Exclude concurrent drain/copy/write batches and wait for already copied batches to finish their ordered writes.
5. Acquire-read each descriptor ring's producer position.
6. Drain through every noted target. Retry BUSY reservations below the target. An empty poll or advanced consumer pointer is insufficient evidence that the copied records were written.
7. Write all target-dependent records in complete DATA frames. Release drain exclusion as soon as these writes finish.
8. Read loss/refusal counters, individual program skips, missing-wake samples, required settings, inventory status and reader/writer error counts. Record the evidence interval.
9. Derive R09's reasons and class from that evidence and persistent writer history. Serialize exactly one checkpoint frame after its dependencies. Other complete DATA frames may have been appended after exclusion was released; B includes them.
10. Complete the checkpoint write and flush userspace buffering.
11. Perform one file sync covering the checkpoint and all preceding bytes.
12. Advance the live “checked through” publication boundary only after successful sync of that checkpoint and successful persistence of the newly created file's directory entry. Publication also requires the reader to find the checkpoint usable.

There is no dependency sync before the checkpoint. Do not hold drain exclusion during persistence. An append serializer prevents interleaved frame bytes without preventing other workers from draining throughout a slow sync.

A checkpoint already serialized cannot describe its own subsequent sync outcome. If that sync fails, do not publish its W; record the error in the next FAILED attempt's error count and prior-sync receipt if the append path remains usable. Continue representing later attempts as persistent failures, or end the recording.

An unrecoverable partial write, process kill or storage failure may prevent the required frame from reaching the file. Then the recording is incomplete; absence cannot be interpreted as a completed attempt. Never append a replacement chain beyond an unrecovered partial frame. This physical failure limit does not permit silently omitting an ordinary failed check.

### Barrier and audit evidence

`update=OK` means the actual map-update call returned zero. ERROR means it returned nonzero; NOT_RUN means it was not invoked.

The allowed internally consistent tuples are:

- Success: update OK, audit OK, both audit samples known, after strictly greater than before; barrier OK.
- Update-call failure: update ERROR, audit NOT_RUN, before known, after null; barrier ERROR.
- Audit-before read failure: update NOT_RUN, audit ERROR, both samples null; barrier ERROR.
- Audit-after failure: update OK, audit ERROR, before known, and after either null or no greater than before; barrier ERROR.
- Entire operation omitted: update NOT_RUN, audit NOT_RUN, both samples null; barrier NOT_RUN.

Any other tuple is CHECKPOINT_EVIDENCE. In particular, labeling a non-rising or unavailable audit OK does not make it successful.

Audit ERROR produces both BARRIER_FAILED and BARRIER_AUDIT_FAILED, persistently. A call failure with the audit-after operation not attempted produces BARRIER_FAILED without BARRIER_AUDIT_FAILED and is not completed. No automatic retry within an attempt may erase its failed audit evidence.

The audit is the loader-pid-filtered synchronize_rcu counter, not a generic unrelated event counter. Qualification must establish attribution of the observed increment to the barrier procedure.

### Error accounting

`reader_errors` counts actual ring-reader/copy/data-path errors cumulatively; a positive count is persistent. A failed check-only counter, setting or inventory read is represented by its own unavailable evidence and does not by itself increment this data-path error counter.

`writer_errors` counts reported failures of stream/container append writes, short-write operations, flushes and file syncs cumulatively, including failures encountered after a stream terminal. A completed retry does not erase an observed error. Final evidence additionally includes the stream-writing handle's close outcome and errors through that close.

An inability to sample an error count is null, not a positive error and not zero.

Evidence basis: J:335–360 establishes W/barrier/positions/drain order and BUSY handling; J:297–298 explains copied-but-unwritten batches. J:319–332 sums CPU counters, and J:368–375 reads individual program skips. U:36–49 and B:55–60 supply the update/audit mechanism. The prototype's pre-checkpoint sync and longer exclusion at J:362–409 are explicitly replaced by this userspace protocol. The frozen loader does not implement this container or publication protocol.

## R08 — Reader-only stream-prefix usability

Evaluate these checks only for candidates; the writer does not supply their reasons.

For a candidate C:

1. Validate local S kind, field and flag grammar for every DATA record physically before B, including process records excluded by W.
2. Assemble all preceding text messages according to S; a message begun before B must terminate before B.
3. Select process and run records by R13.
4. Apply S lifetime assignment and sequence checks to the selection, using all selected exits rather than physical delivery order.
5. Apply S's remaining applicable refusal rules in its existing priority order, omitting UNFINISHED, WRITER_STATUS_UNKNOWN and WRITER_CLOSE_FAILED. For WRITE_ERROR, inspect a present terminal's pre0; checkpoint error evidence is handled separately by R09.
6. Apply terminal-dependent or resolved-lifetime-dependent relationships only when the required dependency exists.

An applicable violation produces reader certificate reason STREAM_PREFIX_INVALID at C. The whole stream is not made valid by omitting those three whole-run refusals; this is solely checkpoint usability.

No terminal, exit, snapshot or lifetime is synthesized. The reader does not evaluate waits or accounting.

A sequence gap filled before B is not a gap at that checkpoint. Filling it after B cannot repair that certificate. Once STREAM_PREFIX_INVALID occurs, that claim and all later CLEAN claims remain unusable.

## R09 — Writer predicate, wire reasons and classes

“Mandatory counters” means only the six loss/refusal families and each program's skip counter. Missing-wake and ordinary pointer-assignment counters are not mandatory counters.

Derive the complete set of applicable writer reasons below. Reason numbers are their u16 wire codes. Serialize in numeric order without duplicates.

| Code | Name | Condition | Class contribution |
|---:|---|---|---|
| 1 | BASELINE_INVALID | Initialization incomplete/failed; any mandatory loss/refusal baseline unavailable/nonzero; reader baseline nonzero; writer baseline unavailable/nonzero; any program skip baseline unavailable; or required initial setting unavailable/unsafe | Persistent |
| 2 | BARRIER_UNQUALIFIED | Descriptor qualified=0 | Persistent |
| 3 | BARRIER_FAILED | Consistent barrier tuple has barrier ERROR or NOT_RUN | Not completed |
| 4 | INVENTORY_UNAVAILABLE | inventory UNAVAILABLE | Not completed |
| 5 | INVENTORY_CHANGED | inventory CHANGED | Persistent |
| 6 | COUNTER_UNAVAILABLE | Any current loss sum or program skip is null | Not completed |
| 7 | COUNTER_DISCONTINUITY | A known mandatory counter is below its known baseline or last known sample; or a ring target/reached regresses below its initial or last known corresponding position | Persistent |
| 8 | RECORD_LOSS | Known cnt[0] sum exceeds its known baseline sum | Persistent |
| 9 | ADMISSION_REFUSED | Known cnt[1] sum exceeds its known baseline sum | Persistent |
| 10 | STORE_SITE_MISSING | Known cnt[4] sum exceeds its known baseline sum | Persistent |
| 11 | POINTER_COVERAGE_UNKNOWN | Known pointer_counts[0] sum exceeds its known baseline sum | Persistent |
| 12 | POINTER_ZERO_GUARD | Known pointer_counts[3] sum exceeds its known baseline sum | Persistent |
| 13 | POINTER_TRACKING_FAILED | Known pointer_counts[4] sum exceeds its known baseline sum | Persistent |
| 14 | PROGRAM_SKIPPED | Any known program skip exceeds its known baseline | Persistent |
| 15 | SETTINGS_UNAVAILABLE | Any required current setting is null | Not completed |
| 16 | SETTINGS_CHANGED | A required setting is known initially/currently and differs | Persistent |
| 17 | SETTING_UNSAFE | A required current setting is known and unsafe | Persistent |
| 18 | READER_ERROR | Known reader_errors is positive | Persistent |
| 19 | WRITE_ERROR | Known writer_errors differs from its known baseline | Persistent |
| 20 | DRAIN_INCOMPLETE | A target/reached sample is null, either position is unaligned, or reached is less than target | Not completed |
| 21 | SYNC_FAILED | prior_sync status ERROR | Persistent |
| 22 | STREAM_PREFIX_INVALID | Reserved legacy wire name; never a writer reason | Never derived |
| 23 | ADDRESS_GAP | Reserved legacy wire name; never a writer reason | Never derived |
| 24 | MISSING_WAKE | Reserved legacy wire name; never a writer reason | Never derived |
| 25 | PREVIOUS_FAILURE | An earlier semantically valid FAILED had class PERSISTENT | Persistent |
| 26 | BARRIER_AUDIT_FAILED | Consistent barrier tuple has audit ERROR | Persistent |
| 27 | READER_EVIDENCE_UNAVAILABLE | reader_errors is null | Not completed |
| 28 | WRITER_EVIDENCE_UNAVAILABLE | writer_errors is null | Not completed |

For a baseline sum, any unavailable component makes that baseline sum unavailable; otherwise sum exactly. Do not compare a known value against an unavailable baseline.

“Last known sample” means the last available sample at an earlier semantically valid checkpoint, including a NOT_COMPLETED checkpoint. Null does not replace that history. Samples in semantic-fault checkpoints do not update it.

The class is CLEAN if the derived set is empty; otherwise PERSISTENT if any persistent reason applies; otherwise NOT_COMPLETED.

CLEAN is consistent exactly when its class is CLEAN and the derived set is empty. FAILED is consistent exactly when its class and complete supplied reason list equal the derivation. A mismatch is CHECKPOINT_EVIDENCE.

A reserved reason 22, 23 or 24 in FAILED is therefore CHECKPOINT_EVIDENCE, not an unknown-code schema fault. An unknown code outside 1–28 is CHECKPOINT_SCHEMA.

Missing-wake evidence never adds a delivery-failure reason. Current ordinary pointer assignments are omitted from checkpoints; their descriptor values do not affect cleanliness. cnt[2], cnt[5], thread counters and pointer_counts[1,2] are not implicit mandatory evidence.

A change from NONE to FULL yields both SETTINGS_CHANGED and SETTING_UNSAFE. A mixture of loss and unavailable evidence is PERSISTENT and retains both reasons.

Sources: B:124–134, B:163–174 and B:509 cover loss/refusal/store-table effects. B:183–199 covers zero-pointer assignment and tracking failure. U:169–203 establishes per-program baselines and skip evidence. U:810–822 demonstrates errors after the terminal.

## R10 — Scheduler split cursor

Missing-wake baselines are compared component by component. A known nonzero baseline is pre-recording evidence, not a newly observed miss.

Initialize the split latch open if every descriptor missing-wake baseline is available. Otherwise it starts stopped.

At every semantically valid checkpoint, permanently stop the split latch if a current missing-wake sample is unavailable or differs from its baseline. Samples in a checkpoint with CHECKPOINT_SCHEMA or CHECKPOINT_EVIDENCE do not change the split latch. Also stop it when an accepted DATA frame contains a locally well-formed kind 73 with positive count.

A usable CLEAN advances the split cursor to W only while that latch remains open. NOT_COMPLETED and PERSISTENT never advance it. Later samples returning to baseline do not reopen a stopped latch.

Consequently, a new missing wake leaves delivery checking available but keeps “scheduler split checked through” at the W of the last usable clean checkpoint whose samples still equaled their baselines. The split is unavailable from that boundary onward.

A later kind 73 preserves earlier split cursor values. After certificate invalidation, report the greatest split-eligible W among surviving usable candidates, or null.

This is an evidence cursor; it computes no scheduler accounting.

## R11 — Failure state and incomplete-check streak

A semantically valid FAILED/PERSISTENT permanently latches writer failure. Later FAILED blocks include PREVIOUS_FAILURE and remain persistent. A later CLEAN is CHECKPOINT_EVIDENCE; it is accepted as framing and cannot resume certification.

A semantically valid FAILED/NOT_COMPLETED does not latch. A later complete attempt may be CLEAN if its current evidence equals the immutable baselines and no persistent reason applies.

A semantic checkpoint fault permanently latches reader certification. It is represented as a reader-assigned persistent failure with the single reason CHECKPOINT_SCHEMA or CHECKPOINT_EVIDENCE. It does not manufacture a writer reason or affect the byte framing of later data.

`failure` records the first persistent checkpoint failure in physical attempt order, including reader-assigned semantic failures. Subsequent failures do not replace it.

`not_completed` describes the consecutive trailing sequence of semantically valid NOT_COMPLETED attempts:

- `count` is their number.
- `since` is W of the first attempt in that sequence.
- `reason` is the lowest-numbered reason of the latest attempt.

A CLEAN, PERSISTENT or semantic-fault attempt resets that object to count 0, since null, reason null. DATA and FINAL do not reset it. Thus a finished file may retain evidence that its last checks did not complete.

Failure and incomplete attempts never advance W or the certified cut. A persistent failure ordinarily preserves earlier sound certificates; contradictory reader evidence can retract them under R12.

## R12 — Reader certificate invalidation

Continue examining accepted DATA after checkpoints, including after failed attempts.

For a candidate C and a locally well-formed process record r:

- If r is physically after C's frame and `stamp(r)<C.W`, C has LATE_RECORD.
- If r is kind 68 and `r.ts<C.W`, C has ADDRESS_GAP, whether r precedes or follows C and whether its end is below, equal to or above W.

A kind-68 interval is relevant by its beginning for this contradiction check. Its cut membership still uses its end under R13.

R08 gives STREAM_PREFIX_INVALID at its affected candidate. A semantic checkpoint fault gives CHECKPOINT_SCHEMA or CHECKPOINT_EVIDENCE at its physical attempt ordinal.

Find the lowest affected attempt ordinal across all these reader faults. That attempt and every later CLEAN claim are unusable, permanently. `invalidated_checkpoints` contains the physical ordinals of all accepted CLEAN frames at or after that attempt, including semantic-fault CLEAN frames and subsequent claims. Earlier uncontradicted candidates remain usable.

Diagnostic precedence:

1. Lowest affected checkpoint ordinal.
2. At that ordinal: CHECKPOINT_SCHEMA, then CHECKPOINT_EVIDENCE, then record contradictions, then STREAM_PREFIX_INVALID.
3. Among record contradictions: lowest global record ordinal; for the same record, LATE_RECORD before ADDRESS_GAP.

Schema, evidence and prefix-invalid diagnostics use witness_record null. Record contradictions use the global DATA-record ordinal.

A later ordinary run-level failure does not by itself retract an earlier certificate. Unknown or locally malformed process records do not supply a trusted stamp for LATE_RECORD; they affect subsequent prefix checks and S's whole-stream verdict.

The address-gap counter invariant is reader-checkable without a generated producer history: a CLEAN with a positive zero-assignment or tracking-failure sum must be unusable even if no kind 68 exists. A subsequent kind 68 can expose a false historical claim, but its absence cannot prove that no gap was open.

B:189–198 shows gap opening alongside zero assignment or pointer-map failure; B:268–273 emits kind 68 only when the gap closes.

## R13 — Certified cut

Use R01's global record ordinals without renumbering either selected list.

For the last usable checkpoint C:

- Include a process record exactly when its complete record bytes precede C.B and its observation stamp is strictly less than C.W.
- Include a run record exactly when its complete record bytes precede C.B.

Use S's process/run kind classification. Observation stamp is end for `{20,22,53,54,61,62,63,66,68}` and ts for every other process kind.

Return each list as a JSON array of integer global DATA-record ordinals in strictly increasing order, never decoded record objects. The record bytes remain unchanged in the file; the result refers to them by ordinal.

Stamp equal to W is excluded on either side of B and does not constitute a late-delivery contradiction. A call starting before W but ending at or after W is excluded by its end stamp.

Without a usable checkpoint, checkpoint is null and both lists are empty. This is unavailable evidence, not zero activity.

Do not synthesize stream records, endings, pending intervals or lifetime horizons.

## R14 — FINAL and writer-close evidence

FINAL describes the actual completed stream-writing handle, not a prediction about its own future close.

The single-file protocol is:

1. Stop stream production and checkpoint attempts.
2. Finish DATA, including the actual terminal when available, and pending checkpoint sync attempts.
3. Flush and close the stream-writing handle. Retain the actual close result and cumulative write errors through that close.
4. Open an evidence-appending handle to the same file, verify its identity, length and chain, and append FINAL.
5. Flush, sync and close that evidence handle. Report receipt-storage failures operationally.

The stream-writing handle never writes again after step 3. The appender adds no S records. No second storage object is introduced.

FINAL's write_errors includes stream/container-writing errors through the stream writer's close, including errors after terminal emission. It does not predict errors from the later receipt-appending handle.

UNKNOWN and null remain representable. Missing FINAL never defaults to success.

FINAL requires:

- Exactly the fixed payload size and valid encodings.
- data_end equal to the FINAL frame offset.
- record_count equal to all preceding accepted DATA records.
- stream_crc equal to CRC of their unchanged concatenated payload bytes.
- A prior-sync receipt referencing the latest accepted checkpoint frame, or the exact NONE receipt when none exists.
- A known error count not below a known count in an earlier semantically valid checkpoint or a locally well-formed terminal's pre0.

Ignore values inside semantic-fault checkpoints for that last comparison; their defect must not poison otherwise intact final evidence. FINAL's own independent inconsistency remains FINAL_SCHEMA.

The frozen loader emits its terminal before final flush and close at U:810–822. This new receipt protocol is required because the terminal cannot supply errors that occur afterward.

## R15 — Whole-stream verdict and finished containers

Concatenate accepted DATA payloads unchanged in physical order.

If FINAL was accepted, supply its close status and error count to S. Otherwise supply UNKNOWN and null. Run S r3 unchanged and report its status and refusal reason; for VALID, report reason null.

A structurally complete container has an accepted header, accepted FINAL and EOF scan stop. Its S stream may nevertheless be INVALID.

A successful finished container is structurally complete, has S status VALID and no reader certificate invalidation. An unqualified raw recording can meet this definition without having any checkpoint.

A container with a semantic checkpoint defect can still contain an intact S-VALID stream. Preserve that stream verdict and final receipt while reporting the checkpoint defect.

Checkpoints are never inserted into the extracted stream. Experimental kind 90 is not a production stream record.

## R16 — Exact result object

Every scenario produces exactly this shape:

    {
      "prefix": {
        "end": 0,
        "blocks": 0,
        "stop": "HEADER_TRUNCATED",
        "error_offset": 0
      },
      "last_clean": null,
      "split_checked_through": null,
      "certificate": {
        "status": "NOT_CHECKED",
        "reason": null,
        "witness_record": null,
        "invalidated_checkpoints": []
      },
      "failure": null,
      "not_completed": {
        "count": 0,
        "since": null,
        "reason": null
      },
      "cut": {
        "checkpoint": null,
        "process_records": [],
        "run_records": []
      },
      "disposition": "NO_FINAL_EVIDENCE",
      "activity": "UNKNOWN",
      "durability": "UNOBSERVABLE",
      "stream": null
    }

This is a schema illustration, not a scenario answer.

The following field table is normative for JSON representation. A dotted field names a member of its containing object; it does not introduce a dotted JSON key.

| Field | JSON representation and meaning |
|---|---|
| `prefix` | Always an object with exactly `end`, `blocks`, `stop` and `error_offset`; never null. |
| `prefix.end` | A nonnegative integer giving the zero-based file byte offset immediately after accepted framing; zero without an accepted header. |
| `prefix.blocks` | A nonnegative integer count of all accepted frames, including DATA, CLEAN, FAILED, FINAL and semantically defective checkpoint frames, excluding the header and rejected frames; zero when no frame was accepted. |
| `prefix.stop` | A string equal to one of `EOF`, `HEADER_TRUNCATED`, `HEADER_MAGIC`, `HEADER_VERSION`, `HEADER_SCHEMA`, `HEADER_CRC`, `TRAILING_BYTES`, `BLOCK_TRUNCATED`, `BLOCK_LENGTH`, `BLOCK_CRC`, `BLOCK_SCHEMA`, `BLOCK_SEQUENCE`, `BLOCK_LINK`, `FINAL_SCHEMA` or `MALFORMED_FIXTURE`, selected by R05/R19; never a numeric code or null. |
| `prefix.error_offset` | Null at EOF; otherwise a nonnegative integer giving the zero-based file byte offset of the rejected unit's start, with TRAILING_BYTES using the accepted FINAL end and MALFORMED_FIXTURE using zero. |
| `last_clean` | Null when no usable checkpoint exists; otherwise an object with exactly `checkpoint`, `block`, `offset`, `end` and `W` identifying the last usable checkpoint. |
| `last_clean.checkpoint` | A positive integer giving the one-based physical checkpoint ordinal defined in R01. |
| `last_clean.block` | A positive integer giving the checkpoint frame's one-based sequence among all accepted frames, excluding the header; it is neither a zero-based fixture block index nor a checkpoint-only ordinal. |
| `last_clean.offset` | A nonnegative integer giving B as a zero-based file byte offset. |
| `last_clean.end` | A nonnegative integer giving E as an exclusive zero-based file byte offset immediately after the checkpoint frame's checksum. |
| `last_clean.W` | A positive integer giving the checkpoint's CLOCK_MONOTONIC stamp in nanoseconds in the descriptor's boot identity; never a string. |
| `split_checked_through` | A positive integer CLOCK_MONOTONIC nanosecond stamp equal to R10's greatest split-eligible W among surviving usable candidates, or null when none exists; never a checkpoint ordinal, object or string. |
| `certificate` | Always an object with exactly `status`, `reason`, `witness_record` and `invalidated_checkpoints`; never null. |
| `certificate.status` | A string equal to `CERTIFICATE_INVALID` if R12 found any reader fault, otherwise `CHECKED` if last_clean exists, otherwise `NOT_CHECKED`. |
| `certificate.reason` | Null when R12 found no reader fault; otherwise the string `CHECKPOINT_SCHEMA`, `CHECKPOINT_EVIDENCE`, `LATE_RECORD`, `ADDRESS_GAP` or `STREAM_PREFIX_INVALID` selected by R12's diagnostic precedence, never a numeric code or list. |
| `certificate.witness_record` | A nonnegative integer global record ordinal defined in R01 when the selected diagnostic is LATE_RECORD or ADDRESS_GAP; otherwise null, including schema, evidence, prefix-invalid and no-fault cases. |
| `certificate.invalidated_checkpoints` | An array of positive integer one-based physical checkpoint ordinals for exactly the CLEAN frames specified by R12, in strictly increasing order without duplicates; use `[]` when none are invalidated, never null. |
| `failure` | Null when R11 has no persistent checkpoint failure; otherwise an object with exactly `checkpoint`, `W_attempt`, `class` and `reasons` for the first such failure in physical attempt order. LATE_RECORD, ADDRESS_GAP and STREAM_PREFIX_INVALID are certificate reasons, not persistent checkpoint failures: when certificate.reason is one of these, failure remains null unless a separate R11 persistent checkpoint failure exists; such a failure is still reported. |
| `failure.checkpoint` | A positive integer giving the failing frame's one-based physical checkpoint ordinal defined in R01, including when its body is semantically defective. |
| `failure.W_attempt` | Null for CHECKPOINT_SCHEMA; otherwise a positive integer giving the failing attempt's schema-valid CLOCK_MONOTONIC W in nanoseconds, including CHECKPOINT_EVIDENCE. |
| `failure.class` | The string `PERSISTENT`, never its wire code or another class. |
| `failure.reasons` | A nonempty array of reason-name strings: writer reasons in ascending R09 wire-code order without duplicates, or the single reader-assigned string `CHECKPOINT_SCHEMA` or `CHECKPOINT_EVIDENCE`; never numeric codes, null or an empty array. |
| `not_completed` | Always an object with exactly `count`, `since` and `reason`; the empty streak is `{"count":0,"since":null,"reason":null}`, never null. |
| `not_completed.count` | A nonnegative integer count of R11's consecutive trailing semantically valid NOT_COMPLETED attempts; zero when that streak is empty. |
| `not_completed.since` | A positive integer CLOCK_MONOTONIC nanosecond W of the first attempt in the nonempty streak, or null exactly when count is zero; it is a stamp, not an elapsed duration or string. |
| `not_completed.reason` | The single R09 reason-name string having the lowest wire code in the latest attempt of the nonempty streak, or null exactly when count is zero; never a numeric code or array. |
| `cut` | Always an object with exactly `checkpoint`, `process_records` and `run_records`; never null. |
| `cut.checkpoint` | A positive integer equal to last_clean.checkpoint when a usable checkpoint exists, otherwise null; it is a one-based physical checkpoint ordinal, not a frame sequence, byte offset or object. |
| `cut.process_records` | An array of nonnegative integer global DATA-record ordinals defined in R01 for exactly R13's selected process records, in strictly increasing order without renumbering or decoded record objects; use `[]` when none are selected, including when no usable checkpoint exists, never null. |
| `cut.run_records` | An array of nonnegative integer global DATA-record ordinals defined in R01 for exactly R13's selected run records, in strictly increasing order without renumbering or decoded record objects; use `[]` when none are selected, including when no usable checkpoint exists, never null. |
| `disposition` | The string `FINAL_EVIDENCE_PRESENT` if FINAL was accepted, otherwise the string `NO_FINAL_EVIDENCE`. |
| `activity` | Always the string `UNKNOWN`. |
| `durability` | Always the string `UNOBSERVABLE`. |
| `stream` | Null until the header is accepted; thereafter an object with exactly `status` and `reason` reporting R15's unchanged S evaluation. |
| `stream.status` | The string `VALID` or `INVALID` returned by S under R15, never a numeric code or null. |
| `stream.reason` | Null when stream.status is VALID; otherwise the exact S refusal-name string selected by S, never a numeric code, array or decoded record object. |

All keys are mandatory whenever their containing object is present. Nullable objects use JSON null when absent, not an omitted key or an object filled with null members. No extra diagnostics or output defaults are allowed. JSON integers are exact, unquoted base-10 integer tokens, never booleans, fractional or exponent notation, or strings. Ignore object-key order and whitespace only; compare every array position and value.

## R17 — Recovery versus live publication

Evaluate a stable byte snapshot. Do not combine inconsistent rereads of the same offsets.

A complete, usable checkpoint in those bytes supplies delivery evidence, but bytes alone cannot establish that its subsequent sync returned successfully. Therefore R16 is not, by itself, authority to advance a live published boundary.

The live publisher must receive the writer's successful-sync completion for that checkpoint and use a reader result covering it. This operational completion is not an extra input to the byte validator and is not a second stored recording.

Under the persistence assumptions of successful file and directory sync, reopening after a kill or power failure must retain at least the last published boundary. If failure occurred before a new checkpoint's sync completed, that W had not been published; replay may find the prior boundary or a later complete surviving checkpoint.

Arbitrary media corruption and storage that violates successful-sync guarantees are outside that persistence guarantee. The checksum reader still reports what survives.

A torn suffix retains earlier accepted framing and sound checkpoints. Removing a complete suffix at a boundary is indistinguishable from an earlier snapshot.

No in-file bit proves successful persistence of its own final byte.

## R18 — Properties

Each property is a statement over encoded containers or explicitly identified operation traces, with its preconditions included.

P01. For every byte string F and k, stateless evaluation of `F[0:k]` equals an incremental reader's evaluation of exactly the same immutable bytes.

P02. For an append-only sequence with no reader certificate invalidation, last usable W and cut membership never decrease. NOT_COMPLETED does not advance them but permits later growth. After the first persistent failure they cannot grow.

P03. Appending a semantically valid FAILED does not advance last_clean, split_checked_through or the cut.

P04. Rebatching unchanged ordered records into nonempty DATA frames, while preserving placement on each side of each checkpoint and regenerating framing and physical references, preserves cut record ordinals, W, split cursor and S verdict. Offsets, frame counts and CRCs may differ.

P05. Extracting accepted DATA and supplying accepted FINAL inputs, or UNKNOWN/null when absent, gives exactly the reported S verdict.

P06. No rejected frame contributes records or checkpoint/final evidence. Once a non-truncation framing fault is established, appending bytes cannot change its accepted prefix or semantic result. This stability assertion excludes HEADER_TRUNCATED and BLOCK_TRUNCATED.

P07. For a container with equal aggregate program-skip totals but an individual decrease/increase, replacing its FAILED by CLEAN while retaining evidence cannot produce a usable checkpoint.

P08. Changing only descriptor pointer_counts[1,2], with framing regenerated, cannot change the certificate, failure, cut or split result.

P09. Changing only current missing-wake samples cannot add writer failure reasons. A difference from baseline stops split advancement, and restoring baseline later cannot reopen it.

P10. For every locally valid process kind, a record stamped exactly W is absent from that checkpoint's cut regardless of physical side.

P11. A locally valid process record appended after C with stamp below C.W invalidates C and every later CLEAN claim, retaining any earlier uncontradicted checkpoint.

P12. For a schema-valid checkpoint with zero loss baselines, relabeling it CLEAN while retaining a positive cnt[0], pointer_counts[0] or pointer_counts[4] sum cannot yield a usable claim. No kind-68 record is required for this property.

P13. A terminal without accepted FINAL supplies no successful external writer inputs. Changing FINAL's close/error evidence can change S's verdict without erasing an earlier sound checkpoint.

P14. Regenerating a corrupted frame's own checksum cannot repair its incorrect sequence or link. A reader never searches beyond the first framing fault.

P15. For every valid fixture F and every byte offset k in its encoding, let b be the accepted prefix end obtained from `F[0:k]`. The result for `F[0:k]` equals that for `F[0:b]` except prefix.stop and prefix.error_offset.

P16. A complete semantic-fault checkpoint remains in prefix.blocks and prefix.end; subsequent independently valid DATA and FINAL remain scannable. Its CLEAN claim and later claims cannot become usable.

P17. Replacing a NOT_COMPLETED attempt's unavailable evidence with baseline evidence in a later complete attempt permits certification if no persistent or reader fault occurred. Replacing evidence after persistent failure does not.

P18. The streak count increments only on consecutive valid NOT_COMPLETED attempts, retains the first W of that streak, and reports the lowest-code reason of its latest attempt. A later CLEAN or persistent/semantic failure resets the streak.

P19. Summation over CPU values uses exact integers. Any positive component makes its corresponding zero-baseline loss sum positive, including when the sum exceeds u64.

P20. Qualified and raw descriptors follow separate identity rules; a raw container with no checkpoints still passes framing and receives S validation.

Procedure properties requiring operation traces are listed in MUTANTS.md. They are not represented as byte-only guarantees.

## R19 — Fixture format

Each scenario is one JSON object with mandatory id, neutral description and blocks. Optional keys are descriptor, duplicate, corrupt and truncate. Unknown keys are malformed.

Blocks:

- DATA: `{"type":"DATA","records":[<S fixture records>]}`.
- CLEAN: `{"type":"CLEAN","W":<u64>}`.
- FAILED: `{"type":"FAILED","W":<u64>,"reasons":[<reason names or u16 codes>],"class":"NOT_COMPLETED|PERSISTENT"}`.
- FINAL: `{"type":"FINAL","close_status":"OK|ERROR|UNKNOWN","write_errors":<u64|null>}`.

Every block may have set. FAILED class defaults to PERSISTENT when omitted. CLEAN class defaults to CLEAN. W, DATA records, FAILED reasons and FINAL's two writer fields have no defaults.

S fixture records use S section 11, including omitted-zero fields and text shorthand. Unencodable record types/widths give MALFORMED_FIXTURE before the byte reader. Encodable violations, including unknown kinds, reach the reader. An explicitly empty DATA records list is encodable, not MALFORMED_FIXTURE: `"records":[]` produces a zero-byte payload and a 44-byte frame, which, if reached without an earlier framing fault or byte modification, is rejected at R05 step 7 with BLOCK_SCHEMA.

Descriptor defaults:

- capture_id: sixteen `01` bytes; boot_id: sixteen `02` bytes.
- Each of the six digests is 32 bytes of its own value: recorder is 32 `03` bytes, loader is 32 `04` bytes, postgres is 32 `05` bytes, sites is 32 `06` bytes, kernel is 32 `07` bytes, and qualification is 32 `08` bytes; all byte values are hexadecimal.
- clock 1; anchor_mono 0; anchor_realtime 1000000000.
- qualified 1; mechanism MAP_IN_MAP; tracing_applicable 1; initialization 1.
- reader_baseline 0; writer_baseline 0; settings `[1,0,1]`.
- CPUs 0 and 1, online 1, nine zero counters each.
- Rings 1 and 2, CPUs 0 and 1, capacity 4096, producer/consumer zero.
- Programs 10 and 11, digests of 32 `09` and `0a` bytes respectively, skip zero.

Descriptor is exactly `{"set":{...}}` when present. Its replacements occur before checkpoint defaults are derived. Setting qualified=0 does not automatically alter digests or mechanism; a fixture must supply the raw descriptor's complete required changes.

Checkpoint defaults:

- Ordinal n is the number of checkpoint blocks through this block.
- B and previous_checkpoint derive from encoded offsets.
- W is the explicitly supplied checkpoint field; the seven interval fields default to barrier_begin=W, barrier_end=W+1, positions_begin=W+2, positions_end=W+3, drain_end=W+4, evidence_begin=W+5 and evidence_end=W+6.
- barrier OK, update OK, audit OK, inventory OK.
- audit_before n-1; audit_after n.
- reader_errors 0; writer_errors 0.
- Settings copy the expanded descriptor.
- Each loss sum is the exact sum of its descriptor family, or null if any component is null.
- missing_wake copies each CPU's cnt[3].
- skips copies each program's skip.
- Ring target and reached use the fixture construction below.
- Prior-sync receipt is offset 0/NONE/null before the first checkpoint; otherwise it references the preceding checkpoint and is OK/duration 1.
- CLEAN reasons default empty. FAILED reasons have no default and retain supplied order.

For fixture targets only, assign process records cumulatively across all DATA blocks physically preceding the checkpoint, in physical process-record order, round-robin to descriptor rings starting at the first ring for the first process record in the file. Neither a DATA boundary nor a checkpoint restarts the assignment or byte count. Classify record kinds using S's process/run classification. Each assigned process record consumes 72 ring bytes. Target and reached equal that ring's initial position plus its cumulative assigned bytes. Run records and test-only or unknown kinds outside S's process-kind classification, including kind 90, consume no ring bytes and do not advance the round-robin assignment. This is fixture construction, not a production ring-provenance field.

FINAL derives data_end, record_count, stream_crc and prior_sync. Its receipt references the latest checkpoint with OK/duration 1, or NONE/null/zero when none exists.

`set` maps JSON Pointer paths to replacements in the expanded descriptor or payload. Paths use table names: cpus, counters, rings, programs, loss, missing_wake, skips, settings and prior_sync. Checkpoint ring entries contain only target and reached.

Paths must already exist. Whole existing arrays may be replaced. Paths must not overlap. Apply replacements in ascending ASCII path order. There is no merge, insertion or metadata replacement. Framing offsets/counts/CRCs derive after replacements; explicit payload replacements such as `/B` or `/record_count` remain as supplied.

For all enum fields, set accepts either the exact listed name or an integer fitting the wire width. Unknown names are MALFORMED_FIXTURE; unknown numeric enum values are encoded and reach schema validation. This applies to mechanism, barrier, update, audit, inventory, class, prior_sync/status and close_status. Numeric flags qualified, tracing_applicable, initialization and online have no name aliases.

Reason names map to the R09 codes, including reserved legacy names. Numeric u16 codes are also encodable. Preserve reason order; never sort or deduplicate fixture input.

Identity values in set are lowercase hex strings of exactly twice their byte width. Samples are integers or null, never booleans. Any replacement must preserve its wire type and width. A wrong array length is encodable and reaches checkpoint schema validation; default offsets for later frames use its actual encoded length.

Framing and checksums are generated after logical expansion.

### Duplicate

Optional instruction:

    {"source":0,"target":1}

Indices are zero-based block indices. After initial encoding, replace the target block's entire bytes with an exact copy of the source block. Both indices must exist, differ and have equal originally encoded lengths. Otherwise the fixture is malformed.

Do not regenerate the copied sequence, offsets, links, payload references or CRC, and do not repair successor links. This duplicates bytes, not a logical block definition.

### Corruption

Optional instruction:

    {
      "target":{"block":1,"at":"START","delta":24},
      "bytes":"0000000000000000",
      "repair":"SELF"
    }

A target instead may use `"header":true`. START, PAYLOAD, CRC and END refer to the originally encoded unit. PAYLOAD is byte 40 in a block and byte 24 in the header. Delta is a signed integer.

Overwrite the hex bytes without changing file length. The range must exist and remain within the targeted unit. SELF recomputes only that unit's CRC over its original extent; NONE does not. Do not repair successors or semantic references.

### Truncation and order

truncate is an absolute byte count or a target object of the same form. Keep `[0,k)`. Resolve against original encoded extents; negative or beyond-EOF k is malformed.

The order is expansion, encoding, duplicate, corruption, truncation. Missing duplicate/corrupt/truncate means no such operation. Missing set means empty set.

Malformed fixture handling returns the initial R16 object with prefix.stop MALFORMED_FIXTURE and error_offset 0; stream remains null.

The default descriptor has D=630, H=658. A default CLEAN payload is 352 bytes and frame is 396 bytes. One-record DATA is 108 bytes; FINAL is 92 bytes. A reason adds two bytes.

Fixtures contain inputs only.

## R20 — Qualification and limits

A qualified flag and artifact digests record an assertion; they cannot authenticate it or reproduce a kernel experiment.

Qualification must cover the exact recorder, loader, site table, kernel, barrier mechanism, audit mechanism and settings applicability. Required evidence includes W-before-barrier ordering, audited barrier completion, strict-stamp delivery, reached BUSY targets, completed dependency writes, release before persistence, one post-checkpoint sync, publication ordering and error/crash handling.

Ubuntu 6.8 and OL9/UEK 6.12 qualification remains required. Saved EL8 results do not qualify those kernels or this new container.

The checkpoint policy is stricter than the frozen whole-run recorder in two declared places: pointer_counts[0] prevents clean certification although U:770–771 only makes pointer_counts[4] fatal there; unavailable program-skip baselines prevent certification although U:194–196 emits a non-fatal kind 70 for unavailable skip evidence.

The audit policy also refuses the unobservable-audit path at U:42–44. A returned map update alone is insufficient.

The writer retains counter-map and program identities and must not reset or replace counters during a capture. Summing into u128 prevents aggregation overflow; it does not detect an unobserved native-counter wrap or an illicit increment-and-reset entirely between observations.

Equal settings at two reads cannot reveal tracing switched off and back on between them. Checkpoints cannot detect hook invocations that never reached any counted recorder path. S's same-number lost exit/entry limitation remains unchanged.

Ring binding is established by the writer's exclusive control of its private map; a privileged external rebinding during capture is not observed at checkpoints, is observed at stop unless a later barrier rewrote that slot, and receipts issued before then stand.

Actual power-loss persistence, directory persistence and post-close receipt behavior require machine/implementation evidence. JSON answer agreement cannot prove them.

## Boundary scenarios for the owner

1. A normal check completes, even while a call is still in flight; on an idle system it still writes one checkpoint block each second. The product advances the checked boundary only after the block is synced, and it certifies records strictly before that boundary without claiming the call has ended.

2. A loss or refusal counter rises between checks. The product retains the last sound boundary, with up to about a second before the loss still unchecked under the normal schedule, and nothing later is checked until recording restarts.

3. A counter or setting cannot be read, the barrier call fails, or draining times out. The product retains its boundary and reports how long checks have not completed, how many in a row and the latest reason; a later complete check at baseline can resume checking.

4. The barrier call returns but its audit does not rise, or the audit cannot be read. The product reports a persistent barrier-audit failure and does not silently retry its way back into certification.

5. New missing-wake evidence appears. Delivery checking continues, but the scheduler split remains checked only through the last clean baseline checkpoint and is unavailable from that boundary onward.

6. A process is killed during a block write, or power fails before the new checkpoint's sync completes. The new boundary had not been published, and reopening uses the surviving valid prefix while retaining the previously published boundary under successful-sync storage guarantees.

7. A late record disproves a checkpoint that was already shown as checked. The affected figures already shown as checked are withdrawn, the last earlier sound boundary is retained if one exists, and checking does not resume in that recording.

8. A checkpoint has an invalid body or a clean label inconsistent with its evidence, but the data after it is intact. The product reports the checkpoint defect and stops later certification while preserving those data and the final stream verdict; a failed final writer close is likewise reported rather than inferred successful from the terminal.

9. The kernel has no qualified barrier. The product records a valid raw file with no live checked boundary and validates the unchanged stream after recording stops.

10. Tracing is switched off and back on between two checks whose observed settings match. The product cannot detect that hidden interval from these checks, and it does not claim that matching settings prove uninterrupted hook delivery.
