# sites-v1 r3 — hand answers (writer: sonnet)

Conventions used throughout (all derived from CONTRACT.md):

- `P = 3000`; a rip-relative `movq` whose displacement resolves to 3000 loads/stores the pointer variable. A pointer loaded from it is `W` (wait-word address). `leaq` to 3000 only takes the address of `P`.
- `B` binding bytes are the eight bytes starting at the probe address, from listed instruction bytes; unlisted bytes are zero-filled (contract 6, binding exercises).
- Hex constants are lowercase without leading zeros (`0a000001` is `a000001`).
- When no `elf` key is supplied the image type is unknown, so `INITIALIZER` is not an available evidence category (it needs an image-appropriate interpretation); the default symbol (4000) is `SYMBOL` evidence and the default synthetic local-word storage is `STORAGE` evidence. `RESET` is listed only where a reset assignment to 4000 is actually in the graph.
- Sidecar entries for one site are ordered by ASCII class: call, control, direct-word, execution, latch, pointer, role, route, source, unrelated, wait.

## 01-immediate-start
### base
Candidate 1007 (len 6, `c7000100000a`): movl $0x0a000001,(%rax). rax was loaded from P at 1000 (8-byte load from 3000), so destination = wait-word; role wait_start; value source immediate, 0x0a000001 (nonzero constant). No source-instance relationships supplied.
Placement: search forward from 100d; 100d is a one-byte NOP (`90`), emulated, no independent entry (entries only 1000). Eligible, so probe 100d, kind emulated. B bytes from 100d: `90 c3` then zeros.
```json
{
  "rows": ["H 1007 100d emulated B 90c3000000000000"],
  "header": null,
  "sidecar": [
    {"site":"1007","class":"role","reason":"WAIT_START"},
    {"site":"1007","class":"source","reason":"IMMEDIATE"}
  ],
  "blockers": [],
  "input_conflicts": [],
  "ambiguous": false
}
```

## 02-immediate-end
### base
Candidate 1007 (len 6, `c70000000000`): movl $0,(%rax); destination wait-word (rax loaded from P); role wait_end; immediate 0.
Placement: forward from 100d: `addq $8,%rsp` (`4883c408`) is not emulated and is not a boundary; 1011 `ret` is a boundary. No emulated candidate. Immediate-next: 100d is decoded, same block, no entry, not an inventory write (register arithmetic) -> kind singlestep. B from 100d: `48 83 c4 08 c3` + zeros.
```json
{
  "rows": ["H 1007 100d singlestep B 4883c408c3000000"],
  "header": null,
  "sidecar": [
    {"site":"1007","class":"role","reason":"WAIT_END"},
    {"site":"1007","class":"source","reason":"IMMEDIATE"}
  ],
  "blockers": [],
  "input_conflicts": [],
  "ambiguous": false
}
```

## 03-register-zero
### base
Candidate 1009 (len 2, `8908`): movl %ecx,(%rax). 1007 `xorl %ecx,%ecx` (full-register zeroing, single predecessor) proves ecx = 0 at the store. Destination: rax from P load at 1000, unclobbered. Role wait_end; value source register ecx, proven constant 0 (remains a register source).
Placement: 100b NOP, emulated, no entry -> probe 100b emulated (no on-store fallback is needed, so no register refusal).
```json
{
  "rows": ["H 1009 100b emulated B 90c3000000000000"],
  "header": null,
  "sidecar": [
    {"site":"1009","class":"role","reason":"WAIT_END"},
    {"site":"1009","class":"source","reason":"REGISTER"}
  ],
  "blockers": [],
  "input_conflicts": [],
  "ambiguous": false
}
```

## 04-register-constant
### base
Candidate 100c (len 2, `8908`): movl %ecx,(%rax). 1007 `movl $0x0a000001,%ecx` (5 bytes) is the sole definition on the only path. Role wait_start; source register ecx, constant 0x0a000001. Destination via rax from the P load.
Placement: 100e NOP emulated, no entry -> probe 100e.
```json
{
  "rows": ["H 100c 100e emulated B 90c3000000000000"],
  "header": null,
  "sidecar": [
    {"site":"100c","class":"role","reason":"WAIT_START"},
    {"site":"100c","class":"source","reason":"REGISTER"}
  ],
  "blockers": [],
  "input_conflicts": [],
  "ambiguous": false
}
```

## 05-immediate-widths
### base
Three writers, each through W (rax loaded from P in its own function), none a four-byte store:
- 1007 (len 3, `c60001`): movb $1,(%rax) — writes 1 byte at W. Destination wait-word; role unresolved (unsupported width); source immediate 1. Placement facts: 100a NOP would be an eligible emulated probe.
- 1107 (len 5, `66c7000100`): movw $1,(%rax) — 2 bytes at W. Same; 110c NOP would be the emulated probe.
- 1207 (len 7, `48c7000100000a`): movq $0x0a000001,(%rax) — 8 bytes at W (sign-extended immediate). Same; 120e NOP would be the probe.
Only UNSUPPORTED_WAIT_WIDTH applies to each (the instruction is a MOV; VALUE_UNPROVEN is not added for an unsupported width).
```json
{
  "rows": [
    "R 1007 wait UNSUPPORTED_WAIT_WIDTH",
    "R 1107 wait UNSUPPORTED_WAIT_WIDTH",
    "R 1207 wait UNSUPPORTED_WAIT_WIDTH"
  ],
  "header": null,
  "sidecar": [
    {"site":"1007","class":"role","reason":"UNRESOLVED"},
    {"site":"1007","class":"source","reason":"IMMEDIATE"},
    {"site":"1007","class":"wait","reason":"UNSUPPORTED_WAIT_WIDTH"},
    {"site":"1107","class":"role","reason":"UNRESOLVED"},
    {"site":"1107","class":"source","reason":"IMMEDIATE"},
    {"site":"1107","class":"wait","reason":"UNSUPPORTED_WAIT_WIDTH"},
    {"site":"1207","class":"role","reason":"UNRESOLVED"},
    {"site":"1207","class":"source","reason":"IMMEDIATE"},
    {"site":"1207","class":"wait","reason":"UNSUPPORTED_WAIT_WIDTH"}
  ],
  "blockers": ["REQUIRED_SITE_REFUSED"],
  "input_conflicts": [],
  "ambiguous": false
}
```

## 06-join-clobber
### base
Candidate 1016 (len 2, `8908`): movl %ecx,(%rax); destination wait-word (rax from P load, never clobbered). Two predecessors: the `je` edge 100e->1016 carries ecx = 0x0a000001; the fallthrough 1010 `movl %esi,%ecx` makes ecx = esi (unconstrained, no wait-event provenance). 1014/1015 NOPs are unreachable padding and supply no facts. So ecx is neither a constant on every path, nor zero, nor traced to a wait-start argument: role wait_unknown, source register ecx, domain unknown. Refusal VALUE_UNPROVEN (only applicable reason). Placement fact kept in prose: 1018 NOP emulated would be the probe.
```json
{
  "rows": ["R 1016 wait VALUE_UNPROVEN"],
  "header": null,
  "sidecar": [
    {"site":"1016","class":"role","reason":"WAIT_UNKNOWN"},
    {"site":"1016","class":"source","reason":"REGISTER"},
    {"site":"1016","class":"wait","reason":"VALUE_UNPROVEN"}
  ],
  "blockers": ["REQUIRED_SITE_REFUSED"],
  "input_conflicts": [],
  "ambiguous": false
}
```

## 07-pointer-and-pointee
### base
f:
- 1000 `leaq` takes the address of P (3000) into rax: not a write, not W.
- 1007 (len 3, `488938`): movq %rdi,(%rax) writes eight bytes to P; rdi = shared PGPROC.wait_event_info -> pointer_set; source register rdi (`di`), supported. Continuation 100a (`movq (%rax),%rdx`, a load): decoded, same fragment, no entry, not a write, not a trap; rdi untouched. Supported -> `P 1007 3 488938 di 0`.
- 100a loads the pointer value into rdx (= shared word W). 100d (len 6, `c7020100000a`): movl $0x0a000001,(%rdx) is a four-byte store to W: wait_start, immediate 0x0a000001. Placement: 1013 NOP emulated, no entry -> probe 1013.
partial_pointer_writer:
- 1100 leaq -> P address in rax. 1107 (len 6, `c70000000000`): movl $0,(%rax) is a four-byte immediate write to the low half of P. Resulting 64-bit pointer unproven. Applicable pointer reasons: POINTER_VALUE_UNPROVEN, UNSUPPORTED_POINTER_WIDTH, UNSUPPORTED_POINTER_INSTRUCTION; first is the R reason. Role unresolved, source immediate (0). Continuation 110d NOP is safe (not applicable).
```json
{
  "rows": [
    "P 1007 3 488938 di 0",
    "H 100d 1013 emulated B 90c3000000000000",
    "R 1107 pointer POINTER_VALUE_UNPROVEN"
  ],
  "header": null,
  "sidecar": [
    {"site":"1007","class":"role","reason":"POINTER_SET"},
    {"site":"1007","class":"source","reason":"REGISTER"},
    {"site":"100d","class":"role","reason":"WAIT_START"},
    {"site":"100d","class":"source","reason":"IMMEDIATE"},
    {"site":"1107","class":"pointer","reason":"POINTER_VALUE_UNPROVEN"},
    {"site":"1107","class":"pointer","reason":"UNSUPPORTED_POINTER_INSTRUCTION"},
    {"site":"1107","class":"pointer","reason":"UNSUPPORTED_POINTER_WIDTH"},
    {"site":"1107","class":"role","reason":"UNRESOLVED"},
    {"site":"1107","class":"source","reason":"IMMEDIATE"}
  ],
  "blockers": ["REQUIRED_SITE_REFUSED"],
  "input_conflicts": [],
  "ambiguous": false
}
```

