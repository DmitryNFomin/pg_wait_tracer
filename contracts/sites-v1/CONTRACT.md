# sites-v1 — site inventory and table contract

Status: proposed contract increment C0, revision r5. Revision-r4 answers alone do not certify the revised census or runtime qualification. Refs #1007.

This contract defines facts U2 must discover and rules U3 must verify. Route selection, placement implementation, table emission and product code are outside C0. Independent answer-writers receive exactly the isolated packet listed in oracle-v1/TASK-r5.md; CONTRACT.md and PREMISES-r5.md supply its normative rules.

The immediate-next-instruction fallback remains available. The stricter K16/F census is not the placement specification. Revision r5 defines typed writer identities, exhaustive counted dispositions, bulk-transfer effects and independent runtime corroboration. Complete the limited independent answer round specified by this revision before tool implementation.

## 1. Domain and site definitions

### 1.1 Identity and population

The domain is an identified little-endian x86-64 PostgreSQL executable. A physical site is one machine instruction, identified by `(executable build-id, ELF virtual address)`, with its decoded length and exact bytes.

A writer site is a data-writing instruction or an executable CALL or tail JMP representing a summarized write effect. Preserve its executable build-id, transfer VA, exact bytes and decoded length, separately from destination, write extent and callee evidence. Static coverage concerns the identified executable and modeled transfer effects; it does not enumerate instructions inside libc, extensions or generated code.

A site address is not a probe address, a file offset, or a relocated runtime address.

Compiler-duplicated instructions are separate sites. Several source instances may share one physical instruction. Both relations must survive qualification; neither source-instance counts nor instruction counts alone prove completeness.

The inventory includes:

- All proven stores through `my_wait_event_info`.
- All proven assignments to `my_wait_event_info`.
- The three latch control instructions when latch stores use kernel coverage.
- Suspected members whose destination, value, decoding, or support cannot be established.
- Direct writers that are inventory members under §1.7.

Separately report overlapping scalar, vector, atomic, loop, repeated and summarized-transfer writes reached through §1.8’s roots; §1.7 decides primary-row membership.

The inventory is static. A store that has not executed in a test remains a site. A candidate writer that one analysis reports and another drops is explained or kept as refused.

### 1.2 Wait-word stores

Let `P` denote the address of the 64-bit variable `my_wait_event_info`. Loading eight bytes from `P` obtains a wait-word address `W`. Taking the address of `P` does not obtain `W`.

A supported wait-word store writes exactly four bytes at `W`, using a decoded x86 `MOV` with an immediate or 32-bit register source. Destination identity must hold on every reachable incoming path.

Evidence may follow pointer loads, copies, spills, reloads, and joins. It must distinguish:

- The address of the pointer variable.
- The pointer value loaded from that variable.
- An unrelated address.
- An address that might, but need not, be the wait-word address.

A byte, word, or eight-byte write through `W` is an unsupported writer, not a four-byte store after masking its operand. Other write instructions require an explicit supported semantic definition; matching a memory operand alone is insufficient.

| Role | Deciding evidence |
|---|---|
| `wait_end` | The four-byte value written is proven zero on every reachable incoming path. |
| `wait_start` | The value is a proven nonzero wait-event constant, or its register source is traced to the wait-event argument of a wait-start operation. |
| `wait_unknown` | Destination is established, but the available evidence does not establish either role. |

A `wait_unknown` store is refused: `R <site> wait VALUE_UNPROVEN`, whatever placement exists; its independently decidable placement facts are still reported.

For a dynamic wait-event argument, preserve its origin and domain restriction. A source-operation origin is not permission to replace a dynamic value with a guessed constant.

The value source remains separate from the role:

- `immediate`: decoded unsigned 32-bit value.
- `register`: named 32-bit source register, with a proven constant if available and otherwise an explicit unknown or dynamic domain.

A register proven zero is an end and remains a register source. A constant reaching a register must be valid on every reachable predecessor. Calls invalidate affected caller-saved registers. Partial-register writes and overlapping stack writes invalidate affected facts unless their exact effect is established. Establishing an exact partial-write effect does not establish that the resulting pointer still equals its original value.

Unreachable alignment padding supplies no predecessor facts.

`VALUE_UNPROVEN` applies to the value of a supported-width, supported-instruction wait-store candidate, including a candidate with an independently uncertain destination. It is not an additional refusal merely because an unsupported-width write leaves some of the four-byte word unknown. Unsupported-width wait writers have unresolved wait-operation roles; their actual written values and ranges remain evidence.

Refusals are `DECODE_CONFLICT`, `DESTINATION_UNPROVEN`, `UNSUPPORTED_WAIT_WIDTH`, `UNSUPPORTED_WAIT_INSTRUCTION`, `VALUE_UNPROVEN`, and, when on-store recording is required, `UNSUPPORTED_ONSTORE_REGISTER`.

### 1.3 Pointer assignments

A supported pointer-assignment site writes eight bytes to the variable at `P`. Partial writes to that variable remain pointer-class candidates.

| Role | Deciding evidence |
|---|---|
| `pointer_set` | The assigned value is the address of the backend’s shared `PGPROC.wait_event_info` word. |
| `pointer_reset` | The assigned value is the address of the process-local wait word. |

Names such as `ProcKill`, `InitProcess`, or `pgstat_reset_wait_event_storage` are provenance, not classification rules. Classify the destination and assigned address.

`POINTER_VALUE_UNPROVEN` applies whenever the resulting full 64-bit pointer value is not proven to identify either the shared word or the process-local word, including a partial pointer-variable write. Knowing the partial operand does not prove the resulting pointer. Therefore this reason precedes an independently applicable unsupported-width reason.

The process-local identity of a reset target may be established for an individual assignment by its address computation and explicit local-object storage evidence even when the initializer evidence required for header qualification is missing or conflicting. Preserve that site-level classification and separately report the header blocker under §3.2.

An out-of-line helper contributes its actual assignment instruction. Calls to it are recorded as call relationships in the sidecar, not as additional pointer-assignment probes. Each inlined assignment contributes its own physical site.

The supported pointer recipe probes the instruction immediately after the assignment and extracts the assignment’s still-intact source register. The assignment must be a register-to-memory move, have length 1–8 bytes, and have a source extractable as one of:

`di`, `ax`, `cx`, `si`, `dx`

These name the full 64-bit registers `rdi`, `rax`, `rcx`, `rsi`, and `rdx`.

The continuation must be a decoded instruction in the same function fragment, reached only after the assignment. It may be a return, call or jump because the probe fires before it executes. The recipe is forbidden when the continuation is a direct branch or call target, a function entry or a jump-table target, or is itself a wait-word or pointer-variable write. An unresolved indirect jump in the owning function, including cold fragments, prevents proving that condition. A trap cannot carry the probe.

Do not move a pointer probe past an instruction that changes its source register. Do not substitute an on-assignment probe: the supported mechanism observes a completed assignment.

An immediate-to-memory pointer write has `UNSUPPORTED_POINTER_INSTRUCTION`; it does not additionally have `UNSUPPORTED_POINTER_REGISTER`, because it has no register source. A register-source move with an unavailable extractor has `UNSUPPORTED_POINTER_REGISTER`. An assignment encoding longer than eight bytes has `UNSUPPORTED_POINTER_INSTRUCTION`.

Refusals are `DECODE_CONFLICT`, `POINTER_VALUE_UNPROVEN`, `UNSUPPORTED_POINTER_WIDTH`, `UNSUPPORTED_POINTER_INSTRUCTION`, `UNSUPPORTED_POINTER_REGISTER`, and `UNSAFE_POINTER_CONTINUATION`.

### 1.4 Latch control sites

These are control instructions, not wait-word stores:

| Kind | Required control-flow and value evidence |
|---|---|
| `wes1` | The negative-timeout retry branch. At the probe, the signed 64-bit timeout register is negative exactly on its retry edge. |
| `wes2` | The positive-current-timeout retry branch. Positive means another attempt; nonpositive means timeout without a further kernel wait in that iteration. |
| `wes3` | The unconditional branch on the already-set-latch path to the common end path, while the wait word is still set. |

Probes are on these branch instructions, before execution. Finding a `js`, `jg`, or `jmp` mnemonic is insufficient. The sidecar must connect the selected instruction to the wait loop, returned-event paths, timeout recomputation, and end store.

The frozen programs support one timeout register choice per build: `r15` or `rbx`. Derive the choice from actual dataflow at both retry sites. Platform names do not decide it. Incompatible register choices within one table, or another required register, are unrepresentable.

Refusals are `DECODE_CONFLICT`, `LATCH_CONTROL_UNPROVEN`, `LATCH_REGISTER_UNPROVEN`, and `UNSUPPORTED_LATCH_REGISTER`.

### 1.5 Covered stores and connected families

A covered store remains in the inventory and has a `C` row. It has no production store probe because an explicitly identified route supplies its recording behavior.

| Route atom | Required hooks |
|---|---|
| `epoll` | `fentry/__x64_sys_epoll_wait` and `fexit/__x64_sys_epoll_wait` |
| `pread` | Entry and exit hooks for both `__x64_sys_pread64` and `__x64_sys_preadv` |
| `pwrite` | Entry and exit hooks for both `__x64_sys_pwrite64` and `__x64_sys_pwritev` |
| `uring` | `fentry/__x64_sys_io_uring_enter` and `fexit/__x64_sys_io_uring_enter` |

A latch route additionally requires all three qualified latch control sites. A file-I/O route requires the active start word’s class byte to satisfy `(word >> 24) == 0x0a`. The end’s zero operand is not the word to which this class test is applied.

For each covered store, establish the paths connecting starts, calls, retries, and ends; identify actual syscall alternatives behind library calls; and show that the table enables every required hook. “This function does I/O,” a library symbol alone, a hotness estimate, or absence from `H` is not coverage evidence.

Connect a start and an end when a supplied reachable path associates them with the same wait interval. A connected family is a connected component of that start/end relation, including transitive connections through shared stores.

