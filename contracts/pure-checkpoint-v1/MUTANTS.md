# Required mutants

Revision r2. Refs #1007.

Every mutant remains NOT_RUN. A catch requires a built or executable mutant, evidence that it reached its intended case, and failure of the intended assertion. An unrelated crash, adapter rejection or failed reason-list comparison is insufficient for a predicate mutant.

Byte fixtures test the reader and adapter. Writer sequencing, real counter observations and persistence require separately instrumented operations. None is proved by answer agreement.

| Mutant | Change | Witness and intended assertion |
|---|---|---|
| M01 | Scan forward after bad length or CRC | 70,71; accepted prefix and certificate cannot advance past the rejected frame |
| M02 | Salvage complete-looking records from torn DATA | 61; no record from that frame contributes |
| M03 | Accept a checkpoint before its checksum is complete | 48,65; incomplete frame does not advance W |
| M04 | Infer successful close from terminal | 54; S receives the specified missing-FINAL inputs |
| M05 | Infer final zero errors from terminal pre0 | 52; later FINAL error evidence reaches S |
| M06 | Ignore failed stream close | 51; S's close-failure priority is retained |
| M07 | Treat a prior-sync receipt as proof of current persistence | 79; snapshot durability remains UNOBSERVABLE |
| M08 | Infer RUNNING or CLOSED from file ending | 01,54,66; activity remains UNKNOWN |
| M09 | Use stamp<=W | 05,06; equality is excluded |
| M10 | Use ts for span membership | 09; use the S observation stamp |
| M11 | Use end for every process kind | 10; a store address does not determine membership |
| M12 | Use physical append order for lifetime sequences | 11,12,14; resolve the selected evidence under S |
| M13 | Perform prefix sequence checking before target writes complete | Instrument delayed sequence-one write; checkpoint's reader selection includes all dependency writes |
| M14 | Ignore prefix sequence gaps or derive them in the writer | 13 and writer operation trace; reader invalidates the claim without requiring stream parsing in the writer |
| M15 | Sum individual program skips before comparison | 29; equal total cannot hide the decrease and increment |
| M16 | Include ordinary pointer assignments in the clean predicate | 19 plus writer counter injection; assignments alone do not reject delivery |
| M17 | Drop pointer_counts[0] | 82; positive-evidence CLEAN cannot become usable, even without kind 68 |
| M18 | Drop pointer_counts[4] | 83; positive-evidence CLEAN cannot become usable, even without kind 68 |
| M19 | Drop pointer_counts[3] | 22 and a generated CLEAN relabeling; positive guard evidence prevents a usable claim |
| M20 | Replace unavailable mandatory counter evidence with zero | 27,96; incomplete evidence cannot become a clean attempt |
| M21 | Adopt current values as new baselines | 25,28,43,118; initialization, increments and resets retain their meaning |
| M22 | Permit certification after persistent failure | 17,18,107; later claims remain unusable and framing continues |
| M23 | Advance W to a failed attempt's W | 15,47,110; attempt stamp does not advance the cut |
| M24 | Make missing wake a delivery failure | 30,31,33; delivery and split evidence stay separate |
| M25 | Reopen the split latch when samples return to baseline | 32; later zeros do not reopen it |
| M26 | Erase an earlier split cursor on a positive later kind 73 | 55; earlier split eligibility is preserved |
| M27 | Ignore changed inventory | 37,38,89,90 and writer identity injection; changed bindings prevent clean certification |
| M28 | Check setting changes but not availability or safety | 34,35,119; derive the complete applicable reasons |
| M29 | Treat a late strict-stamp record as ordinary suffix data | 07,08; affected certificates retract deterministically |
| M30 | Inspect only end when checking a delayed address gap | 57; the gap's beginning can contradict the earlier certificate |
| M31 | Let any later run failure erase earlier delivery certification | 50,51,52,56; whole-stream invalidity remains separate |
| M32 | Select run records by ts | Generated run records on both sides of B; selection is physical |
| M33 | Reorder or modify extracted records | 49 and retained replay; compare extracted bytes, not just verdict/count |
| M34 | Ignore predecessor offset or CRC or self offset | 72,115,116; each repaired-CRC link mutation reaches BLOCK_LINK |
| M35 | Ignore frame sequence | 73,94; copied bytes do not become another accepted frame |
| M36 | Skip an unknown frame type | 74; stop at the first unsupported envelope |
| M37 | Check header CRC before version precedence | 75; apply the ordered header checks |
| M38 | Coerce JSON booleans to integers | 76; adapter preserves the malformed-type boundary |
| M39 | Accept empty DATA | 77; encodable empty payload reaches and fails byte schema validation |
| M40 | Continue interpreting after FINAL | 80; trailing bytes take precedence |
| M41 | Read W after the barrier | Actual operation trace; assert W-before-call independently of workload luck |
| M42 | Omit the barrier | Widened-race and oversubscription controls; intended delivery/order assertion must be reached |
| M43 | Accept empty poll or consumer advance before copied writes complete | Delay BUSY reservation and copied batch separately; target dependencies must be written |
| M44 | Hold drain exclusion through sync | Inject slow sync and observe lock ownership; exclusion ends before persistence |
| M45 | Publish after DATA sync but before checkpoint sync | Operation trace and crash model; live W waits for checkpoint's successful sync |
| M46 | Predict close success in FINAL | Inject stream-close failure; receipt contains actual outcome or is absent |
| M47 | Publish newly created recording before directory persistence | Operation trace and persistence model; filename persistence precedes publication |
| M48 | Change cut membership through rebatching | 04,78 and P04 generation; compare record ordinals and W |
| M49 | Keep only one simultaneous reason | 46,107,122; retain all reasons in numeric order and classify persistent contributions |
| M50 | Choose the wrong fault or witness | 91,95,133 plus combined frame mutations; apply R05/R12 precedence |
| M51 | Treat map-update return zero as sufficient barrier success | 107,108,126; audit samples and outcome participate |
| M52 | Retry a failed audit and resume certification | 107–109 plus writer trace; audit failure is persistent and represented |
| M53 | Latch every FAILED forever | 96,104,111,122,136; complete baseline evidence can recover after NOT_COMPLETED |
| M54 | Omit an ordinary failed attempt from the file | Inject counter/setting/call/drain failure; every attempt produces its single terminal block |
| M55 | Stop framing at checkpoint schema/evidence faults | 86,113,124; later intact DATA and FINAL remain accepted |
| M56 | Miscount or retain an obsolete incomplete-check streak | 110–112,122; count, since, latest reason and reset follow R11 |
| M57 | Sum CPU counters in u64 | 120 and generated components; aggregate overflow cannot hide positive evidence |
| M58 | Stop checking merely because a CPU comes online | 36 plus hotplug operation trace; preallocated possible-CPU ring coverage remains usable |
| M59 | Require fabricated qualification digests on a raw recording | 42,137; raw identity sentinels produce a valid container |
| M60 | Offer checkpoint certification on the raw descriptor | 127; no usable certificate follows an unqualified assertion |
| M61 | Sum missing-wake components with nonzero baselines | 121; opposite changes cannot hide lost split evidence |
| M62 | Normalize reason ordering or enums inconsistently in the adapter | 95,98,117,128; preserve supplied reason order and specified numeric/name mapping |
| M63 | Treat every append after truncation as permanently rejected | 48 followed by its missing final byte; completion can extend the accepted prefix |
| M64 | Let a semantic checkpoint's invented writer count invalidate later honest FINAL | Generated version of 86 with inconsistent writer evidence; ignore semantically invalid checkpoint values for FINAL relationships |

Writer tests must additionally verify that check-only read failures are not incorrectly counted as persistent data-path errors, and that a failed sync prevents publication even if its preceding CLEAN bytes are readable.

An off/on tracing cycle with identical samples is a declared observational limit, not a mutant that this byte reader can catch.