## 08-helper-names-and-calls
### base
Classification is by assigned address, not helper name.
- Function named `pgstat_set_wait_event_storage`: 1000 `leaq` gives 1000+7+0x2ff9 = 4000 (the local word); 1007 (len 7, `488905f21f0000`) movq %rax,0x1ff2(%rip) -> 1007+7+0x1ff2 = 3000 = P. Assigned value local word -> pointer_reset (reset=1). Source rax (`ax`). Continuation 100e `ret`: decoded, same fragment, no entry (entries 1000/1100/1200), allowed. -> `P 1007 7 488905f21f0000 ax 1`.
- Function named `pgstat_reset_wait_event_storage`: 1100 (len 7, `48893df91e0000`) movq %rdi,0x1ef9(%rip) -> 3000; rdi = shared word -> pointer_set, source rdi (`di`). Continuation 1107 `ret` allowed. -> `P 1100 7 48893df91e0000 di 0`.
- Caller 1200: `call 1100` (e8 fbfeffff, 1205 - 0x105 = 1100) and 1205 `call 1000` (e8 f6fdffff, 120a - 0x20a = 1000). Both targets are listed pointer-assignment helpers: POINTER_HELPER_CALL at 1200 and 1205; calls are not extra P rows.
Header: P is 3000 (all assignments use it); local-word candidate 4000 from the default symbol; reset assignment at 1007 proven (address computation 4000) with default local-object storage; no `elf` key, so no initializer evidence. Status established, evidence SYMBOL, RESET, STORAGE.
```json
{
  "rows": [
    "P 1007 7 488905f21f0000 ax 1",
    "P 1100 7 48893df91e0000 di 0"
  ],
  "header": {
    "pointer_variable": "3000",
    "local_word": {"candidate": "4000", "status": "established", "evidence": ["SYMBOL","RESET","STORAGE"]}
  },
  "sidecar": [
    {"site":"1007","class":"role","reason":"POINTER_RESET"},
    {"site":"1007","class":"source","reason":"REGISTER"},
    {"site":"1100","class":"role","reason":"POINTER_SET"},
    {"site":"1100","class":"source","reason":"REGISTER"},
    {"site":"1200","class":"call","reason":"POINTER_HELPER_CALL"},
    {"site":"1205","class":"call","reason":"POINTER_HELPER_CALL"}
  ],
  "blockers": [],
  "input_conflicts": [],
  "ambiguous": false
}
```

## 09-inline-reset
### base
- 1000 `leaq` -> 4000 into rsi. 1007 (len 7, `488935f21f0000`) movq %rsi,0x1ff2(%rip) -> 3000: pointer_reset, source rsi (`si`). Continuation 100e (`movq 0x1feb(%rip),%rax`, a load from P at 3000): decoded, no entry, not a write, rsi intact. -> `P 1007 7 488935f21f0000 si 1`. Debug inline instance `pgstat_reset_wait_event_storage` 1000-100e covers it.
- 100e loads P's value into rax: after the reset assignment, pointer = 4000, so rax = local word W. 1015 (len 6, `c70000000000`) movl $0,(%rax): wait_end, immediate 0; inline instance `pgstat_report_wait_end` 100e-101b covers it, one-to-one. Placement: 101b NOP emulated, no entry -> probe 101b.
Header: pointer_variable 3000; local-word candidate 4000 by default symbol, reset 1007 proven, default storage; no elf -> no initializer category. Established.
```json
{
  "rows": [
    "P 1007 7 488935f21f0000 si 1",
    "H 1015 101b emulated B 90c3000000000000"
  ],
  "header": {
    "pointer_variable": "3000",
    "local_word": {"candidate": "4000", "status": "established", "evidence": ["SYMBOL","RESET","STORAGE"]}
  },
  "sidecar": [
    {"site":"1007","class":"role","reason":"POINTER_RESET"},
    {"site":"1007","class":"source","reason":"REGISTER"},
    {"site":"1015","class":"role","reason":"WAIT_END"},
    {"site":"1015","class":"source","reason":"IMMEDIATE"}
  ],
  "blockers": [],
  "input_conflicts": [],
  "ambiguous": false
}
```

## 10-pointer-register-and-entry
### base
- 1000 (len 7, `4c8905f91f0000`) movq %r8,0x1ff9(%rip) -> 3000. r8 = shared word -> pointer_set (value proven), but r8 is not one of di/ax/cx/si/dx: UNSUPPORTED_POINTER_REGISTER. Continuation 1007 NOP has no entry (the only direct jump is `1200 jmp 1107`, encoded e9 02ffffff: 1205 - 0xfe = 1107), so no continuation refusal. Source register.
- 1100 (len 7, `48893df91e0000`) movq %rdi,0x1ef9(%rip) -> 3000: pointer_set, register rdi extractable. Continuation 1107 is the direct jump target of 1200: UNSAFE_POINTER_CONTINUATION. Register applicable reasons: only that one.
```json
{
  "rows": [
    "R 1000 pointer UNSUPPORTED_POINTER_REGISTER",
    "R 1100 pointer UNSAFE_POINTER_CONTINUATION"
  ],
  "header": null,
  "sidecar": [
    {"site":"1000","class":"pointer","reason":"UNSUPPORTED_POINTER_REGISTER"},
    {"site":"1000","class":"role","reason":"POINTER_SET"},
    {"site":"1000","class":"source","reason":"REGISTER"},
    {"site":"1100","class":"pointer","reason":"UNSAFE_POINTER_CONTINUATION"},
    {"site":"1100","class":"role","reason":"POINTER_SET"},
    {"site":"1100","class":"source","reason":"REGISTER"}
  ],
  "blockers": ["REQUIRED_SITE_REFUSED"],
  "input_conflicts": [],
  "ambiguous": false
}
```

## 11-alternate-entry
### base
Candidate 1007 (len 6, `c7000100000a`): wait_start, immediate 0x0a000001, W from P load.
`1100 jmp 100d` (e9 08ffffff: 1105 - 0xf8 = 100d) makes 100d (`addl %ecx,%ecx`) an independent entry. Search from 100d: first instruction has an entry -> stop (the NOP at 100f is not reachable by crossing). Immediate-next is 100d: has an entry -> forbidden. On-store: supported four-byte immediate store, constant 0x0a000001 -> `atstore a000001`. B from 1007: `c7 00 01 00 00 0a 01 c9`.
```json
{
  "rows": ["H 1007 1007 atstore a000001 B c7000100000a01c9"],
  "header": null,
  "sidecar": [
    {"site":"1007","class":"execution","reason":"STORE_AUTHENTICITY_REQUIRED"},
    {"site":"1007","class":"role","reason":"WAIT_START"},
    {"site":"1007","class":"source","reason":"IMMEDIATE"}
  ],
  "blockers": [],
  "input_conflicts": [],
  "ambiguous": false
}
```

## 12-bounded-jump-table
### base
Candidate 1007: wait_start immediate 0x0a000001 (len 6).
Dispatch 1105 (`ff24cd00500000`, 7 bytes) is guarded by `cmpl $1,%ecx; ja 1110` with rcx a zero-extended 32-bit index, so index <= 1: table 5000..5010 (two 8-byte entries) is fully bounded. Entries: 0x100d and 0x1010 (little-endian), both instruction boundaries. Hence 100d and 1010 are independent entries; no unresolved indirect jump.
Placement: forward from 100d: entry -> stop. Immediate-next 100d: entry -> forbidden. On-store.
```json
{
  "rows": ["H 1007 1007 atstore a000001 B c7000100000a01c9"],
  "header": null,
  "sidecar": [
    {"site":"1007","class":"execution","reason":"STORE_AUTHENTICITY_REQUIRED"},
    {"site":"1007","class":"role","reason":"WAIT_START"},
    {"site":"1007","class":"source","reason":"IMMEDIATE"}
  ],
  "blockers": [],
  "input_conflicts": [],
  "ambiguous": false
}
```