Every store in a connected family must use the same production recording mode: complete kernel coverage, or store probes. Kernel mode may use different route atoms on different arms; each shared store names the union required by its associated paths.

When kernel coverage is requested and complete for the entire family, choose kernel mode. If any associated path lacks required hooks, has an ordinary uncovered no-syscall return, fails the event-class test, or lacks required latch controls, withdraw kernel mode for the entire family and apply store-probe placement to every member. A member whose store recipe is unsupported receives `R`; supported members retain their `H` rows, and the required refusal blocks qualification.

Do not retain a covered read start beside a probed write start and probed shared end. In particular, a read/write family with write hooks disabled uses store-probe mode for both starts and their shared end. Latch-control `H` rows are additional control probes and do not violate the family’s kernel recording mode.

The following owner limits remain explicit:

- Kernel-covered duration is the kernel-call interval.
- Latch paths without a kernel wait use the specified point-event mechanism.
- Abnormal termination between a covered start store and its kernel entry has the declared decision-C limitation.
- Read failure means unknown word and an explicit failure record, not a reused word.
- Missing kernel exit does not fabricate a completed duration.

These limits do not authorize omitting ordinary paths or arbitrary stores.

### 1.6 Refused sites

A refused site retains its address, known role or candidate class, reason code, and evidence. Refusal is distinct from kernel coverage and from a proven unrelated instruction.

A required refused site blocks qualification. Unknown function boundaries, missing source relationships, unresolved writers, conflicting decoding, unsupported extraction, and contradictory identity cannot become successful empty inventories.

Every decoded write receives a disposition. Proven disjointness, exclusion under a printed premise, and unresolved rooted effects are distinct. Missing root provenance does not permit omission.

### 1.7 Direct writers

An overlapping direct writer whose destination is established to be undesignated throughout its effect, by machine evidence or an admissible declared lifecycle premise under §1.8, is OTHER_WORD_ONLY and sidecar-only. Record which basis applies; apply this exclusion before width or instruction support checks.

Other direct candidates are required inventory members. After decoding conflicts are assessed, a direct-word candidate with unestablished rooted overlap receives only `DIRECT_OVERLAP_UNPROVEN`, and one with established overlap but unestablished designation receives only `DIRECT_WRITER_UNPROVEN`; either has role `UNRESOLVED` and source determined by its operand, with `NOT_APPLICABLE` for string and bulk writers. Width, instruction and value refusals become applicable only after overlap and designation are established. Then scalar writers follow the ordinary support/value rules, while a REP string writer or summarized bulk CALL/tail JMP receives `UNSUPPORTED_WAIT_INSTRUCTION`. A transfer's encoding length is never its write width. An unknown transfer with rooted parameters but no established write destination follows §7.4's effect/escape rule and receives no primary row solely for that transfer.

Supported-width direct writers remain subject to instruction, value, placement, binding, and refusal rules. An unknown value is not exempt from §1.2, and a register source is not an on-store extraction capability.

Enumerate overlapping writes by their entire byte range, not only an exact destination offset or four-byte width. Preserve the instruction, overlap, pointer/lifecycle relationship, and reason for including or excluding its primary row.

Establish the union of destination bytes over every loop/string iteration, including count, stride, direction and wraparound. For bulk transfers establish destination and length at the boundary, resolve operation and PLT/wrapper relationships, and account for all effects. Unknown rooted extent or an unfollowed escape remains blocking.

The located pgstat_report_activity writer targets the designated word and is an inventory member. The located InitProcess initialization writer has the declared premise that pointer and recorder still designate the local word; it is sidecar-only before width checks. Census mode records this declaration under §1.8 and requires machine overlap evidence and later runtime exercise; it does not demand an additional whole-program proof.

### 1.8 Typed census and counted premises

R1 is the eight-byte my_wait_event_info variable and its address-taking uses. R2 comprises values loaded from R1 and independently established local/shared wait-word objects. R3 comprises typed PGPROC objects/bases from matching variable and parameter locations, aggregate members, MyProc/allProcs seeds, allocation relationships and array arithmetic using matching sizes and offsets.

Use an independent may-analysis over every executable region, including startup, cold fragments and linker stubs, without helper-range or first-enumerator filtering. Preserve roots and offsets through copies, casts, followed spills/reloads, joins, aggregate loads, analyzed calls and returns. An arbitrary integer constant is not an address seed; require independently established address use/storage. Overwrites kill obsolete facts; losing equality must not erase a still-possible rooted alias. Non-stack storage of a rooted pointer follows the explicit ROOT_COPIES_STORED boundary below; this boundary never permits discarding an already established root at a later access.

After the required seed/location search, an address has root provenance iff may-analysis reaches it from R1–R3. Unless a disjointness proof applies, an address with no root fact—including an argument, call result or heap load of unseen origin—is ASSUMED_UNTYPED. A known root with unestablished offset, extent or lifecycle is UNRESOLVED. A rooted value passed to an unknown or unsummarized transfer creates one `escape:<site>` obligation as well as its effect obligation. A rooted value stored to non-stack memory other than the pointer variable creates no escape obligation merely because it was stored: classify that store by its own destination, retain its identity and copied-root evidence in the full sidecar, and print `ROOT_COPIES_STORED n=<count>` with its exact unique site set as an A1 dependency. Follow recoverable reloads; a later reload through an untyped path that cannot be linked back to a root is covered only by A1, whose first clause assumes that such a path never writes the protected bytes. An observed contrary write falsifies A1 and withdraws completeness. Unsupported propagation of an already known root remains blocking.

For an otherwise unrooted write whose entire destination is a fixed address range, synthetic disjointness is established iff every supplied object's base resolves to a fixed address and the complete range misses P, the local word and every supplied object; otherwise it is ASSUMED_UNTYPED. The synthetic object list is complete. In production, a fixed-range proof must place the whole range in the executable's own data storage and prove it disjoint from P, the local word and any identified static PGPROC storage; a numeric address alone supplies no such proof.

D contains unique executable instruction identities with explicit data writes, implicit string-data writes, summarized write effects, every direct transfer to external code, and every indirect call. Resolve PLT dispatch when identifying external transfers. Include each instruction once regardless of operands, iterations, targets or discovery paths; a PLT relationship must not duplicate the originating site. Unmodeled transfer effects are UNRESOLVED when rooted, otherwise ASSUMED_UNTYPED. Proven effect summaries may establish disjointness.

PUSH/CALL stack effects appear once in implicit_stack_sites and frame.sites and do not themselves create D members; an external direct transfer or indirect CALL nevertheless belongs to D once for its separately enumerated transfer effect, even when a `none` summary makes that effect PROVEN_UNRELATED. An internal direct CALL with no independently summarized write effect contributes only its stack site, while writes in its listed callee are counted at their own instructions. An indirect JMP used only as dispatch by listed transfers, with resolved supplied targets and no address in `entries`, is not another population member; a separately entered dispatch means its instruction address is in `entries` and its external effect is counted there. Preserve code obligations for undecoded regions and unfollowed possible external transfers.

Each D member has exactly one class: POINTER_WRITE, WAIT_POINTER_WRITE, ACTIVE_WORD, OTHER_WORD_ONLY, PROVEN_UNRELATED, ASSUMED_IN_BOUNDS, ASSUMED_UNTYPED or UNRESOLVED. These respectively identify R1 writes, R2 writes, designated direct-word writes, lifecycle-excluded direct-word writes, disjoint writes, A2 exclusions, A1 exclusions and unresolved effects. Account for all effects before classification; incompatible relevant destinations or an unexplained additional effect make the instruction UNRESOLVED. Require exact identity-set equality and `|D| = sum(class_counts)`.

A1_NO_STRAY_OR_TYPE_PUNNED_WRITE: Assume that the eight bytes of the pointer variable, an identified local wait word, and the four bytes of the wait_event_info member of any PGPROC are written only through addresses the census derives from R1–R3: no wild, stale, out-of-bounds, corrupted-stack, integer-reconstructed or type-punned address, and no pointer whose declared type designates another object or another PGPROC member, reaches those bytes.

Apply A1 only after required root search, explicit residual-location accounting and escape analysis. Print exact text, count and affected-site set, including zero. A demonstrated forbidden overlap falsifies A1; missing analysis of a known root is an obligation, not an A1 exclusion.

A2_MEMBER_ARRAY_BOUNDS: Assume an access established to address an array member of a particular PGPROC stays within that member's matching DWARF byte bounds when machine evidence does not establish its index bound. ASSUMED_IN_BOUNDS requires that entire member to miss the wait word. Unknown member identity and whole-object writes are ineligible. An access whose index machine evidence establishes is classified by its actual byte range, applies no A2 and raises no ASSUMPTION_FALSIFIED merely for exceeding the member; contradiction of an actually applied A2 premise does raise that blocker.

FRAME_STACK: Assume RSP designates the current thread’s stack, disjoint from the pointer variable and wait-word storage. Under this printed premise, stores at established constant offsets within the function’s own frame and the stack effects of PUSH/CALL are PROVEN_UNRELATED and are not placement barriers. RBP requires a demonstrated frame relationship; indexed or unestablished frame extents do not receive this rule. Print the frame-site count/set separately, including separately enumerated implicit stack sites.

A3_DECLARED_LIFECYCLE, instantiated separately per site: During this writer's entire effect, no live backend's wait-event pointer and no recorder designate any wait word in its destination range. Each declaration identifies the build/site, object/allocation, lifecycle phase and matching source citation. The tool must prove destination identity and full extent independently. Print each instantiated declaration as its own counted line and retain its machine witnesses. A fresh qualification run must exercise every applied machine writer on an independently watched affected word while the observed live-pointer streams designate other words; an eligible minor build may instead meet this prerequisite through the declaration-bearing W mapping in its §3.4 reuse certificate.

Maintain reviewed lifecycle declarations in a versioned declarations file keyed by qualified source function, declared object/allocation and lifecycle phase, with normalized token hashes of the declared write statement, its ordering anchor statement when one is named, and its citation anchor; neither machine addresses nor a function-body hash is a declaration key. PREMISES-r5.md defines the closed record and token normalization.

