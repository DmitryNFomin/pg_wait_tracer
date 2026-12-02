Per-scenario counts are evaluations / total primary rows across those evaluations.
01-immediate-start: 1 / 1; 02-immediate-end: 1 / 1
03-register-zero: 1 / 1; 04-register-constant: 1 / 1
05-immediate-widths: 1 / 3; 06-join-clobber: 1 / 1
07-pointer-and-pointee: 1 / 3; 08-helper-names-and-calls: 1 / 2
09-inline-reset: 1 / 2; 10-pointer-register-and-entry: 1 / 2
11-alternate-entry: 1 / 1; 12-bounded-jump-table: 1 / 1
13-unbounded-jump-table: 1 / 1; 14-second-store: 1 / 2
15-interior-byte-target: 1 / 1; 16-unresolved-cold-jump: 1 / 1
17-call-boundaries: 1 / 2; 18-terminating-branch: 1 / 1
19-trap-boundary: 1 / 1; 20-function-boundary: 1 / 1
21-unreachable-padding: 1 / 1; 22-shared-and-duplicated: 1 / 3
23-register-on-store: 3 / 3; 24-latch-r15: 1 / 5
25-latch-rbx: 1 / 5; 26-read-coverage: 2 / 4
27-shared-read-write-end: 2 / 6; 28-uring-and-event-class: 3 / 6
29-local-word-without-symbol: 3 / 3; 30-identity-debug-and-binding: 7 / 7
31-direct-word-writers: 1 / 3; 32-aliases-and-clobbers: 1 / 3
33-later-target: 1 / 1; 34-emulation-classes: 3 / 3
35-unrelated-write: 3 / 4; 36-trap-successor: 1 / 1
37-typeless-reset: 5 / 4; 38-typeless-runtime-and-mapping: 2 / 2
39-typeless-relocation: 4 / 4; 40-typeless-disagreeing-bytes: 2 / 2
41-referenced-code-ranges: 5 / 5; 42-initializer-relocation-types: 8 / 8
43-relative-addend-and-file-bytes: 4 / 4; 44-local-word-storage: 5 / 5
45-unbacked-code-load: 11 / 11; 46-local-word-symbol-shapes: 5 / 5
Audit §§1.1–1.7: rechecked physical identities, reachable dataflow, roles versus sources, pointer continuations, latch relationships, connected kernel families, refusal applicability, and overlapping direct writers; retained except the supported-register conflict correction below.
Audit §§2.1–2.3: retained byte-sensitive first-emulated search, independent entries, inventory barriers, fragments, conservative indirect-flow handling, immediate-next fallback, register on-store refusal, and authenticity notes.
Audit §§3–5: rechecked scoped identity/debug obligations, header evidence, row grammar, capacities, refusal precedence, and T1 qualification scope; migration files and real-binary tiers require no access for these graphs.
Audit §§6–7: rechecked independent variants, null/default semantics, six-key output, closed vocabularies, numeric/ASCII ordering, mandatory sidecar membership, scoped blockers, and deliberate input conflicts.
Changed default application (§6): materialize the inherited symbol before variant changes. Sentence: "Apply defaults to the base graph, then each variant’s changes independently."
Changed symbol validation (§6): accept only null, a hexadecimal string, or the address-only string-valued object; reject malformed shapes. Sentence: "The two non-null `local_word_symbol` forms are the entire allowed shape: a number, array, object without `address`, object with a null address, or object with extra keys is not a valid symbol input."
Changed missing-image interpretation (§3.2): unknown image types supply neither initializer identities nor relocation evidence. Sentence: "A graph with no supplied image type has no usable initializer or applicable relocation, even when initializer bytes or relocation records are present."
Changed PIE relocation acceptance (§3.2): inspect all records at P, require the supported type and explicit addend, and exclude mixed types; retain addend replacement of raw bytes. Sentences: "In a position-independent image (`ET_DYN`), the supported initializer relocation is `R_X86_64_RELATIVE` with virtual offset exactly `P` and an explicit addend." "If any record at `P` has another type, interpretation of the initializer as a whole is unsupported: neither the raw bytes nor any records at that offset supply `INITIALIZER` or `RELOCATION` evidence." "The raw eight-byte value is replaced, not added to the addend, and need not be zero or equal to the addend."
Changed conflicting-initializer evidence (§3.2): retain INITIALIZER and RELOCATION even without a unique addend. Sentence: "Different addends supply conflicting interpreted identities; retain the `INITIALIZER` and `RELOCATION` categories and report the local-word evidence conflict."
Changed fixed-image initializer acceptance (§3.2): any relocation at P disables raw interpretation. Sentence: "A supplied relocation of any type at `P` makes this raw-value interpretation unavailable; this contract supplies no fixed-image relocation interpretation."
Changed nullable segment handling (§6): normalize null segment lists to absent evidence while retaining independent storage and file-offset rules. Sentence: "An absent, null, or empty `elf.segments` supplies no segment evidence."
Added complete emitted-recipe mapping scope (§3.2): retain all listed instruction ranges and supplied binding ranges, and add "Every eight-byte binding range of the resulting `H` and `O` rows." and "The assignment and decoded immediate-continuation ranges used by resulting `P` rows." Sentence: "Thus mapping scope is not restricted to instructions selected as production probes."
Changed incomplete fixed-image load (§3.2): return null/unproven unless every referenced range is backed with one nonzero delta; retain positive-contradiction precedence and ET_DYN image-only zero. Sentence: "For `ET_EXEC`, a value is established only when all referenced code ranges are file-backed and establish one common nonzero delta."
Added emitted-binding checks (§7.4): check every resulting H/O binding, independently of binding_input. Sentence: "A requested `binding` check assesses the complete binding ranges of resulting probe rows and any supplied `binding_input`."
Changed debug usability precedence (§3.1): explicit identity agreement/disagreement decides usability ahead of status. Sentences: "Explicit executable/debug identities determine whether supplied debug relationships are usable." "A descriptive `debug.status` cannot override those identities."
Changed latch-conflict applicability (§7.4): reserve LATCH_REGISTER_CONFLICT for incompatible supported selections; unsupported registers retain their site refusal. Trigger sentence: "Required latch sites demand incompatible supported register selections."
Storage review (§3.2): retained complete four-byte file/zero-fill/unmapped/unknown classification and the default-object contradiction rule. Sentence: "An `unmapped` retained candidate is a storage contradiction, including when a synthetic default supplied the symbol or local-object fact."
Ambiguities judged in general: none; missing evidence, unsupported interpretations, storage contradictions, and mapping failures have determined outcomes under r4.
Validation: both CLI modes agree for every graph; checked exact sorted-key JSON, evaluation names, six-key schemas, canonical rows, sidecar vocabularies/order, and r4 header invariants.
Total: 46 scenarios; 105 evaluations; 137 primary rows.
