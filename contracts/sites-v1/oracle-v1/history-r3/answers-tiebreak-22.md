## 22-shared-and-duplicated
### base

Hand derivation.

Checks. Lengths and encodings: 1000 `48 8b 05 f9 1f 00 00` is 7 bytes, rip-relative: 1007 + 0x1ff9 = 3000 = P (contract 6: P = 3000), so it loads eight bytes from P into rax, giving W (contract 1.2: loading eight bytes from P obtains W). 1007 `85 ff` 2 bytes. 1009 `75 05`: 100b + 5 = 1010, matches operand and transfer. 100b `eb 03`: 100d + 3 = 1010, matches. 1100 `48 8b 05 f9 1e 00 00`: 1107 + 0x1ef9 = 3000 = P. 1109 `75 0a`: 110b + 0xa = 1115, matches. 1010, 110b, 1115 are each `c7 00 00 00 00 00`, 6 bytes, `movl $0,(%rax)`. All instructions lie inside function ranges (merged [1000,1018), duplicated [1100,1113) and [1115,111d), half-open; ret at 1017 and 1112/111c end exactly at the range ends). No target enters an instruction interior. No input conflicts. 100d-100f are unreachable alignment padding (no predecessor, not entries), supplying no facts. Debug status matching, no identities supplied, none requested.

Candidates (all three are physical wait-word store candidates; there is no pointer assignment, latch control, direct writer other than via the pointer, call, or indirect jump).

1. Address 1010, length 6, bytes c70000000000. destination: wait-word (rax was loaded from P at 1000 on both incoming paths, 1009 and 100b; testl and jmp do not write rax, so destination identity holds on every reachable incoming path, contract 1.2). Four-byte write at W. role: wait_end (immediate zero, contract 1.2 role table). value source: immediate, value 0. Source instances: A (merged.c:10, range 1010-1016) and B (merged.c:12, empty range 1010-1010) both map to this one physical instruction (source_facts: nonzero-edi arm line 10, zero-edi arm line 12, both reach 1010); several source instances, one physical site (contract 1.1), so exactly one row. Placement (contract 2.1): 1010 is a join target (allowed at the original store); the next instruction 1016 `90` is the one-byte NOP, emulated, contiguous, no independent entry, in the same block, so it is the first eligible emulated instruction: probe 1016, kind emulated. Binding: eight bytes from 1016: 1016=90, 1017=c3, 1018-101d unlisted so zero-filled (contract 6, binding exercises): 90 c3 00 00 00 00 00 00.

2. Address 110b, length 6, bytes c70000000000. destination: wait-word (rax from the load at 1100, reaching on the fallthrough path from 1109, no clobber). role wait_end; source immediate, value 0. Source instance C (duplicated.c:20, ranges 110b-1111 and 1115-111b) covers this and the next store: one source instance, two physical stores (compiler duplication, contract 1.1), so two rows. Placement: 1111 `90` NOP, no entry, eligible: probe 1111, emulated. Binding from 1111: 1111=90, 1112=c3, 1113-1114 unlisted zero, 1115-1118=c7 00 00 00 (listed instruction bytes are available): 90 c3 00 00 c7 00 00 00.

3. Address 1115, length 6, bytes c70000000000. destination wait-word (rax from 1100, via jne at 1109, no clobber on the path). role wait_end; source immediate, value 0. Source instance C, second copy. 1115 is a direct branch target (from 1109), allowed because it is the store itself. Placement: 111b `90` NOP eligible, no entry: probe 111b, emulated. Binding from 111b: 90 c3 then 111d-1122 unlisted zero: 90 c3 00 00 00 00 00 00.

No covered routes (no requested_hooks), so no C rows; no refusals; no on-store sites, so no STORE_AUTHENTICITY_REQUIRED. No header requested (header null). No blockers: no refused rows, no requested checks, no conflicts. The empty range of instance B is explained by source_facts, so there is no unexplained correspondence; no debug-coverage check is requested anyway. Ambiguity: none.

```json
{
  "rows": [
    "H 1010 1016 emulated B 90c3000000000000",
    "H 110b 1111 emulated B 90c30000c7000000",
    "H 1115 111b emulated B 90c3000000000000"
  ],
  "header": null,
  "sidecar": [
    {"site": "1010", "class": "role", "reason": "WAIT_END"},
    {"site": "1010", "class": "source", "reason": "IMMEDIATE"},
    {"site": "110b", "class": "role", "reason": "WAIT_END"},
    {"site": "110b", "class": "source", "reason": "IMMEDIATE"},
    {"site": "1115", "class": "role", "reason": "WAIT_END"},
    {"site": "1115", "class": "source", "reason": "IMMEDIATE"}
  ],
  "blockers": [],
  "input_conflicts": [],
  "ambiguous": false
}
```

## Ambiguities
none