## 13-unbounded-jump-table
### base
Candidate 1007: wait_start immediate 0x0a000001. Dispatch 1100 (`jmp *0x5000(,%rcx,8)`) in the same function f has no index bound and `extent: null`: incompletely bounded jump-table dispatch -> UNRESOLVED_INDIRECT_JUMP at 1100. Enumerated readable targets (0x1000, 0x100e) still count as entries. The unresolved dispatch forbids after-store placement throughout f, so neither the 100d NOP (emulated) nor the immediate successor 100d is allowed (the NOP would otherwise be eligible). On-store with constant. Unresolved indirect control handled conservatively is a sidecar obligation, not a blocker.
```json
{
  "rows": ["H 1007 1007 atstore a000001 B c7000100000a90c3"],
  "header": null,
  "sidecar": [
    {"site":"1007","class":"execution","reason":"STORE_AUTHENTICITY_REQUIRED"},
    {"site":"1007","class":"role","reason":"WAIT_START"},
    {"site":"1007","class":"source","reason":"IMMEDIATE"},
    {"site":"1100","class":"control","reason":"UNRESOLVED_INDIRECT_JUMP"}
  ],
  "blockers": [],
  "input_conflicts": [],
  "ambiguous": false
}
```

## 14-second-store
### base
Two four-byte stores through the same W:
- 1007 (len 6): wait_start, immediate 0x0a000001. Forward search from 100d: 100d is another wait-word store (inventory member) -> stop. Immediate-next 100d is an inventory-write barrier -> forbidden. On-store, B from 1007: `c7 00 01 00 00 0a c7 00`.
- 100d (len 6, `c70000000000`): wait_end, immediate 0. Forward from 1013: NOP, emulated, no entry -> probe 1013.
```json
{
  "rows": [
    "H 1007 1007 atstore a000001 B c7000100000ac700",
    "H 100d 1013 emulated B 90c3000000000000"
  ],
  "header": null,
  "sidecar": [
    {"site":"1007","class":"execution","reason":"STORE_AUTHENTICITY_REQUIRED"},
    {"site":"1007","class":"role","reason":"WAIT_START"},
    {"site":"1007","class":"source","reason":"IMMEDIATE"},
    {"site":"100d","class":"role","reason":"WAIT_END"},
    {"site":"100d","class":"source","reason":"IMMEDIATE"}
  ],
  "blockers": [],
  "input_conflicts": [],
  "ambiguous": false
}
```

## 15-interior-byte-target
### base
Candidate 1007 (len 6, bytes occupy 1007..100c): movl $0x0a000001,(%rax); conditional facts: wait-word destination, wait_start, immediate 0x0a000001. `1100 jmp 1009` (e9 04ffffff: 1105 - 0xfc = 1009) matches its transfer, but 1009 is inside the store: INTERIOR_INSTRUCTION_TARGET input conflict, a decode conflict for the affected region -> `R 1007 wait DECODE_CONFLICT`. The decode is not certified, so role is unresolved (conditional facts in prose only). Placement is not assessed beyond that (100d NOP would be a probe under the unrepaired decode). Required R row => REQUIRED_SITE_REFUSED; the conflict has a required R row, so no INPUT_INCONSISTENT.
```json
{
  "rows": ["R 1007 wait DECODE_CONFLICT"],
  "header": null,
  "sidecar": [
    {"site":"1007","class":"role","reason":"UNRESOLVED"},
    {"site":"1007","class":"source","reason":"IMMEDIATE"},
    {"site":"1007","class":"wait","reason":"DECODE_CONFLICT"}
  ],
  "blockers": ["REQUIRED_SITE_REFUSED"],
  "input_conflicts": ["INTERIOR_INSTRUCTION_TARGET"],
  "ambiguous": false
}
```

## 16-unresolved-cold-jump
### base
Candidate 1007: wait_start immediate 0x0a000001. 100e `jmp 1100` (e9 ed000000: 1013 + 0xed = 1100) goes to the cold fragment of the same function, whose `1100 jmp *%r11` (`41ffe3`) is an unresolved indirect jump (targets null). It forbids after-store placement throughout f and its cold fragments, including the NOP at 100d and the immediate successor. On-store, B from 1007: `c7 00 01 00 00 0a 90 e9`.
```json
{
  "rows": ["H 1007 1007 atstore a000001 B c7000100000a90e9"],
  "header": null,
  "sidecar": [
    {"site":"1007","class":"execution","reason":"STORE_AUTHENTICITY_REQUIRED"},
    {"site":"1007","class":"role","reason":"WAIT_START"},
    {"site":"1007","class":"source","reason":"IMMEDIATE"},
    {"site":"1100","class":"control","reason":"UNRESOLVED_INDIRECT_JUMP"}
  ],
  "blockers": [],
  "input_conflicts": [],
  "ambiguous": false
}
```

## 17-call-boundaries
### base
direct function:
- 1007 (len 6): wait_start immediate 0x0a000001. 100d is `call 2000` (e8 ee0f0000: 1012 + 0xfee = 2000), a direct relative call (e8): emulated, no entry, and the terminating call may itself carry the probe -> probe 100d emulated. B from 100d: `e8 ee 0f 00 00 90 c3 00`. Summary for 2000 says wait_effects unknown -> WAIT_EFFECTS_UNPROVEN at 100d.
indirect function:
- 1107 (len 6): wait_start immediate 0x0a000001. 110d is `call *%rbp` (`ffd5`), an indirect call, not emulated (and a boundary). Immediate-next: 110d decoded, same block, no entry, not an inventory write; may be an indirect call -> singlestep at 110d. B: `ff d5 90 c3 00 00 00 00`. Unsummarized indirect call -> WAIT_EFFECTS_UNPROVEN at 110d.
```json
{
  "rows": [
    "H 1007 100d emulated B e8ee0f000090c300",
    "H 1107 110d singlestep B ffd590c300000000"
  ],
  "header": null,
  "sidecar": [
    {"site":"1007","class":"role","reason":"WAIT_START"},
    {"site":"1007","class":"source","reason":"IMMEDIATE"},
    {"site":"100d","class":"call","reason":"WAIT_EFFECTS_UNPROVEN"},
    {"site":"1107","class":"role","reason":"WAIT_START"},
    {"site":"1107","class":"source","reason":"IMMEDIATE"},
    {"site":"110d","class":"call","reason":"WAIT_EFFECTS_UNPROVEN"}
  ],
  "blockers": [],
  "input_conflicts": [],
  "ambiguous": false
}
```

## 18-terminating-branch
### base
Candidate 1007: wait_start immediate 0x0a000001. Forward: 100d `testl %edi,%edi` (not emulated, not a boundary), then 100f `jne 1020` (750f: 1011 + 0xf = 1020), a direct conditional jump (70-7f), emulated, no entry; the terminating branch carries the probe -> 100f emulated. B from 100f: `75 0f c3 00 ...`.
```json
{
  "rows": ["H 1007 100f emulated B 750fc30000000000"],
  "header": null,
  "sidecar": [
    {"site":"1007","class":"role","reason":"WAIT_START"},
    {"site":"1007","class":"source","reason":"IMMEDIATE"}
  ],
  "blockers": [],
  "input_conflicts": [],
  "ambiguous": false
}
```

## 19-trap-boundary
### base
Candidate 1007: wait_start immediate 0x0a000001. Forward: 100d `addq $8,%rsp` not emulated; 1011 `ud2` is a trap boundary -> stop; the NOP at 1013 is unreachable past the trap. Immediate-next 100d: decoded, same block, no entry, not a write -> singlestep. B from 100d: `48 83 c4 08 0f 0b 90 c3`.
```json
{
  "rows": ["H 1007 100d singlestep B 4883c4080f0b90c3"],
  "header": null,
  "sidecar": [
    {"site":"1007","class":"role","reason":"WAIT_START"},
    {"site":"1007","class":"source","reason":"IMMEDIATE"}
  ],
  "blockers": [],
  "input_conflicts": [],
  "ambiguous": false
}
```

## 20-function-boundary
### base
Candidate 1007: wait_start immediate 0x0a000001. f ends at 100d; g starts at 100d (listed entry, function-fragment boundary). Search stops at the boundary; immediate successor lies in another fragment and has an entry -> forbidden. On-store, B from 1007: `c7 00 01 00 00 0a 90 c3`.
```json
{
  "rows": ["H 1007 1007 atstore a000001 B c7000100000a90c3"],
  "header": null,
  "sidecar": [
    {"site":"1007","class":"execution","reason":"STORE_AUTHENTICITY_REQUIRED"},
    {"site":"1007","class":"role","reason":"WAIT_START"},
    {"site":"1007","class":"source","reason":"IMMEDIATE"}
  ],
  "blockers": [],
  "input_conflicts": [],
  "ambiguous": false
}
```

