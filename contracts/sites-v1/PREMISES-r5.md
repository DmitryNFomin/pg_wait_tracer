# sites-v1 r5 — closed premise interchange

This file is normative alongside CONTRACT.md. It defines input evidence and the comparison projection, not evaluation answers.

## 1. Validation and modes

The r4 graph envelope, defaults, instruction tuples and independent variant-patching rules remain unchanged. The new graph keys are census_input and watchpoint_input; requested_checks additionally permits census and watchpoint.

Every record below has exactly its listed keys, all required. Null is allowed only where specified. Reject duplicate JSON keys, unknown fields/tags, wrong types, malformed addresses/ranges, duplicate identities and dangling references before evaluation. Do not coerce strings, numbers, booleans or null. Arrays are finite.

Validate supplied new records even when their assessment is unrequested. An absent/null census_input or watchpoint_input is missing evidence, not malformed evidence. Requested missing census input creates input:census. Missing runtime input cannot satisfy runtime qualification.

Null evidence is not a conflict. Contradictory well-formed evidence produces EVIDENCE_CONFLICT and the applicable blocker. Evidence expressions never override conflicting instruction bytes.

Without census requested, retain r4 classification, placement and six-key output. Supplying census_input alone does not activate census rules. With census requested, add exactly census as the seventh key. A watchpoint request alone does not add it.

New prose descriptions, function names and requested_assessment text supply no census/watchpoint facts. Existing r4 prose premises retain their scoped r4 meaning. The static reference validates watchpoint syntax but rejects requested runtime verdict evaluation with an explicit unsupported-assessment error.

## 2. Primitive types and citations

U is a nonnegative JSON integer; I is a signed JSON integer; booleans are neither. U64 is an integer in [0,2^64). VA is a nonempty hexadecimal string matching [0-9a-fA-F]+ with value below 2^64. Bytes is an even-length hexadecimal string; empty is allowed only for captured stack bytes. Hash is exactly 64 lowercase hexadecimal characters. BuildID is nonempty even-length lowercase hexadecimal.

ID matches [A-Za-z_][A-Za-z0-9_.-]*. Path is a relative POSIX path without empty, "." or ".." components. Range is [VA,VA], half-open with increasing endpoints. TimeRange is [U,U], half-open with increasing endpoints. Width is 1, 2, 4, 8, 16, 32 or 64 bytes.

Reg is rax, rbx, rcx, rdx, rsi, rdi, rbp, rsp, or r8 through r15. SampleReg additionally permits rip and rflags.

Phase is startup, installation, waits, reset, teardown, backend_creation, backend_exit, prepare, completion or activity_clear. LifecyclePhase is before_install, prepared_slot, new_allocation, after_reset or active.

Citation is null or {package_sha256,path,line_start,line_end}, respectively Hash, Path, U and U, with one-based inclusive lines and line_end >= line_start >= 1.

Production citations resolve through the verified source lock to matching source files and patch effects. In the synthetic packet, the fixture itself is the source package: package_sha256 is the SHA-256 of its exact UTF-8 bytes including final LF. Citation resolution checks the hash, path and line interval structurally; it never interprets the cited English text.

Sets contain no duplicates. Address ordering is numeric. Output VAs use canonical lowercase hexadecimal without leading zeros except "0".

## 3. Expressions

Expr is exactly one of:
["const",I]
["reg",Reg]
["object",ObjectRef]
["add",Expr,Expr]
["mul",Expr,Expr]
["load",Expr,Width]
["entry",ID]
["cfa"]
["frame_base"]
["piece",Expr,U,U]
["unknown"]

A piece has positive size; offset and size are bytes. A complete eight-byte pointer piece may supply a pointer; incomplete pieces cannot invent missing bytes.

Arithmetic follows the corresponding machine address/value width; establish bounds without discarding wraparound. Integer constants are not provenance seeds merely because they resemble addresses. load reads available or machine-established memory; unavailable memory yields unknown evidence. entry denotes the same variable's original function-entry value and requires another evaluable entry-covering location; recursive entry-only definitions cannot discharge themselves.

For SysV synthetic graphs, CFA at entry is entry RSP+8, propagated through demonstrated stack adjustments. A Frame establishes frame_base within its function/range and cannot recursively use frame_base. Production uses matching CFI/DWARF.

