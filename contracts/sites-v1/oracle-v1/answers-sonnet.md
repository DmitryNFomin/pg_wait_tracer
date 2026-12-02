# sites-v1 r4 expected answers (writer: sonnet)

Conventions used throughout: `P = 3000`; a load `movq 0x1ff9(%rip),%rax` at 1000 reads P (1007 + 0x1ff9 = 3000) and gives W in rax (a read, not a write). Binding bytes are the eight bytes from the probe: listed bytes where an instruction is listed, zero fill elsewhere. Hex constants are written without leading zeros (0x0a000001 is `a000001`).

## 01-immediate-start
### base
Candidate 1007: `c7 00 01 00 00 0a` (6 bytes, 1007-100c), `movl $0x0a000001,(%rax)`; rax = value of P on the only path, so destination wait-word; role wait_start; value source immediate 0x0a000001 (nonzero constant). Placement: 100d is `90` NOP (emulated), no independent entry (only entry 1000) -> emulated probe 100d. Binding bytes 100d: `90`, 100e: `c3`, then zero fill.
```json
{"rows":["H 1007 100d emulated B 90c3000000000000"],"header":null,"sidecar":[{"site":"1007","class":"role","reason":"WAIT_START"},{"site":"1007","class":"source","reason":"IMMEDIATE"}],"blockers":[],"input_conflicts":[],"ambiguous":false}
```

## 02-immediate-end
### base
Candidate 1007: `c7 00 00 00 00 00` (6 bytes), `movl $0,(%rax)`, wait-word, wait_end, immediate 0. Same-block search: 100d `addq $8,%rsp` (4883c408) is not emulated, 1011 `ret` is a boundary and not emulated -> no emulated instruction. Immediate successor 100d is decoded, same block, no entry, not a write barrier -> singlestep at 100d. Bytes: 4883c408 c3 000000.
```json
{"rows":["H 1007 100d singlestep B 4883c408c3000000"],"header":null,"sidecar":[{"site":"1007","class":"role","reason":"WAIT_END"},{"site":"1007","class":"source","reason":"IMMEDIATE"}],"blockers":[],"input_conflicts":[],"ambiguous":false}
```

## 03-register-zero
### base
Candidate 1009: `89 08` (2 bytes), `movl %ecx,(%rax)`; 1007 `xorl %ecx,%ecx` (31c9) proves ecx = 0 on the only path; wait-word; wait_end; source register ecx, proven constant 0. Placement: 100b NOP emulated, no entry. Bytes 100b: 90 c3 then zeros.
```json
{"rows":["H 1009 100b emulated B 90c3000000000000"],"header":null,"sidecar":[{"site":"1009","class":"role","reason":"WAIT_END"},{"site":"1009","class":"source","reason":"REGISTER"}],"blockers":[],"input_conflicts":[],"ambiguous":false}
```

## 04-register-constant
### base
1007 `b9 01 00 00 0a` (5 bytes) sets ecx = 0x0a000001 on the only path. Candidate 100c: `89 08` (2 bytes), `movl %ecx,(%rax)`, wait-word, wait_start, register ecx, proven constant 0x0a000001. Placement: 100e NOP emulated. Bytes 100e: 90 c3 + zeros.
```json
{"rows":["H 100c 100e emulated B 90c3000000000000"],"header":null,"sidecar":[{"site":"100c","class":"role","reason":"WAIT_START"},{"site":"100c","class":"source","reason":"REGISTER"}],"blockers":[],"input_conflicts":[],"ambiguous":false}
```

## 05-immediate-widths
### base
Three independent physical candidates, all destination wait-word (rax loaded from P in each function), all unsupported widths (supported width is exactly four bytes):
- 1007 `c6 00 01` (3 bytes) `movb $1,(%rax)`; writes 1 byte; role unresolved (unsupported width); source immediate 1. Placement fact kept: 100a NOP emulated would be the probe.
- 1107 `66 c7 00 01 00` (5 bytes) `movw $1,(%rax)`; writes 2 bytes; unresolved; immediate 1. Placement fact: 110c NOP emulated.
- 1207 `48 c7 00 01 00 00 0a` (7 bytes) `movq $0x0a000001,(%rax)`; writes 8 bytes (sign-extended imm32); unresolved; immediate. Placement fact: 120e NOP emulated.
Only UNSUPPORTED_WAIT_WIDTH applies to each (the instruction is a decoded MOV; VALUE_UNPROVEN is not added for width alone; destination is proven).
```json
{"rows":["R 1007 wait UNSUPPORTED_WAIT_WIDTH","R 1107 wait UNSUPPORTED_WAIT_WIDTH","R 1207 wait UNSUPPORTED_WAIT_WIDTH"],"header":null,"sidecar":[{"site":"1007","class":"role","reason":"UNRESOLVED"},{"site":"1007","class":"source","reason":"IMMEDIATE"},{"site":"1007","class":"wait","reason":"UNSUPPORTED_WAIT_WIDTH"},{"site":"1107","class":"role","reason":"UNRESOLVED"},{"site":"1107","class":"source","reason":"IMMEDIATE"},{"site":"1107","class":"wait","reason":"UNSUPPORTED_WAIT_WIDTH"},{"site":"1207","class":"role","reason":"UNRESOLVED"},{"site":"1207","class":"source","reason":"IMMEDIATE"},{"site":"1207","class":"wait","reason":"UNSUPPORTED_WAIT_WIDTH"}],"blockers":["REQUIRED_SITE_REFUSED"],"input_conflicts":[],"ambiguous":false}
```

## 06-join-clobber
### base
Candidate 1016: `89 08` (2 bytes) `movl %ecx,(%rax)`; rax = W on all paths. ecx on the je-taken path (100e->1016) is 0x0a000001 (from 1007); on the fallthrough path 1010 `movl %esi,%ecx` (89f1) then `jmp 1016` ecx = esi, an unconstrained argument without wait-event provenance. The join is not constant and not a wait-start argument -> destination established, role wait_unknown (supported width/instruction), source register ecx, domain unknown -> VALUE_UNPROVEN. Placement fact kept: 1018 NOP emulated (1016 itself being a target is allowed). 1014/1015 are unreachable padding and supply no facts.
```json
{"rows":["R 1016 wait VALUE_UNPROVEN"],"header":null,"sidecar":[{"site":"1016","class":"role","reason":"WAIT_UNKNOWN"},{"site":"1016","class":"source","reason":"REGISTER"},{"site":"1016","class":"wait","reason":"VALUE_UNPROVEN"}],"blockers":["REQUIRED_SITE_REFUSED"],"input_conflicts":[],"ambiguous":false}
```

## 07-pointer-and-pointee
### base
Function 1000: 1000 `leaq` gives rax = address of P (not W). 
- Candidate 1007 `48 89 38` (3 bytes) `movq %rdi,(%rax)`: destination pointer-variable (8-byte write to P); value rdi = address of the shared PGPROC.wait_event_info (entry fact) -> role pointer_set; source register rdi (extractor `di`). Continuation 100a `movq (%rax),%rdx` (48 8b 10): decoded, same fragment, not an entry/target, a load (no write) -> safe. P row `P 1007 3 488938 di 0`.
- 100a loads the pointer value into rdx: rdx = W (the shared word just installed). Candidate 100d `c7 02 01 00 00 0a` (6 bytes) `movl $0x0a000001,(%rdx)`: wait-word, wait_start, immediate 0x0a000001. Placement: 1013 NOP emulated. Bytes 1013: 90 c3 zeros.
Function 1100: 1100 leaq -> rax = address of P. Candidate 1107 `c7 00 00 00 00 00` (6 bytes) `movl $0,(%rax)`: destination pointer-variable, writes the low four bytes of P; resulting pointer not proven; role unresolved; source immediate 0. Applicable pointer reasons: POINTER_VALUE_UNPROVEN, UNSUPPORTED_POINTER_WIDTH, UNSUPPORTED_POINTER_INSTRUCTION; R reason is the first. (Continuation 110d NOP is not a hypothetical failure here.)
```json
{"rows":["P 1007 3 488938 di 0","H 100d 1013 emulated B 90c3000000000000","R 1107 pointer POINTER_VALUE_UNPROVEN"],"header":null,"sidecar":[{"site":"1007","class":"role","reason":"POINTER_SET"},{"site":"1007","class":"source","reason":"REGISTER"},{"site":"100d","class":"role","reason":"WAIT_START"},{"site":"100d","class":"source","reason":"IMMEDIATE"},{"site":"1107","class":"pointer","reason":"POINTER_VALUE_UNPROVEN"},{"site":"1107","class":"pointer","reason":"UNSUPPORTED_POINTER_INSTRUCTION"},{"site":"1107","class":"pointer","reason":"UNSUPPORTED_POINTER_WIDTH"},{"site":"1107","class":"role","reason":"UNRESOLVED"},{"site":"1107","class":"source","reason":"IMMEDIATE"}],"blockers":["REQUIRED_SITE_REFUSED"],"input_conflicts":[],"ambiguous":false}
```

## 08-helper-names-and-calls
### base
- 1000 (helper named `..._set_...`): `leaq` rax = 4000 (1007 + 0x2ff9), then candidate 1007 `48 89 05 f2 1f 00 00` (7 bytes) `movq %rax,0x1ff2(%rip)` -> 100e + 0x1ff2 = 3000 = P; assigned value is the local word address 4000 -> pointer_reset (the name misleads); register rax (`ax`); reset 1. Continuation 100e `ret`: allowed; not a function entry, not a direct branch/call target.
- 1100 (helper named `..._reset_...`): candidate 1100 `48 89 3d f9 1e 00 00` (7 bytes) `movq %rdi,0x1ef9(%rip)` -> 1107 + 0x1ef9 = 3000 = P; rdi = shared word (entry fact) -> pointer_set; register `di`; reset 0. Continuation 1107 `ret` fine.
- Caller 1200: `call 1100` (e8 fbfeffff: 1205-0x105 = 1100) and `call 1205->1000` (e8 f6fdffff: 120a-0x20a = 1000): calls to listed pointer-assignment helpers; recorded as POINTER_HELPER_CALL, no P rows of their own; the listed bodies establish wait effects so no WAIT_EFFECTS_UNPROVEN.
Header: pointer_variable 3000 (uses by both assignments). local_word: default symbol 4000 (SYMBOL); the 1007 assignment independently proves reset target 4000 (RESET); default synthetic local-object storage (STORAGE); no image type so no INITIALIZER/RELOCATION; established.
```json
{"rows":["P 1007 7 488905f21f0000 ax 1","P 1100 7 48893df91e0000 di 0"],"header":{"pointer_variable":"3000","local_word":{"candidate":"4000","status":"established","evidence":["SYMBOL","RESET","STORAGE"]}},"sidecar":[{"site":"1007","class":"role","reason":"POINTER_RESET"},{"site":"1007","class":"source","reason":"REGISTER"},{"site":"1100","class":"role","reason":"POINTER_SET"},{"site":"1100","class":"source","reason":"REGISTER"},{"site":"1200","class":"call","reason":"POINTER_HELPER_CALL"},{"site":"1205","class":"call","reason":"POINTER_HELPER_CALL"}],"blockers":[],"input_conflicts":[],"ambiguous":false}
```

## 09-inline-reset
### base
1000 `leaq` rsi = 4000. Candidate 1007 `48 89 35 f2 1f 00 00` (7 bytes) `movq %rsi,0x1ff2(%rip)` -> 100e + 0x1ff2 = 3000 = P; value 4000 = local word -> pointer_reset; register rsi (`si`); reset 1. Continuation 100e is the load `movq 0x1feb(%rip),%rax` (reads P, 1015+0x1feb = 3000): a read, no entry, same fragment -> safe. Inline instances: first range [1000,100e) is pgstat_reset_wait_event_storage = the assignment; second [100e,101b) pgstat_report_wait_end = the end store.
Candidate 1015 `c7 00 00 00 00 00` (6 bytes) `movl $0,(%rax)`: rax loaded from P after the assignment = W; wait-word; wait_end; immediate 0. Placement: 101b NOP emulated, bytes 90 c3 zeros.
Header: pointer_variable 3000; local_word 4000 via default symbol, reset (the assignment), default storage; established.
```json
{"rows":["P 1007 7 488935f21f0000 si 1","H 1015 101b emulated B 90c3000000000000"],"header":{"pointer_variable":"3000","local_word":{"candidate":"4000","status":"established","evidence":["SYMBOL","RESET","STORAGE"]}},"sidecar":[{"site":"1007","class":"role","reason":"POINTER_RESET"},{"site":"1007","class":"source","reason":"REGISTER"},{"site":"1015","class":"role","reason":"WAIT_END"},{"site":"1015","class":"source","reason":"IMMEDIATE"}],"blockers":[],"input_conflicts":[],"ambiguous":false}
```

