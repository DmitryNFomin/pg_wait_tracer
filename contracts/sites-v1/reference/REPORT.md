# Reference r5 report
Counts below are evaluations and total primary rows across those evaluations. Audit: CONTRACT §§1–7 and PREMISES §§1–10 read in full; scoped r4 rules, identities, headers, routes, bindings and migration limits checked against r5.
01-immediate-start evaluations=1 rows=1; 02-immediate-end evaluations=1 rows=1
03-register-zero evaluations=1 rows=1; 04-register-constant evaluations=1 rows=1
05-immediate-widths evaluations=1 rows=3; 06-join-clobber evaluations=1 rows=1
07-pointer-and-pointee evaluations=1 rows=3; 08-helper-names-and-calls evaluations=1 rows=2
09-inline-reset evaluations=1 rows=2; 10-pointer-register-and-entry evaluations=1 rows=2
11-alternate-entry evaluations=1 rows=1; 12-bounded-jump-table evaluations=1 rows=1
13-unbounded-jump-table evaluations=1 rows=1; 14-second-store evaluations=1 rows=2
15-interior-byte-target evaluations=1 rows=1; 16-unresolved-cold-jump evaluations=1 rows=1
17-call-boundaries evaluations=1 rows=2; 18-terminating-branch evaluations=1 rows=1
19-trap-boundary evaluations=1 rows=1; 20-function-boundary evaluations=1 rows=1
21-unreachable-padding evaluations=1 rows=1; 22-shared-and-duplicated evaluations=1 rows=3
23-register-on-store evaluations=3 rows=3; 24-latch-r15 evaluations=1 rows=5
25-latch-rbx evaluations=1 rows=5; 26-read-coverage evaluations=2 rows=4
27-shared-read-write-end evaluations=2 rows=6; 28-uring-and-event-class evaluations=3 rows=6
29-local-word-without-symbol evaluations=3 rows=3; 30-identity-debug-and-binding evaluations=7 rows=7
31-direct-word-writers evaluations=1 rows=3; 32-aliases-and-clobbers evaluations=1 rows=3
33-later-target evaluations=1 rows=1; 34-emulation-classes evaluations=3 rows=3
35-unrelated-write evaluations=3 rows=4; 36-trap-successor evaluations=1 rows=1
37-typeless-reset evaluations=5 rows=4; 38-typeless-runtime-and-mapping evaluations=2 rows=2
39-typeless-relocation evaluations=4 rows=4; 40-typeless-disagreeing-bytes evaluations=2 rows=2
41-referenced-code-ranges evaluations=5 rows=5; 42-initializer-relocation-types evaluations=8 rows=8
43-relative-addend-and-file-bytes evaluations=4 rows=4; 44-local-word-storage evaluations=5 rows=5
45-unbacked-code-load evaluations=11 rows=11; 46-local-word-symbol-shapes evaluations=5 rows=5
47-census-partition evaluations=6 rows=1; 48-root-offsets evaluations=3 rows=3
49-typed-locations evaluations=12 rows=8; 50-bulk-extents evaluations=5 rows=5
51-bulk-calls evaluations=8 rows=7; 52-object-lifecycle evaluations=6 rows=9
53-member-bounds evaluations=3 rows=4; 54-pointer-callers evaluations=2 rows=2
57-assumed-placement evaluations=4 rows=5; 58-unowned-code evaluations=3 rows=0
Changed/added rules and their deciding r5 sentences:
Mode/output (CONTRACT §7.1): “Each evaluation has exactly six keys—rows, header, sidecar, blockers, input_conflicts, ambiguous—and a seventh, census, if and only if `requested_checks` contains census.”
Strict records, primitives, identities and references (PREMISES §1): “Reject duplicate JSON keys, unknown fields/tags, wrong types, malformed addresses/ranges, duplicate identities and dangling references before evaluation.”
Independent variants and checked patch containers/indexes (CONTRACT §6): “Apply defaults to the base graph, then each variant’s changes independently.” “Change paths are dot-separated object keys and zero-based decimal list indexes, except `instructions.<address>`, which selects an instruction tuple by hexadecimal address.”
Unrequested validation and missing input (PREMISES §1): “Validate supplied new records even when their assessment is unrequested.” “Requested missing census input creates input:census.”
Citation resolution, without interpreting prose (PREMISES §2): “Citation resolution checks the hash, path and line interval structurally; it never interprets the cited English text.”
Independent may-roots, widening, copies and overwrite kills (CONTRACT §1.8): “Preserve roots and offsets through copies, casts, followed spills/reloads, joins, aggregate loads, analyzed calls and returns.” “Overwrites kill obsolete facts; losing equality must not erase a still-possible rooted alias.”
Typed locations, entry expressions, pieces and nulls (PREMISES §§3,5): “A complete eight-byte pointer piece may supply a pointer; incomplete pieces cannot invent missing bytes.” “A location does not continuously recreate an old register value.” “Null pointer values provide no nonnull root.”
Location residuals and reconciliation (PREMISES §§5,7): “A residual absence is a Location whose expr and const_value are both null, or whose entry expression lacks another evaluable record covering function entry; a PC interval without any Location record is not a residual absence.” “Accepted records put the residual in reconciled but do not remove it from absent.”
Retained reconciliation writers (PREMISES §7): “An accepted location_absent record with an empty sites list explains the residual as an A1 dependency; one listing writing sites puts each listed writer in UNRESOLVED with root:<site>, treating it as a retained R3 candidate of unknown offset without inventing a recovered register.”
Population/dispatch deduplication (CONTRACT §1.8): “Include each instruction once regardless of operands, iterations, targets or discovery paths; a PLT relationship must not duplicate the originating site.” “PUSH/CALL stack effects appear once in implicit_stack_sites and frame.sites and do not themselves create D members; an external direct transfer or indirect CALL nevertheless belongs to D once for its separately enumerated transfer effect, even when a `none` summary makes that effect PROVEN_UNRELATED.”
A1 and fixed-range disjointness (CONTRACT §1.8): “Unless a disjointness proof applies, an address with no root fact—including an argument, call result or heap load of unseen origin—is ASSUMED_UNTYPED.” “For an otherwise unrooted write whose entire destination is a fixed address range, synthetic disjointness is established iff every supplied object's base resolves to a fixed address and the complete range misses P, the local word and every supplied object; otherwise it is ASSUMED_UNTYPED.”
A2 and own-frame proof (CONTRACT §1.8): “ASSUMED_IN_BOUNDS requires that entire member to miss the wait word.” “RBP requires a demonstrated frame relationship; indexed or unestablished frame extents do not receive this rule.”
Stored-root recovery/dependencies (CONTRACT §1.8): “Follow recoverable reloads; a later reload through an untyped path that cannot be linked back to a root is covered only by A1, whose first clause assumes that such a path never writes the protected bytes.” Exact stored-copy sites are retained internally; they add neither escape obligations nor census keys.
Full iteration extent, counts, direction, stride holes and wrap bounds (CONTRACT §1.7): “Establish the union of destination bytes over every loop/string iteration, including count, stride, direction and wraparound.”
Transfers, checked bounds, wrappers, ABI effects and caller/return flow (PREMISES §6): “The six memory operations supply their ordinary SysV destination/length effect; checked forms require a bound permitting that length.” “Internal listed callees receive incoming facts from every caller.”
Unknown rooted transfers (CONTRACT §7.4): “A transfer with operation `unknown`, or no summary, and a rooted parameter discovered by analysis or supplied in tracked_parameters yields `effect:<site>` and `escape:<site>`, makes its population member UNRESOLVED, adds CENSUS_INCOMPLETE when census is requested, and creates no primary row solely for that transfer.”
Machine designation/A3 (PREMISES §7): “Supported pointer assignment and its observed continuation establish matching recorder state in these single-backend synthetic graphs.” “Missing citation, missing extent or unknown designation cannot become an admissible A3 exclusion.”
Direct refusal gates and bulk recipes (CONTRACT §§1.7,4.3): “Width, instruction and value refusals become applicable only after overlap and designation are established.” “Bulk CALL/tail-JMP effects have no r5 H/O/C/P recording recipe.” Added DIRECT_OVERLAP_UNPROVEN before DIRECT_WRITER_UNPROVEN in the closed order.
Placement barriers (CONTRACT §2.1): “In census mode, A1/A2 data-write exclusions and declaration-dependent lifecycle exclusions also remain barriers.” “Bulk-writer CALLs/tail JMPs are always barriers and cannot carry a preceding probe.” Applies to immediate-next and pointer continuation too.
Census sidecar membership (CONTRACT §7.3): “In census mode, emit one `unrelated PROVEN_UNRELATED_WRITE` record for each PROVEN_UNRELATED population member that is a data-writing instruction and each explicit PUSH in frame.sites, whether disjointness was supplied or derived; CALL and JMP members never receive this record.” Applied A1/A2/A3 and effective transfer records follow §7.3(8,12).
Canonical ledger, code intervals and completion (PREMISES §§4,10): “Maximal domain intervals lacking validated instructions create code obligations, including unreachable suffixes.” “complete_under_model is boolean and requires exact partition equality, no unresolved static census obligation, no contradictory applied premise and no relevant input conflict.” “Primary-row refusals and non-census qualification obligations remain separate.”
Runtime syntax/deferred verdict (PREMISES §1): “The static reference validates watchpoint syntax but rejects requested runtime verdict evaluation with an explicit unsupported-assessment error.” Nested run records and references are validated; requested verdicts exit 2 without a JSON object.
Ambiguous sentences judged: none. All corpus refusals, missing-evidence cases and conflicts have determined outcomes.
Malformed rejection evidence: 18 independent copies in /private/tmp/sites-r5-rejections-fttalxiw, each re-run through the final CLI; all exit 2 with no stdout. Classes: unknown key; unknown seed tag; unknown Expr tag; wrong primitive type; malformed VA; malformed range; duplicate object; duplicate member; dangling type; dangling member; dangling instruction; dangling function; missing required key; bad object patch path; bad list patch path; invalid unrequested premise; invalid runtime schema; duplicate JSON key.
Validation: all 56 CLI scenario outputs checked; 157 valid objects; independently enumerated census D and stack sets agree; canonical row/sidecar ordering, premise counts and prose/function-rename invariance pass; 51 census objects and 106 six-key objects; valid unrequested watchpoint syntax accepted and requested runtime assessment explicitly rejected.
REFERENCE r5 scenarios=56 evaluations=157 valid_objects=157 malformed_rejected=PASS structured_premises=PASS unrequested_census_key=ABSENT runtime_verdicts=DEFERRED