## 21-unreachable-padding
### base
1007 `jmp 100b` (eb02: 1009 + 2) skips the unreachable padding NOPs at 1009/100a (no predecessor facts). The store is at 100b (len 6): wait_start immediate 0x0a000001, W from P load at 1000 (the jump preserves rax). 100b is a branch target (1007 and 1014 `jne`: 75f5, 1016 - 0xb = 100b), allowed because the target is at the original store. Forward from 1011: NOP, emulated, no entry -> probe 1011. B from 1011: `90 85 c9 75 f5 c3 00 00`.
```json
{
  "rows": ["H 100b 1011 emulated B 9085c975f5c30000"],
  "header": null,
  "sidecar": [
    {"site":"100b","class":"role","reason":"WAIT_START"},
    {"site":"100b","class":"source","reason":"IMMEDIATE"}
  ],
  "blockers": [],
  "input_conflicts": [],
  "ambiguous": false
}
```

## 22-shared-and-duplicated
### base
merged: one physical end store at 1010 (len 6, `c70000000000`), wait_end immediate 0, reached from `jne 1010` (1009) and `jmp 1010` (100b); the NOPs 100d-100f are unreachable padding. Source instances A (line 10, range 1010-1016) and B (line 12, empty range 1010-1010) both map to this single instruction; source_facts explain B (zero-edi arm executes the end at line 12 via the shared jump), so the empty range is explained, not a missing store. Exactly one row (no duplicate attachment). Placement: forward from 1016: NOP, no entry -> probe 1016.
duplicated: instance C (line 20) maps to two physical stores, 110b (len 6) and 1115 (len 6, entry from `jne 1115`: 750a, 110b + 0xa = 1115; entry at the store is allowed). Each is a wait_end immediate 0 with its own row; probes 1111 and 111b (NOPs).
```json
{
  "rows": [
    "H 1010 1016 emulated B 90c3000000000000",
    "H 110b 1111 emulated B 90c3000000000000",
    "H 1115 111b emulated B 90c3000000000000"
  ],
  "header": null,
  "sidecar": [
    {"site":"1010","class":"role","reason":"WAIT_END"},
    {"site":"1010","class":"source","reason":"IMMEDIATE"},
    {"site":"110b","class":"role","reason":"WAIT_END"},
    {"site":"110b","class":"source","reason":"IMMEDIATE"},
    {"site":"1115","class":"role","reason":"WAIT_END"},
    {"site":"1115","class":"source","reason":"IMMEDIATE"}
  ],
  "blockers": [],
  "input_conflicts": [],
  "ambiguous": false
}
```

## 23-register-on-store
### dynamic
Candidate 1007 (len 2, `8918`): movl %ebx,(%rax); destination W; ebx = wait-event argument, any nonzero event: role wait_start, source register ebx, dynamic nonzero domain. 1009 (NOP) is the target of `1100 jmp 1009` (e9 04ffffff: 1105 - 0xfc), so it is an independent entry: search blocked, immediate successor blocked. On-store is required but the source is a register -> UNSUPPORTED_ONSTORE_REGISTER.
```json
{
  "rows": ["R 1007 wait UNSUPPORTED_ONSTORE_REGISTER"],
  "header": null,
  "sidecar": [
    {"site":"1007","class":"role","reason":"WAIT_START"},
    {"site":"1007","class":"source","reason":"REGISTER"},
    {"site":"1007","class":"wait","reason":"UNSUPPORTED_ONSTORE_REGISTER"}
  ],
  "blockers": ["REQUIRED_SITE_REFUSED"],
  "input_conflicts": [],
  "ambiguous": false
}
```
### known-zero
ebx exactly 0 -> proven zero: role wait_end, source register ebx (proven constant 0). Same entry at 1009 forces on-store; a register source, even a proven constant, is refused.
```json
{
  "rows": ["R 1007 wait UNSUPPORTED_ONSTORE_REGISTER"],
  "header": null,
  "sidecar": [
    {"site":"1007","class":"role","reason":"WAIT_END"},
    {"site":"1007","class":"source","reason":"REGISTER"},
    {"site":"1007","class":"wait","reason":"UNSUPPORTED_ONSTORE_REGISTER"}
  ],
  "blockers": ["REQUIRED_SITE_REFUSED"],
  "input_conflicts": [],
  "ambiguous": false
}
```
### known-event
ebx exactly 0x0a000001 -> role wait_start, source register ebx, constant 0x0a000001. On-store still needed and still a register source -> refused.
```json
{
  "rows": ["R 1007 wait UNSUPPORTED_ONSTORE_REGISTER"],
  "header": null,
  "sidecar": [
    {"site":"1007","class":"role","reason":"WAIT_START"},
    {"site":"1007","class":"source","reason":"REGISTER"},
    {"site":"1007","class":"wait","reason":"UNSUPPORTED_ONSTORE_REGISTER"}
  ],
  "blockers": ["REQUIRED_SITE_REFUSED"],
  "input_conflicts": [],
  "ambiguous": false
}
```

## 24-latch-r15
### base
Latch loop (wait word loaded from P at 1000, 1022):
- 1007 (len 2, `8938`) movl %edi,(%rax): wait_start, register edi, dynamic nonzero wait-event argument.
- 1029 (len 6) movl $0,(%rax): wait_end, immediate 0.
- Controls (not memory writers): 1017 `js 1009` after `testq %r15,%r15` — retry on negative timeout: wes1; 1020 `jg 1009` after `subq $1,%r15; testq %r15,%r15` — positive retry: wes2; 1056 `jmp 1022` on the 100d `jne 1050` already-set-latch path to the common end store, with the word still set: wes3. Both retry sites test/decrement r15 -> latch=r15 (r14 only addresses the latch byte; r8 is irrelevant).
- Family: 1007 start connects (via loop, the call 2000 summarized as exactly one epoll_wait, and the 1050 latch-set path) to end 1029. Hooks requested epoll,pread: epoll hooks present, all three latch controls qualified; the 1050 path is the specified latch point-event path covered by wes3. Kernel mode complete, so C rows with route `epoll+latch`, reason LATCH_PATHS. The covered register-source start gets no on-store refusal.
- B bytes: wes1 at 1017 `78 f0 49 83 ef 01 4d 85`; wes2 at 1020 `7f e7 48 8b 05 d7 1f 00`; wes3 at 1056 `eb ca` + zeros.
- 1100-1106 is a separate function with `testq %rax,%rax; js 1106` and no wait family: NOT_LATCH_CONTROL at 1103.
- Call 2000 has a summary naming its kernel call, so no WAIT_EFFECTS_UNPROVEN.
```json
{
  "rows": [
    "C 1007 epoll+latch LATCH_PATHS",
    "H 1017 1017 wes1 B 78f04983ef014d85",
    "H 1020 1020 wes2 B 7fe7488b05d71f00",
    "C 1029 epoll+latch LATCH_PATHS",
    "H 1056 1056 wes3 B ebca000000000000"
  ],
  "header": {"latch": "r15", "hooks": ["epoll","pread"]},
  "sidecar": [
    {"site":"1007","class":"role","reason":"WAIT_START"},
    {"site":"1007","class":"source","reason":"REGISTER"},
    {"site":"1017","class":"role","reason":"WES1"},
    {"site":"1017","class":"source","reason":"NOT_APPLICABLE"},
    {"site":"1020","class":"role","reason":"WES2"},
    {"site":"1020","class":"source","reason":"NOT_APPLICABLE"},
    {"site":"1029","class":"role","reason":"WAIT_END"},
    {"site":"1029","class":"source","reason":"IMMEDIATE"},
    {"site":"1056","class":"role","reason":"WES3"},
    {"site":"1056","class":"source","reason":"NOT_APPLICABLE"},
    {"site":"1103","class":"unrelated","reason":"NOT_LATCH_CONTROL"}
  ],
  "blockers": [],
  "input_conflicts": [],
  "ambiguous": false
}
```

## 25-latch-rbx
### base
Identical structure to scenario 24, but both retry sites test/decrement `%rbx` (`4885db`, `4883eb01`); r15 is an unrelated signed value, never touched. latch=rbx. Controls: 1017 `js` (wes1), 1020 `jg` (wes2), 1056 `jmp 1022` (wes3). 1007 register start (edi, dynamic nonzero), 1029 immediate zero end; kernel route epoll+latch complete -> C rows. 1103 `js` in the unrelated function -> NOT_LATCH_CONTROL. B bytes: 1017 `78 f0 48 83 eb 01 48 85`; 1020 `7f e7 48 8b 05 d7 1f 00`; 1056 `eb ca` + zeros.
```json
{
  "rows": [
    "C 1007 epoll+latch LATCH_PATHS",
    "H 1017 1017 wes1 B 78f04883eb014885",
    "H 1020 1020 wes2 B 7fe7488b05d71f00",
    "C 1029 epoll+latch LATCH_PATHS",
    "H 1056 1056 wes3 B ebca000000000000"
  ],
  "header": {"latch": "rbx", "hooks": ["epoll","pread"]},
  "sidecar": [
    {"site":"1007","class":"role","reason":"WAIT_START"},
    {"site":"1007","class":"source","reason":"REGISTER"},
    {"site":"1017","class":"role","reason":"WES1"},
    {"site":"1017","class":"source","reason":"NOT_APPLICABLE"},
    {"site":"1020","class":"role","reason":"WES2"},
    {"site":"1020","class":"source","reason":"NOT_APPLICABLE"},
    {"site":"1029","class":"role","reason":"WAIT_END"},
    {"site":"1029","class":"source","reason":"IMMEDIATE"},
    {"site":"1056","class":"role","reason":"WES3"},
    {"site":"1056","class":"source","reason":"NOT_APPLICABLE"},
    {"site":"1103","class":"unrelated","reason":"NOT_LATCH_CONTROL"}
  ],
  "blockers": [],
  "input_conflicts": [],
  "ambiguous": false
}
```

