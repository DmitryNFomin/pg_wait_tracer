# sites-v1 mutants

These are required broken behaviors, not implementations or expected answers.

A mutant counts as caught only when it builds, reaches its named case, and fails the intended independently frozen assertion. A crash before reaching the case, an unrelated parser failure, an unchanged output, or a diagnostic-only difference does not count.

Compare complete normalized evaluation objects in T1, including their evaluation-key set. Later tiers compare full normalized facts and rows. A changed role, source, pointer classification, route, placement, constant, binding, header fact, sidecar obligation, conflict, or required refusal must be observable independently of totals.

| ID | Deliberate defect | Intended observation |
|---|---|---|
| M01 | Emit one physical row per source instance, duplicating a merged store. | Physical identity and multiplicity comparison. |
| M02 | Keep only one machine store for a compiler-duplicated source instance. | Complete physical site-set comparison. |
| M03 | Treat byte, word, or qword immediate writes as four-byte wait stores. | Decoded-width and unsupported-writer assertion. |
| M04 | Change a nonzero on-store immediate to another event value. | Exact literal-value assertion. |
| M05 | Substitute zero for a nonzero on-store start. | Role/value assertion at the same physical site. |
| M06 | Classify a register-zero write as a start solely because its operand is a register. | End role and retained register-source assertion. |
| M07 | Retain a constant across a join where one predecessor clobbers it, or emit a production probe for the resulting wait_unknown store because placement exists. | Reaching-definition/value-certainty and required-refusal assertions. |
| M08 | Treat `&my_wait_event_info` as the wait-word pointer. | Destination and pointer-versus-word classification. |
| M09 | Retain a spilled pointer after an overlapping byte write. | Destination-proof/refusal assertion. |
| M10 | Preserve a caller-saved pointer through an unconstrained external call. | Destination-proof/refusal assertion. |
| M11 | Swap set and reset using helper names instead of assigned addresses. | Pointer-role assertion. |
| M12 | Omit an inlined reset. | Complete pointer-site inventory assertion. |
| M13 | Probe both a helper assignment and its callers as separate assignments. | Physical assignment-set and call-relationship assertion. |
| M14 | Accept an unsupported pointer source such as `r8`. | Extractor-support refusal assertion. |
| M15 | Accept an independently entered pointer continuation. | Pointer-placement refusal assertion. |
| M16 | Require an emulated instruction for every after-store placement. | Immediate-next fallback assertion. |
| M17 | Select a later instruction despite an earlier eligible emulated instruction. | Ordered-placement assertion, including scenario 21. |
| M18 | Reject an eligible terminating direct call or branch as a probe location. | Terminal-instruction placement assertion. |
| M19 | Ignore an alternate entry between store and probe. | Direct-entry placement assertion. |
| M20 | Ignore bounded jump-table targets. | Table-target placement assertion. |
| M21 | Treat a readable jump-table prefix as a complete bounded table. | Unresolved-function restriction assertion. |
| M22 | Cross a function boundary to obtain a probe instruction. | Same-function/block assertion. |
| M23 | Search past an indirect call for a later NOP. | Call-boundary assertion. |
| M24 | Search across or place the immediate-next probe on a second wait store. | Store-boundary and ownership assertion. |
| M25 | Search past a trap into unreachable instructions. | Trap-boundary assertion. |
| M26 | Accept a branch target inside an instruction as an ordinary boundary. | Decoding-conflict refusal and input-conflict assertions. |
| M27 | Apply unresolved-indirect restrictions only to the local block, excluding cold fragments. | Whole-owning-function restriction assertion. |
| M28 | Add fallthrough from unreachable post-jump padding into the loop head. | Reachable predecessor/site-set assertion. |
| M29 | Emit an on-store register source as a constant, including a proven-zero register. | Supported-on-store-source refusal assertion. |
| M30 | Always use `r15` for latch timeout extraction. | Register assertion on the `rbx` graph. |
| M31 | Always use `rbx`, or infer the register from a platform label. | Register assertion on the `r15` graph. |
| M32 | Select a nearby matching branch mnemonic instead of the actual latch control path. | Control-site identity and path assertion. |
| M33 | Drop a hot store without an `H`, `C`, or `R` inventory record. | Complete primary inventory assertion. |
| M34 | Mark a normal no-syscall file-I/O path covered. | Route-completeness assertion. |
| M35 | Mark an io_uring path covered without its enabled entry/exit hooks. | Hook-set/route assertion. |
| M36 | Apply file-I/O coverage to a non-I/O-class word. | Recorder predicate/route assertion. |
| M37 | Mark the shared read/write end covered when write hooks are disabled. | Every-incoming-path route assertion. |
| M38 | Require a local-word symbol and ignore a complete consistent symbol-free proof. | Header establishment assertion. |
| M39 | Use an initializer without its required relocation in a position-independent image, require a relocation for a fixed-address initializer, or ignore conflicting reset/relocation evidence. | Image-appropriate local-word status, provenance, conflict, and runtime-address assertions. |
| M40 | Accept a table for another executable build-id. | Executable identity blocker/conflict assertion with candidate rows preserved. |
| M41 | Accept debug data for another build-id or let a descriptive status override explicit identities. | Debug identity blocker/conflict and usable-source-evidence assertions. |
| M42 | Accept incorrect probe binding bytes. | Exact binding blocker/conflict assertion with executable-derived binding preserved. |
| M43 | Use virtual addresses as file offsets, apply a wrong uniform subtraction, or ignore disagreement between the two meanings of `load`. | ELF translation, runtime-address and separate load-mismatch assertions. |
| M44 | Qualify a new build from candidates without matching debug coverage. | Permitted-claim and scoped qualification-blocker assertions. |
| M45 | Ignore a missing or empty debug origin instead of reconciling its source relationship. | Coverage-obligation assertion, distinguishing explained empty ranges from unexplained missing origins. |
| M46 | Discard every direct word writer because it bypasses the pointer. | Active direct-writer primary-inventory assertion. |
| M47 | Compare totals only, accepting an exchanged missing and extra row or a changed non-row object field. | Complete normalized comparison assertion. |
| M48 | Accept an unknown kind or named flag through a default parser branch. | Canonical grammar refusal assertion. |
| M49 | Accept duplicate primary identities or omit covered/refused primary rows during serialization. | Round-trip inventory assertion. |
| M50 | Truncate an oversized immediate to 32 bits or accept a missing atstore constant. | Field-range/presence assertion. |
| M51 | Permit truncated bindings, unsupported pointer lengths/registers, or capacity overflow. | Frozen-interface representability assertion. |
| M52 | Report a real-binary tier passing/skipped when a required cache object or hash is absent, including a required supplementary debug file. | Acquisition prerequisite assertion, later T2/T3. |
| M53 | Populate a held-out table using manual register, reset, local-word, covered-set, or latch-address decisions. | Automated held-out qualification assertion, later T4. |
| M54 | Treat a target later in the block as forbidding the immediate successor. | Immediate-next placement assertion on scenario 33. |
| M55 | Treat any NOP mnemonic, POP, or RET as emulated. | Byte-sensitive emulation and ordered-placement assertions on scenario 34 variants. |
| M56 | Treat every memory write as a barrier. | Search and immediate-next assertions on proven-unrelated variants of scenario 35. |
| M57 | Cross a write with an unproven destination or use it as the immediate-next probe. | Barrier and unresolved-writer assertions on scenario 35. |
| M58 | Put an after-store probe on the immediate-successor trap. | Trap prohibition and placement assertion on scenario 36. |
| M59 | Ignore legacy mode bit 128, or map bit 512 to a hook set without pwrite. | Exact named-flag mapping assertion for migration fixtures. |
| M60 | Reject a pointer continuation solely because it is a return, call or jump. | Continuation eligibility assertion on scenarios 08, 29 and 31, and migration fixtures. |
| M61 | Select a later applicable refusal reason, including width before unproven full pointer value in scenario 07. | Exact canonical primary refusal and complete applicable-reason projection. |
| M62 | Emit numeric hexadecimal fields with leading zeros, or strip necessary leading zeros from build-id/byte-string tokens. | Canonical text and exact token-identity assertions. |
| M63 | Enumerate only four-byte direct writes at the exact wait-word address, omitting an overlapping wider write. | Complete direct-writer sidecar assertion on scenario 31. |
| M64 | Merge named variants, omit an evaluation, add a duplicate base, omit a JSON field, accept an unknown vocabulary token, or sort rows lexically instead of numerically by site. | Evaluation-key, object-schema, closed-vocabulary and canonical-order assertions. |
| M65 | Treat an omitted local-word symbol as absent, or erase inherited symbol evidence when debug becomes absent or mismatched. | Scenario 30 local-word evidence and establishment assertions. |
| M66 | Establish a symbol-free local header from reset/storage alone when its required PIE relocation is missing; alternatively discard the independently proven pointer assignment or call the missing relocation a contract ambiguity or an address conflict. | Separate candidate, header status, assignment row, blocker, conflict and ambiguity assertions on scenario 29. |
| M67 | Retain the covered read start while probing the write arm and shared end when only read hooks are enabled; alternatively force all covered arms to use identical route-atom strings when both hook families are enabled. | Whole-family mode and per-store route-atom assertions on scenario 27. |
| M68 | Mark a determined conflict ambiguous; import unrequested whole-build blockers into scoped exercises; leave a kernel-route blocker after complete store fallback; or add missing-origin failure when debug is absent/mismatched. | Exact blocker/conflict/ambiguity projection and scope assertions. |
| M69 | Omit a mandatory sidecar-only writer, additional refusal, helper-call record, unrelated-write witness, unresolved-control record, route-withdrawal cause, or on-store execution obligation. | Exact sidecar-set assertion for the corresponding named scenario. |
| M70 | Replace the derived load with a wrong supplied load, require a common code/data segment delta, or treat a memory-only local object as missing storage or file-backed bytes. | Scenario 30 header, storage, translation and blocker assertions. |
| M71 | Add VALUE_UNPROVEN solely because a wait writer has unsupported width, add an unsupported-register reason to an immediate pointer write, or add an unused on-store-register failure to a covered start. | Exact applicable-refusal sidecar set on scenarios 05, 07 and 24. |
| M72 | Keep rows unchanged while changing a register-zero end to a start, a register source to immediate, or the known-zero role in a refused register-on-store variant. | Mandatory role/source sidecar comparison. |
| M73 | Treat absent or null image type as ET_EXEC and list INITIALIZER. | Scenario 37 image-default and evidence assertions, including absent/null `elf` and absent/null `elf.type`. |
| M74 | Hides INITIALIZER from the evidence list but still uses the initializer to establish the local word. | Scenario 37 reset variants: independent comparison of status and local-word blocker, not evidence alone. |
| M75 | Use typeless initializer bytes to select a candidate when neither symbol nor reset is supplied. | Scenario 37 `no-reset` candidate, status, storage and blocker assertions. |
| M76 | Use a typeless relocation to corroborate or conflict with reset or symbol evidence. | Scenario 39 relocation variants, including disagreeing addends and the symbol-present variant. |
| M77 | Treat disagreeing typeless raw initializer bytes as a local-word conflict. | Scenario 40 symbol-only and symbol-plus-reset assertions. |
| M78 | Infer an image type, runtime address or load from a supplied bias/table load; alternatively suppress segment-derived file offsets or storage solely because the type is absent. | Scenario 38 header fields, mapping blocker and absence of invented local-word conflict. |
| M79 | Assess code mappings only for selected rows and probes, ignoring unselected or unreachable listed instructions. | Scenario 41 `unselected-other-delta` and `unselected-unbacked` load/blocker assertions. |
| M80 | Check only listed instruction bytes or the first probe byte, omitting the complete emitted eight-byte binding range. | Scenario 41 `emitted-binding-unbacked` range and load assertions. |
| M81 | Omit the full supplied binding range from referenced code mapping. | Scenario 41 `supplied-binding-unbacked` range, file-offset and load assertions. |
| M82 | Accept a non-relative relocation at P as the required PIE relocation, or accept a relative relocation at another offset. | Scenario 42 `unsupported-type` and `other-offset` local-word proof and evidence assertions. |
| M83 | Keep using a supported relative record when an unsupported record is also supplied at P. | Scenario 42 `mixed-types` missing-usable-evidence assertion, without inventing an addend conflict. |
| M84 | Interpret a fixed-image initializer’s raw value despite a supplied relocation at P. | Scenario 42 `fixed-with-relocation` compared independently with `fixed-without-relocation`. |
| M85 | Treat repeated equal relative addends as a conflict, or ignore disagreement between supported relative addends. | Scenario 42 `repeated-addend` and `different-addends`, including retained evidence categories. |
| M86 | Add raw file bytes to a relative relocation addend, use the raw value instead, or require raw bytes to be zero/equal to the addend. | Scenario 43 raw-different, raw-equal and raw-zero variants. |
| M87 | Add runtime bias to the relocation-derived VA before retaining the candidate, or add the bias twice to runtime addresses. | Scenario 43 candidate and runtime-address assertions. |
| M88 | Retain STORAGE or established status for a candidate outside supplied memory mappings. | Scenario 44 `outside-memory` and `partial-object` evidence, status and conflict assertions. |
| M89 | Discard a symbol-selected candidate merely because it is unmapped, or report only missing proof instead of the storage conflict. | Scenario 44 retained candidate and specific blocker/conflict assertions. |
| M90 | Treat absent mapping evidence or valid zero-fill storage as an unmapped conflict. | Scenario 44 `without-segments` and `zero-fill-object` controls. |
| M91 | Publish a partial non-null ET_EXEC load with status unproven when some code is unbacked. | Scenario 45 `fixed-partial` and `fixed-none` load assertions. |
| M92 | Remove ET_DYN’s independently selected zero or use unproven status solely because supplied segments leave code unbacked. | Scenario 45 `pie-partial` and `pie-none` image-only assertions. |
| M93 | Establish load after checking only a backed subset, or erase otherwise derived row fragments when backing fails. | Scenario 45 partial/none variants compared with complete controls; row and blocker assertions. |
| M94 | Let incomplete backing hide a known incompatible code delta and return image-only or unproven instead of unrepresentable. | Scenario 45 `pie-nonzero-delta` and `fixed-zero-delta`, including both applicable mapping blockers. |
| M95 | Treat seven file-backed initializer bytes as eight, or use synthetic/default bytes to extend the file extent. | Scenario 45 `initializer-unbacked` initializer evidence, pointer offset and file-range blocker assertions. |
| M96 | Ignore or misparse an accepted address-object symbol, treat its explicit address as the inherited default, or restore the default after explicit null. | Scenario 46 string/object equivalence, object-address conflict, candidate precedence and null-removal assertions. |
| M97 | Drop, duplicate or exchange a population identity while preserving totals. | Exact population identity-set and partition comparison. |
| M98 | Omit an A1 member or its premise ledger entry, or relabel it proven unrelated without evidence. | Population class, exact A1 site set, count and assumption-sidecar comparison. |
| M99 | Seed an address from an arbitrary integer, retain overwritten provenance or propagate a fact outside its justified range. | Root propagation, kill and PC-range assertions. |
| M100 | Lose an established root through a cast, followed spill/reload or location, suppress an unknown-call escape, or omit a stored-root dependency. | Root/effect/escape obligations and full-evidence ROOT_COPIES_STORED identity-set assertions in their applicable tiers. |
| M101 | Lose an interior offset or array-element stride. | Complete object-relative destination-range and overlap comparison. |
| M102 | Invent an index bound, apply A2 to a whole-object writer or report an unapplied A2 as falsified for a known index. | Member eligibility, actual byte-range, premise-site-set and blocker assertions. |
| M103 | Treat one loop/string iteration as the full effect or accept an unestablished count, stride, direction or wraparound bound. | Full-extent and unresolved-extent assertions. |
| M104 | Omit a bulk effect, duplicate its PLT identity, use transfer encoding length as write width or invent a supported bulk recording recipe. | Transfer population, complete extent, primary refusal and sidecar assertions. |
| M105 | Exclude a writer by function name alone or accept a declaration without its resolving source citation or independent machine extent. | Lifecycle admissibility, primary membership and applied-A3 assertions. |
| M106 | Classify a pointer helper from its name or one caller while ignoring another caller. | Assignment identity, assigned-address role and caller-reconciliation assertions. |
| M107 | Cross a census-mode assumed or declaration-dependent data write, or carry a preceding probe on a bulk writer. | Ordered placement and immediate-next/carrier restriction assertions. |
| M108 | Describe the static executable census as enumerating instructions inside libraries, extensions or generated code. | Production scope-report assertion against the contract's executable/effect boundary; runtime unmapped-hit alternatives belong to the watchpoint unit. |
| M111 | Omit startup/linker-stub effects or silently close an undecoded code interval. | Whole-domain population and exact code-obligation assertions. |
| M112 | Omit census when requested, or emit census or census:null when it is unrequested. | Exact evaluation-object key-set assertion. |
| M113 | Emit or suppress an unknown-origin primary refusal under the wrong assessment mode. | Scoped-r4 versus requested-census row, sidecar and blocker assertions. |
| M114 | Omit an external transfer or indirect CALL from D because its data-write effect is unknown or summarized as none. | Transfer population identity and disposition assertions. |
| M115 | Omit a modeled bulk tail JMP or count its dispatch twice. | Originating transfer identity, bulk effect and partition assertions. |
| M117 | Discharge an entry expression without an evaluable entry-covering record, omit a residual absence or treat source-linked unresolved accesses as recovered locations. | Exact absent/reconciled sets and location/root obligations. |
| M118 | Infer a frame proof from RBP alone or from an indexed access without a bound. | Frame site-set, population disposition and placement assertions. |
| M120 | Emit WAIT_EFFECTS_UNPROVEN instead of BULK_WRITE_EFFECT for a recognized memory-operation transfer, or omit WAIT_EFFECTS_UNPROVEN for an unsummarized census transfer. | Exact call-reason sidecar comparison. |