For each build, automatically match those declarations to the prepared matching source and then, through matching debug locations and source-instance relationships, to every corresponding machine writer, generating build-specific sites and exact source citations while independently proving destination identity and full write extent.

Versioned source-keyed reconciliation records for residual absent locations live in the same declarations file, keyed by qualified source function and variable name and matched automatically to each build's matching source, debug records and machine accesses. Generate build-specific Reconciliation records and retain their matching evidence; an unmatched or ambiguous residual refuses completion instead of requesting routine per-build annotation.

Names, zero pid values and address order alone establish no lifecycle exclusion. A declaration without its source citation or machine extent is inadmissible; contradiction falsifies it. A1/A2 cannot exclude known whole-object overlaps. Admissible A3 permits static completion under declared premises while runtime corroboration remains pending; qualification requires either the fresh-run exercise or the eligible reuse certificate specified in §3.4.

Relative to the last qualified build of the same PostgreSQL major and distributor, a missing or ambiguous declaration/reconciliation match, changed declared statement or anchor, changed set of source functions containing pointer assignments, newly discovered whole-object writer or newly discovered typed overlap causes a nonzero automated refusal naming the affected identities and evidence. Other edits to a declaring function are logged and do not refuse. Human maintenance is required only after a named refusal or failed required check; source-line movement, new inlined instances of an unchanged wait-pointer operation and changed counts of assumed/frame/unrelated writes are not refusal triggers.

Print every premise and its exact affected identities, including zero counts; separately count root, location, escape, code and effect obligations. `complete_under_model=true` requires an exact partition and no unresolved static census obligation. Complete classification also requires source, pointer-role, latch, route and reconciliation closure. Runtime qualification is separate.

Every build runs the complete static census, classification, source reconciliation, declaration matching, premise counting and writer-set comparison automatically inside the existing less-than-24-hour package-to-table job, without a routine human approval or annotation step.

## 2. Placement rule

The handover’s section 2.4 states:

> Placement rule: an after-store probe is allowed only on an instruction in the same basic block as the store with no call, branch or trap between them; the block's terminating call or branch may itself carry the probe, since the probe fires before it executes. Otherwise the probe goes ON the store with the value from the table (immediate or register). Jump-table targets count as targets; a function with an unresolved indirect jump is treated conservatively.

For this increment, the three ordered outcomes are:

1. An eligible emulated same-block instruction.
2. Else the instruction directly after the store, when it is neither an independent entry nor an inventory-write barrier and is not a trap.
3. Else on the store with the table constant.

The supported recorder cannot extract a register-valued on-store operand. Such a required placement is refused; the handover’s parenthetical “or register” is not an implemented capability of this contract.

### 2.1 Same-block search

Search forward from the end of the store along contiguous instruction boundaries. Choose the first eligible emulated instruction. There is no arbitrary twelve-instruction limit.

The frozen emulation classes are:

- The one-byte `90` NOP.
- Register PUSH encoded by `50`–`57`, optionally preceded by `41`.
- Direct relative CALL encoded by `e8`.
- Direct relative JMP encoded by `e9` or `eb`.
- Direct conditional jumps encoded by `70`–`7f`, or `0f 80`–`0f 8f`.

This is a byte-sensitive list. A different NOP encoding, POP, RET, indirect CALL, or indirect JMP is not made emulated by a similar mnemonic.

Every instruction after the store through the candidate, inclusive, must lack an independent entry. Function entries, direct branch targets, direct call targets, and all bounded jump-table targets count. A target at the original store is allowed.

Stop before crossing:

- A call, branch, return, trap, or other control-transfer boundary.
- An inventory write or unresolved relevant write is a barrier. In census mode, A1/A2 data-write exclusions and declaration-dependent lifecycle exclusions also remain barriers. Proven-disjoint writes, FRAME_STACK writes and machine-proven OTHER_WORD_ONLY writes may be crossed. Bulk-writer CALLs/tail JMPs are always barriers and cannot carry a preceding probe. Implicit CALL stack traffic alone is not a barrier.
- A function-fragment boundary.
- A gap or undecoded instruction.
- An independent entry.

An eligible terminating direct call or branch can itself carry the probe. Do not continue beyond it.

The terminating-transfer carrier permission excludes modeled bulk writers and census-mode assumed/unresolved write effects, even when encoded by e8/e9/eb or excluded under A3. This also applies to immediate-next and pointer-continuation selection. Ordinary scoped r4 calls retain their existing carrier behavior.

A target inside an instruction is a decoding conflict, not a harmless block boundary. Refuse qualification of the affected decoding region. Preserve conditional facts from the supplied decode without certifying that decode.

An unresolved indirect jump, or a jump table whose full extent and index bound are not established, forbids after-store placement throughout the owning function and its cold fragments. Enumerated targets still count even when the table’s extent is incomplete.

### 2.2 Immediate-next fallback

If no eligible emulated instruction exists, consider only the instruction whose address equals `store_address + decoded_store_length`.

It need not be emulated. It must be decoded in the same block, have no independent entry and pass §2.1’s write-barrier/carrier rules; a proven-disjoint memory write remains eligible. The unresolved-function restriction still applies. It may be a return, indirect call or indirect jump. It may not be a trap (`ud2`, `int3`, `hlt`, `int`); then the choice is on-store.

Do not search for a different non-emulated instruction. Do not let a later target retroactively invalidate a safe immediate successor that precedes that target.

### 2.3 On-store fallback

When both after-store choices are forbidden, use the store itself only if:

- Its destination and semantic identity are established.
- It is a supported four-byte immediate store.
- Its decoded unsigned 32-bit immediate is preserved exactly.
- The site is an instruction boundary with valid byte binding.

The table constant is the impending value, not the memory value before execution. Zero is valid for an end; it is not a substitute for an unknown start value.

A register source, including a register proven constant, is not exported as an on-store recipe. Report `UNSUPPORTED_ONSTORE_REGISTER`.

A pre-execution observation does not prove the store completed. Store-authenticity execution evidence is a separate qualification obligation. A hot on-store site is retained and measured; cost alone does not permit omission.

## 3. Evidence and qualification

### 3.1 With and without debug information

Without debug information, a tool may report byte-backed candidate stores, pointer assignments, values, and control flow, with scope and uncertainty stated.

It may not claim complete inline-call coverage, complete pointer-writer coverage, or qualification of a newly encountered build.

New qualification requires:

- Identified executable bytes and a matching build-id.
- Matching debug information, including required supplementary files.
- Proven instruction and function boundaries.
- Bidirectional reconciliation of wait-helper source instances and physical stores.
- Enumeration and classification of pointer assignments, including inlines.
- Explicit treatment of empty ranges, missing DIEs, moved stores, and shared or duplicated stores.
- Complete route and placement evidence for required sites.
- Supported table fields and bindings.
- Resolution of relevant direct-writer obligations.

Qualification additionally requires the complete typed census and premise ledger, pinned matching source evidence, and independent hardware write-watchpoint corroboration under §3.4. Require a fresh run for each newly qualified PostgreSQL major and kernel identity, and thereafter when the writer set changes or equivalence to the exercised set cannot be established; an eligible minor build may instead use the §3.4 reuse certificate.

A missing DIE is an obligation to explain with independent source, line, and machine evidence, not automatically proof of a missing store or permission to ignore one. Proximity alone is not a mapping.

Evaluate PC-scoped DWARF locations with location/value semantics, including register-relative offsets, frame-base/CFA, dereferences, arithmetic, entry values and pieces. Discharge an entry-value range iff the same variable has an evaluable location covering function entry; propagate that entry value rather than substituting the current register. DW_AT_const_value needs no location. NULL supplies no nonnull root.

Print `R3_LOCATION_ABSENT n=<count>` with exact DIE/range identities for residual absent/unrecoverable locations. Reconcile each against matching source and machine accesses; explained residual absence remains visible as an A1 dependency, while unexplained relevant access or unsupported known-root propagation blocks completion.

An already qualified, exactly identified table may be used on a customer host without debug data or a disassembler. An unknown build-id or mismatched table must be refused.

Explicit executable/debug identities determine whether supplied debug relationships are usable. A descriptive `debug.status` cannot override those identities. When debug is absent or mismatched, do not additionally report a missing-origin defect merely because the unusable debug cannot supply an origin.

### 3.2 Header facts

Derive the pointer variable address from matching ELF/debug evidence and its uses.

Distinguish a local-word candidate address from an established local-word header fact.

A supplied local-word symbol, including the default synthetic symbol in §6, establishes the address unless usable initializer, relocation, reset, or storage evidence conflicts with it. Absence of a reset instruction in a scoped graph does not invalidate supplied symbol evidence.

Without a local-word symbol, establishing the header address requires all of: a usable pointer initializer, its required relocation in a position-independent image, an independently proven reset assignment to that address, and process-local target-object storage evidence, with all addresses consistent.

Initializer interpretation requires an explicitly supplied image type. A graph with no supplied image type has no usable initializer or applicable relocation, even when initializer bytes or relocation records are present. Those uninterpreted inputs neither corroborate nor conflict with symbol, reset, or storage evidence. They cannot select a candidate or complete a symbol-free proof.

For initializer interpretation, all eight bytes at `P` must be available. When nonempty segment mappings are supplied, the entire eight-byte range must also be file-backed. With no segment evidence, the synthetic bytes may support the scoped image-appropriate initializer derivation; this does not prove file offsets or whole-build mapping.

In a position-independent image (`ET_DYN`), the supported initializer relocation is `R_X86_64_RELATIVE` with virtual offset exactly `P` and an explicit addend. These fixture records use an explicit addend: each supported record supplies the local-word VA from its addend alone. The raw eight-byte value is replaced, not added to the addend, and need not be zero or equal to the addend. Runtime bias is applied only when deriving a runtime address.