## 26-read-coverage
### complete-wrapper
Stores: 1007 (len 6, class byte 0x0a): wait_start immediate 0x0a000015 through W (rbx loaded from P); 1012 (len 6): wait_end immediate 0. Call 2000 exactly one pread64/preadv syscall on every normal path; pread route needs both entry+exit hooks of pread64 and preadv: `pread` is requested. Class test on the active start word: 0x0a000015 >> 24 = 0x0a, passes (the end zero is not tested). Complete -> kernel mode, C rows `pread IO_PATHS` for both. The summary states wait effects (no word writes), so no WAIT_EFFECTS_UNPROVEN.
```json
{
  "rows": [
    "C 1007 pread IO_PATHS",
    "C 1012 pread IO_PATHS"
  ],
  "header": {"hooks": ["epoll","pread"]},
  "sidecar": [
    {"site":"1007","class":"role","reason":"WAIT_START"},
    {"site":"1007","class":"source","reason":"IMMEDIATE"},
    {"site":"1012","class":"role","reason":"WAIT_END"},
    {"site":"1012","class":"source","reason":"IMMEDIATE"}
  ],
  "blockers": [],
  "input_conflicts": [],
  "ambiguous": false
}
```
### normal-no-syscall-path
The wrapper may return normally without a syscall: an ordinary uncovered no-syscall return -> KERNEL_NORMAL_PATH_UNCOVERED for the family {1007, 1012}; kernel mode withdrawn, store-probe placement for both. 1007: forward from 100d: `call 2000` direct e8, emulated, no entry -> probe 100d; B `e8 ee 0f 00 00 c7 03 00`. 1012: forward from 1018: NOP emulated -> probe 1018.
```json
{
  "rows": [
    "H 1007 100d emulated B e8ee0f0000c70300",
    "H 1012 1018 emulated B 90c3000000000000"
  ],
  "header": {"hooks": ["epoll","pread"]},
  "sidecar": [
    {"site":"1007","class":"role","reason":"WAIT_START"},
    {"site":"1007","class":"route","reason":"KERNEL_NORMAL_PATH_UNCOVERED"},
    {"site":"1007","class":"source","reason":"IMMEDIATE"},
    {"site":"1012","class":"role","reason":"WAIT_END"},
    {"site":"1012","class":"route","reason":"KERNEL_NORMAL_PATH_UNCOVERED"},
    {"site":"1012","class":"source","reason":"IMMEDIATE"}
  ],
  "blockers": [],
  "input_conflicts": [],
  "ambiguous": false
}
```

## 27-shared-read-write-end
### read-hooks
Stores (W from rbx = P load): 100b read start (imm 0x0a000015), 1020 write start (imm 0x0a000018), 1030 shared end (imm 0). Each start connects to 1030 (jmp 1016->1030, 102b->1030): one family. Read arm needs `pread` (enabled); write arm needs `pwrite` (hooks requested epoll,pread only) -> KERNEL_HOOKS_MISSING; kernel mode is withdrawn for the entire family, union cause propagated to all three stores. Store-probe placement: 100b -> 1011 `call 2000` (e8) emulated, B `e8 ea 0f 00 00 eb 18 00`; 1020 -> 1026 `call 2100` emulated, B `e8 d5 10 00 00 eb 03 00`; 1030 -> 1036 NOP, B `90 c3 ...`. Class tests would pass (0x0a) but are moot.
```json
{
  "rows": [
    "H 100b 1011 emulated B e8ea0f0000eb1800",
    "H 1020 1026 emulated B e8d5100000eb0300",
    "H 1030 1036 emulated B 90c3000000000000"
  ],
  "header": {"hooks": ["epoll","pread"]},
  "sidecar": [
    {"site":"100b","class":"role","reason":"WAIT_START"},
    {"site":"100b","class":"route","reason":"KERNEL_HOOKS_MISSING"},
    {"site":"100b","class":"source","reason":"IMMEDIATE"},
    {"site":"1020","class":"role","reason":"WAIT_START"},
    {"site":"1020","class":"route","reason":"KERNEL_HOOKS_MISSING"},
    {"site":"1020","class":"source","reason":"IMMEDIATE"},
    {"site":"1030","class":"role","reason":"WAIT_END"},
    {"site":"1030","class":"route","reason":"KERNEL_HOOKS_MISSING"},
    {"site":"1030","class":"source","reason":"IMMEDIATE"}
  ],
  "blockers": [],
  "input_conflicts": [],
  "ambiguous": false
}
```
### read-and-write-hooks
Hooks epoll,pread,pwrite all enabled; both arms call exactly one listed syscall on every normal path; both start words have class 0x0a. Kernel mode for the whole family: 100b route `pread`, 1020 route `pwrite`, shared end 1030 names the union `pread+pwrite` (ordered pread, pwrite).
```json
{
  "rows": [
    "C 100b pread IO_PATHS",
    "C 1020 pwrite IO_PATHS",
    "C 1030 pread+pwrite IO_PATHS"
  ],
  "header": {"hooks": ["epoll","pread","pwrite"]},
  "sidecar": [
    {"site":"100b","class":"role","reason":"WAIT_START"},
    {"site":"100b","class":"source","reason":"IMMEDIATE"},
    {"site":"1020","class":"role","reason":"WAIT_START"},
    {"site":"1020","class":"source","reason":"IMMEDIATE"},
    {"site":"1030","class":"role","reason":"WAIT_END"},
    {"site":"1030","class":"source","reason":"IMMEDIATE"}
  ],
  "blockers": [],
  "input_conflicts": [],
  "ambiguous": false
}
```

## 28-uring-and-event-class
### uring-enabled
1007 (len 6): wait_start imm 0x0a000002 (class 0x0a); 1012: wait_end imm 0. Call 2200: exactly one `io_uring_enter` on every normal path; hooks include uring; kernel mode complete -> `C ... uring IO_PATHS`.
```json
{
  "rows": [
    "C 1007 uring IO_PATHS",
    "C 1012 uring IO_PATHS"
  ],
  "header": {"hooks": ["epoll","pread","pwrite","uring"]},
  "sidecar": [
    {"site":"1007","class":"role","reason":"WAIT_START"},
    {"site":"1007","class":"source","reason":"IMMEDIATE"},
    {"site":"1012","class":"role","reason":"WAIT_END"},
    {"site":"1012","class":"source","reason":"IMMEDIATE"}
  ],
  "blockers": [],
  "input_conflicts": [],
  "ambiguous": false
}
```
### uring-disabled
Hooks epoll,pread,pwrite lack uring -> KERNEL_HOOKS_MISSING on both members; kernel withdrawn. 1007: `call 2200` at 100d (e8 ee 11 00 00, 1012 + 0x11ee = 2200) emulated, probe 100d, B `e8 ee 11 00 00 c7 03 00`; 1012: NOP at 1018, probe 1018.
```json
{
  "rows": [
    "H 1007 100d emulated B e8ee110000c70300",
    "H 1012 1018 emulated B 90c3000000000000"
  ],
  "header": {"hooks": ["epoll","pread","pwrite"]},
  "sidecar": [
    {"site":"1007","class":"role","reason":"WAIT_START"},
    {"site":"1007","class":"route","reason":"KERNEL_HOOKS_MISSING"},
    {"site":"1007","class":"source","reason":"IMMEDIATE"},
    {"site":"1012","class":"role","reason":"WAIT_END"},
    {"site":"1012","class":"route","reason":"KERNEL_HOOKS_MISSING"},
    {"site":"1012","class":"source","reason":"IMMEDIATE"}
  ],
  "blockers": [],
  "input_conflicts": [],
  "ambiguous": false
}
```
### other-event-class
Store 1007 replaced by `c70301000005`: immediate 0x05000001, class byte 0x05 != 0x0a; uring hook enabled but the file-I/O route fails the event-class test -> KERNEL_EVENT_CLASS_UNSUPPORTED for the family (both members); store probes as in uring-disabled (100d call emulated with B `e8 ee 11 00 00 c7 03 00`; 1018 NOP).
```json
{
  "rows": [
    "H 1007 100d emulated B e8ee110000c70300",
    "H 1012 1018 emulated B 90c3000000000000"
  ],
  "header": {"hooks": ["epoll","pread","pwrite","uring"]},
  "sidecar": [
    {"site":"1007","class":"role","reason":"WAIT_START"},
    {"site":"1007","class":"route","reason":"KERNEL_EVENT_CLASS_UNSUPPORTED"},
    {"site":"1007","class":"source","reason":"IMMEDIATE"},
    {"site":"1012","class":"role","reason":"WAIT_END"},
    {"site":"1012","class":"route","reason":"KERNEL_EVENT_CLASS_UNSUPPORTED"},
    {"site":"1012","class":"source","reason":"IMMEDIATE"}
  ],
  "blockers": [],
  "input_conflicts": [],
  "ambiguous": false
}
```