Seed expressions apply immediately before pc. Transfer expressions apply at the transfer boundary. Extent expressions describe the first iteration. Location expressions apply within their PC range. Object base expressions describe identity, not repeated register assignments.

## 4. Census domain

census_input is null or {schema,scope,types,objects,seeds,frames,locations,transfers,extents,lifecycle,reconciliation}.

schema is integer 1. scope is Scope. All remaining fields are arrays of their corresponding records below.

Scope = {ranges,entries}: ranges is a set of nonoverlapping Range values defining the complete modeled executable domain; entries is a set of listed instruction VAs equal to graph.entries. Every listed instruction belongs to the domain. Maximal domain intervals lacking validated instructions create code obligations, including unreachable suffixes. Binding zero-fill never supplies instructions.

Type = {id,size,members}: id is ID, size is positive U, members is an array of Member with unique ids.

Member = {id,offset,size,kind}: id is ID, offset is U, size is positive U, kind is scalar|array|aggregate, and offset+size <= type size. Overlapping members are permitted evidence, not disjointness. PGPROC.wait_event_info, when present, has size four.

Object = {id,type,base,size,storage}: id is ID, type references Type, base is Expr or null, size is positive U describing the entire object/allocation, storage is static|stack|heap|shared. An allocation may hold multiple elements of its Type. Unknown base does not erase typed identity.

ObjectRef is an object id, object-id.member-id, or reserved pointer/local. pointer denotes P and local the default local four-byte word. Neither may be redeclared. Member references preserve containing-object identity and byte offset. The synthetic object list is complete.

Population membership follows CONTRACT.md §1.8. Stack effects alone add no D member; external direct transfers and indirect CALLs remain D members even with operation none. A resolved indirect JMP used only as dispatch is not another member unless its address is in entries.

## 5. Roots, frames and locations

Seed = {pc,expr,object,kind,source}: pc is a listed instruction VA; expr is Expr; object is ObjectRef; kind is pointer_variable|pointer_load|typed_variable|typed_member|allocation; source is Citation.

Seeds supply source/debug identity relationships, not dispositions. Validate against available bytes and object facts. pointer_variable identifies R1 storage; pointer_load identifies an R2 value; typed_variable/allocation identify typed bases; typed_member identifies the resolved containing member. Seeds do not restore later overwritten values.

Default P/local evidence remains available without explicit seeds. A bare member-pointer type without a containing-object relationship does not establish an R3 base.

Frame = {function,pc_range,base,lo,hi}: function references a graph function; pc_range is within its ranges; base is Expr; lo and hi are I with lo < hi. [base+lo,base+hi) is supplied own-frame extent evidence. RBP needs a demonstrated frame relationship. Indexed accesses need proven bounds. PUSH/CALL stack effects use FRAME_STACK separately.

Location = {variable,type,function_entry,pc_range,semantics,expr,const_value,source}: variable is ID scoped to function_entry; type is TypeID, TypeID*, or TypeID.MemberID*; function_entry is a listed function-entry VA; pc_range is within that function; semantics is location|value; expr is Expr or null; const_value is I or null; source is Citation.

Distinct ranges may describe the same variable. Overlapping evidence must agree. Nonnull const_value needs no expr; when both exist they must agree. With semantics=value, expr is the variable value. With semantics=location, ["reg",r] is register storage and other expressions denote memory storage read at the variable width. Pointer width is eight. Loading typed pointer storage propagates its identity. Null pointer values provide no nonnull root.

A PGPROC pointer location supplies the typed relationship even with unknown absolute address. Propagate its established value through instructions and kill overwritten values; a location does not continuously recreate an old register value.

A residual absence is a Location whose expr and const_value are both null, or whose entry expression lacks another evaluable record covering function entry; a PC interval without any Location record is not a residual absence. Each residual of a variable whose type is, or points to, a supplied Type creates location:<LocationID> unless accepted Reconciliation names that variable.

Production must additionally retain unsupported/unrecoverable location evidence by exact DIE/range identity; it cannot erase a known root by calling the location absent. Such evidence may be discharged only by checked source/machine reconciliation.

## 6. Transfers and extents

Transfer = {site,targets,operation,destination,length,tracked_parameters,tracked_return}: site is a listed CALL or tail-JMP VA; targets is null or a nonempty set of VAs; operation is memset|memcpy|memmove|checked_memset|checked_memcpy|checked_memmove|wrapper|none|unknown; destination and length are Expr or null; tracked_parameters is an array of Parameter with unique registers; tracked_return is Parameter or null.

