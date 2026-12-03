1. Logical fixture validation and default expansion.

I used only TASK.md, CONTRACT.md, STREAM-CONTRACT.md and the 137 supplied scenario JSON files as task evidence. I did not consult cited source paths, product code or output, previous answers, another author, or a supplied encoder/replay. I wrote temporary arithmetic and byte-layout calculations within this directory to apply the contracts and check the answers. These calculations are answer-writing aids, not an implementation or qualification claim. AMBIGUITIES.md is empty because I found no undetermined question affecting these answers.

I expanded the descriptor first, including its set replacements, before deriving checkpoint defaults. The default identities, two CPUs, two rings and two programs come from R19. Set paths replace existing fields, in ASCII order, without merging; explicit payload replacements survive subsequent framing calculations. Checkpoint ordinals count CLEAN and FAILED definitions in physical order, while block sequences count every frame. Receipt references, B, prior-checkpoint offsets and ring targets derive from physical layout. Ring assignment continues across DATA and checkpoint boundaries: each preceding process record consumes 72 bytes on the next descriptor ring, while run records and unknown kind 90 consume none.

I kept JSON types distinct: booleans are not integers. Scenario 76 therefore returns the untouched R16 initial shape except for MALFORMED_FIXTURE. An empty DATA array is encodable and is a later BLOCK_SCHEMA fault, as in 77. Unknown numeric enum and reason values remain encodable; unknown names would be malformed fixtures. Qualified=0 does not repair descriptor digests or mechanism implicitly. Scenarios 42, 127 and 137 explicitly supply the required raw identity combination, whereas 100 supplies an encodable but invalid mechanism and 129 supplies a zero capture identity.

2. Enum, sample and record encoding.

I encoded unsigned integers in little-endian widths from R02/R03 and S section 3, with no padding. I mapped enum names by their listed wire values, including NONE/OK/ERROR for receipt status and UNKNOWN/OK/ERROR for close status. Integer aliases are encoded directly, so 98 has the same barrier evidence and incomplete result as 41. Reason names map to the R09 numeric codes; the supplied order and duplicates are retained.

A sample is one availability byte followed by eight value bytes; a wide sample uses sixteen value bytes. Null encodes as availability zero and value zero; zero is an available sample. Loss totals use exact integer arithmetic, and each known total is bounded by the descriptor CPU count times 2^64-1. Thus scenario 120's value 18446744073709551616 fits the two-CPU bound 36893488147419103230 and produces RECORD_LOSS rather than overflow or a schema fault.

I expanded every S record to its eleven integer fields, filling omissions with zero, and packed six u64 fields, three u32 fields and two u16 fields. Text shorthand becomes ASCII, a NUL and zero padding, then four little-endian u64 words. This preserves the kind-72 text in 56 without adding text to any answer object. The supplied records exercise seven known local kinds, 1, 20, 50, 68, 72, 73 and 78, plus unknown kind 90; local S rules were checked for those kinds. Temporary calculations did not claim coverage of absent record kinds.

3. Length, offset, link and checksum calculations.

I independently summed the field table. The descriptor's fixed part is 304 bytes. A CPU entry is 4+1+9*9=86 bytes, a ring entry is 4+4+8+8+8=32, and a program entry is 4+32+9=45. Hence D=304+2*86+2*32+2*45=630, and H=24+D+4=658.

A checkpoint's fixed payload is 280 bytes: four u64 identity fields (32), seven u64 interval fields (56), five enum bytes (5), two error samples (18), three settings (27), two audit samples (18), six wide loss samples (102), a receipt (18), and reason_count (4). The default arrays add 2*9+2*9+2*18=72 bytes, so a CLEAN payload is 352 and its frame is 40+352+4=396. A FAILED frame with N reasons is 396+2N. A DATA frame with m records is 44+64m, and FINAL is 44+48=92. These sizes were derived before checking them against R19's anchors.

Offsets accumulate actual encoded frame sizes. The first frame starts at 658 and links to offset zero and the header CRC. Each later frame links to its physical predecessor's start and CRC, regardless of type. Checkpoint-only references form a separate chain. The first checkpoint receipt is 0/NONE/null; subsequent receipts refer to the preceding checkpoint and carry a known duration with OK or ERROR.

I calculated CRC-32/ISO-HDLC over each header/frame excluding its own final four bytes, and stream_crc over only unchanged concatenated DATA payloads. The standard check string gives cbf43926. I separately implemented the reflected bit recurrence with initial and final ffffffff and polynomial edb88320; it agreed with the CRC library calculation on every encodable supplied scenario's byte string.

4. Duplicate, corruption and truncation processing.

The order was expansion, full encoding, duplicate, corruption, truncation. All target positions were resolved against original unit extents: header payload starts at 24, frame payload at 40, CRC at length-4, END at length. A duplicate copies bytes without repairing sequence, self offset, links or payload references. Scenario 94 therefore stops at BLOCK_SEQUENCE before reaching its link defects.