A relocation at another offset does not relocate the initializer. If no supported record at `P` is supplied, the initializer is unusable. If any record at `P` has another type, interpretation of the initializer as a whole is unsupported: neither the raw bytes nor any records at that offset supply `INITIALIZER` or `RELOCATION` evidence. This includes a mixture of supported and unsupported types. Unsupported interpretation is missing usable evidence, not by itself an address conflict; do not use an unsupported record’s addend to create or resolve a conflict.

When all records at `P` have the supported type, repeated equal addends supply the same evidence once. Different addends supply conflicting interpreted identities; retain the `INITIALIZER` and `RELOCATION` categories and report the local-word evidence conflict. No unique initializer-derived candidate exists in that case, although the symbol or reset candidate takes precedence as specified below.

A missing or unsupported required relocation leaves the symbol-free derivation unproven, even when reset code and object storage agree. This is the fail-closed rule; do not infer a missing relocation or an unlisted startup assignment.

In a fixed-address image (`ET_EXEC`), with no relocation record at `P`, the available file initializer’s unsigned little-endian value is the address and requires no relocation. A supplied relocation of any type at `P` makes this raw-value interpretation unavailable; this contract supplies no fixed-image relocation interpretation. Such a record does not earn `RELOCATION` and does not by itself create a local-word address conflict.

A candidate may be retained before the full symbol-free proof is complete. Select its address from the supplied symbol first; otherwise from a proven reset target with local-object evidence; otherwise from a usable initializer whose target has local-object evidence. If the selected source category supplies different addresses, retain no unique candidate. A helper name alone supplies neither a candidate nor proof.

Conflicting usable initializer, relocation, reset, symbol, or storage evidence blocks header qualification. A missing relocation is missing evidence, not by itself a conflict with reset code: an unrelocated null initializer and a later nonnull reset can coexist. This contract does not invent a startup-lifecycle assertion.

Defaults apply before variant changes. In particular, omission of `local_word_symbol` inherits the symbol at `4000`; only explicit null removes it. Scenario 30 therefore has inherited symbol evidence, corroborated by its fixed-image initializer. Its candidate is not an initializer-only inference.

Translate an ELF virtual address through its containing `PT_LOAD` segment:

`file_offset = p_offset + virtual_address - p_vaddr`

Apply runtime load bias separately. Validate an entire requested file-read range against file-backed segment bounds. Segment translation and storage classification do not require an image type; an unknown image type does not erase supplied segment evidence.

For the retained four-byte local-word candidate, a nonempty supplied segment list is the mapping evidence. A wholly file-backed object has storage kind `file`; an object wholly within a segment’s memory extent but not wholly file-backed has kind `zero-fill`. If no supplied segment contains the entire four-byte object in memory, its kind is `unmapped`. Without a candidate or without segment evidence, its kind is `unknown`.

A local object within `p_memsz` but beyond `p_filesz` may be valid zero-initialized storage. It is not readable file data. Such storage does not invalidate a separately file-backed pointer initializer or code binding.

An `unmapped` retained candidate is a storage contradiction, including when a synthetic default supplied the symbol or local-object fact. Retain the candidate address, omit `STORAGE`, set local-word status to `conflicting`, and report `LOCAL_WORD_EVIDENCE_CONFLICT`; a requested local-word check adds `LOCAL_WORD_CONFLICT`. Other usable evidence categories remain listed. Storage kind `unknown` is absence of mapping evidence, not that contradiction: independent synthetic local-object evidence may still earn `STORAGE`.

The frozen loader uses `virtual_address - load` for code bindings and uprobe offsets. A recipe is representable only when that expression agrees with ELF segment translation at every referenced code range. For a synthetic graph, the referenced code ranges are the union of:

- The complete byte range of every listed instruction, including unselected instructions, unreachable instructions, and instructions belonging to covered or refused sites.
- Every eight-byte binding range of the resulting `H` and `O` rows.
- The assignment and decoded immediate-continuation ranges used by resulting `P` rows.
- The eight-byte range beginning at a supplied `binding_input.probe`.

Thus mapping scope is not restricted to instructions selected as production probes. Unlisted function-range padding and external targets named only by summaries do not add code-read ranges. Different data-segment deltas do not violate this code-range requirement. Nonuniform referenced code mappings cannot be repaired by redefining `load`.

The loader also reads `load = 0` as position-independent addressing and any other value as fixed addressing. Both meanings must agree with the image.

Derive the appropriate `load` independently of a supplied `elf.table_load`. A wrong supplied value is a recipe defect; it does not erase the independently derivable correct value. Image type alone may determine a candidate selection value without proving code-offset compatibility.

Use the deltas `p_vaddr - p_offset` established for wholly file-backed referenced code ranges. Different such deltas prove unrepresentability. A nonzero such delta in `ET_DYN`, or a zero such delta in `ET_EXEC`, also proves unrepresentability. These positive contradictions take precedence over incomplete backing elsewhere. The derived load is then null with status `unrepresentable`.

Otherwise, derive load as follows:

- Without a supplied image type, the value is null and status is `unproven`. Neither segment deltas, runtime bias, nor a supplied table load chooses the image type.
- For `ET_DYN`, the independently selected value is zero. Its status is `established` only when segment evidence establishes file backing and zero delta for every referenced code range. Otherwise its status is `image-only`, including when segments are supplied but some or all referenced code is not file-backed.
- For `ET_EXEC`, a value is established only when all referenced code ranges are file-backed and establish one common nonzero delta. Otherwise the value is null and status is `unproven`, including when a proper subset of the ranges supplies a common nonzero delta.

Listed instruction bytes and synthetic binding bytes remain available for the scoped row derivation when a segment assessment fails. Preserve those derived row fragments and report the mapping blocker; their presence does not certify a file read or permit attachment.

### 3.3 Sidecar qualification report

Witnesses belong in a sidecar keyed by executable build-id and the SHA-256 of exact table bytes. The table is the sole executable recipe.

The full qualification sidecar contains:

- Executable/debug/package identities and hashes, including required supplementary debug files.
- Header-address derivations and ELF segment translations.
- For each site: instruction bytes, length, destination proof, semantic role, and value source.
- Pointer assignment evidence, helper call relationships, and inline relationships.
- Source-instance correspondence, including shared and duplicated stores.
- Function extents, reachable predecessor facts, branch targets, jump-table bounds, and unresolved edges.
- Each placement choice and reasons earlier choices were unavailable.
- Each covered store’s complete hook/path evidence.
- Every refusal and unresolved qualification obligation.
- Every overlapping direct writer and its pointer/lifecycle relationship, including writers with no primary rows.
- Migration differences, with evidence and the authorizing clause.
- The `copy_file` tail-dispatch evidence required by §4.4.
- Static qualification separately from executed-site evidence.

The full sidecar contains the partition, premises, residual locations, object/range witnesses and raw runtime artifacts. Static analysis binds executable/debug/source hashes and analysis revision; final qualification also binds the exact table SHA-256.

Only after the applicable static and runtime prerequisites pass, print: “This inventory is complete through the wait-event pointer and tracked PGPROC accesses in the identified postgres executable, conditional on the printed no-stray/type-punning premise covering N further writes, member-bounds premise covering B writes, frame premise covering F sites and lifecycle declarations covering L sites. A1 additionally depends on C stored-root-copy sites and R reconciled residual locations. Loaded-library instructions are not statically enumerated; runtime corroboration covers exercised paths or the explicitly identified source/effect equivalence classes of a reuse certificate.” Substitute measured counts and identify which runtime basis applies.

A report with unresolved required obligations cannot authorize attachment. This contract does not prescribe the full production sidecar serialization. Section 7 defines the mandatory comparison projection for synthetic hand answers; the surrounding hand derivation preserves detailed witnesses.

### 3.4 Independent watchpoint corroboration and reuse

Require a fresh independent watchpoint run for each newly qualified PostgreSQL major and kernel identity, and thereafter whenever W changes or its equivalence to the exercised W cannot be established. In each fresh run, independently watch the local four-byte wait word and selected shared PGPROC words through startup, installation, waits, reset and teardown. Include prepared-transaction slots and newly allocated startup slots, and every process able to write them. Exercise backend creation/exit, ordinary waits, PREPARE/completion and the track_activities activity clear. Eligible minor builds use the certificate below instead of another full run.

A qualification kernel identity is the distributor kernel release line plus the versioned breakpoint collection/interpretation mechanism. Preserve the exact kernel build-id, image hash and configuration hash as run evidence. An errata kernel within the same release line requires only automated register-smoke, same-value and inheritance controls on that kernel; failure invalidates reuse. A changed release line or mechanism requires a fresh full run. A PostgreSQL minor update on an unchanged kernel/mechanism requires no kernel controls merely because PostgreSQL changed.

W is the set of tuples `(class, abstract_origin, outer_function, object_range, effect, declaration)` for POINTER_WRITE, WAIT_POINTER_WRITE, ACTIVE_WORD and OTHER_WORD_ONLY population members and modeled bulk transfers with a rooted destination that are not proven unrelated. `abstract_origin` is the qualified source function owning the source operation before inlining; `outer_function` is null for WAIT_POINTER_WRITE and otherwise the qualified outermost containing source function. `object_range` is the source object/allocation or containing type/member identity and its byte range; `effect` contains the scalar width or normalized full iteration/transfer extent and operation; `declaration` is its declaration id or null. Equal tuples collapse as a set. Two statically complete builds of the same major and distributor are writer-equivalent iff their W sets are equal and all referenced declarations/reconciliation records still match. Assumed, frame, root-copy and proven-unrelated site sets are printed but are not W components. Addresses, registers, machine multiplicity, build-id and line numbers do not participate. Missing source identity or an unnormalizable relevant effect makes equivalence unestablished, never guessed.

A minor-release build with writer equivalence, valid declaration/reconciliation matches and unchanged qualification kernel/mechanism automatically reuses the recorded watchpoint corroboration. A changed or unestablished W, changed pointer-assigning source-function set, newly discovered direct overlap or whole-object writer requires a fresh full run before qualification. Changed statement/anchor or reconciliation evidence first requires resolving the named static refusal; after resolution, a full run is required only if those runtime triggers fire. New machine instances of an unchanged W tuple do not by themselves require another run.