## 10-pointer-register-and-entry
### base
- 1000 `4c 89 05 f9 1f 00 00` (7 bytes) `movq %r8,0x1ff9(%rip)`: 1007 + 0x1ff9 = 3000 = P; r8 = shared word -> pointer_set (identity proven), source register r8, not in the extractor set {di,ax,cx,si,dx} -> UNSUPPORTED_POINTER_REGISTER. Continuation 1007 NOP is safe.
- 1100 `48 89 3d f9 1e 00 00` (7 bytes) `movq %rdi,0x1ef9(%rip)` -> P; rdi = shared -> pointer_set, register `di`. Continuation 1107: the function at 1200 has `jmp 1107` (e9 02ffffff: 1205 - 0xfe = 1107), so 1107 is a direct branch target = independent entry -> UNSAFE_POINTER_CONTINUATION.
The `jmp` at 1200 is not a memory write.
```json
{"rows":["R 1000 pointer UNSUPPORTED_POINTER_REGISTER","R 1100 pointer UNSAFE_POINTER_CONTINUATION"],"header":null,"sidecar":[{"site":"1000","class":"pointer","reason":"UNSUPPORTED_POINTER_REGISTER"},{"site":"1000","class":"role","reason":"POINTER_SET"},{"site":"1000","class":"source","reason":"REGISTER"},{"site":"1100","class":"pointer","reason":"UNSAFE_POINTER_CONTINUATION"},{"site":"1100","class":"role","reason":"POINTER_SET"},{"site":"1100","class":"source","reason":"REGISTER"}],"blockers":["REQUIRED_SITE_REFUSED"],"input_conflicts":[],"ambiguous":false}
```

## 11-alternate-entry
### base
Candidate 1007 `c7 00 01 00 00 0a` (6 bytes): wait-word, wait_start, immediate 0x0a000001. 1100 `jmp` (e9 08ffffff: 1105 - 0xf8 = 100d) targets 100d, the instruction right after the store: independent entry. Same-block search stops at 100d (entry) -> no emulated; immediate successor 100d has an entry -> forbidden; on-store. Constant 0x0a000001 = `a000001`. Binding bytes from 1007: c7 00 01 00 00 0a 01 c9.
```json
{"rows":["H 1007 1007 atstore a000001 B c7000100000a01c9"],"header":null,"sidecar":[{"site":"1007","class":"execution","reason":"STORE_AUTHENTICITY_REQUIRED"},{"site":"1007","class":"role","reason":"WAIT_START"},{"site":"1007","class":"source","reason":"IMMEDIATE"}],"blockers":[],"input_conflicts":[],"ambiguous":false}
```

## 12-bounded-jump-table
### base
Candidate 1007: `movl $0x0a000001,(%rax)`, wait-word, wait_start, immediate. The dispatch `jmp *0x5000(,%rcx,8)` (ff 24 cd 00 50 00 00, 7 bytes) is bounded: `cmpl $1,%ecx; ja 1110` (1103+2+0xb = 1110) with rcx a zero-extended 32-bit index -> index in {0,1}; table extent [5000,5010) = two 8-byte entries 0x100d and 0x1010, fully resolved. Targets 100d and 1010 count as independent entries. 100d (immediately after the store) is an entry: no emulated, no immediate-next; on-store. The jump table is fully bounded, so no UNRESOLVED_INDIRECT_JUMP. Bytes from 1007: c7 00 01 00 00 0a 01 c9.
```json
{"rows":["H 1007 1007 atstore a000001 B c7000100000a01c9"],"header":null,"sidecar":[{"site":"1007","class":"execution","reason":"STORE_AUTHENTICITY_REQUIRED"},{"site":"1007","class":"role","reason":"WAIT_START"},{"site":"1007","class":"source","reason":"IMMEDIATE"}],"blockers":[],"input_conflicts":[],"ambiguous":false}
```

## 13-unbounded-jump-table
### base
Candidate 1007: wait-word, wait_start, immediate 0x0a000001. The dispatch `jmp *0x5000(,%rcx,8)` at 1100 (in the same function f, second range) has extent null and guard null: readable prefix entries 0x1000 and 0x100e only; not bounded -> UNRESOLVED_INDIRECT_JUMP. After-store placement is forbidden throughout the owning function (both emulated and immediate-next, despite 100d being NOP with no listed target). On-store. Bytes from 1007: c7 00 01 00 00 0a, 100d 90, 100e c3.
```json
{"rows":["H 1007 1007 atstore a000001 B c7000100000a90c3"],"header":null,"sidecar":[{"site":"1007","class":"execution","reason":"STORE_AUTHENTICITY_REQUIRED"},{"site":"1007","class":"role","reason":"WAIT_START"},{"site":"1007","class":"source","reason":"IMMEDIATE"},{"site":"1100","class":"control","reason":"UNRESOLVED_INDIRECT_JUMP"}],"blockers":[],"input_conflicts":[],"ambiguous":false}
```

## 14-second-store
### base
Both stores write through rax = W, supported four-byte immediates. 1007 `c7 00 01 00 00 0a` wait_start imm 0x0a000001. 100d `c7 00 00 00 00 00` wait_end imm 0.
- 1007: the next instruction 100d is another inventory member (wait-word store): the forward search stops before it, no emulated instruction; immediate successor is a write barrier -> on-store, constant a000001, bytes c7 00 01 00 00 0a c7 00.
- 100d: 1013 NOP emulated, bytes 90 c3 zeros.
```json
{"rows":["H 1007 1007 atstore a000001 B c7000100000ac700","H 100d 1013 emulated B 90c3000000000000"],"header":null,"sidecar":[{"site":"1007","class":"execution","reason":"STORE_AUTHENTICITY_REQUIRED"},{"site":"1007","class":"role","reason":"WAIT_START"},{"site":"1007","class":"source","reason":"IMMEDIATE"},{"site":"100d","class":"role","reason":"WAIT_END"},{"site":"100d","class":"source","reason":"IMMEDIATE"}],"blockers":[],"input_conflicts":[],"ambiguous":false}
```

## 15-interior-byte-target
### base
The store 1007 is `c7 00 01 00 00 0a` (1007-100c). The `jmp` at 1100 is `e9 04 ff ff ff`: 1105 + 0xffffff04 (-0xfc) = 1009, which equals the transfer operand (no ENCODED_TARGET_MISMATCH) but lies inside the store (interior byte). That is INTERIOR_INSTRUCTION_TARGET. The decode of the region is not certified: the store is refused DECODE_CONFLICT; role unresolved; conditional facts (immediate source 0x0a000001, destination wait-word through rax, would be wait_start, 100d NOP emulated placement) kept in prose only. Required R row => REQUIRED_SITE_REFUSED (no separate INPUT_INCONSISTENT).
```json
{"rows":["R 1007 wait DECODE_CONFLICT"],"header":null,"sidecar":[{"site":"1007","class":"role","reason":"UNRESOLVED"},{"site":"1007","class":"source","reason":"IMMEDIATE"},{"site":"1007","class":"wait","reason":"DECODE_CONFLICT"}],"blockers":["REQUIRED_SITE_REFUSED"],"input_conflicts":["INTERIOR_INSTRUCTION_TARGET"],"ambiguous":false}
```

## 16-unresolved-cold-jump
### base
Candidate 1007: wait-word, wait_start, immediate 0x0a000001. Function f includes the cold fragment [1100,1103) whose `jmp *%r11` (41 ff e3) has targets null -> unresolved indirect jump in the owning function including its cold fragment: after-store placement forbidden throughout (emulated NOP at 100d and the direct jmp at 100e would otherwise be possible). On-store, bytes from 1007: c7 00 01 00 00 0a, 100d 90, 100e e9.
```json
{"rows":["H 1007 1007 atstore a000001 B c7000100000a90e9"],"header":null,"sidecar":[{"site":"1007","class":"execution","reason":"STORE_AUTHENTICITY_REQUIRED"},{"site":"1007","class":"role","reason":"WAIT_START"},{"site":"1007","class":"source","reason":"IMMEDIATE"},{"site":"1100","class":"control","reason":"UNRESOLVED_INDIRECT_JUMP"}],"blockers":[],"input_conflicts":[],"ambiguous":false}
```

## 17-call-boundaries
### base
Direct function: candidate 1007 `c7 00 01 00 00 0a` wait_start imm 0x0a000001. 100d is `e8 ee 0f 00 00` call 2000 (1012 + 0xfee = 2000), a direct relative CALL = emulated; no entry at 100d; it terminates the block and may carry the probe. Emulated probe 100d; bytes e8 ee 0f 00 00 90 c3 00. The call's summary has wait_effects unknown -> WAIT_EFFECTS_UNPROVEN at 100d.
Indirect function: candidate 1107 same shape, wait_start. 110d is `ff d5` `call *%rbp`: indirect call, not emulated; the search stops at it (call boundary) without finding an emulated instruction. Immediate successor 110d: decoded, same block, no entry, not a barrier; indirect calls are allowed -> singlestep 110d; bytes ff d5 90 c3 00 00 00 00. Unsummarized indirect call -> WAIT_EFFECTS_UNPROVEN at 110d.
```json
{"rows":["H 1007 100d emulated B e8ee0f000090c300","H 1107 110d singlestep B ffd590c300000000"],"header":null,"sidecar":[{"site":"1007","class":"role","reason":"WAIT_START"},{"site":"1007","class":"source","reason":"IMMEDIATE"},{"site":"100d","class":"call","reason":"WAIT_EFFECTS_UNPROVEN"},{"site":"1107","class":"role","reason":"WAIT_START"},{"site":"1107","class":"source","reason":"IMMEDIATE"},{"site":"110d","class":"call","reason":"WAIT_EFFECTS_UNPROVEN"}],"blockers":[],"input_conflicts":[],"ambiguous":false}
```

## 18-terminating-branch
### base
Candidate 1007 wait_start imm 0x0a000001. Search: 100d `testl %edi,%edi` (85ff) not emulated, crossed; 100f `jne 1020` (75 0f: 1011 + 0xf = 1020) is a direct conditional jump = emulated, no entry at 100d/100f -> probe 100f (terminating branch carries the probe). Bytes 75 0f c3 then zeros (1012 is past the range, no instruction).
```json
{"rows":["H 1007 100f emulated B 750fc30000000000"],"header":null,"sidecar":[{"site":"1007","class":"role","reason":"WAIT_START"},{"site":"1007","class":"source","reason":"IMMEDIATE"}],"blockers":[],"input_conflicts":[],"ambiguous":false}
```

## 19-trap-boundary
### base
Candidate 1007 wait_start imm. Search: 100d `addq $8,%rsp` not emulated; 1011 `ud2` (0f0b) is a trap boundary -> stop; the NOP at 1013 is not reachable by the search. No emulated. Immediate successor 100d is a plain decoded instruction -> singlestep. Bytes 100d: 48 83 c4 08, 1011: 0f 0b, 1013: 90, 1014: c3.
```json
{"rows":["H 1007 100d singlestep B 4883c4080f0b90c3"],"header":null,"sidecar":[{"site":"1007","class":"role","reason":"WAIT_START"},{"site":"1007","class":"source","reason":"IMMEDIATE"}],"blockers":[],"input_conflicts":[],"ambiguous":false}
```

## 20-function-boundary
### base
Candidate 1007 wait_start imm 0x0a000001, ends at 100d, which is the start of function g (a supplied function-fragment boundary and a listed entry): not searchable, immediate successor has an independent entry/fragment boundary -> on-store. Bytes 1007: c7 00 01 00 00 0a, 100d 90, 100e c3.
```json
{"rows":["H 1007 1007 atstore a000001 B c7000100000a90c3"],"header":null,"sidecar":[{"site":"1007","class":"execution","reason":"STORE_AUTHENTICITY_REQUIRED"},{"site":"1007","class":"role","reason":"WAIT_START"},{"site":"1007","class":"source","reason":"IMMEDIATE"}],"blockers":[],"input_conflicts":[],"ambiguous":false}
```

## 21-unreachable-padding
### base
1007 `jmp 100b` (eb 02) skips the unreachable NOPs 1009/100a. Candidate 100b `c7 00 01 00 00 0a` (6 bytes): rax = W on every path (1000 load; loop back edge 1014 preserves rax); wait-word, wait_start, immediate. 100b is a target of 1007 and 1014 (75 f5: 1016 - 0xb = 100b): a target at the store itself is allowed. 1011 NOP emulated, no entry -> probe 1011. Bytes: 90 85 c9 75 f5 c3 00 00.
```json
{"rows":["H 100b 1011 emulated B 9085c975f5c30000"],"header":null,"sidecar":[{"site":"100b","class":"role","reason":"WAIT_START"},{"site":"100b","class":"source","reason":"IMMEDIATE"}],"blockers":[],"input_conflicts":[],"ambiguous":false}
```