Parameter = {register,expr}: register is Reg and expr is Expr. These are boundary values. Null tracked_return supplies no return provenance. Empty tracked_parameters cannot suppress rooted arguments independently discovered by analysis.

Resolve ultimate targets against direct bytes, indirect_targets, pointer data and PLT/wrapper relationships. A summary at an originating transfer does not create another writer at its dispatch. Separately entered dispatch means an instruction address in entries.

The six memory operations supply their ordinary SysV destination/length effect; checked forms require a bound permitting that length. none guarantees no nonstack write effect. unknown supplies no such guarantee. wrapper requires a listed body and composed effects; resolve it to named operations, none or unknown before projection.

Summaries cover every nonstack effect. Additional unexplained effects remain obligations. Unknown or absent summaries with rooted parameters create effect and escape obligations and no primary row solely for the transfer. Internal listed callees receive incoming facts from every caller.

Extent = {site,destination,width,count,stride,witness_sites}: site is a listed data writer; destination is Expr or null; width is Width or null; count is Expr or null; stride is I or null; witness_sites is a set of listed VAs.

Validate the complete per-iteration union against instructions, loop control, count, direction and wraparound. Missing extent evidence is well-formed. Scalar operand width differs from total extent; transfer encoding length is never write width.

Non-stack stores of rooted pointer values follow ROOT_COPIES_STORED in the contract. Their exact site set is full evidence and an A1 dependency, not an extra census-object field. Classify their destinations normally.

## 7. Lifecycle and reconciliation

Lifecycle = {site,object,phase,basis,designated_objects,source}: site is a listed writer; object is ObjectRef; phase is LifecyclePhase; basis is machine|declared; designated_objects is null or a set of ObjectRef; source is Citation.

The record covers the whole effect. designated_objects identifies wait-word owners. local means the local word; a PGPROC object means its wait_event_info word. Empty means no designation; null means unknown designation.

For machine basis, derive the relationship from the graph. Supported pointer assignment and its observed continuation establish matching recorder state in these single-backend synthetic graphs. Before that evidence, the mutable initializer does not establish current designation. This is not a cross-process production proof.

For declared basis, a resolving citation supplies the declared cross-process assertion. Independently establish destination object and full extent. Missing citation, missing extent or unknown designation cannot become an admissible A3 exclusion. Names and phase tags alone prove nothing.

Reconciliation = {variable,source,sites,kind}: variable references a Location variable; source is Citation; sites is a set of listed VAs; kind is machine_access|optimized_away|location_absent.

An accepted reconciliation requires a resolving source citation and consistent links. machine_access links identity to machine accesses validated against locations/instructions. optimized_away requires an empty sites list and no contradictory machine effect.

An accepted location_absent record with an empty sites list explains the residual as an A1 dependency; one listing writing sites puts each listed writer in UNRESOLVED with root:<site>, treating it as a retained R3 candidate of unknown offset without inventing a recovered register. Accepted records put the residual in reconciled but do not remove it from absent. They discharge the location obligation only; listed unresolved writes remain blocking.

A supplied reconciliation that cannot be validated creates reconciliation:<variable>. Missing reconciliation is represented by the applicable location obligation, not an invented reconciliation record.

## 8. Versioned production declarations

The declarations file is {schema,declarations,reconciliations}, with schema integer 1 and arrays of the following records.

Declaration = {id,function,object,phase,source_path,statement_sha256,anchor_sha256,citation_anchor_sha256}.

id is unique ID; function/object are nonempty qualified source identity strings; phase is LifecyclePhase other than active; source_path is Path; statement_sha256 and citation_anchor_sha256 are Hash; anchor_sha256 is Hash or null.

statement_sha256 identifies the declared write statement. anchor_sha256 identifies an ordering-anchor statement, or null when none is required. citation_anchor_sha256 identifies the cited source context. Match within the named source/function uniquely. An ordering anchor must retain the declaration's before/after relationship to the write; the reviewed declaration's lifecycle phase and source context establish that relationship. A function-body edit alone is not a key change.

SourceReconciliation = {id,function,variable,source_path,statement_sha256,citation_anchor_sha256,kind}.

id is unique ID across this file; function/variable are qualified source identity strings; source_path is Path; statement_sha256 is Hash or null for a variable without an access statement; citation_anchor_sha256 is Hash; kind is machine_access|optimized_away|location_absent.