Corruption overwrites bytes without changing lengths. SELF recalculates only the targeted unit's CRC. It cannot repair sequence or link errors, as shown by 72, 73, 115 and 116. NONE preserves the old checksum, but earlier framing checks still win: 75 is HEADER_VERSION rather than HEADER_CRC, and 70 and 93 are BLOCK_LENGTH rather than checksum failures. The latter interprets the second magic prefix as a little-endian length, not as a restart header.

Truncation keeps [0,k). A complete record inside a torn DATA frame contributes nothing. Scenarios 60-62 and 102 retain the first checkpoint at end 1054; 63-65 retain only the header at 658. Scenarios 67-69 retain the checkpoint and terminal DATA through 1162 but no FINAL evidence. Exact truncation at checkpoint END in 66 gives EOF, not BLOCK_TRUNCATED.

5. Framing and checkpoint-semantic evaluation.

I applied R05's checks in their stated order, without scanning beyond the first framing fault. Rejected headers leave end and blocks zero and stream null. Accepted headers make stream evaluation available even if no frame is accepted. Frame count includes every accepted frame, including a checkpoint with an invalid body.

For checkpoint frames I first accepted framing, then applied R06, and only then derived R09 evidence. Bad enums, ordinal, W ordering, positional array decoding, receipt reference, tracing applicability, or reason vocabulary/order produce CHECKPOINT_SCHEMA. Type/class, barrier-tuple or derived-reason disagreement produces CHECKPOINT_EVIDENCE after schema passes. Reserved reason 24 in 85 is recognized but not derivable, whereas 65535 in 117 is a schema fault. Descending reasons in 95 and duplicate reasons in 128 are schema faults; neither is silently normalized.

Both defects consume a physical checkpoint ordinal, permanently block certification from that ordinal onward, and permit further intact DATA and FINAL framing. Scenarios 86, 113 and 124 therefore retain their complete S-VALID streams and final receipts. Schema-fault failure objects have W_attempt null even when their raw bytes contain a plausible W; evidence-fault objects retain the schema-valid W.

6. Counter histories, failure classes and incomplete-check streaks.

I retained the immutable descriptor baselines throughout the recording. The six baseline loss sums use CPU counter indices 0,1,3,4,7,8 in the descriptor's nine-element order. Missing-wake baselines use index 2. Ordinary pointer assignment counters at indices 5 and 6 do not affect cleanliness. Unavailable mandatory baselines invalidate certification; nonzero program skip baselines are allowed.

I derived the complete R09 reason set, sorted by numeric code, and compared it with the supplied FAILED class and list. Current loss/skip/ring samples compare with both their known initial values and last known semantically valid observations. Null does not erase history. Semantic-fault observations do not enter that history. Program samples remain individual: [5,5] to [4,6] in 29 gives COUNTER_DISCONTINUITY and PROGRAM_SKIPPED despite the equal aggregate sum.

A persistent reason sets PERSISTENT; otherwise a nonempty set is NOT_COMPLETED. Only a semantically valid FAILED/PERSISTENT sets the writer latch and requires PREVIOUS_FAILURE later. Scenario 18 retains the first failure at checkpoint 2 while accepting the later persistent FAILED. Scenario 17 retains that same failure but invalidates the later CLEAN for CHECKPOINT_EVIDENCE. Positive-counter CLEAN labels in 82-84 fail evidence without requiring an address-gap record.

The first persistent checkpoint failure is preserved independently of certificate diagnostics. Consecutive valid NOT_COMPLETED attempts increment the streak, preserving its first W and reporting the latest attempt's lowest-code reason. In 110 the result is count 2, since 200, reason SETTINGS_UNAVAILABLE. A CLEAN, persistent or semantic-fault attempt resets it; DATA and FINAL do not. Recovery occurs in 96, 104, 111, 122 and 136.

Barrier evidence distinguishes the call result, audit samples, audit result and barrier result. A failed call with audit NOT_RUN is recoverable BARRIER_FAILED. A failed audit-before or audit-after read, or a non-rising audited count, produces persistent codes 3 and 26. Scenario 107 preserves that failure and rejects checkpoint 3's CLEAN label. Scenario 126's audit OK label with no rise is inconsistent evidence, not a successful barrier.

7. Reader prefix checks, certificate diagnostics and cut selection.

For each candidate I checked all preceding records' local grammar and text assembly, even records later excluded by W. I then applied the selected-prefix S checks with exactly R08's omissions of the three whole-run refusals. Lifetimes use all selected exit stamps, and observation sequence order is independent of physical append order. This admits the reordered sequences in 11/12 and the delayed predecessor exit in 14. A missing sequence at B is not repaired retroactively.

I also examined all accepted later DATA. A locally valid process record delivered after a checkpoint with stamp<W gives LATE_RECORD. Kind 68 uses its beginning ts<W for ADDRESS_GAP, even though its membership stamp is its end. Unknown kind 90 supplies no trusted process stamp; in 132 it invalidates the following candidate through STREAM_PREFIX_INVALID and the whole stream through UNKNOWN_KIND.