## 29-local-word-without-symbol
All variants share: `local_word_symbol` null (default 4000 symbol removed), ET_DYN with bias 0x70000000, no segments. Code: 1000 `leaq` -> 1000+7+0x2ff9 = 4000; 1007 (len 7, `488905f21f0000`) movq %rax,0x1ff2(%rip) -> 3000 = P; assigned value is the process-local word (address computation + explicit local-object storage data at 4000), so pointer_reset, source rax (`ax`); continuation 100e `ret` allowed. This site-level classification is kept in every variant. Header: pointer variable 3000 (proven from the assignment target and the 8-byte data object); load: ET_DYN selects 0, but no segments are supplied so code translation cannot be confirmed -> `{value:"0", status:"image-only"}`; runtime_pointer 70000000+3000 = 70003000; runtime_local_word 70004000 (retained candidate 4000). Check requested: local-word only (no mapping check, so no CODE_MAPPING_UNPROVEN).
### matching-relocation
R_X86_64_RELATIVE at 3000 addend 4000: relocated initializer 4000 agrees with the reset target 4000 and storage 4000. Complete symbol-free proof -> established; evidence INITIALIZER, RELOCATION, RESET, STORAGE.
```json
{
  "rows": ["P 1007 7 488905f21f0000 ax 1"],
  "header": {
    "pointer_variable": "3000",
    "local_word": {"candidate": "4000", "status": "established", "evidence": ["INITIALIZER","RELOCATION","RESET","STORAGE"]},
    "load": {"value": "0", "status": "image-only"},
    "runtime_pointer": "70003000",
    "runtime_local_word": "70004000"
  },
  "sidecar": [
    {"site":"1007","class":"role","reason":"POINTER_RESET"},
    {"site":"1007","class":"source","reason":"REGISTER"}
  ],
  "blockers": [],
  "input_conflicts": [],
  "ambiguous": false
}
```
### conflicting-relocation
Addend 5000: relocated initializer says 5000 but reset target and storage say 4000: inconsistent usable evidence -> conflicting; candidate chosen from proven reset target with storage = 4000; disagreeing categories are all retained. LOCAL_WORD_CONFLICT (not also UNPROVEN) and conflict code LOCAL_WORD_EVIDENCE_CONFLICT. The P row stays (site-level reset identity does not depend on the header evidence).
```json
{
  "rows": ["P 1007 7 488905f21f0000 ax 1"],
  "header": {
    "pointer_variable": "3000",
    "local_word": {"candidate": "4000", "status": "conflicting", "evidence": ["INITIALIZER","RELOCATION","RESET","STORAGE"]},
    "load": {"value": "0", "status": "image-only"},
    "runtime_pointer": "70003000",
    "runtime_local_word": "70004000"
  },
  "sidecar": [
    {"site":"1007","class":"role","reason":"POINTER_RESET"},
    {"site":"1007","class":"source","reason":"REGISTER"}
  ],
  "blockers": ["LOCAL_WORD_CONFLICT"],
  "input_conflicts": ["LOCAL_WORD_EVIDENCE_CONFLICT"],
  "ambiguous": false
}
```
### missing-relocation
No relocations: the PIE initializer is null and unrelocated, so it earns neither INITIALIZER nor RELOCATION; the symbol-free proof is incomplete (fail-closed). Reset target and storage agree (candidate 4000 retained, evidence RESET, STORAGE). Missing evidence, not a conflict: LOCAL_WORD_UNPROVEN, no conflict code, status unproven.
```json
{
  "rows": ["P 1007 7 488905f21f0000 ax 1"],
  "header": {
    "pointer_variable": "3000",
    "local_word": {"candidate": "4000", "status": "unproven", "evidence": ["RESET","STORAGE"]},
    "load": {"value": "0", "status": "image-only"},
    "runtime_pointer": "70003000",
    "runtime_local_word": "70004000"
  },
  "sidecar": [
    {"site":"1007","class":"role","reason":"POINTER_RESET"},
    {"site":"1007","class":"source","reason":"REGISTER"}
  ],
  "blockers": ["LOCAL_WORD_UNPROVEN"],
  "input_conflicts": [],
  "ambiguous": false
}
```

## 30-identity-debug-and-binding
Common derivation. Candidate 1007 (len 6): wait_start immediate 0x0a000001; NOP at 100d eligible emulated (entries: only 1000; no entry) -> probe 100d, B from 100d: `90 c3` + zero-fill (inside the 1000-1100 RX segment, fully file-backed). Executable build-id 1111...1111. ELF: ET_EXEC; code segment RX vaddr 1000 offset 200: file_offset = 200 + va - 1000, so code load = va - offset = 0xe00, nonzero = fixed addressing, consistent with ET_EXEC: load 0xe00 established. probe_file_offset: 200 + 100d - 1000 = 0x20d. Pointer initializer at 3000: RW segment offset 800 filesz 8 -> file offset 0x800, wholly file-backed; value 0x4000 (fixed image, no relocation needed) = local word 4000, corroborating the inherited default symbol. Local word 4000..4003 lies in memsz 0x1004 but beyond filesz (3000+8): zero-fill storage, not invalidating the initializer. Evidence SYMBOL, INITIALIZER, STORAGE (no reset instruction, no relocation); established. pointer_variable 3000 (movq load at 1000 and initializer). Binding bytes supplied `90c3000000000000` equal the executable bytes at 100d.
### matching
Every identity equal, debug matching, inline instance A (1007-100d) covers the store, binding equal, table_load e00 correct.
```json
{
  "rows": ["H 1007 100d emulated B 90c3000000000000"],
  "header": {
    "build_id": "1111111111111111111111111111111111111111",
    "pointer_variable": "3000",
    "local_word": {"candidate": "4000", "status": "established", "evidence": ["SYMBOL","INITIALIZER","STORAGE"]},
    "load": {"value": "e00", "status": "established"},
    "probe_file_offset": "20d",
    "pointer_file_offset": "800",
    "local_word_storage": "zero-fill"
  },
  "sidecar": [
    {"site":"1007","class":"role","reason":"WAIT_START"},
    {"site":"1007","class":"source","reason":"IMMEDIATE"}
  ],
  "blockers": [],
  "input_conflicts": [],
  "ambiguous": false
}
```
### wrong-table-id
Table id 2222... differs from executable 1111...: conflict TABLE_EXECUTABLE_ID_MISMATCH, blocker TABLE_ID_MISMATCH. Derived executable-based facts and row unchanged; header build_id remains the executable id.
```json
{
  "rows": ["H 1007 100d emulated B 90c3000000000000"],
  "header": {
    "build_id": "1111111111111111111111111111111111111111",
    "pointer_variable": "3000",
    "local_word": {"candidate": "4000", "status": "established", "evidence": ["SYMBOL","INITIALIZER","STORAGE"]},
    "load": {"value": "e00", "status": "established"},
    "probe_file_offset": "20d",
    "pointer_file_offset": "800",
    "local_word_storage": "zero-fill"
  },
  "sidecar": [
    {"site":"1007","class":"role","reason":"WAIT_START"},
    {"site":"1007","class":"source","reason":"IMMEDIATE"}
  ],
  "blockers": ["TABLE_ID_MISMATCH"],
  "input_conflicts": ["TABLE_EXECUTABLE_ID_MISMATCH"],
  "ambiguous": false
}
```
### wrong-debug-id
Debug id 2222... differs and `debug.status` is mismatching: consistent with the identity comparison (no status conflict). Debug is present but unusable: DEBUG_EXECUTABLE_ID_MISMATCH / DEBUG_ID_MISMATCH (not DEBUG_MISSING, and no source-origin inference from unusable debug).
```json
{
  "rows": ["H 1007 100d emulated B 90c3000000000000"],
  "header": {
    "build_id": "1111111111111111111111111111111111111111",
    "pointer_variable": "3000",
    "local_word": {"candidate": "4000", "status": "established", "evidence": ["SYMBOL","INITIALIZER","STORAGE"]},
    "load": {"value": "e00", "status": "established"},
    "probe_file_offset": "20d",
    "pointer_file_offset": "800",
    "local_word_storage": "zero-fill"
  },
  "sidecar": [
    {"site":"1007","class":"role","reason":"WAIT_START"},
    {"site":"1007","class":"source","reason":"IMMEDIATE"}
  ],
  "blockers": ["DEBUG_ID_MISMATCH"],
  "input_conflicts": ["DEBUG_EXECUTABLE_ID_MISMATCH"],
  "ambiguous": false
}
```
### no-debug
`debug` and the debug id are both null: debug absent, no presence contradiction, no identity conflict. The requested debug-coverage check lacks usable debug because it is absent: DEBUG_MISSING; no SOURCE_ORIGIN_UNRECONCILED.
```json
{
  "rows": ["H 1007 100d emulated B 90c3000000000000"],
  "header": {
    "build_id": "1111111111111111111111111111111111111111",
    "pointer_variable": "3000",
    "local_word": {"candidate": "4000", "status": "established", "evidence": ["SYMBOL","INITIALIZER","STORAGE"]},
    "load": {"value": "e00", "status": "established"},
    "probe_file_offset": "20d",
    "pointer_file_offset": "800",
    "local_word_storage": "zero-fill"
  },
  "sidecar": [
    {"site":"1007","class":"role","reason":"WAIT_START"},
    {"site":"1007","class":"source","reason":"IMMEDIATE"}
  ],
  "blockers": ["DEBUG_MISSING"],
  "input_conflicts": [],
  "ambiguous": false
}
```
### missing-origin
Debug matching and usable, but `inline_instances` is empty: the store at 1007 has no origin instance, a required physical/source correspondence left unexplained -> SOURCE_ORIGIN_UNRECONCILED. No input conflict (missing evidence).
```json
{
  "rows": ["H 1007 100d emulated B 90c3000000000000"],
  "header": {
    "build_id": "1111111111111111111111111111111111111111",
    "pointer_variable": "3000",
    "local_word": {"candidate": "4000", "status": "established", "evidence": ["SYMBOL","INITIALIZER","STORAGE"]},
    "load": {"value": "e00", "status": "established"},
    "probe_file_offset": "20d",
    "pointer_file_offset": "800",
    "local_word_storage": "zero-fill"
  },
  "sidecar": [
    {"site":"1007","class":"role","reason":"WAIT_START"},
    {"site":"1007","class":"source","reason":"IMMEDIATE"}
  ],
  "blockers": ["SOURCE_ORIGIN_UNRECONCILED"],
  "input_conflicts": [],
  "ambiguous": false
}
```
### wrong-binding
Supplied binding `91c3...` vs executable `90c3...` at 100d: BINDING_BYTES_CONFLICT / BINDING_MISMATCH. The row keeps the executable-derived bytes `90c3000000000000`.
```json
{
  "rows": ["H 1007 100d emulated B 90c3000000000000"],
  "header": {
    "build_id": "1111111111111111111111111111111111111111",
    "pointer_variable": "3000",
    "local_word": {"candidate": "4000", "status": "established", "evidence": ["SYMBOL","INITIALIZER","STORAGE"]},
    "load": {"value": "e00", "status": "established"},
    "probe_file_offset": "20d",
    "pointer_file_offset": "800",
    "local_word_storage": "zero-fill"
  },
  "sidecar": [
    {"site":"1007","class":"role","reason":"WAIT_START"},
    {"site":"1007","class":"source","reason":"IMMEDIATE"}
  ],
  "blockers": ["BINDING_MISMATCH"],
  "input_conflicts": ["BINDING_BYTES_CONFLICT"],
  "ambiguous": false
}
```
### wrong-load
Supplied table_load 0: disagrees with segment translation (needs e00) -> LOAD_OFFSET_CONFLICT / LOAD_OFFSET_MISMATCH; and load 0 selects position-independent addressing while the image is ET_EXEC -> LOAD_IMAGE_CONFLICT / LOAD_IMAGE_MISMATCH. Both meanings fail, so both codes; independently derived load stays e00 established.
```json
{
  "rows": ["H 1007 100d emulated B 90c3000000000000"],
  "header": {
    "build_id": "1111111111111111111111111111111111111111",
    "pointer_variable": "3000",
    "local_word": {"candidate": "4000", "status": "established", "evidence": ["SYMBOL","INITIALIZER","STORAGE"]},
    "load": {"value": "e00", "status": "established"},
    "probe_file_offset": "20d",
    "pointer_file_offset": "800",
    "local_word_storage": "zero-fill"
  },
  "sidecar": [
    {"site":"1007","class":"role","reason":"WAIT_START"},
    {"site":"1007","class":"source","reason":"IMMEDIATE"}
  ],
  "blockers": ["LOAD_IMAGE_MISMATCH","LOAD_OFFSET_MISMATCH"],
  "input_conflicts": ["LOAD_IMAGE_CONFLICT","LOAD_OFFSET_CONFLICT"],
  "ambiguous": false
}
```