Disable address randomisation for qualification runs and perform a learning run using matching symbols/types and allocation observation, without consulting the inventory’s writer list. Record local/pointer addresses and shared allocation/slot addresses; verify identical mappings and allocation layout on each measurement run. Arm watches before the relevant clearing operations; a changed layout invalidates the run.

Use hardware write breakpoints at period 1, for example `perf record -e mem:0xADDR/4:w -c 1 -- <controlled-launch>`, with inherited observation, timestamps, pid/tid, sampled user registers and user-stack bytes configured and verified. Install the complete event set before the controlled workload. Rate-limit workloads until required windows contain zero lost records, zero throttling/multiplexing gaps and no unwatched writer process.

Watch the eight-byte pointer variable too. Establish its initial value independently, inherit state at fork, and reconstruct each pointer update from the recovered writing instruction and sampled operands/registers. Order these updates per process lifetime to derive pointer values at word hits; do not pretend perf sampled arbitrary memory. Missing or ambiguous pointer reconstruction makes lifecycle exercise incomplete.

One debug register covers one watched address in each inheriting process; a shared word at the same virtual address does not consume one register per backend. Budget four registers: pointer variable, local word and two shared slots. Use separate complete runs for further slots, validating addresses and fork coverage each time; report actual capacity and windows.

Candidates are a REP string instruction at the reported PC and the validated instruction ending there. Reconstruct the written byte range, accounting for post-instruction register changes and REP progress; require exactly one candidate covering the watched bytes. Ambiguous or late samples are unmapped, never resolved by arbitrary subtraction.

For a library writer, use the sampled stack’s return address and the executable CALL ending there, with validated wrapper/PLT relationships. A tail JMP leaves no caller return address: require independently captured transfer/branch evidence connecting that JMP to the hit, or report an unmapped writer. A library symbol or guessed caller is insufficient.

Required for pass: machine/kernel and image identities, observation windows/process lifetimes, watched object/address/lifetime, timestamp, raw PC, sufficient registers/stack evidence, recovered writer/range, derived pointer state and justified inventory/sidecar mapping. Capture at least 16 user-stack bytes and enlarge when attribution needs more. Record old/new data values and richer call chains when available; these optional values cannot replace required identity/range evidence.

Require every workload phase, a same-value-write control, complete loss-free windows, every applied A3 site exercised on an undesignated watched word, and a justified mapping for every hit. A forbidden overlap falsifies its premise; an unmatched hit falsifies the inventory. Clean runs corroborate exercised paths only and remove no static assumption. Known-site uprobes are not the independent discovery check.

Reuse produces an auditable certificate binding the old run artifacts, both W sets and their equality, the physical-site-to-W mapping for each build, valid declaration/reconciliation matches, kernel/mechanism identity, any required errata controls, and the new executable/debug/source/table hashes. Every new A3 instance must map to a declaration-bearing W tuple exercised in the original run. The certificate reuses corroboration of that source/effect class; it never represents old samples as observations of the new binary and never removes a printed premise.

First watch a static word written N controlled times, including same-value writes, and require exactly N hits with valid writer recovery; test inheritance as well. A breakpoint-open error or failed control means that box has not demonstrated usable debug registers. Run on the dedicated qualification box with the same kernel/build, or leave qualification pending. Retain commands, identities, raw samples, losses, mappings and verdict hashes.

## 4. Table grammar and meaning

### 4.1 Frozen input grammar

The kept k22 recipes use:

```text
PGWT_TABLE 1 <build-id> <load> <pointer-variable> <local-word> <numeric-mode>
P <site> <length> <assignment-bytes> <source-register> <reset>
H <site> <probe> <kind> [<constant>] B <eight-binding-bytes>
O <site> <probe> <kind> [<constant>] B <eight-binding-bytes>
```

Addresses and constants are hexadecimal. `length`, `reset`, version, and legacy mode are decimal. Byte strings have two hexadecimal characters per byte.

The frozen loader:

- Requires version 1 and six parsed values after `PGWT_TABLE`.
- Requires at least one `P` row; permits at most 16.
- Requires pointer lengths 1–8, matching byte-string length, reset 0 or 1, and the five supported source registers.
- Retains at most 4096 combined `H`/`O` rows.
- Uses 512-byte line buffers; retained probe rows require a newline.
- Requires an eight-byte `B` binding for selected probe rows.
- Requires a constant for `atstore`.
- Checks build-id, load, pointer/local setup, and selected binding bytes before the coverage gate opens.
- Selects `H` for production and `O` for all-store diagnostic operation.
- Dispatches `wes1`, `wes2`, `wes3`, `atstore`, and `witness` specially; other kind strings fall through to the ordinary store program.
- Ignores unrecognized non-`P`/`H`/`O` lines.

Those tolerances do not prove semantic validity. K22 does not establish complete inventories, validate placements, reject every unknown kind, or implement covered/refused rows.

### 4.2 sites-v1 extension

The settled wire version is 2. Named flags replace numeric mode, and covered/refused records are added:

```text
PGWT_TABLE 2 <build-id> <load> <pointer-variable> <local-word> <flags>
P <site> <length> <assignment-bytes> <source-register> <reset>
H <site> <probe> <kind> [<constant>] B <eight-binding-bytes>
O <site> <probe> <kind> [<constant>] B <eight-binding-bytes>
C <site> <routes> <reason>
R <site> <class> <reason>
```

This is one table format, not a JSON inventory plus an adapter. Version-1 tables are migration inputs. The unchanged k22 executable does not consume version 2; support belongs to the later loader unit.

Canonical output is ASCII with LF endings, one space between tokens, no trailing fields, lowercase hexadecimal without `0x` or leading zeros, and no unknown records or tokens. Zero is `0`. The no-leading-zero rule applies to numeric hexadecimal fields; build-id and byte-string tokens retain every digit. Each line including LF must fit the frozen buffer limit. Preserve frozen pointer/probe capacities; overflow is refusal, not truncation.

`flags` is exactly:

```text
latch=<r15|rbx>,hooks=<hook-set>
```

`hook-set` is `none` or a `+`-separated subset of `epoll`, `pread`, `pwrite`, `uring`, in that order. Frozen production families are:

- `epoll+pread`
- `epoll+pread+pwrite`
- `epoll+pread+pwrite+uring`

`none` is diagnostic-only. Other combinations are unrepresentable.

| Legacy mode bits | Named meaning |
|---|---|
| 128 absent/present | `latch=r15` / `latch=rbx` |
| Neither 256 nor 512 | `hooks=epoll+pread` |
| 256 without 512 | `hooks=epoll+pread+pwrite` |
| 512, with or without 256 | `hooks=epoll+pread+pwrite+uring` |

Scheduler, diagnostic selection, injection, and mutant settings are not build-site facts and do not belong in this header. Unknown legacy mode bits block automatic migration.

### 4.3 Field meanings and refusal precedence

| Field | Fact carried |
|---|---|
| Header build-id | Exact executable identity. |
| Header load | Code VA-to-file-offset subtraction and fixed/position-independent image selection, constrained by §3.2. |
| Header pointer-variable | Address of the variable, not its pointee. |
| Header local-word | Process-local reset target. |
| Header latch flag | Register used at both retry controls. |
| Header hook flags | Kernel hook families enabled for coverage. |
| `P.site` | Assignment instruction address. |
| `P.length`, assignment bytes | Identity and size of assignment; implicit probe is `site + length`. |
| `P.source-register` | Full pointer value extracted at continuation. |
| `P.reset` | `0` for set; `1` for reset, decided by assigned address. |
| `H/O.site` | Semantic store address, or latch-control instruction address. |
| `H/O.probe` | Instruction receiving the independently validated probe. |
| `kind=emulated` | First eligible emulated same-block placement. |
| `kind=singlestep` | Eligible non-emulated immediate-next fallback. |
| `kind=atstore` | On-store placement with required literal constant. |
| `kind=wes1/wes2/wes3` | Corresponding latch control; requires `site == probe`. |
| `kind=witness` | Diagnostic store-authenticity observation, never production coverage. |
| `constant` | Exact four-byte immediate for `atstore`; forbidden for other canonical kinds. |
| `B` bytes | Exactly eight executable-file bytes beginning at `probe`; semantic-store verification remains required. |
| `C.site` | Covered wait-store address retained in the inventory. |
| `C.routes` | Required route atoms. `epoll+latch` includes all three latch controls; file routes use `pread`, `pwrite`, and/or `uring`, in that order. |
| `C.reason` | `LATCH_PATHS` or `IO_PATHS`. |
| `R.site` | Refused instruction or suspected-writer address. |
| `R.class` | `wait`, `pointer`, `latch`, or `direct-word`. |
| `R.reason` | First applicable class-specific refusal below. |

The following lists are closed and ordered:

| Class | Reason order |
|---|---|
| `wait` | `DECODE_CONFLICT`, `DESTINATION_UNPROVEN`, `UNSUPPORTED_WAIT_WIDTH`, `UNSUPPORTED_WAIT_INSTRUCTION`, `VALUE_UNPROVEN`, `UNSUPPORTED_ONSTORE_REGISTER` |
| `pointer` | `DECODE_CONFLICT`, `POINTER_VALUE_UNPROVEN`, `UNSUPPORTED_POINTER_WIDTH`, `UNSUPPORTED_POINTER_INSTRUCTION`, `UNSUPPORTED_POINTER_REGISTER`, `UNSAFE_POINTER_CONTINUATION` |
| `direct-word` | `DECODE_CONFLICT`, `DIRECT_OVERLAP_UNPROVEN`, `DIRECT_WRITER_UNPROVEN`, `UNSUPPORTED_WAIT_WIDTH`, `UNSUPPORTED_WAIT_INSTRUCTION`, `VALUE_UNPROVEN`, `UNSUPPORTED_ONSTORE_REGISTER` |
| `latch` | `DECODE_CONFLICT`, `LATCH_CONTROL_UNPROVEN`, `LATCH_REGISTER_UNPROVEN`, `UNSUPPORTED_LATCH_REGISTER` |