## 22-shared-and-duplicated
### base
Merged function: one physical store 1010 `c7 00 00 00 00 00` `movl $0,(%rax)` (rax = W on both predecessor paths: je/jne arm 1009->1010, jmp 100b->1010); wait_end, immediate 0. Two source instances (A line 10, B line 12; B's debug range [1010,1010) is empty) share this single physical instruction; the source facts explain both arms reaching it, so one physical site, no duplicate attachment. 100d-100f NOPs are unreachable. Placement: 1016 NOP emulated; 1010 as target is allowed. Bytes 90 c3 zeros.
Duplicated function: two physical stores 110b and 1115 (each `movl $0,(%rax)`, wait_end, immediate 0) for one source instance C (line 20, two ranges). Each is a separate site. 110b: 1111 NOP emulated (bytes 90 c3, gap 1113-1114 zero fill, then the listed bytes c7 00 00 00 of the store at 1115). 1115 (a branch target, allowed at the store): 111b NOP emulated (bytes 90 c3 + zeros).
```json
{"rows":["H 1010 1016 emulated B 90c3000000000000","H 110b 1111 emulated B 90c30000c7000000","H 1115 111b emulated B 90c3000000000000"],"header":null,"sidecar":[{"site":"1010","class":"role","reason":"WAIT_END"},{"site":"1010","class":"source","reason":"IMMEDIATE"},{"site":"110b","class":"role","reason":"WAIT_END"},{"site":"110b","class":"source","reason":"IMMEDIATE"},{"site":"1115","class":"role","reason":"WAIT_END"},{"site":"1115","class":"source","reason":"IMMEDIATE"}],"blockers":[],"input_conflicts":[],"ambiguous":false}
```

## 23-register-on-store
Common: candidate 1007 `89 18` (2 bytes) `movl %ebx,(%rax)`, rax = W, destination wait-word, source register ebx. 1100 `jmp 1009` (e9 04ffffff: 1105 - 0xfc = 1009) makes 1009 (the immediate successor) an independent entry: no emulated, no immediate-next; on-store required, and a register source cannot be exported on-store -> UNSUPPORTED_ONSTORE_REGISTER. Only that reason applies (value/destination established in each variant).
### dynamic
ebx = wait-start argument, any nonzero 32-bit event: role wait_start, source register ebx with dynamic nonzero domain (VALUE_UNPROVEN not applicable: role is established).
```json
{"rows":["R 1007 wait UNSUPPORTED_ONSTORE_REGISTER"],"header":null,"sidecar":[{"site":"1007","class":"role","reason":"WAIT_START"},{"site":"1007","class":"source","reason":"REGISTER"},{"site":"1007","class":"wait","reason":"UNSUPPORTED_ONSTORE_REGISTER"}],"blockers":["REQUIRED_SITE_REFUSED"],"input_conflicts":[],"ambiguous":false}
```
### known-zero
ebx exactly zero: role wait_end, register source, proven constant 0; still refused (a register proven constant is not an on-store recipe).
```json
{"rows":["R 1007 wait UNSUPPORTED_ONSTORE_REGISTER"],"header":null,"sidecar":[{"site":"1007","class":"role","reason":"WAIT_END"},{"site":"1007","class":"source","reason":"REGISTER"},{"site":"1007","class":"wait","reason":"UNSUPPORTED_ONSTORE_REGISTER"}],"blockers":["REQUIRED_SITE_REFUSED"],"input_conflicts":[],"ambiguous":false}
```
### known-event
ebx exactly 0x0a000001: role wait_start, register source with proven constant 0x0a000001; still refused.
```json
{"rows":["R 1007 wait UNSUPPORTED_ONSTORE_REGISTER"],"header":null,"sidecar":[{"site":"1007","class":"role","reason":"WAIT_START"},{"site":"1007","class":"source","reason":"REGISTER"},{"site":"1007","class":"wait","reason":"UNSUPPORTED_ONSTORE_REGISTER"}],"blockers":["REQUIRED_SITE_REFUSED"],"input_conflicts":[],"ambiguous":false}
```

## 24-latch-r15
### base
Wait-word stores: 1007 `89 38` (2 bytes) `movl %edi,(%rax)`, rax = W (load at 1000), source register edi, a wait-event argument (nonzero) -> wait_start. 1029 `c7 00 00 00 00 00` (6 bytes), rax reloaded from P at 1022, wait_end, immediate 0. Both are connected (same wait interval via the loop 1009..1020 and the 1050 already-set path through 1022). Latch controls (not memory writers): 1017 `78 f0` `js 1009` after `testq %r15,%r15` = wes1 (negative timeout retry); 1020 `7f e7` `jg 1009` after `subq $1,%r15; testq %r15,%r15` = wes2 (positive remaining timeout retries); 1056 `eb ca` `jmp 1022` on the already-set-latch path (1050 `movl $1,%r8d`; 100d `jne 1050`) to the common end path while the word is still set = wes3. Both retry sites use r15 -> latch r15. Kernel coverage: epoll hook enabled; the call at 100f (summary: __x64_sys_epoll_wait, one unsuccessful attempt) is covered; the 1050 path has no kernel wait and is handled by wes3 (point-event mechanism); no event-class test (latch route); all three latch controls qualified -> kernel mode complete for the family {1007,1029}: C rows `epoll+latch LATCH_PATHS`. The register-source start does not acquire an on-store refusal. The unrelated `js` at 1103 in function `unrelated` (no wait family) is NOT_LATCH_CONTROL. The call summary establishes wait behaviour, so no WAIT_EFFECTS_UNPROVEN. Bindings: 1017: 78 f0 49 83 ef 01 4d 85; 1020: 7f e7 48 8b 05 d7 1f 00; 1056: eb ca + zero fill.
```json
{"rows":["C 1007 epoll+latch LATCH_PATHS","H 1017 1017 wes1 B 78f04983ef014d85","H 1020 1020 wes2 B 7fe7488b05d71f00","C 1029 epoll+latch LATCH_PATHS","H 1056 1056 wes3 B ebca000000000000"],"header":{"latch":"r15","hooks":["epoll","pread"]},"sidecar":[{"site":"1007","class":"role","reason":"WAIT_START"},{"site":"1007","class":"source","reason":"REGISTER"},{"site":"1017","class":"role","reason":"WES1"},{"site":"1017","class":"source","reason":"NOT_APPLICABLE"},{"site":"1020","class":"role","reason":"WES2"},{"site":"1020","class":"source","reason":"NOT_APPLICABLE"},{"site":"1029","class":"role","reason":"WAIT_END"},{"site":"1029","class":"source","reason":"IMMEDIATE"},{"site":"1056","class":"role","reason":"WES3"},{"site":"1056","class":"source","reason":"NOT_APPLICABLE"},{"site":"1103","class":"unrelated","reason":"NOT_LATCH_CONTROL"}],"blockers":[],"input_conflicts":[],"ambiguous":false}
```

## 25-latch-rbx
### base
Same structure as 24 with the timeout in rbx (`testq %rbx,%rbx` 48 85 db, `subq $1,%rbx` 48 83 eb 01); r15 is an unrelated value. 1007 start (register edi), 1029 end (imm 0) covered `epoll+latch LATCH_PATHS`; wes1 1017 `78 f0`, wes2 1020 `7f e7`, wes3 1056 `eb ca`; latch rbx. Bindings: 1017: 78 f0 48 83 eb 01 48 85; 1020: 7f e7 48 8b 05 d7 1f 00; 1056: eb ca + zeros. 1103 NOT_LATCH_CONTROL.
```json
{"rows":["C 1007 epoll+latch LATCH_PATHS","H 1017 1017 wes1 B 78f04883eb014885","H 1020 1020 wes2 B 7fe7488b05d71f00","C 1029 epoll+latch LATCH_PATHS","H 1056 1056 wes3 B ebca000000000000"],"header":{"latch":"rbx","hooks":["epoll","pread"]},"sidecar":[{"site":"1007","class":"role","reason":"WAIT_START"},{"site":"1007","class":"source","reason":"REGISTER"},{"site":"1017","class":"role","reason":"WES1"},{"site":"1017","class":"source","reason":"NOT_APPLICABLE"},{"site":"1020","class":"role","reason":"WES2"},{"site":"1020","class":"source","reason":"NOT_APPLICABLE"},{"site":"1029","class":"role","reason":"WAIT_END"},{"site":"1029","class":"source","reason":"IMMEDIATE"},{"site":"1056","class":"role","reason":"WES3"},{"site":"1056","class":"source","reason":"NOT_APPLICABLE"},{"site":"1103","class":"unrelated","reason":"NOT_LATCH_CONTROL"}],"blockers":[],"input_conflicts":[],"ambiguous":false}
```

## 26-read-coverage
Common: rbx = W; start 1007 `c7 03 15 00 00 0a` (6 bytes) imm 0x0a000015 (class byte 0x0a passes `(word>>24)==0x0a`), wait_start; end 1012 `c7 03 00 00 00 00` (6 bytes) imm 0, wait_end; connected via the call at 100d to 2000 (summary: pread64/preadv, wait_word_writes false).
### complete-wrapper
Exactly one listed syscall on every normal return path; `pread` hook enabled (entry/exit for both pread64 and preadv) -> kernel mode complete: C rows.
```json
{"rows":["C 1007 pread IO_PATHS","C 1012 pread IO_PATHS"],"header":{"hooks":["epoll","pread"]},"sidecar":[{"site":"1007","class":"role","reason":"WAIT_START"},{"site":"1007","class":"source","reason":"IMMEDIATE"},{"site":"1012","class":"role","reason":"WAIT_END"},{"site":"1012","class":"source","reason":"IMMEDIATE"}],"blockers":[],"input_conflicts":[],"ambiguous":false}
```
### normal-no-syscall-path
The wrapper may return normally without any syscall: ordinary uncovered no-syscall return -> kernel mode withdrawn for the family; store-probe placement for both. 1007: 100d `call 2000` (e8 ee 0f 00 00) direct call, emulated, carries the probe; bytes e8 ee 0f 00 00 c7 03 00. 1012: 1018 NOP emulated; bytes 90 c3 zeros. KERNEL_NORMAL_PATH_UNCOVERED at both members; complete fallback so no route blocker.
```json
{"rows":["H 1007 100d emulated B e8ee0f0000c70300","H 1012 1018 emulated B 90c3000000000000"],"header":{"hooks":["epoll","pread"]},"sidecar":[{"site":"1007","class":"role","reason":"WAIT_START"},{"site":"1007","class":"route","reason":"KERNEL_NORMAL_PATH_UNCOVERED"},{"site":"1007","class":"source","reason":"IMMEDIATE"},{"site":"1012","class":"role","reason":"WAIT_END"},{"site":"1012","class":"route","reason":"KERNEL_NORMAL_PATH_UNCOVERED"},{"site":"1012","class":"source","reason":"IMMEDIATE"}],"blockers":[],"input_conflicts":[],"ambiguous":false}
```

## 27-shared-read-write-end
Common: rbx = W. Stores: 100b imm 0x0a000015 (read path, call 2000 pread), 1020 imm 0x0a000018 (write path, call 2100 pwrite), 1030 imm 0 (shared end, reached by `jmp 1030` from 1016 and 102b). Both start words have class byte 0x0a. All three form one connected family via the shared end.
### read-hooks
Hooks epoll,pread: the write arm needs pwrite hooks which are missing -> kernel mode withdrawn for the whole family, store probes for all three, KERNEL_HOOKS_MISSING at every member. 100b: 1011 `call 2000` direct emulated -> probe 1011, bytes e8 ea 0f 00 00 eb 18 00. 1020: 1026 `call 2100` emulated -> bytes e8 d5 10 00 00 eb 03 00. 1030: 1036 NOP emulated, bytes 90 c3 zeros.
```json
{"rows":["H 100b 1011 emulated B e8ea0f0000eb1800","H 1020 1026 emulated B e8d5100000eb0300","H 1030 1036 emulated B 90c3000000000000"],"header":{"hooks":["epoll","pread"]},"sidecar":[{"site":"100b","class":"role","reason":"WAIT_START"},{"site":"100b","class":"route","reason":"KERNEL_HOOKS_MISSING"},{"site":"100b","class":"source","reason":"IMMEDIATE"},{"site":"1020","class":"role","reason":"WAIT_START"},{"site":"1020","class":"route","reason":"KERNEL_HOOKS_MISSING"},{"site":"1020","class":"source","reason":"IMMEDIATE"},{"site":"1030","class":"role","reason":"WAIT_END"},{"site":"1030","class":"route","reason":"KERNEL_HOOKS_MISSING"},{"site":"1030","class":"source","reason":"IMMEDIATE"}],"blockers":[],"input_conflicts":[],"ambiguous":false}
```
### read-and-write-hooks
Hooks epoll,pread,pwrite: every path covered -> kernel mode; the shared end names the union `pread+pwrite`.
```json
{"rows":["C 100b pread IO_PATHS","C 1020 pwrite IO_PATHS","C 1030 pread+pwrite IO_PATHS"],"header":{"hooks":["epoll","pread","pwrite"]},"sidecar":[{"site":"100b","class":"role","reason":"WAIT_START"},{"site":"100b","class":"source","reason":"IMMEDIATE"},{"site":"1020","class":"role","reason":"WAIT_START"},{"site":"1020","class":"source","reason":"IMMEDIATE"},{"site":"1030","class":"role","reason":"WAIT_END"},{"site":"1030","class":"source","reason":"IMMEDIATE"}],"blockers":[],"input_conflicts":[],"ambiguous":false}
```

## 28-uring-and-event-class
Common: rbx = W; start 1007 `c7 03 02 00 00 0a` (6 bytes) imm 0x0a000002 wait_start; end 1012 `c7 03 00 00 00 00` wait_end; connected through `call 2200` (100d; e8 ee 11 00 00) whose summary is exactly one io_uring_enter syscall.
### uring-enabled
Hooks include uring; class byte 0x0a OK -> kernel mode.
```json
{"rows":["C 1007 uring IO_PATHS","C 1012 uring IO_PATHS"],"header":{"hooks":["epoll","pread","pwrite","uring"]},"sidecar":[{"site":"1007","class":"role","reason":"WAIT_START"},{"site":"1007","class":"source","reason":"IMMEDIATE"},{"site":"1012","class":"role","reason":"WAIT_END"},{"site":"1012","class":"source","reason":"IMMEDIATE"}],"blockers":[],"input_conflicts":[],"ambiguous":false}
```
### uring-disabled
No uring hooks -> KERNEL_HOOKS_MISSING; store probes. 1007: probe 100d call (bytes e8 ee 11 00 00 c7 03 00); 1012: probe 1018 NOP.
```json
{"rows":["H 1007 100d emulated B e8ee110000c70300","H 1012 1018 emulated B 90c3000000000000"],"header":{"hooks":["epoll","pread","pwrite"]},"sidecar":[{"site":"1007","class":"role","reason":"WAIT_START"},{"site":"1007","class":"route","reason":"KERNEL_HOOKS_MISSING"},{"site":"1007","class":"source","reason":"IMMEDIATE"},{"site":"1012","class":"role","reason":"WAIT_END"},{"site":"1012","class":"route","reason":"KERNEL_HOOKS_MISSING"},{"site":"1012","class":"source","reason":"IMMEDIATE"}],"blockers":[],"input_conflicts":[],"ambiguous":false}
```
### other-event-class
Start word 0x05000001: `(word>>24)` = 0x05 != 0x0a -> KERNEL_EVENT_CLASS_UNSUPPORTED (instruction 1007 `c7 03 01 00 00 05`, imm 0x05000001, still a proven nonzero constant -> wait_start). Hooks all enabled but the file-I/O class test fails: family withdrawn, store probes, cause propagated to the end 1012. Probes as in uring-disabled (bytes e8 ee 11 00 00 c7 03 00 and 90 c3...).
```json
{"rows":["H 1007 100d emulated B e8ee110000c70300","H 1012 1018 emulated B 90c3000000000000"],"header":{"hooks":["epoll","pread","pwrite","uring"]},"sidecar":[{"site":"1007","class":"role","reason":"WAIT_START"},{"site":"1007","class":"route","reason":"KERNEL_EVENT_CLASS_UNSUPPORTED"},{"site":"1007","class":"source","reason":"IMMEDIATE"},{"site":"1012","class":"role","reason":"WAIT_END"},{"site":"1012","class":"route","reason":"KERNEL_EVENT_CLASS_UNSUPPORTED"},{"site":"1012","class":"source","reason":"IMMEDIATE"}],"blockers":[],"input_conflicts":[],"ambiguous":false}
```

## 29-local-word-without-symbol
Common: no symbol; ET_DYN, bias 0x70000000; 1000 `leaq` rax = 4000 (1007+0x2ff9); candidate 1007 `48 89 05 f2 1f 00 00` (7 bytes) `movq %rax,0x1ff2(%rip)` -> 3000 = P; assigned 4000 = process-local object (explicit storage evidence) -> pointer_reset, register rax (`ax`), reset 1; continuation 100e `ret` is safe. Row `P 1007 7 488905f21f0000 ax 1`. Header facts: pointer_variable 3000; load: ET_DYN, no segments -> value 0, status image-only; runtime_pointer = 3000 + 70000000 = 70003000; runtime_local_word = 4000 + 70000000 = 70004000. No segments, so no mapping conclusions. Sidecar: role POINTER_RESET, source REGISTER.
### matching-relocation
Initializer bytes available, ET_DYN, R_X86_64_RELATIVE at 3000 with addend 4000 -> INITIALIZER and RELOCATION agree with reset 4000 and storage -> established.
```json
{"rows":["P 1007 7 488905f21f0000 ax 1"],"header":{"pointer_variable":"3000","local_word":{"candidate":"4000","status":"established","evidence":["INITIALIZER","RELOCATION","RESET","STORAGE"]},"load":{"value":"0","status":"image-only"},"runtime_pointer":"70003000","runtime_local_word":"70004000"},"sidecar":[{"site":"1007","class":"role","reason":"POINTER_RESET"},{"site":"1007","class":"source","reason":"REGISTER"}],"blockers":[],"input_conflicts":[],"ambiguous":false}
```
### conflicting-relocation
Relocation addend 5000 gives initializer-derived 5000, reset says 4000: conflicting usable evidence. Candidate from reset with storage = 4000.
```json
{"rows":["P 1007 7 488905f21f0000 ax 1"],"header":{"pointer_variable":"3000","local_word":{"candidate":"4000","status":"conflicting","evidence":["INITIALIZER","RELOCATION","RESET","STORAGE"]},"load":{"value":"0","status":"image-only"},"runtime_pointer":"70003000","runtime_local_word":"70004000"},"sidecar":[{"site":"1007","class":"role","reason":"POINTER_RESET"},{"site":"1007","class":"source","reason":"REGISTER"}],"blockers":["LOCAL_WORD_CONFLICT"],"input_conflicts":["LOCAL_WORD_EVIDENCE_CONFLICT"],"ambiguous":false}
```
### missing-relocation
No relocation record at P in a PIE: initializer unusable (fail-closed); only reset and storage remain: candidate 4000 from reset+storage, unproven, no conflict.
```json
{"rows":["P 1007 7 488905f21f0000 ax 1"],"header":{"pointer_variable":"3000","local_word":{"candidate":"4000","status":"unproven","evidence":["RESET","STORAGE"]},"load":{"value":"0","status":"image-only"},"runtime_pointer":"70003000","runtime_local_word":"70004000"},"sidecar":[{"site":"1007","class":"role","reason":"POINTER_RESET"},{"site":"1007","class":"source","reason":"REGISTER"}],"blockers":["LOCAL_WORD_UNPROVEN"],"input_conflicts":[],"ambiguous":false}
```

## 30-identity-debug-and-binding
Common derivation: candidate 1007 `c7 00 01 00 00 0a` (6 bytes), wait-word, wait_start, immediate 0x0a000001; 100d NOP emulated -> `H 1007 100d emulated B 90c3000000000000` (the supplied binding bytes 90c3000000000000 equal the executable bytes: 90, c3, zero fill). Header: build_id is the executable build-id 1111...; pointer_variable 3000; local_word candidate 4000 from the default symbol, corroborated by the fixed-image initializer (ET_EXEC, no relocation, 3000..3008 file-backed in segment 2, raw value 0x4000) and by storage (4000..4004 lies inside segment 2 memsz 0x1004 beyond filesz 8 -> zero-fill): evidence SYMBOL, INITIALIZER, STORAGE, established, storage kind zero-fill. Referenced code ranges: listed instructions [1000,100f), H binding [100d,1015), binding_input [100d,1015) -> all inside segment 1 (1000..1100, delta 0x1000-0x200 = e00, nonzero as required for ET_EXEC) -> load e00 established. probe_file_offset = 0x200 + 0x100d - 0x1000 = 20d; pointer_file_offset = 0x800 + 0 = 800. Debug inline instance A origin pgstat_report_wait_start covers [1007,100d), matching the store.
### matching
All identities equal, debug matching, table_load e00 equals derived load, binding bytes equal: no conflicts.
```json
{"rows":["H 1007 100d emulated B 90c3000000000000"],"header":{"build_id":"1111111111111111111111111111111111111111","pointer_variable":"3000","local_word":{"candidate":"4000","status":"established","evidence":["SYMBOL","INITIALIZER","STORAGE"]},"load":{"value":"e00","status":"established"},"probe_file_offset":"20d","pointer_file_offset":"800","local_word_storage":"zero-fill"},"sidecar":[{"site":"1007","class":"role","reason":"WAIT_START"},{"site":"1007","class":"source","reason":"IMMEDIATE"}],"blockers":[],"input_conflicts":[],"ambiguous":false}
```
### wrong-table-id
Table id 2222... differs from the executable id: TABLE_EXECUTABLE_ID_MISMATCH / TABLE_ID_MISMATCH. Executable-derived facts unchanged.
```json
{"rows":["H 1007 100d emulated B 90c3000000000000"],"header":{"build_id":"1111111111111111111111111111111111111111","pointer_variable":"3000","local_word":{"candidate":"4000","status":"established","evidence":["SYMBOL","INITIALIZER","STORAGE"]},"load":{"value":"e00","status":"established"},"probe_file_offset":"20d","pointer_file_offset":"800","local_word_storage":"zero-fill"},"sidecar":[{"site":"1007","class":"role","reason":"WAIT_START"},{"site":"1007","class":"source","reason":"IMMEDIATE"}],"blockers":["TABLE_ID_MISMATCH"],"input_conflicts":["TABLE_EXECUTABLE_ID_MISMATCH"],"ambiguous":false}
```
### wrong-debug-id
Debug id 2222... differs and status is `mismatching`, which agrees with the comparison (no DEBUG_STATUS_ID_CONFLICT). Debug is unusable; no missing-origin blocker is inferred and DEBUG_MISSING is not used for present mismatching debug.
```json
{"rows":["H 1007 100d emulated B 90c3000000000000"],"header":{"build_id":"1111111111111111111111111111111111111111","pointer_variable":"3000","local_word":{"candidate":"4000","status":"established","evidence":["SYMBOL","INITIALIZER","STORAGE"]},"load":{"value":"e00","status":"established"},"probe_file_offset":"20d","pointer_file_offset":"800","local_word_storage":"zero-fill"},"sidecar":[{"site":"1007","class":"role","reason":"WAIT_START"},{"site":"1007","class":"source","reason":"IMMEDIATE"}],"blockers":["DEBUG_ID_MISMATCH"],"input_conflicts":["DEBUG_EXECUTABLE_ID_MISMATCH"],"ambiguous":false}
```
### no-debug
Debug object null and debug id null: absent consistently (no presence conflict); requested debug-coverage check -> DEBUG_MISSING. No SOURCE_ORIGIN_UNRECONCILED from absent debug.
```json
{"rows":["H 1007 100d emulated B 90c3000000000000"],"header":{"build_id":"1111111111111111111111111111111111111111","pointer_variable":"3000","local_word":{"candidate":"4000","status":"established","evidence":["SYMBOL","INITIALIZER","STORAGE"]},"load":{"value":"e00","status":"established"},"probe_file_offset":"20d","pointer_file_offset":"800","local_word_storage":"zero-fill"},"sidecar":[{"site":"1007","class":"role","reason":"WAIT_START"},{"site":"1007","class":"source","reason":"IMMEDIATE"}],"blockers":["DEBUG_MISSING"],"input_conflicts":[],"ambiguous":false}
```
### missing-origin
Matching usable debug with an empty inline_instances list: the physical store 1007 has no source correspondence -> SOURCE_ORIGIN_UNRECONCILED.
```json
{"rows":["H 1007 100d emulated B 90c3000000000000"],"header":{"build_id":"1111111111111111111111111111111111111111","pointer_variable":"3000","local_word":{"candidate":"4000","status":"established","evidence":["SYMBOL","INITIALIZER","STORAGE"]},"load":{"value":"e00","status":"established"},"probe_file_offset":"20d","pointer_file_offset":"800","local_word_storage":"zero-fill"},"sidecar":[{"site":"1007","class":"role","reason":"WAIT_START"},{"site":"1007","class":"source","reason":"IMMEDIATE"}],"blockers":["SOURCE_ORIGIN_UNRECONCILED"],"input_conflicts":[],"ambiguous":false}
```
### wrong-binding
Supplied binding bytes 91c3... differ from executable 90c3...: BINDING_BYTES_CONFLICT / BINDING_MISMATCH. The emitted row keeps the executable-derived bytes.
```json
{"rows":["H 1007 100d emulated B 90c3000000000000"],"header":{"build_id":"1111111111111111111111111111111111111111","pointer_variable":"3000","local_word":{"candidate":"4000","status":"established","evidence":["SYMBOL","INITIALIZER","STORAGE"]},"load":{"value":"e00","status":"established"},"probe_file_offset":"20d","pointer_file_offset":"800","local_word_storage":"zero-fill"},"sidecar":[{"site":"1007","class":"role","reason":"WAIT_START"},{"site":"1007","class":"source","reason":"IMMEDIATE"}],"blockers":["BINDING_MISMATCH"],"input_conflicts":["BINDING_BYTES_CONFLICT"],"ambiguous":false}
```
### wrong-load
Supplied table_load 0 disagrees with the segment delta e00 (offset meaning) and 0 selects position-independent addressing for an ET_EXEC image (image meaning): both conflicts and both blockers. Derived load stays e00 established.
```json
{"rows":["H 1007 100d emulated B 90c3000000000000"],"header":{"build_id":"1111111111111111111111111111111111111111","pointer_variable":"3000","local_word":{"candidate":"4000","status":"established","evidence":["SYMBOL","INITIALIZER","STORAGE"]},"load":{"value":"e00","status":"established"},"probe_file_offset":"20d","pointer_file_offset":"800","local_word_storage":"zero-fill"},"sidecar":[{"site":"1007","class":"role","reason":"WAIT_START"},{"site":"1007","class":"source","reason":"IMMEDIATE"}],"blockers":["LOAD_IMAGE_MISMATCH","LOAD_OFFSET_MISMATCH"],"input_conflicts":["LOAD_IMAGE_CONFLICT","LOAD_OFFSET_CONFLICT"],"ambiguous":false}
```

## 31-direct-word-writers
### base
Shared word address 5000; P = 3000.
- 1000 `c7 07 00 00 00 00` (6 bytes) `movl $0,(%rdi)`: writes 5000..5003, exactly the shared word; entry fact: pointer and recorder designate local word 4000, so it runs only while the pointer designates another word -> sidecar only, OTHER_WORD_ONLY; value role wait_end, source immediate 0; no row.
- 1006 `48 89 3d f3 1f 00 00` (7 bytes) `movq %rdi,0x1ff3(%rip)` -> 100d + 0x1ff3 = 3000 = P; rdi = 5000 shared -> pointer_set, register `di`, reset 0; continuation 100d `ret` fine. Row `P 1006 7 48893df31f0000 di 0`.
- 1100 `c7 07 00 00 00 00`: writes 5000..5003 while the pointer designates 5000 (nonzero current value) -> ACTIVE_WORD, an inventory member; supported 4-byte immediate store, wait_end, immediate 0; placement 1106 NOP emulated; row `H 1100 1106 emulated B 90c3000000000000`.
- 1200 `48 c7 47 fc 00 00 00 00` (8 bytes) `movq $0,-4(%rdi)`: writes 4ffc..5003 (eight bytes), overlapping the whole shared word plus four bytes below it; pointer still designates local 4000 -> OTHER_WORD_ONLY, sidecar only, no row and no width refusal; being an eight-byte write its role is unresolved (no four-byte wait value), source immediate 0.
- 1208 `48 89 3d f1 1d 00 00` (7 bytes) `movq %rdi,0x1df1(%rip)` -> 120f + 0x1df1 = 3000; rdi = 5000 -> pointer_set, `di`, 0; continuation 120f `ret`. Row `P 1208 7 48893df11d0000 di 0`.
Header: pointer_variable 3000; local_word 4000 from the default symbol with default synthetic storage (no reset assignment targets 4000 in code; no image type): SYMBOL, STORAGE, established.
```json
{"rows":["P 1006 7 48893df31f0000 di 0","H 1100 1106 emulated B 90c3000000000000","P 1208 7 48893df11d0000 di 0"],"header":{"pointer_variable":"3000","local_word":{"candidate":"4000","status":"established","evidence":["SYMBOL","STORAGE"]}},"sidecar":[{"site":"1000","class":"direct-word","reason":"OTHER_WORD_ONLY"},{"site":"1000","class":"role","reason":"WAIT_END"},{"site":"1000","class":"source","reason":"IMMEDIATE"},{"site":"1006","class":"role","reason":"POINTER_SET"},{"site":"1006","class":"source","reason":"REGISTER"},{"site":"1100","class":"direct-word","reason":"ACTIVE_WORD"},{"site":"1100","class":"role","reason":"WAIT_END"},{"site":"1100","class":"source","reason":"IMMEDIATE"},{"site":"1200","class":"direct-word","reason":"OTHER_WORD_ONLY"},{"site":"1200","class":"role","reason":"UNRESOLVED"},{"site":"1200","class":"source","reason":"IMMEDIATE"},{"site":"1208","class":"role","reason":"POINTER_SET"},{"site":"1208","class":"source","reason":"REGISTER"}],"blockers":[],"input_conflicts":[],"ambiguous":false}
```

## 32-aliases-and-clobbers
### base
Function 1000: rax = W; 1007 `48 89 45 f8` spill to -8(%rbp) (private frame, stable) -> PROVEN_UNRELATED_WRITE; 100b reload rcx = same slot = W (slot untouched); candidate 100f `c7 01 01 00 00 0a` (6 bytes) `movl $0x0a000001,(%rcx)`: wait-word, wait_start, immediate; placement 1015 NOP emulated, bytes 90 c3 zeros.
Function 1100: rax = W spilled at 1107 (unrelated write); 110b `c6 45 fc 00` `movb $0,-4(%rbp)` writes the byte rbp-4, inside the spilled 8-byte slot (rbp-8..rbp-1): private frame, unrelated to wait words (PROVEN_UNRELATED_WRITE) but it partially overwrites the saved pointer; the exact effect (one byte of the pointer set to 0) does not prove the reloaded rcx still equals W. Candidate 1113 `c7 01 01 00 00 0a` `movl $0x0a000001,(%rcx)`: destination uncertain (might but need not be W) -> DESTINATION_UNPROVEN; role unresolved; source immediate 0x0a000001 (value proven, so no VALUE_UNPROVEN). Placement fact: 1119 NOP emulated.
Function 1200: rax = W then `call 2200` (e8 f4 0f 00 00; returns unconstrained registers; rax caller-saved clobbered) -> WAIT_EFFECTS_UNPROVEN at 1207; candidate 120c `c7 00 01 00 00 0a` `movl $0x0a000001,(%rax)`: rax unconstrained after the call -> DESTINATION_UNPROVEN; role unresolved; immediate. Placement fact: 1212 NOP emulated.
```json
{"rows":["H 100f 1015 emulated B 90c3000000000000","R 1113 wait DESTINATION_UNPROVEN","R 120c wait DESTINATION_UNPROVEN"],"header":null,"sidecar":[{"site":"1007","class":"unrelated","reason":"PROVEN_UNRELATED_WRITE"},{"site":"100f","class":"role","reason":"WAIT_START"},{"site":"100f","class":"source","reason":"IMMEDIATE"},{"site":"1107","class":"unrelated","reason":"PROVEN_UNRELATED_WRITE"},{"site":"110b","class":"unrelated","reason":"PROVEN_UNRELATED_WRITE"},{"site":"1113","class":"role","reason":"UNRESOLVED"},{"site":"1113","class":"source","reason":"IMMEDIATE"},{"site":"1113","class":"wait","reason":"DESTINATION_UNPROVEN"},{"site":"1207","class":"call","reason":"WAIT_EFFECTS_UNPROVEN"},{"site":"120c","class":"role","reason":"UNRESOLVED"},{"site":"120c","class":"source","reason":"IMMEDIATE"},{"site":"120c","class":"wait","reason":"DESTINATION_UNPROVEN"}],"blockers":["REQUIRED_SITE_REFUSED"],"input_conflicts":[],"ambiguous":false}
```

## 33-later-target
### base
Candidate 1007 wait_start imm 0x0a000001. 1100 `jmp 100f` (e9 0a ff ff ff: 1105 - 0xf6 = 100f) makes the NOP at 100f an independent entry. Search: 100d `addl %ecx,%ecx` (01c9) not emulated, no entry; 100f NOP would be emulated but has an entry -> no emulated instruction. Immediate successor 100d is safe (the later target does not invalidate it) -> singlestep 100d. Bytes 01 c9 90 c3 + zeros.
```json
{"rows":["H 1007 100d singlestep B 01c990c300000000"],"header":null,"sidecar":[{"site":"1007","class":"role","reason":"WAIT_START"},{"site":"1007","class":"source","reason":"IMMEDIATE"}],"blockers":[],"input_conflicts":[],"ambiguous":false}
```

## 34-emulation-classes
Common: candidate 1007 wait_start imm 0x0a000001; 100d `0f 1f 00` `nopl (%rax)` is a multi-byte NOP, not the one-byte `90`, so not emulated.
### nop-push-pop-ret
1010 `53` = `pushq %rbx` (register PUSH 50-57) emulated, no entry -> probe 1010. The PUSH writes private stack memory (entry fact: no overlap): PROVEN_UNRELATED_WRITE entry at 1010 (explicit register PUSH). POP and RET read memory only. Bytes 53 5b c3 + zeros.
```json
{"rows":["H 1007 1010 emulated B 535bc30000000000"],"header":null,"sidecar":[{"site":"1007","class":"role","reason":"WAIT_START"},{"site":"1007","class":"source","reason":"IMMEDIATE"},{"site":"1010","class":"unrelated","reason":"PROVEN_UNRELATED_WRITE"}],"blockers":[],"input_conflicts":[],"ambiguous":false}
```
### nop-pop-ret
1010 `clc`, 1011 `popq %rbx` (5b, POP not emulated), 1012 `ret` boundary: no emulated. Immediate successor 100d (nopl) is safe -> singlestep 100d. Bytes 0f 1f 00 f8 5b c3 00 00. No PUSH in this variant, no unrelated entry.
```json
{"rows":["H 1007 100d singlestep B 0f1f00f85bc30000"],"header":null,"sidecar":[{"site":"1007","class":"role","reason":"WAIT_START"},{"site":"1007","class":"source","reason":"IMMEDIATE"}],"blockers":[],"input_conflicts":[],"ambiguous":false}
```
### nop-ret
1010 `clc`, 1011 `stc`, 1012 `ret`: no emulated; singlestep 100d. Bytes 0f 1f 00 f8 f9 c3 00 00.
```json
{"rows":["H 1007 100d singlestep B 0f1f00f8f9c30000"],"header":null,"sidecar":[{"site":"1007","class":"role","reason":"WAIT_START"},{"site":"1007","class":"source","reason":"IMMEDIATE"}],"blockers":[],"input_conflicts":[],"ambiguous":false}
```

## 35-unrelated-write
Common: candidate 1007 wait_start imm 0x0a000001; 100d `89 54 24 10` (4 bytes) `movl %edx,0x10(%rsp)` is a four-byte register store.
### proven-unrelated
rsp stable private stack, bytes rsp+0x10..13 overlap nothing: proven unrelated write (crossed, and eligible as immediate successor). 1011 `ret` is a boundary; no emulated. Immediate successor 100d is a proven-unrelated memory write -> singlestep 100d. Bytes 89 54 24 10 c3 + zeros.
```json
{"rows":["H 1007 100d singlestep B 89542410c3000000"],"header":null,"sidecar":[{"site":"1007","class":"role","reason":"WAIT_START"},{"site":"1007","class":"source","reason":"IMMEDIATE"},{"site":"100d","class":"unrelated","reason":"PROVEN_UNRELATED_WRITE"}],"blockers":[],"input_conflicts":[],"ambiguous":false}
```
### proven-unrelated-with-nop
Same, with 1011 NOP and 1012 ret: the unrelated write is crossed and the NOP at 1011 is the first eligible emulated instruction -> probe 1011. Bytes 90 c3 + zeros.
```json
{"rows":["H 1007 1011 emulated B 90c3000000000000"],"header":null,"sidecar":[{"site":"1007","class":"role","reason":"WAIT_START"},{"site":"1007","class":"source","reason":"IMMEDIATE"},{"site":"100d","class":"unrelated","reason":"PROVEN_UNRELATED_WRITE"}],"blockers":[],"input_conflicts":[],"ambiguous":false}
```
### unproven-destination-with-nop
entry_facts is empty: rsp is unconstrained, so 100d is a four-byte register-source store through an address that might alias a wait word: a possible writer that must stay visible (inventory member). For 1007: the search stops before 100d (not proven unrelated) and the immediate successor is an inventory-write barrier -> on-store, constant a000001, bytes c7 00 01 00 00 0a 89 54, STORE_AUTHENTICITY_REQUIRED. For 100d: destination uncertain -> DESTINATION_UNPROVEN; its register value edx is unconstrained with no wait-event provenance -> VALUE_UNPROVEN also applies (stated in the contract for candidates with uncertain destination); role unresolved; source register edx. Its placement (1011 NOP emulated) is available so no on-store-register refusal applies. Row reason = first = DESTINATION_UNPROVEN.
```json
{"rows":["H 1007 1007 atstore a000001 B c7000100000a8954","R 100d wait DESTINATION_UNPROVEN"],"header":null,"sidecar":[{"site":"1007","class":"execution","reason":"STORE_AUTHENTICITY_REQUIRED"},{"site":"1007","class":"role","reason":"WAIT_START"},{"site":"1007","class":"source","reason":"IMMEDIATE"},{"site":"100d","class":"role","reason":"UNRESOLVED"},{"site":"100d","class":"source","reason":"REGISTER"},{"site":"100d","class":"wait","reason":"DESTINATION_UNPROVEN"},{"site":"100d","class":"wait","reason":"VALUE_UNPROVEN"}],"blockers":["REQUIRED_SITE_REFUSED"],"input_conflicts":[],"ambiguous":false}
```

## 36-trap-successor
### base
Candidate 1007 wait_start imm 0x0a000001. Immediate successor 100d is `ud2` (0f 0b): a trap -> stops the search, no emulated; singlestep forbidden for a trap -> on-store. Bytes c7 00 01 00 00 0a 0f 0b.
```json
{"rows":["H 1007 1007 atstore a000001 B c7000100000a0f0b"],"header":null,"sidecar":[{"site":"1007","class":"execution","reason":"STORE_AUTHENTICITY_REQUIRED"},{"site":"1007","class":"role","reason":"WAIT_START"},{"site":"1007","class":"source","reason":"IMMEDIATE"}],"blockers":[],"input_conflicts":[],"ambiguous":false}
```

## 37-typeless-reset
Common: symbol removed; reset code 1000 `leaq` rax = 4000, candidate 1007 `48 89 05 f2 1f 00 00` (7 bytes) `movq %rax,0x1ff2(%rip)` -> P (100e + 0x1ff2 = 3000); value 4000 = process-local object with explicit storage evidence -> pointer_reset, register `ax`, reset 1; continuation 100e `ret` safe. Row `P 1007 7 488905f21f0000 ax 1`; sidecar POINTER_RESET / REGISTER. Without an image type the default pointer initializer bytes (0040000000000000 at 3000) are uninterpreted evidence: no INITIALIZER, no mapping, no runtime addresses, load null/unproven, pointer_file_offset null (no segments), storage kind unknown. The retained candidate comes from the reset target with local-object evidence (4000); evidence RESET and STORAGE (synthetic local-object evidence earns STORAGE with kind unknown); the symbol-free proof is incomplete -> unproven, LOCAL_WORD_UNPROVEN.
### absent-elf
```json
{"rows":["P 1007 7 488905f21f0000 ax 1"],"header":{"pointer_variable":"3000","local_word":{"candidate":"4000","status":"unproven","evidence":["RESET","STORAGE"]},"load":{"value":null,"status":"unproven"},"runtime_pointer":null,"runtime_local_word":null,"pointer_file_offset":null,"local_word_storage":"unknown"},"sidecar":[{"site":"1007","class":"role","reason":"POINTER_RESET"},{"site":"1007","class":"source","reason":"REGISTER"}],"blockers":["LOCAL_WORD_UNPROVEN"],"input_conflicts":[],"ambiguous":false}
```
### null-elf
Explicit null elf = no image facts; identical result.
```json
{"rows":["P 1007 7 488905f21f0000 ax 1"],"header":{"pointer_variable":"3000","local_word":{"candidate":"4000","status":"unproven","evidence":["RESET","STORAGE"]},"load":{"value":null,"status":"unproven"},"runtime_pointer":null,"runtime_local_word":null,"pointer_file_offset":null,"local_word_storage":"unknown"},"sidecar":[{"site":"1007","class":"role","reason":"POINTER_RESET"},{"site":"1007","class":"source","reason":"REGISTER"}],"blockers":["LOCAL_WORD_UNPROVEN"],"input_conflicts":[],"ambiguous":false}
```
### absent-type
Empty elf object: image type still unknown; identical result.
```json
{"rows":["P 1007 7 488905f21f0000 ax 1"],"header":{"pointer_variable":"3000","local_word":{"candidate":"4000","status":"unproven","evidence":["RESET","STORAGE"]},"load":{"value":null,"status":"unproven"},"runtime_pointer":null,"runtime_local_word":null,"pointer_file_offset":null,"local_word_storage":"unknown"},"sidecar":[{"site":"1007","class":"role","reason":"POINTER_RESET"},{"site":"1007","class":"source","reason":"REGISTER"}],"blockers":["LOCAL_WORD_UNPROVEN"],"input_conflicts":[],"ambiguous":false}
```
### null-type
Null type: image type unknown; identical result.
```json
{"rows":["P 1007 7 488905f21f0000 ax 1"],"header":{"pointer_variable":"3000","local_word":{"candidate":"4000","status":"unproven","evidence":["RESET","STORAGE"]},"load":{"value":null,"status":"unproven"},"runtime_pointer":null,"runtime_local_word":null,"pointer_file_offset":null,"local_word_storage":"unknown"},"sidecar":[{"site":"1007","class":"role","reason":"POINTER_RESET"},{"site":"1007","class":"source","reason":"REGISTER"}],"blockers":["LOCAL_WORD_UNPROVEN"],"input_conflicts":[],"ambiguous":false}
```
### no-reset
Only `movq 0x1ff9(%rip),%rax` (1000, a read of P: 1007 + 0x1ff9 = 3000) and `ret`: no memory write, no pointer assignment, no wait store, no sidecar entries. P = 3000 (the pointer variable the load reads). No symbol, no reset, no usable initializer: no candidate (null), evidence empty (no candidate means no STORAGE), unproven.
```json
{"rows":[],"header":{"pointer_variable":"3000","local_word":{"candidate":null,"status":"unproven","evidence":[]},"load":{"value":null,"status":"unproven"},"runtime_pointer":null,"runtime_local_word":null,"pointer_file_offset":null,"local_word_storage":"unknown"},"sidecar":[],"blockers":["LOCAL_WORD_UNPROVEN"],"input_conflicts":[],"ambiguous":false}
```

## 38-typeless-runtime-and-mapping
Common: candidate 1007 `c7 00 01 00 00 0a` wait_start imm 0x0a000001; 100d NOP emulated; row `H 1007 100d emulated B 90c3000000000000` (equals the supplied binding bytes). No image type: load null/unproven, runtime addresses null even with bias 70000000, supplied table_load 0 cannot select an image (no conflict determinable; code delta 0 agrees anyway). Local word: default symbol 4000 (SYMBOL) plus storage; initializer bytes not interpreted. Mapping check: image type absent -> CODE_MAPPING_UNPROVEN.
### with-segments
Segment 1: vaddr 1000 offset 1000 filesz 100 backs [1000,1100) incl. referenced code [1000,100f) and binding [100d,1015); probe_file_offset = 1000 + 100d - 1000 = 100d. Segment 2: vaddr 3000 offset 3000 filesz 8 memsz 1004: initializer file offset 3000, fully backed; local object 4000..4003 inside memsz beyond filesz -> zero-fill (STORAGE). No FILE_RANGE_UNBACKED.
```json
{"rows":["H 1007 100d emulated B 90c3000000000000"],"header":{"pointer_variable":"3000","local_word":{"candidate":"4000","status":"established","evidence":["SYMBOL","STORAGE"]},"load":{"value":null,"status":"unproven"},"runtime_pointer":null,"runtime_local_word":null,"probe_file_offset":"100d","pointer_file_offset":"3000","local_word_storage":"zero-fill"},"sidecar":[{"site":"1007","class":"role","reason":"WAIT_START"},{"site":"1007","class":"source","reason":"IMMEDIATE"}],"blockers":["CODE_MAPPING_UNPROVEN"],"input_conflicts":[],"ambiguous":false}
```
### without-segments
No segments: no file offsets, local-word storage kind unknown (synthetic local-object evidence still earns STORAGE); mapping unproven.
```json
{"rows":["H 1007 100d emulated B 90c3000000000000"],"header":{"pointer_variable":"3000","local_word":{"candidate":"4000","status":"established","evidence":["SYMBOL","STORAGE"]},"load":{"value":null,"status":"unproven"},"runtime_pointer":null,"runtime_local_word":null,"probe_file_offset":null,"pointer_file_offset":null,"local_word_storage":"unknown"},"sidecar":[{"site":"1007","class":"role","reason":"WAIT_START"},{"site":"1007","class":"source","reason":"IMMEDIATE"}],"blockers":["CODE_MAPPING_UNPROVEN"],"input_conflicts":[],"ambiguous":false}
```

## 39-typeless-relocation
Common: no image type, so the relocation record (3000 at P) has no interpretation: not usable, neither supports nor conflicts. Reset code as in 37: row `P 1007 7 488905f21f0000 ax 1` (1000 leaq rax = 4000; 1007 movq %rax -> P; reset 1; continuation `ret`); sidecar POINTER_RESET / REGISTER. Load null/unproven; runtime addresses null.
### relative-record
No symbol: candidate from reset+storage = 4000; evidence RESET, STORAGE; no INITIALIZER/RELOCATION; symbol-free proof unproven.
```json
{"rows":["P 1007 7 488905f21f0000 ax 1"],"header":{"pointer_variable":"3000","local_word":{"candidate":"4000","status":"unproven","evidence":["RESET","STORAGE"]},"load":{"value":null,"status":"unproven"},"runtime_pointer":null,"runtime_local_word":null},"sidecar":[{"site":"1007","class":"role","reason":"POINTER_RESET"},{"site":"1007","class":"source","reason":"REGISTER"}],"blockers":["LOCAL_WORD_UNPROVEN"],"input_conflicts":[],"ambiguous":false}
```
### different-addend
Addend 5000 is uninterpreted too: same result, no conflict.
```json
{"rows":["P 1007 7 488905f21f0000 ax 1"],"header":{"pointer_variable":"3000","local_word":{"candidate":"4000","status":"unproven","evidence":["RESET","STORAGE"]},"load":{"value":null,"status":"unproven"},"runtime_pointer":null,"runtime_local_word":null},"sidecar":[{"site":"1007","class":"role","reason":"POINTER_RESET"},{"site":"1007","class":"source","reason":"REGISTER"}],"blockers":["LOCAL_WORD_UNPROVEN"],"input_conflicts":[],"ambiguous":false}
```
### other-type
R_X86_64_64 addend 5000: uninterpreted; same result.
```json
{"rows":["P 1007 7 488905f21f0000 ax 1"],"header":{"pointer_variable":"3000","local_word":{"candidate":"4000","status":"unproven","evidence":["RESET","STORAGE"]},"load":{"value":null,"status":"unproven"},"runtime_pointer":null,"runtime_local_word":null},"sidecar":[{"site":"1007","class":"role","reason":"POINTER_RESET"},{"site":"1007","class":"source","reason":"REGISTER"}],"blockers":["LOCAL_WORD_UNPROVEN"],"input_conflicts":[],"ambiguous":false}
```
### symbol-and-different-addend
Explicit symbol 4000 establishes the address; the uninterpreted relocation (5000) does not conflict; reset 4000 and storage corroborate: SYMBOL, RESET, STORAGE, established.
```json
{"rows":["P 1007 7 488905f21f0000 ax 1"],"header":{"pointer_variable":"3000","local_word":{"candidate":"4000","status":"established","evidence":["SYMBOL","RESET","STORAGE"]},"load":{"value":null,"status":"unproven"},"runtime_pointer":null,"runtime_local_word":null},"sidecar":[{"site":"1007","class":"role","reason":"POINTER_RESET"},{"site":"1007","class":"source","reason":"REGISTER"}],"blockers":[],"input_conflicts":[],"ambiguous":false}
```

## 40-typeless-disagreeing-bytes
Common: no image type; the explicit bytes at 3000 (0x5000 little-endian) are uninterpreted: no INITIALIZER, no conflict with the inherited symbol 4000. Candidate 4000 from the symbol; STORAGE from the default synthetic local word.
### symbol-only
Code is the standard start store: 1007 wait_start imm 0x0a000001, 100d NOP emulated.
```json
{"rows":["H 1007 100d emulated B 90c3000000000000"],"header":{"pointer_variable":"3000","local_word":{"candidate":"4000","status":"established","evidence":["SYMBOL","STORAGE"]}},"sidecar":[{"site":"1007","class":"role","reason":"WAIT_START"},{"site":"1007","class":"source","reason":"IMMEDIATE"}],"blockers":[],"input_conflicts":[],"ambiguous":false}
```
### symbol-and-reset
Code replaced by reset (rax = 4000, 1007 `movq %rax` -> P, `ret`): pointer_reset, row `P 1007 7 488905f21f0000 ax 1`; reset target 4000 agrees with the symbol: SYMBOL, RESET, STORAGE.
```json
{"rows":["P 1007 7 488905f21f0000 ax 1"],"header":{"pointer_variable":"3000","local_word":{"candidate":"4000","status":"established","evidence":["SYMBOL","RESET","STORAGE"]}},"sidecar":[{"site":"1007","class":"role","reason":"POINTER_RESET"},{"site":"1007","class":"source","reason":"REGISTER"}],"blockers":[],"input_conflicts":[],"ambiguous":false}
```

## 41-referenced-code-ranges
Common: ET_EXEC; candidate 1007 wait_start imm; row `H 1007 100d emulated B 90c3000000000000`. Referenced code ranges: [1000,100f) (listed instructions), [2000,2001) (the unselected unreachable `ret`, still listed), [100d,1015) (H binding). No binding_input in the base: probe_file_offset null. Initializer [3000,3008) is in segment 3 (offset 800, filesz 8): pointer_file_offset 800. Deltas: segment 1 vaddr-offset = 1000-200 = e00; segment 2 = 2000-1200 = e00.
### common-delta
All ranges file-backed (segment 1 filesz 100 covers 1000..1100; segment 2 filesz 1 covers [2000,2001)); single nonzero delta e00 -> load e00 established. No blockers.
```json
{"rows":["H 1007 100d emulated B 90c3000000000000"],"header":{"load":{"value":"e00","status":"established"},"probe_file_offset":null,"pointer_file_offset":"800"},"sidecar":[{"site":"1007","class":"role","reason":"WAIT_START"},{"site":"1007","class":"source","reason":"IMMEDIATE"}],"blockers":[],"input_conflicts":[],"ambiguous":false}
```
### unselected-other-delta
Segment 2 offset 1600: delta 2000-1600 = a00 != e00: two different deltas for wholly backed referenced ranges -> unrepresentable, load null.
```json
{"rows":["H 1007 100d emulated B 90c3000000000000"],"header":{"load":{"value":null,"status":"unrepresentable"},"probe_file_offset":null,"pointer_file_offset":"800"},"sidecar":[{"site":"1007","class":"role","reason":"WAIT_START"},{"site":"1007","class":"source","reason":"IMMEDIATE"}],"blockers":["CODE_MAPPING_UNREPRESENTABLE"],"input_conflicts":[],"ambiguous":false}
```
### unselected-unbacked
Segment 2 filesz 0: the unselected instruction [2000,2001) is not file-backed -> FILE_RANGE_UNBACKED; the ET_EXEC load is unproven (a proper subset gives delta e00), null.
```json
{"rows":["H 1007 100d emulated B 90c3000000000000"],"header":{"load":{"value":null,"status":"unproven"},"probe_file_offset":null,"pointer_file_offset":"800"},"sidecar":[{"site":"1007","class":"role","reason":"WAIT_START"},{"site":"1007","class":"source","reason":"IMMEDIATE"}],"blockers":["FILE_RANGE_UNBACKED"],"input_conflicts":[],"ambiguous":false}
```
### emitted-binding-unbacked
Segment 1 filesz f backs [1000,100f) (the listed instructions) but not the H binding range [100d,1015) -> FILE_RANGE_UNBACKED; load null/unproven.
```json
{"rows":["H 1007 100d emulated B 90c3000000000000"],"header":{"load":{"value":null,"status":"unproven"},"probe_file_offset":null,"pointer_file_offset":"800"},"sidecar":[{"site":"1007","class":"role","reason":"WAIT_START"},{"site":"1007","class":"source","reason":"IMMEDIATE"}],"blockers":["FILE_RANGE_UNBACKED"],"input_conflicts":[],"ambiguous":false}
```
### supplied-binding-unbacked
binding_input probe 2000, bytes c3 00.. (matches executable: listed `c3` then zero fill). Its range [2000,2008) is not wholly backed (filesz 1) -> FILE_RANGE_UNBACKED, probe_file_offset null, load null/unproven. The emitted H row range [100d,1015) is backed.
```json
{"rows":["H 1007 100d emulated B 90c3000000000000"],"header":{"load":{"value":null,"status":"unproven"},"probe_file_offset":null,"pointer_file_offset":"800"},"sidecar":[{"site":"1007","class":"role","reason":"WAIT_START"},{"site":"1007","class":"source","reason":"IMMEDIATE"}],"blockers":["FILE_RANGE_UNBACKED"],"input_conflicts":[],"ambiguous":false}
```

## 42-initializer-relocation-types
Common: symbol removed, reset code 1000/1007 (rax = 4000; 1007 movq %rax -> P): row `P 1007 7 488905f21f0000 ax 1`, sidecar POINTER_RESET / REGISTER; explicit local-object storage at 4000. No segments. Local-word candidate from reset+storage = 4000 unless stated.
### relative
ET_DYN, RELATIVE at P addend 4000: INITIALIZER, RELOCATION, RESET, STORAGE agree: established. Load 0 image-only; runtime 3000+70000000, 4000+70000000.
```json
{"rows":["P 1007 7 488905f21f0000 ax 1"],"header":{"pointer_variable":"3000","local_word":{"candidate":"4000","status":"established","evidence":["INITIALIZER","RELOCATION","RESET","STORAGE"]},"load":{"value":"0","status":"image-only"},"runtime_pointer":"70003000","runtime_local_word":"70004000"},"sidecar":[{"site":"1007","class":"role","reason":"POINTER_RESET"},{"site":"1007","class":"source","reason":"REGISTER"}],"blockers":[],"input_conflicts":[],"ambiguous":false}
```
### unsupported-type
Record at P has type R_X86_64_64: interpretation unsupported, no INITIALIZER/RELOCATION, no conflict (its addend is not used): unproven.
```json
{"rows":["P 1007 7 488905f21f0000 ax 1"],"header":{"pointer_variable":"3000","local_word":{"candidate":"4000","status":"unproven","evidence":["RESET","STORAGE"]},"load":{"value":"0","status":"image-only"},"runtime_pointer":"70003000","runtime_local_word":"70004000"},"sidecar":[{"site":"1007","class":"role","reason":"POINTER_RESET"},{"site":"1007","class":"source","reason":"REGISTER"}],"blockers":["LOCAL_WORD_UNPROVEN"],"input_conflicts":[],"ambiguous":false}
```
### other-offset
Relocation at 3008 does not relocate the initializer at 3000: no supported record at P -> initializer unusable; unproven.
```json
{"rows":["P 1007 7 488905f21f0000 ax 1"],"header":{"pointer_variable":"3000","local_word":{"candidate":"4000","status":"unproven","evidence":["RESET","STORAGE"]},"load":{"value":"0","status":"image-only"},"runtime_pointer":"70003000","runtime_local_word":"70004000"},"sidecar":[{"site":"1007","class":"role","reason":"POINTER_RESET"},{"site":"1007","class":"source","reason":"REGISTER"}],"blockers":["LOCAL_WORD_UNPROVEN"],"input_conflicts":[],"ambiguous":false}
```
### mixed-types
One supported and one unsupported record at P: interpretation as a whole unsupported; no INITIALIZER/RELOCATION; no conflict; unproven.
```json
{"rows":["P 1007 7 488905f21f0000 ax 1"],"header":{"pointer_variable":"3000","local_word":{"candidate":"4000","status":"unproven","evidence":["RESET","STORAGE"]},"load":{"value":"0","status":"image-only"},"runtime_pointer":"70003000","runtime_local_word":"70004000"},"sidecar":[{"site":"1007","class":"role","reason":"POINTER_RESET"},{"site":"1007","class":"source","reason":"REGISTER"}],"blockers":["LOCAL_WORD_UNPROVEN"],"input_conflicts":[],"ambiguous":false}
```
### repeated-addend
Two identical supported records supply the same evidence once: established.
```json
{"rows":["P 1007 7 488905f21f0000 ax 1"],"header":{"pointer_variable":"3000","local_word":{"candidate":"4000","status":"established","evidence":["INITIALIZER","RELOCATION","RESET","STORAGE"]},"load":{"value":"0","status":"image-only"},"runtime_pointer":"70003000","runtime_local_word":"70004000"},"sidecar":[{"site":"1007","class":"role","reason":"POINTER_RESET"},{"site":"1007","class":"source","reason":"REGISTER"}],"blockers":[],"input_conflicts":[],"ambiguous":false}
```
### different-addends
Two supported records with addends 4000 and 5000: conflicting interpreted identities; no unique initializer candidate; the reset+storage candidate 4000 is retained.
```json
{"rows":["P 1007 7 488905f21f0000 ax 1"],"header":{"pointer_variable":"3000","local_word":{"candidate":"4000","status":"conflicting","evidence":["INITIALIZER","RELOCATION","RESET","STORAGE"]},"load":{"value":"0","status":"image-only"},"runtime_pointer":"70003000","runtime_local_word":"70004000"},"sidecar":[{"site":"1007","class":"role","reason":"POINTER_RESET"},{"site":"1007","class":"source","reason":"REGISTER"}],"blockers":["LOCAL_WORD_CONFLICT"],"input_conflicts":["LOCAL_WORD_EVIDENCE_CONFLICT"],"ambiguous":false}
```
### fixed-without-relocation
ET_EXEC, no relocation at P: the raw initializer 0x4000 is the address (INITIALIZER); no relocation needed; reset and storage agree: established. ET_EXEC without segments: load null/unproven; runtime addresses are the fixed VAs.
```json
{"rows":["P 1007 7 488905f21f0000 ax 1"],"header":{"pointer_variable":"3000","local_word":{"candidate":"4000","status":"established","evidence":["INITIALIZER","RESET","STORAGE"]},"load":{"value":null,"status":"unproven"},"runtime_pointer":"3000","runtime_local_word":"4000"},"sidecar":[{"site":"1007","class":"role","reason":"POINTER_RESET"},{"site":"1007","class":"source","reason":"REGISTER"}],"blockers":[],"input_conflicts":[],"ambiguous":false}
```
### fixed-with-relocation
ET_EXEC with a relocation record at P (any type): raw-value interpretation unavailable, the record earns no RELOCATION and no conflict: RESET, STORAGE only, unproven.
```json
{"rows":["P 1007 7 488905f21f0000 ax 1"],"header":{"pointer_variable":"3000","local_word":{"candidate":"4000","status":"unproven","evidence":["RESET","STORAGE"]},"load":{"value":null,"status":"unproven"},"runtime_pointer":"3000","runtime_local_word":"4000"},"sidecar":[{"site":"1007","class":"role","reason":"POINTER_RESET"},{"site":"1007","class":"source","reason":"REGISTER"}],"blockers":["LOCAL_WORD_UNPROVEN"],"input_conflicts":[],"ambiguous":false}
```

## 43-relative-addend-and-file-bytes
Common: ET_DYN, bias 70000000, reset code (row `P 1007 7 488905f21f0000 ax 1`, sidecar POINTER_RESET / REGISTER). Referenced code ranges [1000,100f) (listed instructions, assignment [1007,100e), continuation [100e,100f)) are inside segment 1 (1000..1100, offset 1000, delta 0) -> load 0 established. Initializer [3000,3008) is in segment 2 (offset 3000, filesz 1004): pointer_file_offset 3000, fully file-backed. The local object [4000,4004) lies wholly inside filesz -> storage `file`. For a supported RELATIVE record the raw bytes are replaced, not added. Runtime: 70003000, 70004000.
### raw-different
Raw 0x5000, addend 4000: relocation-derived 4000 agrees with reset and storage: INITIALIZER, RELOCATION, RESET, STORAGE; established.
```json
{"rows":["P 1007 7 488905f21f0000 ax 1"],"header":{"pointer_variable":"3000","local_word":{"candidate":"4000","status":"established","evidence":["INITIALIZER","RELOCATION","RESET","STORAGE"]},"load":{"value":"0","status":"established"},"runtime_pointer":"70003000","runtime_local_word":"70004000","pointer_file_offset":"3000","local_word_storage":"file"},"sidecar":[{"site":"1007","class":"role","reason":"POINTER_RESET"},{"site":"1007","class":"source","reason":"REGISTER"}],"blockers":[],"input_conflicts":[],"ambiguous":false}
```
### raw-equal
Raw 0x4000 equals the addend: same evidence once; established.
```json
{"rows":["P 1007 7 488905f21f0000 ax 1"],"header":{"pointer_variable":"3000","local_word":{"candidate":"4000","status":"established","evidence":["INITIALIZER","RELOCATION","RESET","STORAGE"]},"load":{"value":"0","status":"established"},"runtime_pointer":"70003000","runtime_local_word":"70004000","pointer_file_offset":"3000","local_word_storage":"file"},"sidecar":[{"site":"1007","class":"role","reason":"POINTER_RESET"},{"site":"1007","class":"source","reason":"REGISTER"}],"blockers":[],"input_conflicts":[],"ambiguous":false}
```
### raw-zero
Raw zero is replaced by the addend 4000: established.
```json
{"rows":["P 1007 7 488905f21f0000 ax 1"],"header":{"pointer_variable":"3000","local_word":{"candidate":"4000","status":"established","evidence":["INITIALIZER","RELOCATION","RESET","STORAGE"]},"load":{"value":"0","status":"established"},"runtime_pointer":"70003000","runtime_local_word":"70004000","pointer_file_offset":"3000","local_word_storage":"file"},"sidecar":[{"site":"1007","class":"role","reason":"POINTER_RESET"},{"site":"1007","class":"source","reason":"REGISTER"}],"blockers":[],"input_conflicts":[],"ambiguous":false}
```
### addend-different
Addend 5000 (raw 0x5000 irrelevant): initializer-derived 5000 vs reset 4000 -> conflicting; candidate from reset+storage 4000.
```json
{"rows":["P 1007 7 488905f21f0000 ax 1"],"header":{"pointer_variable":"3000","local_word":{"candidate":"4000","status":"conflicting","evidence":["INITIALIZER","RELOCATION","RESET","STORAGE"]},"load":{"value":"0","status":"established"},"runtime_pointer":"70003000","runtime_local_word":"70004000","pointer_file_offset":"3000","local_word_storage":"file"},"sidecar":[{"site":"1007","class":"role","reason":"POINTER_RESET"},{"site":"1007","class":"source","reason":"REGISTER"}],"blockers":["LOCAL_WORD_CONFLICT"],"input_conflicts":["LOCAL_WORD_EVIDENCE_CONFLICT"],"ambiguous":false}
```

## 44-local-word-storage
Common: ET_EXEC; candidate 1007 wait_start imm; row `H 1007 100d emulated B 90c3000000000000`; sidecar WAIT_START / IMMEDIATE. Code segment (1000, offset 200, filesz 100) backs all referenced code [1000,100f), [100d,1015); delta e00 -> load e00 established. Initializer [3000,3008) in segment 2 (offset 800, filesz 8) is file-backed: pointer_file_offset 800; fixed image, no relocation -> raw 0x4000 usable (INITIALIZER) and agrees with the symbol 4000. No reset code. Segment 2 covers memory [3000, 3000+memsz).
### outside-memory
memsz 8: the object [4000,4004) is outside every segment -> unmapped: candidate retained, no STORAGE, conflicting.
```json
{"rows":["H 1007 100d emulated B 90c3000000000000"],"header":{"pointer_variable":"3000","local_word":{"candidate":"4000","status":"conflicting","evidence":["SYMBOL","INITIALIZER"]},"local_word_storage":"unmapped","pointer_file_offset":"800","load":{"value":"e00","status":"established"}},"sidecar":[{"site":"1007","class":"role","reason":"WAIT_START"},{"site":"1007","class":"source","reason":"IMMEDIATE"}],"blockers":["LOCAL_WORD_CONFLICT"],"input_conflicts":["LOCAL_WORD_EVIDENCE_CONFLICT"],"ambiguous":false}
```
### partial-object
memsz 1003: memory ends at 4003, so the four-byte object (4000..4003) is only partly inside -> unmapped; same result.
```json
{"rows":["H 1007 100d emulated B 90c3000000000000"],"header":{"pointer_variable":"3000","local_word":{"candidate":"4000","status":"conflicting","evidence":["SYMBOL","INITIALIZER"]},"local_word_storage":"unmapped","pointer_file_offset":"800","load":{"value":"e00","status":"established"}},"sidecar":[{"site":"1007","class":"role","reason":"WAIT_START"},{"site":"1007","class":"source","reason":"IMMEDIATE"}],"blockers":["LOCAL_WORD_CONFLICT"],"input_conflicts":["LOCAL_WORD_EVIDENCE_CONFLICT"],"ambiguous":false}
```
### zero-fill-object
memsz 1004: wholly in memory, beyond filesz -> zero-fill; STORAGE earned; established.
```json
{"rows":["H 1007 100d emulated B 90c3000000000000"],"header":{"pointer_variable":"3000","local_word":{"candidate":"4000","status":"established","evidence":["SYMBOL","INITIALIZER","STORAGE"]},"local_word_storage":"zero-fill","pointer_file_offset":"800","load":{"value":"e00","status":"established"}},"sidecar":[{"site":"1007","class":"role","reason":"WAIT_START"},{"site":"1007","class":"source","reason":"IMMEDIATE"}],"blockers":[],"input_conflicts":[],"ambiguous":false}
```
### file-object
filesz and memsz 1004: the object is wholly file-backed -> `file`; established.
```json
{"rows":["H 1007 100d emulated B 90c3000000000000"],"header":{"pointer_variable":"3000","local_word":{"candidate":"4000","status":"established","evidence":["SYMBOL","INITIALIZER","STORAGE"]},"local_word_storage":"file","pointer_file_offset":"800","load":{"value":"e00","status":"established"}},"sidecar":[{"site":"1007","class":"role","reason":"WAIT_START"},{"site":"1007","class":"source","reason":"IMMEDIATE"}],"blockers":[],"input_conflicts":[],"ambiguous":false}
```
### without-segments
elf is only {type: ET_EXEC}: no segments: storage kind unknown, synthetic local-object evidence earns STORAGE; initializer synthetic bytes usable for ET_EXEC; load null/unproven (ET_EXEC needs backed ranges); no file offset; mapping check lacks segment evidence -> CODE_MAPPING_UNPROVEN.
```json
{"rows":["H 1007 100d emulated B 90c3000000000000"],"header":{"pointer_variable":"3000","local_word":{"candidate":"4000","status":"established","evidence":["SYMBOL","INITIALIZER","STORAGE"]},"local_word_storage":"unknown","pointer_file_offset":null,"load":{"value":null,"status":"unproven"}},"sidecar":[{"site":"1007","class":"role","reason":"WAIT_START"},{"site":"1007","class":"source","reason":"IMMEDIATE"}],"blockers":["CODE_MAPPING_UNPROVEN"],"input_conflicts":[],"ambiguous":false}
```

## 45-unbacked-code-load
Common: candidate 1007 wait_start imm, 100d NOP emulated, row `H 1007 100d emulated B 90c3000000000000`. Referenced code ranges [1000,100f) and binding [100d,1015). Segment 2 (3000, offset 800, filesz 8, memsz 1004): initializer offset 800, object zero-fill. Local-word candidate 4000 from the default symbol (SYMBOL, STORAGE; INITIALIZER only when the ET_EXEC initializer is usable and backed).
### fixed-partial
ET_EXEC seg0 offset 200 filesz 8: delta e00; instruction 1007 (1007-100c) and the binding range are not wholly backed (only 1000..1007); initializer and storage as common; ET_EXEC with one backed range subset: load null/unproven. FILE_RANGE_UNBACKED only.
```json
{"rows":["H 1007 100d emulated B 90c3000000000000"],"header":{"pointer_variable":"3000","local_word":{"candidate":"4000","status":"established","evidence":["SYMBOL","INITIALIZER","STORAGE"]},"load":{"value":null,"status":"unproven"},"probe_file_offset":null,"pointer_file_offset":"800","local_word_storage":"zero-fill"},"sidecar":[{"site":"1007","class":"role","reason":"WAIT_START"},{"site":"1007","class":"source","reason":"IMMEDIATE"}],"blockers":["FILE_RANGE_UNBACKED"],"input_conflicts":[],"ambiguous":false}
```
### pie-partial
ET_DYN, seg0 offset 1000 (delta 0), filesz 8: partly unbacked -> load 0 image-only; no relocation at P in a PIE, so the initializer is unusable (no INITIALIZER); file offsets remain derivable.
```json
{"rows":["H 1007 100d emulated B 90c3000000000000"],"header":{"pointer_variable":"3000","local_word":{"candidate":"4000","status":"established","evidence":["SYMBOL","STORAGE"]},"load":{"value":"0","status":"image-only"},"probe_file_offset":null,"pointer_file_offset":"800","local_word_storage":"zero-fill"},"sidecar":[{"site":"1007","class":"role","reason":"WAIT_START"},{"site":"1007","class":"source","reason":"IMMEDIATE"}],"blockers":["FILE_RANGE_UNBACKED"],"input_conflicts":[],"ambiguous":false}
```
### fixed-none
ET_EXEC filesz 0: no code backed; load null/unproven; FILE_RANGE_UNBACKED only.
```json
{"rows":["H 1007 100d emulated B 90c3000000000000"],"header":{"pointer_variable":"3000","local_word":{"candidate":"4000","status":"established","evidence":["SYMBOL","INITIALIZER","STORAGE"]},"load":{"value":null,"status":"unproven"},"probe_file_offset":null,"pointer_file_offset":"800","local_word_storage":"zero-fill"},"sidecar":[{"site":"1007","class":"role","reason":"WAIT_START"},{"site":"1007","class":"source","reason":"IMMEDIATE"}],"blockers":["FILE_RANGE_UNBACKED"],"input_conflicts":[],"ambiguous":false}
```
### pie-none
ET_DYN filesz 0 offset 1000: load 0 image-only; unbacked.
```json
{"rows":["H 1007 100d emulated B 90c3000000000000"],"header":{"pointer_variable":"3000","local_word":{"candidate":"4000","status":"established","evidence":["SYMBOL","STORAGE"]},"load":{"value":"0","status":"image-only"},"probe_file_offset":null,"pointer_file_offset":"800","local_word_storage":"zero-fill"},"sidecar":[{"site":"1007","class":"role","reason":"WAIT_START"},{"site":"1007","class":"source","reason":"IMMEDIATE"}],"blockers":["FILE_RANGE_UNBACKED"],"input_conflicts":[],"ambiguous":false}
```
### fixed-complete
filesz 100 backs all code; delta e00 nonzero; load e00 established; probe offset 200+0xd = 20d.
```json
{"rows":["H 1007 100d emulated B 90c3000000000000"],"header":{"pointer_variable":"3000","local_word":{"candidate":"4000","status":"established","evidence":["SYMBOL","INITIALIZER","STORAGE"]},"load":{"value":"e00","status":"established"},"probe_file_offset":"20d","pointer_file_offset":"800","local_word_storage":"zero-fill"},"sidecar":[{"site":"1007","class":"role","reason":"WAIT_START"},{"site":"1007","class":"source","reason":"IMMEDIATE"}],"blockers":[],"input_conflicts":[],"ambiguous":false}
```
### pie-complete
ET_DYN offset 1000 filesz 100: delta 0, all backed -> load 0 established; probe offset 1000+0xd = 100d; no relocation -> initializer unusable.
```json
{"rows":["H 1007 100d emulated B 90c3000000000000"],"header":{"pointer_variable":"3000","local_word":{"candidate":"4000","status":"established","evidence":["SYMBOL","STORAGE"]},"load":{"value":"0","status":"established"},"probe_file_offset":"100d","pointer_file_offset":"800","local_word_storage":"zero-fill"},"sidecar":[{"site":"1007","class":"role","reason":"WAIT_START"},{"site":"1007","class":"source","reason":"IMMEDIATE"}],"blockers":[],"input_conflicts":[],"ambiguous":false}
```
### pie-nonzero-delta
ET_DYN with seg0 offset 200 (delta e00 on the backed part): nonzero delta in ET_DYN is a positive contradiction -> unrepresentable, load null; code also partly unbacked (filesz 8) -> both blockers.
```json
{"rows":["H 1007 100d emulated B 90c3000000000000"],"header":{"pointer_variable":"3000","local_word":{"candidate":"4000","status":"established","evidence":["SYMBOL","STORAGE"]},"load":{"value":null,"status":"unrepresentable"},"probe_file_offset":null,"pointer_file_offset":"800","local_word_storage":"zero-fill"},"sidecar":[{"site":"1007","class":"role","reason":"WAIT_START"},{"site":"1007","class":"source","reason":"IMMEDIATE"}],"blockers":["CODE_MAPPING_UNREPRESENTABLE","FILE_RANGE_UNBACKED"],"input_conflicts":[],"ambiguous":false}
```
### fixed-zero-delta
ET_EXEC with seg0 offset 1000 (delta 0): zero delta in ET_EXEC -> unrepresentable; also partly unbacked -> both blockers.
```json
{"rows":["H 1007 100d emulated B 90c3000000000000"],"header":{"pointer_variable":"3000","local_word":{"candidate":"4000","status":"established","evidence":["SYMBOL","INITIALIZER","STORAGE"]},"load":{"value":null,"status":"unrepresentable"},"probe_file_offset":null,"pointer_file_offset":"800","local_word_storage":"zero-fill"},"sidecar":[{"site":"1007","class":"role","reason":"WAIT_START"},{"site":"1007","class":"source","reason":"IMMEDIATE"}],"blockers":["CODE_MAPPING_UNREPRESENTABLE","FILE_RANGE_UNBACKED"],"input_conflicts":[],"ambiguous":false}
```
### fixed-without-segments
ET_EXEC without segments: no file offsets, storage unknown; load null/unproven; absent segment evidence -> CODE_MAPPING_UNPROVEN.
```json
{"rows":["H 1007 100d emulated B 90c3000000000000"],"header":{"pointer_variable":"3000","local_word":{"candidate":"4000","status":"established","evidence":["SYMBOL","INITIALIZER","STORAGE"]},"load":{"value":null,"status":"unproven"},"probe_file_offset":null,"pointer_file_offset":null,"local_word_storage":"unknown"},"sidecar":[{"site":"1007","class":"role","reason":"WAIT_START"},{"site":"1007","class":"source","reason":"IMMEDIATE"}],"blockers":["CODE_MAPPING_UNPROVEN"],"input_conflicts":[],"ambiguous":false}
```
### pie-without-segments
ET_DYN without segments: load 0 image-only; CODE_MAPPING_UNPROVEN; no relocation -> no INITIALIZER.
```json
{"rows":["H 1007 100d emulated B 90c3000000000000"],"header":{"pointer_variable":"3000","local_word":{"candidate":"4000","status":"established","evidence":["SYMBOL","STORAGE"]},"load":{"value":"0","status":"image-only"},"probe_file_offset":null,"pointer_file_offset":null,"local_word_storage":"unknown"},"sidecar":[{"site":"1007","class":"role","reason":"WAIT_START"},{"site":"1007","class":"source","reason":"IMMEDIATE"}],"blockers":["CODE_MAPPING_UNPROVEN"],"input_conflicts":[],"ambiguous":false}
```
### initializer-unbacked
Code filesz 100 backed (load e00 established, probe 20d); seg1 filesz 7 -> initializer [3000,3008) not wholly file-backed: FILE_RANGE_UNBACKED, no INITIALIZER, pointer_file_offset null; local object still zero-fill within memsz.
```json
{"rows":["H 1007 100d emulated B 90c3000000000000"],"header":{"pointer_variable":"3000","local_word":{"candidate":"4000","status":"established","evidence":["SYMBOL","STORAGE"]},"load":{"value":"e00","status":"established"},"probe_file_offset":"20d","pointer_file_offset":null,"local_word_storage":"zero-fill"},"sidecar":[{"site":"1007","class":"role","reason":"WAIT_START"},{"site":"1007","class":"source","reason":"IMMEDIATE"}],"blockers":["FILE_RANGE_UNBACKED"],"input_conflicts":[],"ambiguous":false}
```

## 46-local-word-symbol-shapes
Common: candidate 1007 wait_start imm, 100d NOP emulated, row `H 1007 100d emulated B 90c3000000000000`; no reset code; ET_EXEC with no segments: raw initializer 0x4000 usable (INITIALIZER); local-word storage kind unknown (no segments) but synthetic local-object evidence earns STORAGE.
### inherited
Inherited default symbol 4000, agreeing with the initializer.
```json
{"rows":["H 1007 100d emulated B 90c3000000000000"],"header":{"pointer_variable":"3000","local_word":{"candidate":"4000","status":"established","evidence":["SYMBOL","INITIALIZER","STORAGE"]},"local_word_storage":"unknown"},"sidecar":[{"site":"1007","class":"role","reason":"WAIT_START"},{"site":"1007","class":"source","reason":"IMMEDIATE"}],"blockers":[],"input_conflicts":[],"ambiguous":false}
```
### string
Explicit string symbol 4000: same evidence as the default.
```json
{"rows":["H 1007 100d emulated B 90c3000000000000"],"header":{"pointer_variable":"3000","local_word":{"candidate":"4000","status":"established","evidence":["SYMBOL","INITIALIZER","STORAGE"]},"local_word_storage":"unknown"},"sidecar":[{"site":"1007","class":"role","reason":"WAIT_START"},{"site":"1007","class":"source","reason":"IMMEDIATE"}],"blockers":[],"input_conflicts":[],"ambiguous":false}
```
### address-object
Object form with address 4000: identical symbol evidence.
```json
{"rows":["H 1007 100d emulated B 90c3000000000000"],"header":{"pointer_variable":"3000","local_word":{"candidate":"4000","status":"established","evidence":["SYMBOL","INITIALIZER","STORAGE"]},"local_word_storage":"unknown"},"sidecar":[{"site":"1007","class":"role","reason":"WAIT_START"},{"site":"1007","class":"source","reason":"IMMEDIATE"}],"blockers":[],"input_conflicts":[],"ambiguous":false}
```
### different-address-object
Symbol {address 5000} with explicit local object at 5000: the symbol is selected first (candidate 5000, STORAGE for 5000); the usable initializer names 4000 -> conflicting identities.
```json
{"rows":["H 1007 100d emulated B 90c3000000000000"],"header":{"pointer_variable":"3000","local_word":{"candidate":"5000","status":"conflicting","evidence":["SYMBOL","INITIALIZER","STORAGE"]},"local_word_storage":"unknown"},"sidecar":[{"site":"1007","class":"role","reason":"WAIT_START"},{"site":"1007","class":"source","reason":"IMMEDIATE"}],"blockers":["LOCAL_WORD_CONFLICT"],"input_conflicts":["LOCAL_WORD_EVIDENCE_CONFLICT"],"ambiguous":false}
```
### explicit-null
Symbol removed; no reset; the usable initializer 4000 selects the candidate (its target has default local-object storage); symbol-free proof lacks a reset -> unproven.
```json
{"rows":["H 1007 100d emulated B 90c3000000000000"],"header":{"pointer_variable":"3000","local_word":{"candidate":"4000","status":"unproven","evidence":["INITIALIZER","STORAGE"]},"local_word_storage":"unknown"},"sidecar":[{"site":"1007","class":"role","reason":"WAIT_START"},{"site":"1007","class":"source","reason":"IMMEDIATE"}],"blockers":["LOCAL_WORD_UNPROVEN"],"input_conflicts":[],"ambiguous":false}
```

## Ambiguities
none