I selected the lowest affected checkpoint ordinal first, then schema, evidence, record contradiction, prefix invalidity. Record contradictions use the lowest global record ordinal, with LATE_RECORD before ADDRESS_GAP for the same record. Thus 91 selects witness 1 at checkpoint 1 despite witness 0 affecting checkpoint 2. In 13, the later record contradiction outranks the earlier prefix-sequence diagnosis at the same checkpoint. Scenario 133 chooses LATE_RECORD over ADDRESS_GAP for its single witness; 57 chooses ADDRESS_GAP because its end is above W. Certificate-only faults do not create a failure object.

Every accepted CLEAN claim at or beyond the first affected ordinal is listed as invalidated, including defective claims. The last earlier uncontradicted usable candidate survives, as in 08. The cut uses that candidate's B and strict stamp<W. I returned original zero-based global record indices, with no renumbering or decoded records; frame and checkpoint indices remain one-based. Equal stamps are excluded without being late. Kind 20 uses end; kind 1 uses ts rather than its address in end.

8. Split-cursor derivation.

The latch starts open only if every missing-wake baseline is available. At each semantically valid checkpoint I compared each current component against its own baseline. A null or difference closes the latch permanently, without adding writer reasons. Thus 30/31 retain delivery W=200 with split W=100, and returning to zero in 32 cannot reopen the latch. A matching positive baseline in 33 remains eligible. Component cancellation [5,5] to [4,6] in 121 closes the latch despite an unchanged total.

A locally well-formed positive kind 73 closes the latch when its DATA frame is accepted, preserving prior eligible checkpoints, as in 55. Only surviving usable CLEAN candidates can contribute to the final greatest split-eligible W. Schema/evidence-fault samples are ignored, and incomplete or persistent attempts do not advance the split cursor.

9. FINAL processing and unchanged S evaluation.

I checked FINAL's fixed size, encodings, data_end, accepted record count, concatenated-payload CRC, latest-checkpoint receipt, and known write-error lower bounds. I excluded semantic-fault checkpoints from those lower bounds. Constructing a schema-fault checkpoint with writer_errors=99 followed by an intact success terminal and FINAL write_errors=0 confirmed that the untrusted 99 does not reject the final receipt. Scenarios 99, 130 and 131 independently fail FINAL_SCHEMA and retain only their preceding DATA through offset 766.

I extracted accepted DATA unchanged, omitting every container frame, and supplied accepted FINAL close/error inputs to S. Without FINAL the inputs are UNKNOWN/null. A terminal alone therefore yields WRITER_STATUS_UNKNOWN when no earlier refusal applies; no terminal yields UNFINISHED. A failed close outranks a positive error count in 51; the later error in 52 yields WRITE_ERROR; explicit invalidation outranks the failed terminal in 56. Positive kind 73 is not fatal to S.

Accepted FINAL remains evidence even when trailing bytes stop scanning, so 80 retains a VALID extracted stream and FINAL_EVIDENCE_PRESENT. A raw unqualified recording can likewise be S-VALID without any checkpoint, as in 42. Activity and durability always remain UNKNOWN and UNOBSERVABLE respectively, regardless of final evidence or a sync receipt.

10. Independently hand-checked cases and arithmetic.

For 49 I calculated H=658, first DATA [658,766), CLEAN [766,1162), terminal DATA [1162,1270), FINAL [1270,1362). The checkpoint is physical attempt 1 but block 2; its cut is process ordinal [0], with no run records. The header CRC is 053632cf; the four frame CRCs are 96f4f658, cf5b86c5, b9442ee6 and 95c31563. The two concatenated S records have CRC 39148cd8.

For 04, 658+172+396+396=1622. Rebatching those two records into separate DATA frames in 78 gives 658+108+108+396+396=1666 and one extra block; W, split cursor, cut indices and S verdict stay equal. A single-reason FAILED ends at 658+398=1056; two reasons give 1058; the three reasons of 46 give 1060. Scenario 47 ends at 658+396+400=1454 because its second frame has codes 19 and 21. Three idle CLEAN frames in 134 end at 1846 while their W values are 1000000000, 2000000000 and 3000000000.

I independently constructed exact-W records for each supplied process kind (1,20,50,68), on either physical side of a checkpoint. With locally valid fields and kind-68 beginning also at W, all eight examples retain the certificate and exclude the record from the cut. I also constructed an incomplete ring target of 72, then unavailable target/reached evidence, then a FAILED at baseline positions; the last attempt correctly derives COUNTER_DISCONTINUITY, proving that null did not erase the incomplete attempt's known target.

I exhaustively evaluated all 1363 byte boundaries of the 1362-byte finished example 49 and all 1061 boundaries of the 1060-byte reason-bearing example 46. At each boundary k, truncating instead to the accepted prefix end yielded the same result after removing only prefix.stop and prefix.error_offset, as P15 specifies. This covers cuts inside header identities, counts, enums, sample availability/value fields, wide samples, frame fields, records, receipts, reason codes, CRCs, and exact unit boundaries.

Finally I checked that answer filenames exactly match the scenario filenames and every answer is a single parseable JSON object with the mandatory R16 keys and nested shapes, exact integer tokens, required nulls and array conventions. The temporary calculation files were removed after verification; the deliverables are the 137 answer files, this method and the empty questions file.
