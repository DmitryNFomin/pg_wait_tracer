# Required separating mutants

Revision r4. All mutant statuses are NOT_RUN.

A mutant earns “caught” only when it builds, reaches the named input and fails the intended assertion. Compilation failure, an unrelated refusal, an unrelated assertion or a proposed-but-unexecuted mutation earns no credit.

Scenario numbers name this bundle's input files. Generated transformations must not modify independent expected answers or tolerances. A generated witness named below is an outstanding execution obligation, not a supplied scenario or completed check.

| ID | Deliberate change | Witness | Intended assertion |
|---|---|---|---|
| M01 | Skip S eligibility after synthetic closure | 01, 02, 80 | Refusal has no numerical lifetimes/totals and retains the S reason |
| M02 | Rewrite stop-bound stamps to W | 01 | Captured process bytes remain unchanged and refusal remains |
| M03 | Drop finalization evidence to obtain VALID | 02 | Only the specified kind-73 substitution removes selected records |
| M04 | Use only the latest cut for history checks | 07, 08 | Earlier horizon determines the retrospective decision |
| M05 | Reconstruct finish from the old cut alone | 05, 06, 78, 82 | Actual tail evidence controls the complete finished projection |
| M06 | Expose synthetic zero as observed missing-wake evidence | 03, 04, 40 | Neither output schema contains a synthetic counter observation |
| M07 | Include process records stamped exactly W | 21, 22 | Equality is excluded on either physical side |
| M08 | Select kind 73 by its zero timestamp | 44 | Historical cursor follows physical evidence order |
| M09 | Advance h using scheduler diagnostics | 26 | h uses positive-sequence records only |
| M10 | Invent h or accounting coverage for diagnostic-only evidence | 27 | Null horizon and empty accounting envelope remain explicit |
| M11 | Book the horizon tail as outside-wait | 09, 63 | P03 and pending occupation separate the result |
| M12 | Start pending at the latest same-word store | 30 | Opening support is retained |
| M13 | Let pending replace loss masks | 12, 59 | Masked occupation remains uncovered |
| M14 | Infer an unproved first-store start | 28, 53 | Start and duration remain unavailable |
| M15 | Count synthetic open-at-stop dispositions | 17, 28 | Checkpoint open_at_stop count is zero |
| M16 | Count pending support as a completed wait | 30, 53 | Pending creates no completed count or duration |
| M17 | Finalize an unclosed count at h with an inclusive comparison | 32 | Final count requires strict stamp<h |
| M18 | Delete zero-duration completed calls | 32 | The observed count survives zero occupation |
| M19 | Treat provisional annotation changes as final-value changes | 31 | Annotation changes do not withdraw finalized occupation |
| M20 | Publish an unclosed segment ending exactly h | 35 | The horizon-adjacent segment is withheld |
| M21 | Publish a segment ending at or crossing Sc | 41 | Strict split-cursor restriction remains |
| M22 | Create snapshots at query edges | 39 | WINDOW_CUT remains and no triple is created |
| M23 | Proportionally clip scheduler components | 39 | Clipped occupation does not imply a clipped triple |
| M24 | Treat an absent endpoint pair as zero | 59, 73 | Missing snapshot remains unavailable |
| M25 | Choose one conflicting equal-stamp pair | 36, 77 | SNAPSHOT_CONFLICT remains |
| M26 | Clamp a negative cumulative delta to zero | 37 | TOTAL_REGRESSION remains |
| M27 | Saturate off-CPU time to segment length | 38 | OFFCPU_EXCEEDS_SEGMENT remains |
| M28 | Compare missing-wake samples with zero instead of baselines | 40, 62 | Unchanged nonzero component baselines remain eligible |
| M29 | Treat unavailable current wake evidence as zero | 41 | Split latch stops while waits remain selectable |
| M30 | Treat unavailable baseline as zero | 42 | No split cursor is manufactured |
| M31 | Reopen the latch after samples return to baseline | 43 | Later restoration cannot advance the stopped cursor |
| M32 | Withdraw earlier independently preserved triples after positive actual kind 73 | 64 | Previously certified matching triples survive accepted finish |
| M33 | Freeze waits whenever wake evidence changes | 41, 44 | Wait certification remains distinct from scheduler availability |
| M34 | Exempt every kind 61 from reach-back | 65 | A selected matching hook-4 anchor is required |
| M35 | Remove the hook-4 exception | 12 | The anchored continuation reaches preservation comparison and remains accepted when final values are preserved |
| M36 | Accept a genuinely new pair at old h | 16 | RETROACTIVE_EVIDENCE is reported |
| M37 | Ignore K's address-gap invalidation | 13 | K's certificate contradiction controls historical selectors |
| M38 | Omit pointer_counts[0] from cleanliness | 66 | Inconsistent CLEAN cannot become usable |
| M39 | Resolve historical pending work from post-loss data | 45 | Earlier selector uses exactly its own cut |
| M40 | Latch every NOT_COMPLETED attempt | 46 | Later attempt 3 can become current |
| M41 | Treat failed audit like a recoverable failed update | 47 | Persistent BARRIER_FAILED and BARRIER_AUDIT_FAILED are retained |
| M42 | Share store state across pid reuse | 34, 71 | Lifetimes remain isolated, including across checkpoints |
| M43 | Mark live aggregate final when visible sessions look complete | 15, 74 | Checkpoint totals remain SO_FAR |
| M44 | Require pending ns to be monotone | 09, 17, 72 | Only the stated final fields have growth invariants |
| M45 | Infer live source from absent terminal | 56 | Default is unknown |
| M46 | Infer crashed source from absent terminal | 55, 56 | Caller disposition affects only the specified source label |
| M47 | Treat terminal presence as successful close evidence | 48, 49, 50, 81, 82, 83 | Actual FINAL inputs control finished S validity |
| M48 | Add checkpoint totals and tail-window totals arithmetically | 05, 06 | Crossing calls are reconstructed once over actual support |
| M49 | Convert actual open-at-stop support into completed duration | 52 | End/duration stay null and completed count is not invented |
| M50 | Consume torn or checksum-rejected DATA | 57, 58 | Rejected bytes contribute no records |
| M51 | Convert stamps through binary64 | 62 | Adjacent large integer stamps stay distinct |
| M52 | Sum missing-wake components with wrapping u64 arithmetic | 62 | Component comparisons do not manufacture an aggregate counter |
| M53 | Omit mandatory nulls or sort observations by timestamp | 60; schema checks | Full schemas and W-id ordering match |
| M54 | Mutate upstream observations while applying overrides | All successful cases | Before/after deep equality detects mutation |
| M55 | Disable the finite preservation backstop | 69 | Anchored extent is refused because it changes previously final partition/count/fact evidence |
| M56 | Publish before successful checkpoint sync | Operation trace | Publication follows successful sync for that checkpoint |
| M57 | Use product output as independent truth | Answer-workspace provenance audit | Independent artifacts have no product-code/output dependency |
| M58 | Reject every new pair at old h, including identical pairs | 70 | Identical-pair continuation remains accepted |
| M59 | Raise SPLIT_NOT_CHECKED from any pending tail's split reason | 09, 35, 40 | Healthy Sc=W checkpoint has no such label |
| M60 | Choose greatest CLEAN without testing as-of status | 67; unfinished snapshots of 78 | Current remains the greatest OK selector before accepted finish |
| M61 | Let live source override FINAL-without-terminal failure | 68 and disposition variants | RECORDING_FAILED is disposition-independent |
| M62 | Keep exit-boundary counts, facts and last split provisional | 33, 74 | Selected exit closes those finality conditions |
| M63 | Interpret differing-from-any as differing-from-at-least-one | 77 | Membership in the existing pair set is accepted |
| M64 | Retain W or Sc on a refused figure object | 01, 08, 61, 76, 81 | Every refusal has null boundary and cursor |
| M65 | Let final zero counter reopen a stopped latch | 75 | Unrestored later segments remain withheld |
| M66 | Repeat observations inside each window result | 09, 39, 60 | Q schema has no observations; one O object serves all windows |
| M67 | Use CLEAN-only numbering or alternate null key spelling | 18, 46, 79 | Canonical keys use attempt ordinals and literal null |
| M68 | Omit a label for persistent non-loss failure | 47 | CHECKING_ENDED and its reason data remain present |
| M69 | Retain the r2 finished CERTIFICATE_INVALID refusal despite an admitted whole-valid finish | 78, 81, 82, 83 | Finished is FINISHED_OK with full actual figures and the required warning |
| M70 | Collapse malformed fixture output to one scenario-wide answer | 79 | Output multiplicity follows every requested snapshot/window |
| M71 | Omit h as a segmentation boundary | 73 | Segments and clipped pending/final allocations match O1 |
| M72 | Restore a certified triple into a clipped finish window | Generated cuts of 64, 75 | WINDOW_CUT still prevents proportional restoration |
| M73 | Make historical numeric output depend on later prefix metadata | 45, 48, 63, 75, 78, 82 | P18 compares the same selector across prefixes |
| M74 | Share pending state across a changed nonzero store word | 72 | The old fragment closes and the new fragment has its own pending support |
| M75 | Return finished success but omit the warning label or payload | 78, 81, 82, 83, 86, 87 | O carries the closed payload and successful finished Q carries its label |
| M76 | Keep current at an earlier checkpoint after warned finish | 78, 81, 82, 83, 86, 87 | Every O.current_checkpoint resolves to finished independently of windows |
| M77 | Treat terminal without FINAL as sufficient for warned finish | 81, 82, 83 at the pre-FINAL snapshot | Finished remains FINISHED_INVALID and no finished figures or warning payload are emitted |
| M78 | Return the earlier checkpoint figures under a finished status | 78, 81, 82 | Actual envelopes, observations, counts and qualifications use the whole accepted recording |
| M79 | Repair invalidated historical selectors after whole-valid finish | 78, 81, 83 | Historical refusals and their null figure fields persist |
| M80 | Warn for RETROACTIVE_EVIDENCE only | 81, 83; generated other K-reader-reason finishes | Every combined certificate reason has the same finished acceptance and warning rule |
| M81 | Use the latest attempt or witness ordinal for warning identity | 78; generated multiple-fault continuation | Warning names the earliest responsible physical attempt under combined precedence |
| M82 | Leave final-tail warning checkpoint null or rewrite certificate_checkpoint to fill it | 82, 86 | Warning names the compared checkpoint while certificate_checkpoint remains null |
| M83 | Copy a formerly published triple after its actual endpoint arithmetic changed | Generated warned finish with a changed prior triple | O6 independently checks actual endpoint pairs and withholds unsafe restoration |
| M84 | Suppress SNAPSHOT_CONFLICT at a pending segment's start | 77, keys 0/1/1 and 1/1/1 | Split reasons and scheduler reason unions include the start conflict |
| M85 | Short-circuit split reasons after finding a missing end snapshot | 77 | MISSING_SNAPSHOT and SNAPSHOT_CONFLICT accumulate with every applicable as-of reason |
| M86 | Accept unequal point-pair halves by selecting pre0/slp0 | Generated unequal-half point records | As-of admission refuses without changing upstream objects or returning partial figures |
| M87 | Assign a crossing span by end instead of ts | Generated span 100-300 and exit 150 | The ending lifetime retains the span and LIFETIME_STRUCTURE is not bypassed |
| M88 | Let preservation supply the lowest newly selected process-record ordinal even when a direct test fails | 84;85 | Only direct-test ordinals participate in witness selection |
| M89 | Treat a FAILED-only or defective-only container as having no checkpoint attempts | Generated FAILED-only and defective-only finishes with stopped baseline latch | Finished latch policy applies because accepted checkpoint frames exist |
| M90 | Ignore FAILED missing-wake samples or stop latch reconstruction at the as-of history stop | Generated semantically valid FAILED sample followed by finish | Final latch includes the sample and remains stopped |
| M91 | Use K's last usable cursor when no as-of checkpoint was trusted | 80 | Finished split_checked_ns remains null |
| M92 | Skip final-tail comparison after an eligibility stop | Generated trusted checkpoint, eligibility stop and contradictory admitted finish | RETROACTIVE_EVIDENCE and the finished warning remain present |
| M93 | Promote the first eligible store after a raw-only store to lifetime-first | Generated raw-only first kind-1 record and later otherwise anchorable store | Later store cannot use W R15's special first-store anchor |
| M94 | Exclude kind 65 or unsequenced process records from fixture ring targets | Generated explicit targets with those records across DATA blocks | Expanded fixture targets follow physical process-record classification |
| M95 | Treat the warning as a selector refusal ahead of invalid-window validation | 81 with invalid window | O succeeds with warning; Q is INVALID_WINDOW with null figures and no labels |
| M96 | Add null warning fields to every output object | Unwarned scenarios and refused objects | Conditional schema forbids the key outside warned finished O |
| M97 | Use a schema-fault W as a trusted warning time or split boundary | 83; generated short checkpoint body | W is UNTRUSTED or UNAVAILABLE and never enters trusted arithmetic |
| M98 | Require monotonic equality with contradicted live values at finish | 78, 82 | P12's warned branch compares full actual results and does not preserve contradicted values |
| M99 | Give preservation-only failure a causal or positional non-null witness | 69;86;87 | Preservation-only RETROACTIVE_EVIDENCE has witness_record null |
| M100 | Force witness_record null whenever preservation fails | 84;85 | Preservation does not erase simultaneous direct-test witnesses |
| M101 | Treat null witness as absence of retrospective failure | 86;87 | Diagnostic, applicable refusal, persistent history stop and finished warning survive |
| M102 | Select the highest direct ordinal, or the first lifetime's direct ordinal | 88 | Select the lowest direct-test ordinal across all lifetimes |

M55 has a supplied concrete witness. In scenario 69 the new extent has the permitted old hook-4 anchor, so rejecting it solely by the support-start test does not catch the intended mutation. The assertion must establish that the preservation backstop was reached and prevented changes to the earlier final projection.

M38 tests unchanged K behavior through this integration route; it authorizes no K revision. M86 and M93 test the as-of interface's explicit handling, not edits to S or W.

M69 deliberately reverses its r2 mutation: r3's accepted behavior is full finished success with a warning. Omitting that warning is separately tested by M75.

M56 and barrier/power-loss obligations require implementation or machine operation evidence. Byte fixtures cannot prove successful-sync publication or storage persistence.

For each executed mutant retain its identity, build command/result, reached input and assertion, failure output and implementation/evaluator revisions. No r1b, r2 or r3 result credits an r4 mutant as caught.