M109, M110, M116 and M119 have no retained static alternative and are moved entirely to later:watchpoint: respectively, invalid watchpoint pass despite unmatched hits/missing controls/loss/gaps/known-site-only discovery; successful skipping of unavailable registers; acceptance of an unexercised A3 writer; and ambiguous REP/tail attribution or guessed pointer state. The unmapped-hit alternative of M108 also moves there; its static scope-report alternative remains above. Exercise each alternative independently. None is marked passing by static T1. Full-evidence/reporting alternatives of M100 and M108 belong to production checks, not invented fields in the synthetic comparison object.

For M48–M51 and M62, the later table checker derives valid fragments from independently frozen T1 answers, then applies the specified single corruption or serialization defect. It must not derive correct rows from product output. Capacity cases repeat independent synthetic identities; duplicate-identity cases deliberately reuse one.

M64’s schema/order mutations and M47’s non-row comparison mutation target the answer interchange/comparator. They require a valid independent baseline object that reaches the intended assertion. They are not satisfied by an unrelated parse failure.

Where a row lists alternative defects, exercise each separately; catching one does not establish that the others were caught. In particular, M55 has separate NOP, POP and RET mutations, M59 has separate latch-bit and hook-bit mutations, and M64–M96 retain separate assertions for their alternatives.

M52 and M53 have later-tier obligations. M59 and migration portions of M39 and M60 require the kept fixtures. They must not be reported passing on the strength of C0 text or T1 alone.

M73–M96 are new r4 obligations. Their scenario references identify intended distinguishing inputs, not executed or passing tests. M74 must leave the evidence list superficially correct while changing the local-word proof result, so evidence-list comparison alone cannot satisfy it.

The settled r5 rules are mandatory. A further ambiguity requires contract clarification and new independent answers before testing the affected behavior; product output cannot select the reading.