Applicability is decided before precedence. Preserve every independently applicable reason, including the selected reason, in the §7 sidecar projection. Do not add a hypothetical fallback failure when that fallback is not required. In particular, a covered register-source start does not acquire an on-store-register refusal.

For a four-byte immediate write to the low half of `P` with no proof of its resulting full pointer value, the applicable pointer reasons are `POINTER_VALUE_UNPROVEN`, `UNSUPPORTED_POINTER_WIDTH`, and `UNSUPPORTED_POINTER_INSTRUCTION`; the first determines `R.reason`.

Production has exactly one primary inventory record per wait store: `H`, `C`, or `R`. Pointer assignments have `P` or `R`. Latch controls add `H` rows. Direct writers follow §1.7, including its sidecar-only exclusion.

Bulk CALL/tail-JMP effects have no r5 H/O/C/P recording recipe. Established lifecycle exclusions are sidecar-only; other rooted bulk candidates receive one applicable R row. Census A1/A2 exclusions alone create no primary row.

`O` rows are a separate diagnostic projection over the same site identities, not additional stores. They never discharge production coverage. Their placements and bindings require separate validation; the old all-store recorder is not an independent truth source.

Duplicate primary identities, incompatible roles, unknown kinds/flags, invalid constants, capacity overflow, missing bindings, unsupported registers, or required `R` rows prevent production qualification. Distinct source instances do not justify duplicate physical attachments.

Order primary rows by numeric site address. Put diagnostic rows after primary rows, ordered by numeric site and probe address.

### 4.4 Four migration fixtures

Preserve these files unchanged:

```text
K16/j15/builds/0ca08f409ae0811749ed06717a12629d6b3abedc.table
K16/j15/builds/b37412a2a5e298f2517d4732a7bf0761b8fe373d.table
K16/j15/builds/b2ad346d6ccd2c3c7ac4fb609fcf73b1e8c9ec13.table
K16/j12/builds/8a56511b2ffe631b125762a87c753e8c84fd123e.table
```

`K16` means `tests/results/session-20261122-killtest/flagtest-20261123/killtest16`.

A conforming migration reader reproduces their parsed header facts, pointer records, probe records, constants, and bindings without loss. Preserve their original bytes for reproducibility.

The legacy modes are 0 for EL8 17, 128 for Ubuntu 17, 128 for OL9 17, and 896 for Ubuntu 18. Map them by §4.2, preserving the latch register and complete hook set.

A newly qualified table independently establishes underlying facts. It reproduces facts that remain supported, but may differ where this contract requires:

- Named flags and covered/refused inventory records.
- A different placement because an eligible emulated instruction exists in the block, possibly after the kept single-stepped successor.
- The immediate-next fallback instead of the stricter census’s unnecessary on-store choice.
- Conservative treatment of unresolved indirect control flow.
- Corrected route, register, role, identity, or binding facts supported by independent evidence.
- Direct-writer inventory members required by §1.7.

Every changed, added, or removed row needs sidecar reconciliation. Equal totals are insufficient.

The kept Ubuntu `FileWriteback` row is what this contract yields; only the stricter census differs. The three kept after-store rows of `copy_file` on each Ubuntu build become on-store: its indirect jump is a tail call through a bounded function-pointer table, which C0 does not treat as resolved. Preserve the immediate decoded from each build’s own store; do not transfer event constants between PostgreSQL versions.

Record the tail-dispatch proof: index bound, table extent and storage, relocation-backed target set, epilogue and terminal indirect jump, and whether any target can enter the owning function or its cold fragments between store and probe. The supplied challenge records this proof for Ubuntu 17 and labels the corresponding Ubuntu 18 behavior inferred. Preserve that distinction until the Ubuntu 18 proof is established. Neither evidence level adds a resolved-tail-dispatch class or permits retaining these after-store placements.

The kept tables do not contain the `pgstat_report_activity` site. A conforming newly qualified table contains it. The `InitProcess` overlapping initialization write has a sidecar entry without a row.

The OL9 fixture’s stricter census placements are not mandatory merely because they were kept. Successful runs of a kept table do not excuse unsafe placements.

This contract supplies no independently expected real-binary rows.

## 5. Independent qualification tiers

T1 consists of the synthetic graphs in this bundle, answered independently by two writers. Freeze reconciled answers before implementing discovery or placement.

Later tiers are:

- **T2:** Independent reference enumeration using debug-inline-instance enumeration and a different decoding path from the product. Compare normalized physical site sets and semantic roles; counts are secondary.
- **T3:** Hand examination of every on-store constant, pointer assignment, covered family, latch control, and debug discrepancy, plus ten randomly selected after-store rows per build. Freeze and retain the selection method and seed before viewing product results.
- **T4:** A held-out package/build selected and acquired after implementation freeze. It must qualify without manual address, register, reset, or covered-set decisions.

T2–T4 are later work, not seven complete hand inventories in C0. Kept scanner outputs and tables are reconciliation material, not the origin of independent answers.

All real-binary tiers require the identity-checked cache in `MANIFEST.json`. Missing cache entries, absent required package hashes, mismatched extraction hashes, or missing matching debug data, including supplementary files, produce a failing tier, never a successful skip.

The existing package-fetch step also acquires and hash-checks the matching PostgreSQL source package and distributor patch inputs, records the source files actually used and their hashes, and binds them to the executable/debug identities. Source is required for typed-access reconciliation, residual-location reconciliation, lifecycle declarations and source-to-machine correspondence. Debug paths or package names alone do not supply source. Static completion requires verified matching source for every relied-on citation; full reproducible source preparation is a qualification prerequisite, not a prerequisite for the first static implementer round. A missing pin, unavailable cited file, mismatched source identity or unapplied patch affecting a relied-on citation fails the corresponding check.

## 6. Synthetic scenario interchange

Each JSON file is an input graph, not an expected answer.

Unless explicitly overridden:

- Architecture is little-endian x86-64.
- Addresses and byte strings are hexadecimal.
- Instruction tuples are `[address, bytes, mnemonic, operands]`, with AT&T operand order.
- Function ranges are half-open. Multiple ranges may belong to one function.
- `entries` lists all externally possible entries into the modeled graph.
- `transfers` gives direct source/target pairs; bytes determine their actual encoding.
- Ordinary instructions fall through to the immediately contiguous instruction; returns, unconditional jumps, and traps do not.
- `P = 3000`; a supplied default local-word symbol denotes `4000`.
- Initial data contains the eight-byte pointer initializer `0040000000000000` at `3000` and a zero four-byte local word at `4000`.
- The pointer is mutable at runtime; its initializer does not prove every later load returns the local address.
- Unspecified entry registers are unconstrained.
- External calls follow the SysV AMD64 ABI. Only explicit summaries or listed bodies establish wait-related behavior.
- Listed instruction bytes and explicit data overlays are available. For eight-byte binding exercises only, unlisted bytes within the requested binding range are zero-filled data; they are not instructions or fallthrough edges. This availability does not assert file backing when supplied segment bounds say otherwise.
- Missing debug information is not silently supplied. Candidate classification may proceed; complete-build qualification is not requested unless stated.
- Missing image facts are not silently supplied: no image type, runtime bias, segment mapping, or table `load` is a default. An omitted or null `elf`, or an omitted or null `elf.type`, leaves the image type unknown. Such a graph is neither a fixed-address nor a position-independent image. Its pointer-initializer bytes and any supplied relocation have no interpretation under §3.2: they are not usable evidence, they neither support nor conflict with symbol, reset, or storage evidence, and a symbol-free derivation stays unproven unless independent usable evidence conflicts.
- Synthetic outputs are scoped fragments, not claims that a whole executable with no listed pointer helpers could pass complete-table checks.

An omitted key retains its default. Explicit null removes that evidence. The default local-word symbol and storage are synthetic input facts independent of the optional `debug` object. Removing or mismatching that debug object does not remove those defaults.

Explicit data bytes replace default bytes at overlapping addresses. Where ELF segments are supplied, a default zero local word in a segment’s memory-only tail denotes zero-initialized storage, not extra file bytes.

`entry_facts`, `call_summaries`, `source_facts`, `jump_tables`, `data`, and `debug` are evidence, not classifications. Contradictions must be reported.

Without a census request retain r4 classification/placement behavior; without a watchpoint request impose no runtime-evidence blocker. With census requested, apply §1.8: a no-fact A1 candidate receives no primary DESTINATION_UNPROVEN row solely for absent provenance. Known-root uncertainty remains visible and blocking. New census/watchpoint premises use the closed structured forms below; prose fields never supply their semantics.

PREMISES-r5.md is the normative closed grammar for census_input, watchpoint_input, production declarations and the census projection. Its validation, citation, location, transfer and canonical-identifier rules replace the abbreviated r5 record descriptions. New prose fields supply no semantic facts. The static reference validates watchpoint syntax but returns an explicit unsupported-assessment error for requested runtime verdict evaluation; the offline watchpoint verifier owns that evaluation.

| Additional key | Meaning |
|---|---|
| `requested_hooks` | Enabled hook-family atoms. Absence requests store-probe routing. |
| `indirect_targets` | Target evidence for an indirect instruction; null targets mean unresolved. |
| `cold_ranges` | Cold fragments belonging to the enclosing function. |
| `elf` | Image type, runtime bias, segment mappings, and any supplied table `load`. |
| `relocations` | ELF records with virtual offsets, types, and explicit addends, interpreted only as specified in §3.2. An omitted, null, or empty list supplies no records. |
| `identity` | Executable, table, and debug identities; null means absent evidence. |
| `binding_input` | Supplied probe and bytes to assess, not an expected answer. |
| `local_word_symbol` | A hexadecimal address string, or an object containing exactly `address` with a hexadecimal address string value. Both non-null forms supply the same symbol evidence at that VA. Null removes the default symbol. |
| `requested_assessment` | Human-readable assessment scope. |
| `requested_header` | Header-fact keys to derive under §7.2; absent means no header facts requested. |
| `requested_checks` | Additional scoped checks under §7.4; absent means none. |