Hash normalization lexes C preprocessing tokens, removes whitespace/comments, preserves each remaining token's spelling, and hashes the UTF-8 encoding of the compact JSON array of those spellings with ensure_ascii=false and separators comma/colon. The candidate statement includes its terminating semicolon; compound-statement candidates include their braces. Citation anchors use the same token encoding. Missing or multiple candidates refuse rather than choosing by proximity.

Automatically generate build-specific Lifecycle/Reconciliation records, exact citations and source-to-machine witnesses. Source keys contain no machine addresses, per-build classifications or expected inventory rows. An unmatched residual refuses. Declared statement/anchor changes require review; unrelated body changes are logged.

## 9. Watchpoint evidence

watchpoint_input is null or {schema,required_kernels,required_phases,required_lifecycle_sites,runs}. schema is integer 1; required_kernels is a nonempty set of KernelIdentity; required_phases is a nonempty set of Phase; required_lifecycle_sites is a set of executable writer VAs; runs is an array of Run with unique ids.

KernelIdentity = {distributor,release_line,mechanism}: all fields are nonempty ASCII strings. mechanism identifies the versioned collection and interpretation implementation.

Kernel = {identity,build_id,sha256,config_sha256}: identity is KernelIdentity; build_id is BuildID; both hashes are Hash. Exact builds remain evidence even though release-line identity controls full-run reuse.

Build = {executable_build_id,executable_sha256,debug_sha256,source_sha256,table_sha256,analysis_revision,writer_set_sha256,postgres_major}: executable_build_id is BuildID; all five sha256 fields are Hash; analysis_revision is nonempty ASCII; postgres_major is positive U.

Machine = {id,cpu,perf_version,debug_registers}: id is ID; cpu/perf_version are nonempty strings; debug_registers is null or U in [0,4]. Null/zero does not establish capability.

Run = {id,kernel,build,machine,learning,images,processes,watches,windows,samples,branches,controls,lost,throttled}: fields use the corresponding records; id is ID; images/processes/watches/windows/samples/branches/controls are arrays; lost/throttled are U. Times in one run use one monotonic nanosecond clock.

Learning = {aslr_disabled,source,addresses,mappings}: aslr_disabled is boolean; source is Citation; addresses/mappings are arrays of Address. Discovery is independent of the inventory writer list.

Address = {object,address,size}: object is ID, address is VA, size is positive U. addresses names watched runtime objects; mappings names image ids and complete mapped extents. Conflicting layouts invalidate learning reuse.

Image = {id,build_id,sha256,bias,instructions}: id is unique ID, build_id is BuildID, sha256 is Hash, bias is VA, instructions is an array of ordinary four-element instruction tuples using image-relative ELF VAs. Translate runtime PCs by subtracting bias exactly once.

Process = {id,pid,tid,parent,start,end,initial_pointer}: id is unique lifetime ID; pid/tid are positive U; parent is another process id or null; start is U; end is null or U greater than start; initial_pointer is VA or null. Unknown initial pointer is missing evidence. Fork inheritance must agree with reconstructed parent state.

Watch = {id,address,width,object,slot_lifetime,armed,disarmed}: id is unique ID; address is VA; width is 4 or 8; object references learning.addresses; slot_lifetime is TimeRange; armed/disarmed are U with armed < disarmed. Watch extent must lie in the object and relevant lifetime.

Window = {start,end,processes,phase}: start/end are increasing U; processes is a set of Process ids; phase is Phase. Account for all processes able to write, including forks; a supplied list cannot excuse another observed writer.

Sample = {time,process,watch,pc,registers,stack_address,stack_bytes}: time is U; process/watch reference ids; pc is runtime VA; registers maps SampleReg to U64; stack_address is VA or null; stack_bytes is Bytes. Missing required registers or insufficient stack is incomplete evidence. Attribution requires at least sixteen captured stack bytes and more if needed.

Branch = {time,process,from,to}: time is U; process references a Process; from/to are runtime VAs.

Control = {kind,expected_writes,observed_samples}: kind is same_value|inheritance|register_smoke; expected_writes is positive U; observed_samples is a set of zero-based sample indexes. Validate samples and derive counts; supplied pass flags are forbidden.

Recover candidates from a REP instruction at sampled PC and a validated instruction ending there; reconstruct ranges from post-instruction state and require uniqueness. Derive pointer updates from the pointer-variable stream. CALL attribution needs the validated return-address chain; tail transfers require independent branch evidence. No input record may contain an output disposition, census class or verdict.