## 31-direct-word-writers
### base
- 1000 (len 6, `c70700000000`): movl $0,(%rdi); rdi = 5000 (the shared word). Entry fact: pointer and recorder designate local word 4000 and 1006 installs the pointer afterwards; the writer runs only while the pointer designates another word -> OTHER_WORD_ONLY, no primary row, no placement. Four-byte zero immediate: role WAIT_END, source immediate 0. Range 5000-5003 overlaps the shared word exactly.
- 1006 (len 7, `48893df31f0000`): movq %rdi,0x1ff3(%rip) -> 3000: pointer_set (rdi = shared 5000), source `di`. Continuation 100d `ret`, allowed. `P 1006 7 48893df31f0000 di 0`.
- 1100 (len 6): movl $0,(%rdi), rdi = 5000, pointer designates 5000, current value nonzero -> ACTIVE_WORD; inventory member: supported four-byte immediate zero -> wait_end, immediate 0. Placement: 1106 NOP emulated -> `H 1100 1106 emulated`.
- 1200 (len 8, `48c747fc00000000`): movq $0,-4(%rdi): writes eight bytes 4ffc..5003, overlapping the shared word's four bytes (5000..5003) from below; pointer designates local 4000 -> OTHER_WORD_ONLY, no primary row and no width refusal. Eight-byte write: unsupported width, role unresolved, source immediate 0.
- 1208 (len 7, `48893df11d0000`): movq %rdi,0x1df1(%rip) -> 3000: pointer_set, `di`; continuation 120f `ret`. `P 1208 7 48893df11d0000 di 0`.
Header: pointer_variable 3000; local-word candidate 4000 by default symbol with default storage, no reset assignment and no elf: SYMBOL, STORAGE; established.
```json
{
  "rows": [
    "P 1006 7 48893df31f0000 di 0",
    "H 1100 1106 emulated B 90c3000000000000",
    "P 1208 7 48893df11d0000 di 0"
  ],
  "header": {
    "pointer_variable": "3000",
    "local_word": {"candidate": "4000", "status": "established", "evidence": ["SYMBOL","STORAGE"]}
  },
  "sidecar": [
    {"site":"1000","class":"direct-word","reason":"OTHER_WORD_ONLY"},
    {"site":"1000","class":"role","reason":"WAIT_END"},
    {"site":"1000","class":"source","reason":"IMMEDIATE"},
    {"site":"1006","class":"role","reason":"POINTER_SET"},
    {"site":"1006","class":"source","reason":"REGISTER"},
    {"site":"1100","class":"direct-word","reason":"ACTIVE_WORD"},
    {"site":"1100","class":"role","reason":"WAIT_END"},
    {"site":"1100","class":"source","reason":"IMMEDIATE"},
    {"site":"1200","class":"direct-word","reason":"OTHER_WORD_ONLY"},
    {"site":"1200","class":"role","reason":"UNRESOLVED"},
    {"site":"1200","class":"source","reason":"IMMEDIATE"},
    {"site":"1208","class":"role","reason":"POINTER_SET"},
    {"site":"1208","class":"source","reason":"REGISTER"}
  ],
  "blockers": [],
  "input_conflicts": [],
  "ambiguous": false
}
```

## 32-aliases-and-clobbers
### base
spill_reload: 1000 loads W into rax; 1007 (len 4, `488945f8`) spills it to -8(%rbp) (stable private frame: PROVEN_UNRELATED_WRITE); 100b reloads into rcx (spill slot not overwritten, same bytes). 100f (len 6, `c7010100000a`): movl $0x0a000001,(%rcx) is a four-byte store to W (proven alias via the exact reload): wait_start, immediate 0x0a000001. Inline instance covers 1000-1015. Placement: 1015 NOP emulated -> probe 1015.
overlap: 1100 loads W; 1107 spills it to -8(%rbp) (unrelated private-frame write); 110b (len 4, `c645fc00`) movb $0,-4(%rbp) overwrites the upper four bytes of the spilled pointer with zero (also a private-frame write: PROVEN_UNRELATED_WRITE). Exact partial effect is known (bytes -4..-1 become 0), but that does not establish the reloaded rcx (110f) still equals W: destination only possibly W. 1113 (len 6): movl $0x0a000001,(%rcx): destination unproven -> DESTINATION_UNPROVEN; the immediate is a proven nonzero constant, so VALUE_UNPROVEN does not apply. Role unresolved, source immediate. Placement fact: 1119 NOP emulated would be the probe.
call_clobber: 1200 loads W into rax; 1207 `call 2200` (e8 f40f0000: 120c + 0xff4 = 2200), return registers unconstrained and the summary carries no wait-effect evidence -> WAIT_EFFECTS_UNPROVEN at 1207; rax is caller-saved and clobbered. 120c (len 6): movl $0x0a000001,(%rax): destination unproven -> DESTINATION_UNPROVEN, role unresolved, source immediate. Placement fact: 1212 NOP emulated.
```json
{
  "rows": [
    "H 100f 1015 emulated B 90c3000000000000",
    "R 1113 wait DESTINATION_UNPROVEN",
    "R 120c wait DESTINATION_UNPROVEN"
  ],
  "header": null,
  "sidecar": [
    {"site":"1007","class":"unrelated","reason":"PROVEN_UNRELATED_WRITE"},
    {"site":"100f","class":"role","reason":"WAIT_START"},
    {"site":"100f","class":"source","reason":"IMMEDIATE"},
    {"site":"1107","class":"unrelated","reason":"PROVEN_UNRELATED_WRITE"},
    {"site":"110b","class":"unrelated","reason":"PROVEN_UNRELATED_WRITE"},
    {"site":"1113","class":"role","reason":"UNRESOLVED"},
    {"site":"1113","class":"source","reason":"IMMEDIATE"},
    {"site":"1113","class":"wait","reason":"DESTINATION_UNPROVEN"},
    {"site":"1207","class":"call","reason":"WAIT_EFFECTS_UNPROVEN"},
    {"site":"120c","class":"role","reason":"UNRESOLVED"},
    {"site":"120c","class":"source","reason":"IMMEDIATE"},
    {"site":"120c","class":"wait","reason":"DESTINATION_UNPROVEN"}
  ],
  "blockers": ["REQUIRED_SITE_REFUSED"],
  "input_conflicts": [],
  "ambiguous": false
}
```