The accepted non-null image types in this interchange are `ET_EXEC` and `ET_DYN`. An absent, null, or empty `elf.segments` supplies no segment evidence. A nonempty segment list supplies the mappings used for the complete-range assessments in §3.2.

The two non-null `local_word_symbol` forms are the entire allowed shape: a number, array, object without `address`, object with a null address, or object with extra keys is not a valid symbol input. Such malformed shapes are outside this graph interchange; do not silently coerce them into a symbol or treat them as explicit null. Symbol addresses follow the input hexadecimal convention and are normalized only when emitted.

`debug.status`, when present, is `matching` or `mismatching`. It is descriptive evidence subject to the identity consistency check.

Variants are separate evaluations. Apply defaults to the base graph, then each variant’s changes independently. Variants are not cumulative.

Change paths are dot-separated object keys and zero-based decimal list indexes, except `instructions.<address>`, which selects an instruction tuple by hexadecimal address. Whole-key replacement replaces the entire value. An empty `changes` object evaluates the unchanged base under that variant’s name.

For a graph without variants, the sole evaluation is named `base`. For a graph with variants, evaluate exactly the listed names, in listed order; do not add another base evaluation. Multiple sites in one graph do not create multiple evaluations.

A supplied function boundary remains a placement boundary even if adjacent instructions admit machine fallthrough. That alone is not a contradictory fixture.

An interior-byte target is intentional adversarial evidence in scenario 15. Do not repair its instruction listing or transfer. In scenario 30, wrong recipe/debug identities, bindings, and load values are intentional assessment inputs. The new mapping and local-word scenarios likewise contain deliberate missing evidence and contradictions. A deterministically handled conflict is not contract ambiguity.

## 7. Mechanical hand-answer format

### 7.1 Evaluation object

Each evaluation has exactly six keys—rows, header, sidecar, blockers, input_conflicts, ambiguous—and a seventh, census, if and only if `requested_checks` contains census. Do not emit `census:null` for unrequested checks.

```text
rows
header
sidecar
blockers
input_conflicts
ambiguous
```

Types:

- `rows`: array of canonical row strings, without embedded newlines.
- `header`: null, or the requested header-fact object defined below.
- `sidecar`: array of objects containing exactly `site`, `class`, and `reason`.
- `blockers`: array of closed-list codes.
- `input_conflicts`: array of closed-list codes.
- `ambiguous`: boolean.

Census contains exactly `population,counts,implicit_stack_sites,assumptions,frame,locations,unresolved,complete_under_model`, with the closed shapes and ordering in PREMISES-r5.md. `decoded_total` equals the number of population records, namely |D|, and not the number of all decoded instructions.

No extra keys, comments, duplicate JSON keys, alternative objects, or prose values are permitted. JSON object-key order is insignificant. Array ordering is mandatory.

Sort rows by §4.3: primary rows by numeric site, then diagnostic rows by numeric site/probe. Do not lexically sort whole row strings. Duplicate identities are errors, not entries to deduplicate.

Sort sidecar entries by numeric site, then ASCII `class`, then ASCII `reason`. Remove exact duplicate sidecar entries. Sort and deduplicate blocker and conflict codes by ASCII order.

All address strings use canonical numeric hexadecimal spelling. Build-id and byte strings retain full identity.

The object is the authoritative answer projection. Prose supplies hand derivations, exact operand values, register names, byte ranges, placements of refused candidates, source mappings, and witnesses; prose cannot override or add a competing verdict to the object.

### 7.2 Header vocabulary

`header` is null when `requested_header` is absent or empty. Otherwise it contains exactly the requested keys, even when a requested value is unknown. The closed key set and value types are:

| Key | Value |
|---|---|
| `build_id` | Executable build-id string, or null. Never substitute the table/debug identity. |
| `pointer_variable` | Proven pointer-variable VA string, or null. |
| `local_word` | Object with exactly `candidate`, `status`, and `evidence`, defined below. |
| `load` | Object with exactly `value` and `status`, defined below. |
| `latch` | `r15`, `rbx`, or null. |
| `hooks` | Array of enabled atoms in `epoll`, `pread`, `pwrite`, `uring` order; null if unspecified. An explicit empty enabled set is `[]`. |
| `runtime_pointer` | Proven pointer-variable runtime address, or null. |
| `runtime_local_word` | Runtime address of the retained local-word candidate, or null; this does not promote its status. |
| `probe_file_offset` | File offset of `binding_input.probe`, or null; the entire eight-byte binding range must be file-backed. |
| `pointer_file_offset` | File offset of the entire eight-byte pointer initializer, or null. |
| `local_word_storage` | `file`, `zero-fill`, `unmapped`, or `unknown`, for the retained four-byte candidate object, under §3.2. |

`local_word.candidate` is the candidate VA selected under §3.2, or null.

`local_word.status` is exactly:

- `established`: the symbol-based or complete symbol-free proof succeeds without conflicting evidence.
- `conflicting`: relevant available usable evidence supplies inconsistent identities or storage, including an `unmapped` retained candidate.
- `unproven`: proof is incomplete without such a conflict.

`local_word.evidence` lists available usable evidence categories in this fixed order: `SYMBOL`, `INITIALIZER`, `RELOCATION`, `RESET`, `STORAGE`.

Include `SYMBOL` for inherited or explicit symbol evidence in either accepted shape; `INITIALIZER` only when an image type is supplied and the initializer has an available interpretation under §3.2; `RELOCATION` only for supported `ET_DYN` initializer relocation evidence under that same rule; `RESET` for independently proven reset-target evidence; `STORAGE` for established local-object storage of the retained candidate. Retain usable categories that disagree in a conflict, including supported relocations with different addends. Unknown image type, missing required relocation, unsupported relocation interpretation, or unavailable initializer bytes does not earn `INITIALIZER` or `RELOCATION`. An `unmapped` candidate does not earn `STORAGE`. Merely having a symbol does not invent a reset instruction.

`load.value` and `load.status` are derived by §3.2. The status vocabulary is:

- `established`: image selection and translation at all referenced code ranges agree.
- `image-only`: `ET_DYN` supplies zero for image selection, but backing and translation of every referenced code range have not been established; this includes absent segments and supplied segments with unbacked code.
- `unrepresentable`: supplied mapping facts, or their incompatibility with a known image type, prove no single value can satisfy both meanings; the value is null.
- `unproven`: no independently established value is available and no such contradiction proves unrepresentability; the value is null.

A mismatching supplied `table_load` is reported separately; it does not change an independently established `load.value` into the supplied value. In particular, an incomplete `ET_EXEC` mapping does not expose a partial non-null load with status `unproven`.

For ET_DYN runtime addresses, add the supplied runtime bias to the VA exactly once. For ET_EXEC, runtime address is the fixed VA. Missing ET_DYN bias yields null runtime addresses. A missing image type yields null runtime addresses and a null `load.value`, even when a runtime bias, segments, or a table load is supplied. File offsets remain independently derivable from supplied segments.

### 7.3 Sidecar vocabulary and mandatory membership

`site` is the relevant instruction’s canonical VA. The closed classes and reasons are:

| Class | Allowed reasons |
|---|---|
| `wait`, `pointer`, `direct-word`, `latch` | Applicable refusal codes from that class’s §4.3 list, including `DIRECT_OVERLAP_UNPROVEN` for `direct-word`. |
| `direct-word` | Additionally `ACTIVE_WORD`, `OTHER_WORD_ONLY`. |
| `role` | `WAIT_START`, `WAIT_END`, `WAIT_UNKNOWN`, `POINTER_SET`, `POINTER_RESET`, `WES1`, `WES2`, `WES3`, `UNRESOLVED`. |
| `source` | `IMMEDIATE`, `REGISTER`, `NOT_APPLICABLE`. |
| `unrelated` | `PROVEN_UNRELATED_WRITE`, `NOT_LATCH_CONTROL`. |
| `call` | `POINTER_HELPER_CALL`, `BULK_WRITE_EFFECT`, `WAIT_EFFECTS_UNPROVEN`, `EXTERNAL_WRITE_OBSERVED`. |
| `control` | `UNRESOLVED_INDIRECT_JUMP`. |
| `route` | `KERNEL_HOOKS_MISSING`, `KERNEL_NORMAL_PATH_UNCOVERED`, `KERNEL_EVENT_CLASS_UNSUPPORTED`, `KERNEL_LATCH_CONTROLS_UNPROVEN`. |
| `execution` | `STORE_AUTHENTICITY_REQUIRED`. |

Class `assumption` permits A1_NO_STRAY_OR_TYPE_PUNNED_WRITE, A2_MEMBER_ARRAY_BOUNDS and A3_DECLARED_LIFECYCLE. Exact declaration instances and frame/location accounting reside in census/full evidence.

Emit:

1. One `role` and one `source` record for every primary inventory site and every sidecar-only overlapping direct writer. Latch controls have source `NOT_APPLICABLE`. Use role `UNRESOLVED` when destination, supported wait width/instruction, pointer identity or decoding prevents an unconditional semantic role; preserve conditional facts in prose. A lifecycle-excluded supported four-byte scalar zero writer still has role `WAIT_END`. String writers and summarized bulk CALL/JMP writers always have role `UNRESOLVED` and source `NOT_APPLICABLE`; scalar sources remain `IMMEDIATE` or `REGISTER` according to their encoded operand.
2. Every independently applicable refusal reason for each refused candidate, including its primary reason. Apply §4.3’s applicability rules; do not list hypothetical unused fallback failures.
3. `OTHER_WORD_ONLY` for each overlapping direct writer excluded by machine-established lifecycle evidence or an admissible declaration. Emit no primary row or width/instruction refusal for that excluded writer. In census mode, an applied declaration also receives the A3 assumption record required below; scoped r4 exclusions acquire no new assumption record.
4. `ACTIVE_WORD` for each overlapping direct writer proven to write the currently designated word, even when another defect requires refusal.
5. Without census requested, emit `PROVEN_UNRELATED_WRITE` for each explicitly listed memory-writing instruction excluded by supplied non-overlap evidence, including private-frame spills and an explicit register PUSH; emit none for implicit CALL stack writes. In census mode, emit one `unrelated PROVEN_UNRELATED_WRITE` record for each PROVEN_UNRELATED population member that is a data-writing instruction and each explicit PUSH in frame.sites, whether disjointness was supplied or derived; CALL and JMP members never receive this record.
6. `NOT_LATCH_CONTROL` for an explicitly listed sign/positive branch in a separate function containing no wait family, when the graph requests latch-loop coverage. This records the unrelated branch in scenarios 24 and 25.
7. `POINTER_HELPER_CALL` at each listed call to a listed pointer-assignment helper. Its target and relationship are derived in prose; it is not a pointer-assignment row.
8. Without census requested, emit `WAIT_EFFECTS_UNPROVEN` at a call with explicitly unknown wait effects, an unconstrained external return summary without wait-effect evidence, or an unsummarized indirect call; do not add it when a listed body or supplied wait summary establishes the relevant behavior. In census mode, a CALL or JMP population member receives `call BULK_WRITE_EFFECT` when its effective Transfer names one of the six memory operations, `call WAIT_EFFECTS_UNPROVEN` when its Transfer is absent or `unknown`, and no effect-reason call record when its operation is `none`; compose a `wrapper` from its body before applying this rule. The independent `POINTER_HELPER_CALL` rule still applies. A bulk label does not discharge any rooted extent, effect or lifecycle obligation.
9. `UNRESOLVED_INDIRECT_JUMP` at every listed unresolved indirect jump or incompletely bounded jump-table dispatch.
10. Each applicable `route` failure reason at every store in a family withdrawn from requested kernel mode. Propagate the union of family causes to all members. A complete store fallback does not leave a route blocker.
11. `STORE_AUTHENTICITY_REQUIRED` at every emitted production `H ... atstore ...` site.
12. In census mode, emit exactly one `assumption` record for each site in each applied A1, A2 and A3 site set, with reason equal to the premise id without an `@site` suffix. Frame accounting remains in census.frame, not in an additional assumption record. Observed external writers retain image identity in full runtime evidence; `EXTERNAL_WRITE_OBSERVED` alone never discharges an unmapped hit and is absent from static-only comparison objects.

These entries form a closed comparison projection, not the full production sidecar. Omit optional free-form notes from the JSON. Keep detailed evidence in the hand derivation.

### 7.4 Blocker vocabulary and scope

Always assess required site refusals and supplied input conflicts. Additional `requested_checks` values are drawn from this closed list:

`local-word`, `identity`, `debug-coverage`, `mapping`, `binding`, `census`, `watchpoint`.

The closed blocker list is:

| Code | Trigger |
|---|---|
| `REQUIRED_SITE_REFUSED` | At least one required primary `R` row. |
| `LOCAL_WORD_UNPROVEN` | Requested local-word check lacks the complete §3.2 proof. |
| `LOCAL_WORD_CONFLICT` | Requested local-word check has conflicting evidence. |
| `EXECUTABLE_ID_UNPROVEN` | Requested identity check lacks executable identity. |
| `TABLE_ID_MISMATCH` | Supplied table identity differs from executable identity. |
| `DEBUG_ID_MISMATCH` | Supplied debug identity differs from executable identity. |
| `DEBUG_MISSING` | Requested debug-coverage check lacks usable debug because it is absent. |
| `SOURCE_ORIGIN_UNRECONCILED` | Usable matching debug leaves a required physical/source correspondence unexplained. |
| `CODE_MAPPING_UNPROVEN` | Requested mapping check lacks required segment/image evidence. |
| `CODE_MAPPING_UNREPRESENTABLE` | No single load can satisfy the referenced code mappings and image selection. |
| `FILE_RANGE_UNBACKED` | A requested code, binding, or initializer file-read range is not wholly file-backed. |
| `LOAD_OFFSET_MISMATCH` | Supplied load disagrees with code segment translation. |
| `LOAD_IMAGE_MISMATCH` | Supplied load selects the wrong fixed/position-independent model. |
| `BINDING_MISMATCH` | Supplied binding bytes disagree with executable bytes. |
| `HOOK_SET_UNREPRESENTABLE` | Requested production hook set is outside §4.2. |
| `LATCH_REGISTER_CONFLICT` | Required latch sites demand incompatible supported register selections. |
| `INPUT_INCONSISTENT` | A supplied conflict lacks a more specific blocker in this table or a required `R` row. |
| `CONTRACT_AMBIGUITY` | The contract fails to determine a requested answer. |

CENSUS_INCOMPLETE: unresolved requested static census obligation; CENSUS_PARTITION_INVALID: missing/duplicate identities or inconsistent counts; ASSUMPTION_FALSIFIED: evidence contradicts an applied premise; WATCHPOINT_INCOMPLETE: missing required kernel, phase, lifecycle exercise, control or complete observation; WATCHPOINT_UNMAPPED_WRITER: a hit lacks justified mapping.

Do not add missing whole-build identities, debug, package hashes, supplementary files, loader-minimum rows, or complete inventories to an ordinary scoped placement exercise. They remain whole-build prerequisites under §3.1.

Do not add `CODE_MAPPING_UNPROVEN` to a local-word-only exercise merely because its optional image-selection load fact lacks segments.

For a requested `mapping` check, assess all referenced code ranges defined in §3.2 and the eight-byte initializer range at `P`. Absent segment evidence or absent image type produces `CODE_MAPPING_UNPROVEN`, unless a proven mapping contradiction instead requires `CODE_MAPPING_UNREPRESENTABLE`. When nonempty segments are supplied, any assessed range that is not wholly file-backed produces `FILE_RANGE_UNBACKED`. A known file-backing failure alone does not additionally produce `CODE_MAPPING_UNPROVEN`; the specific file-range blocker records it. A proven load incompatibility and an unbacked range may produce both their respective blockers.

A requested `binding` check assesses the complete binding ranges of resulting probe rows and any supplied `binding_input`. Nonempty segments that fail to back one of these ranges produce `FILE_RANGE_UNBACKED`. Synthetic zero-filled binding bytes do not extend a segment’s file extent.

Unresolved indirect control flow handled by supported conservative placement, unknown external call effects outside the requested interprocedural scope, and future on-store execution evidence are sidecar obligations, not additional static T1 blockers. They do not authorize whole-build qualification or attachment.

A transfer with operation `unknown`, or no summary, and a rooted parameter discovered by analysis or supplied in tracked_parameters yields `effect:<site>` and `escape:<site>`, makes its population member UNRESOLVED, adds CENSUS_INCOMPLETE when census is requested, and creates no primary row solely for that transfer. Unrooted unknown effects remain counted under A1. Unrequested scoped exercises retain r4 behavior and object shape. Static completion does not imply runtime qualification.

Use `LOCAL_WORD_CONFLICT` instead of also adding `LOCAL_WORD_UNPROVEN` for the same failed derivation. Use `DEBUG_ID_MISMATCH` instead of `DEBUG_MISSING` for present mismatched debug. Do not infer `SOURCE_ORIGIN_UNRECONCILED` from absent or unusable debug. Report both load mismatch codes when both meanings fail.

### 7.5 Input-conflict vocabulary

The closed list is:

| Code | Trigger |
|---|---|
| `INTERIOR_INSTRUCTION_TARGET` | A supplied direct or enumerated target enters the interior of a supplied instruction. |
| `ENCODED_TARGET_MISMATCH` | Encoded direct target disagrees with its supplied operand or transfer. |
| `INSTRUCTION_ENCODING_MISMATCH` | Supplied mnemonic/operands or overlapping instruction bytes disagree with the encoding, excluding the separately coded target case. |
| `FUNCTION_RANGE_CONFLICT` | A supplied instruction contradicts its declared ownership/range; mere adjacent fallthrough is not a conflict. |
| `LOCAL_WORD_EVIDENCE_CONFLICT` | Usable local-word evidence gives inconsistent addresses or storage, including an `unmapped` retained candidate. |
| `TABLE_EXECUTABLE_ID_MISMATCH` | Supplied table and executable identities differ. |
| `DEBUG_EXECUTABLE_ID_MISMATCH` | Supplied debug and executable identities differ. |
| `DEBUG_STATUS_ID_CONFLICT` | A supplied matching/mismatching status contradicts explicit identity comparison. |
| `DEBUG_STATUS_PRESENCE_CONFLICT` | Supplied debug-presence facts contradict one another. |
| `BINDING_BYTES_CONFLICT` | Supplied binding bytes differ from executable bytes. |
| `LOAD_OFFSET_CONFLICT` | Supplied load conflicts with segment translation. |
| `LOAD_IMAGE_CONFLICT` | Supplied load conflicts with image selection. |
| `EVIDENCE_CONFLICT` | Another explicit supplied-fact contradiction not covered above. |

Report conflicts even when intentionally supplied. Missing evidence is not a conflict. A missing PIE relocation therefore does not receive a conflict code solely because reset code supplies a later nonnull address. Uninterpretable initializer bytes or unsupported relocation records likewise do not supply local-word identity conflicts. A file-backing failure is reported by its file-range blocker; it does not by itself assert that the listed instruction encoding is contradictory.

A wrong supplied table identity, binding, or load does not rewrite the executable-derived row fragment. Preserve that fragment and report the corresponding conflict and blocker.

### 7.6 Ambiguity

`ambiguous` is false when the contract determines a refusal, a missing-evidence result, or a conflict result. It is true only when two distinct requested outcomes remain permitted by the contract.

For a true ambiguity, include `CONTRACT_AMBIGUITY`, retain only independently determined rows/facts, use null or `unproven` for undecidable requested header facts, and explain both readings in prose. Do not encode two alternative JSON objects.

Scenario 15’s intentional decoding conflict and scenario 30’s intentional mismatches do not make `ambiguous` true. Neither does scenario 29’s missing relocation under the explicit fail-closed rule. The missing-image, unsupported-relocation, unmapped-storage, and unbacked-code cases added in r4 are also determined outcomes.