All required phases, kernel identities, controls, coverage and declaration exercises remain mandatory. Loss, throttling, missing coverage or ambiguous attribution cannot pass. Syntax validity is not runtime sufficiency.

## 10. Canonical census projection

Census has exactly population, counts, implicit_stack_sites, assumptions, frame, locations, unresolved and complete_under_model.

population is an array of {site,class}, unique and numeric-sorted by site. Class is POINTER_WRITE, WAIT_POINTER_WRITE, ACTIVE_WORD, OTHER_WORD_ONLY, PROVEN_UNRELATED, ASSUMED_IN_BOUNDS, ASSUMED_UNTYPED or UNRESOLVED.

counts has decoded_total and all eight Class keys, each U including zero. decoded_total equals the number of population records.

implicit_stack_sites is the numeric-sorted unique list of PUSH/CALL VAs, independently of transfer membership.

Premise = {id,text,count,sites}: id/text are the exact strings below; sites is a numeric-sorted unique VA list; count equals its size.

assumptions contains A1, A2, then applicable A3 instances by numeric site. frame is one Premise. A1, A2 and frame always appear, including zero counts. Emit A3 only for applied admissible declarations.

A1 id: A1_NO_STRAY_OR_TYPE_PUNNED_WRITE
A1 text: Assume that the eight bytes of the pointer variable, an identified local wait word, and the four bytes of the wait_event_info member of any PGPROC are written only through addresses the census derives from R1-R3: no wild, stale, out-of-bounds, corrupted-stack, integer-reconstructed or type-punned address, and no pointer whose declared type designates another object or another PGPROC member, reaches those bytes.

A2 id: A2_MEMBER_ARRAY_BOUNDS
A2 text: Assume an access established to address an array member of a particular PGPROC stays within that member's matching DWARF byte bounds when machine evidence does not establish its index bound.

Frame id: FRAME_STACK
Frame text: Assume RSP designates the current thread's stack, disjoint from the pointer variable and wait-word storage.

A3 id: A3_DECLARED_LIFECYCLE@<canonical-site>
A3 text: During this writer's entire effect, no live backend's wait-event pointer and no recorder designate any wait word in its destination range.

An A3 instance has exactly its one site. Source/object/phase remain in Lifecycle and full evidence. A1 sites are ASSUMED_UNTYPED identities; A2 sites are ASSUMED_IN_BOUNDS identities. Frame sites are justified own-frame data writes plus PUSH/CALL stack sites. Stored-root and reconciled-location dependencies do not inflate A1's write-site count.

locations is {absent,reconciled}, each an ASCII-sorted unique list of LocationID. LocationID is <variable>@<canonical-lo>-<canonical-hi>. absent follows §5's residual definition; reconciled is the accepted subset, never removed from absent.

unresolved is an ASCII-sorted unique list using these closed forms:
input:census
root:<site>
extent:<site>
effect:<site>
escape:<site>
lifecycle:<site>
location:<LocationID>
reconciliation:<variable>
code:<lo>-<hi>

root means a retained root with unestablished destination offset/identity; extent means unestablished full rooted extent; effect means an unmodeled rooted transfer/additional effect; escape means a rooted argument beyond analyzed transfer effects, not merely non-stack storage of its value; lifecycle means established direct overlap without established designation or admissible exclusion; location means an unexplained residual; reconciliation means unresolved supplied correspondence; code means a maximal undecoded/unaccounted scope interval.

Emit every independently applicable obligation. Missing extent alone does not also create lifecycle uncertainty. Demonstrated overlap with independently missing designation may create both. A known-root unknown call has effect and escape obligations.

Partition classes describe destination/effect knowledge, not recorder support. Unsupported value, width or recipe alone does not make an identified pointer-variable/wait-pointer write UNRESOLVED. Uncertain rooted ranges, incompatible relevant effects or unresolved direct designation do.

complete_under_model is boolean and requires exact partition equality, no unresolved static census obligation, no contradictory applied premise and no relevant input conflict. Primary-row refusals and non-census qualification obligations remain separate.

In census mode the sidecar membership rules in CONTRACT.md §7.3 apply to derived as well as supplied proofs. ROOT_COPIES_STORED and production location-dependency details remain full evidence, not extra comparison keys.