## 33-later-target
### base
Candidate 1007: wait_start immediate 0x0a000001. 1100 `jmp 100f` (e9 0aff ffff: 1105 - 0xf6 = 100f) makes the NOP at 100f an independent entry. Forward search: 100d `addl` (not emulated, no entry) then 100f NOP has an entry -> cannot be chosen, search stops. Immediate-next 100d: decoded, same block, no entry, not a write -> singlestep; the later target must not retroactively invalidate it. B from 100d: `01 c9 90 c3 00 00 00 00`.
```json
{
  "rows": ["H 1007 100d singlestep B 01c990c300000000"],
  "header": null,
  "sidecar": [
    {"site":"1007","class":"role","reason":"WAIT_START"},
    {"site":"1007","class":"source","reason":"IMMEDIATE"}
  ],
  "blockers": [],
  "input_conflicts": [],
  "ambiguous": false
}
```

## 34-emulation-classes
### nop-push-pop-ret
Candidate 1007: wait_start immediate 0x0a000001. 100d `nopl (%rax)` (`0f1f00`) is a multi-byte NOP: not emulated, not a boundary; 1010 `pushq %rbx` (`53`) is an emulated register push, stack write proven unrelated (crossed/allowed), no entry -> first eligible emulated: probe 1010. B `53 5b c3 00...`. The PUSH is an explicit memory write proven unrelated: PROVEN_UNRELATED_WRITE at 1010.
```json
{
  "rows": ["H 1007 1010 emulated B 535bc30000000000"],
  "header": null,
  "sidecar": [
    {"site":"1007","class":"role","reason":"WAIT_START"},
    {"site":"1007","class":"source","reason":"IMMEDIATE"},
    {"site":"1010","class":"unrelated","reason":"PROVEN_UNRELATED_WRITE"}
  ],
  "blockers": [],
  "input_conflicts": [],
  "ambiguous": false
}
```
### nop-pop-ret
1010 is `clc` (`f8`), 1011 `popq %rbx` (`5b`, not emulated), 1012 `ret` (boundary). No emulated instruction. Immediate-next 100d (`nopl`, decoded, same block, no entry, no write) -> singlestep. B `0f 1f 00 f8 5b c3 00 00`. No memory-writing instruction, so no unrelated entry.
```json
{
  "rows": ["H 1007 100d singlestep B 0f1f00f85bc30000"],
  "header": null,
  "sidecar": [
    {"site":"1007","class":"role","reason":"WAIT_START"},
    {"site":"1007","class":"source","reason":"IMMEDIATE"}
  ],
  "blockers": [],
  "input_conflicts": [],
  "ambiguous": false
}
```
### nop-ret
1010 `clc`, 1011 `stc` (`f9`), 1012 `ret`: nothing emulated -> singlestep at 100d. B `0f 1f 00 f8 f9 c3 00 00`.
```json
{
  "rows": ["H 1007 100d singlestep B 0f1f00f8f9c30000"],
  "header": null,
  "sidecar": [
    {"site":"1007","class":"role","reason":"WAIT_START"},
    {"site":"1007","class":"source","reason":"IMMEDIATE"}
  ],
  "blockers": [],
  "input_conflicts": [],
  "ambiguous": false
}
```

## 35-unrelated-write
### proven-unrelated
Candidate 1007: wait_start immediate 0x0a000001. 100d (len 4, `89542410`) movl %edx,0x10(%rsp): rsp is a stable private stack base and bytes rsp+0x10..0x13 overlap neither pointer nor wait word -> PROVEN_UNRELATED_WRITE, crossed. 1011 `ret` is a boundary; no emulated instruction. Immediate-next 100d: decoded, same block, no entry, a proven-unrelated write is eligible -> singlestep. B `89 54 24 10 c3 00 00 00`.
```json
{
  "rows": ["H 1007 100d singlestep B 89542410c3000000"],
  "header": null,
  "sidecar": [
    {"site":"1007","class":"role","reason":"WAIT_START"},
    {"site":"1007","class":"source","reason":"IMMEDIATE"},
    {"site":"100d","class":"unrelated","reason":"PROVEN_UNRELATED_WRITE"}
  ],
  "blockers": [],
  "input_conflicts": [],
  "ambiguous": false
}
```
### proven-unrelated-with-nop
Same unrelated write at 100d (crossed), then 1011 is a NOP, emulated, no entry -> probe 1011 (first eligible emulated; it precedes the immediate-next fallback). B `90 c3 ...`.
```json
{
  "rows": ["H 1007 1011 emulated B 90c3000000000000"],
  "header": null,
  "sidecar": [
    {"site":"1007","class":"role","reason":"WAIT_START"},
    {"site":"1007","class":"source","reason":"IMMEDIATE"},
    {"site":"100d","class":"unrelated","reason":"PROVEN_UNRELATED_WRITE"}
  ],
  "blockers": [],
  "input_conflicts": [],
  "ambiguous": false
}
```
### unproven-destination-with-nop
entry_facts is empty: rsp is unconstrained, so 100d `movl %edx,0x10(%rsp)` is not proven unrelated; per section 2.1 it is an inventory member (a write whose destination is not proven unrelated) and a placement barrier. It is also a supported-width four-byte register-source MOV with an uncertain destination, kept visible as a refused suspected member: R 100d wait DESTINATION_UNPROVEN; its value (edx unconstrained, no provenance) is unproven (VALUE_UNPROVEN applies because the destination uncertainty is independent); role unresolved, source register edx. An after-store placement exists for it (1011 NOP emulated), so no on-store register refusal. Judgment call (see summary): I read the contract as determining a row here rather than a barrier with no record.
For 1007: forward search stops before 100d (inventory member); immediate-next 100d is a barrier -> forbidden; on-store with constant. B from 1007: `c7 00 01 00 00 0a 89 54`.
```json
{
  "rows": [
    "H 1007 1007 atstore a000001 B c7000100000a8954",
    "R 100d wait DESTINATION_UNPROVEN"
  ],
  "header": null,
  "sidecar": [
    {"site":"1007","class":"execution","reason":"STORE_AUTHENTICITY_REQUIRED"},
    {"site":"1007","class":"role","reason":"WAIT_START"},
    {"site":"1007","class":"source","reason":"IMMEDIATE"},
    {"site":"100d","class":"role","reason":"UNRESOLVED"},
    {"site":"100d","class":"source","reason":"REGISTER"},
    {"site":"100d","class":"wait","reason":"DESTINATION_UNPROVEN"},
    {"site":"100d","class":"wait","reason":"VALUE_UNPROVEN"}
  ],
  "blockers": ["REQUIRED_SITE_REFUSED"],
  "input_conflicts": [],
  "ambiguous": false
}
```

## 36-trap-successor
### base
Candidate 1007: wait_start immediate 0x0a000001. The only following instruction is `ud2` at 100d (trap): the search stops, and the immediate successor may not be a trap. On-store. B from 1007: `c7 00 01 00 00 0a 0f 0b`.
```json
{
  "rows": ["H 1007 1007 atstore a000001 B c7000100000a0f0b"],
  "header": null,
  "sidecar": [
    {"site":"1007","class":"execution","reason":"STORE_AUTHENTICITY_REQUIRED"},
    {"site":"1007","class":"role","reason":"WAIT_START"},
    {"site":"1007","class":"source","reason":"IMMEDIATE"}
  ],
  "blockers": [],
  "input_conflicts": [],
  "ambiguous": false
}
```

## Ambiguities
none
