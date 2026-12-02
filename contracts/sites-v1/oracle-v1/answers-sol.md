## 01-immediate-start
### base

The RIP-relative load at 1000 reads P=3000 into rax, establishing W. The literal is nonzero. The immediate successor 100d is the first eligible emulated instruction (90); no earlier barrier or independent entry intervenes. No kernel route is requested.

The listed instruction lengths, contiguous boundaries, function ownership and encoded direct targets were checked. No encoding, range or supplied-fact conflict is present except any conflict explicitly identified below. Unlisted binding-tail bytes use the scoped zero-byte default; this does not assert file backing.

- 1007: length 6, bytes c7000100000a; destination: wait-word; role: wait_start; value source: immediate; Unsigned 32-bit value 0x0a000001, domain {0x0a000001}. No source-instance relationship is supplied.

```json
{
  "rows": [
    "H 1007 100d emulated B 90c3000000000000"
  ],
  "header": null,
  "sidecar": [
    {
      "site": "1007",
      "class": "role",
      "reason": "WAIT_START"
    },
    {
      "site": "1007",
      "class": "source",
      "reason": "IMMEDIATE"
    }
  ],
  "blockers": [],
  "input_conflicts": [],
  "ambiguous": false
}
```

## 02-immediate-end
### base

The load at 1000 establishes rax=W from P=3000. No emulated instruction occurs before RET; the ADD at 100d is the decoded immediate successor, without independent entry, so the immediate-next fallback applies. The zero store is an end. No route is requested.

The listed instruction lengths, contiguous boundaries, function ownership and encoded direct targets were checked. No encoding, range or supplied-fact conflict is present except any conflict explicitly identified below. Unlisted binding-tail bytes use the scoped zero-byte default; this does not assert file backing.

- 1007: length 6, bytes c70000000000; destination: wait-word; role: wait_end; value source: immediate; Unsigned 32-bit value 0, domain {0}. No source-instance relationship is supplied.

```json
{
  "rows": [
    "H 1007 100d singlestep B 4883c408c3000000"
  ],
  "header": null,
  "sidecar": [
    {
      "site": "1007",
      "class": "role",
      "reason": "WAIT_END"
    },
    {
      "site": "1007",
      "class": "source",
      "reason": "IMMEDIATE"
    }
  ],
  "blockers": [],
  "input_conflicts": [],
  "ambiguous": false
}
```

## 03-register-zero
### base

The P=3000 load establishes rax=W. XOR ecx,ecx at 1007 proves ecx=0; the source remains register-valued. The first emulated instruction is the immediate NOP at 100b. No route is requested.

The listed instruction lengths, contiguous boundaries, function ownership and encoded direct targets were checked. No encoding, range or supplied-fact conflict is present except any conflict explicitly identified below. Unlisted binding-tail bytes use the scoped zero-byte default; this does not assert file backing.

- 1009: length 2, bytes 8908; destination: wait-word; role: wait_end; value source: register; Register ecx, proven domain {0}. No source-instance relationship is supplied.

```json
{
  "rows": [
    "H 1009 100b emulated B 90c3000000000000"
  ],
  "header": null,
  "sidecar": [
    {
      "site": "1009",
      "class": "role",
      "reason": "WAIT_END"
    },
    {
      "site": "1009",
      "class": "source",
      "reason": "REGISTER"
    }
  ],
  "blockers": [],
  "input_conflicts": [],
  "ambiguous": false
}
```

## 04-register-constant
### base

The P=3000 load establishes rax=W. MOV at 1007 defines ecx=0x0a000001 on the only predecessor. Its nonzero event makes a start while retaining register source. The first eligible emulated instruction is NOP 100e. No route is requested.

The listed instruction lengths, contiguous boundaries, function ownership and encoded direct targets were checked. No encoding, range or supplied-fact conflict is present except any conflict explicitly identified below. Unlisted binding-tail bytes use the scoped zero-byte default; this does not assert file backing.

- 100c: length 2, bytes 8908; destination: wait-word; role: wait_start; value source: register; Register ecx, proven domain {0x0a000001}. No source-instance relationship is supplied.

```json
{
  "rows": [
    "H 100c 100e emulated B 90c3000000000000"
  ],
  "header": null,
  "sidecar": [
    {
      "site": "100c",
      "class": "role",
      "reason": "WAIT_START"
    },
    {
      "site": "100c",
      "class": "source",
      "reason": "REGISTER"
    }
  ],
  "blockers": [],
  "input_conflicts": [],
  "ambiguous": false
}
```

## 05-immediate-widths
### base

Each function loads W from P=3000. All three writes are unsupported-width wait writers, with unresolved operation roles; no VALUE_UNPROVEN is added merely for width. Independently, the supplied decodes offer first eligible NOPs 100a, 110c and 120e, respectively. No kernel route is requested.

The listed instruction lengths, contiguous boundaries, function ownership and encoded direct targets were checked. No encoding, range or supplied-fact conflict is present except any conflict explicitly identified below. Unlisted binding-tail bytes use the scoped zero-byte default; this does not assert file backing.

- 1007: length 3, bytes c60001; destination: wait-word; role: unresolved; value source: immediate; Immediate 1; writes [W,W+1), overlapping the first byte of the four-byte word. No source-instance relationship is supplied.
- 1107: length 5, bytes 66c7000100; destination: wait-word; role: unresolved; value source: immediate; Immediate 1; writes [W,W+2), overlapping the first two bytes. No source-instance relationship is supplied.
- 1207: length 7, bytes 48c7000100000a; destination: wait-word; role: unresolved; value source: immediate; Sign-extended imm32 0x0a000001 yields qword 0x000000000a000001; writes [W,W+8), overlapping all four bytes and four beyond. No source-instance relationship is supplied.

```json
{
  "rows": [
    "R 1007 wait UNSUPPORTED_WAIT_WIDTH",
    "R 1107 wait UNSUPPORTED_WAIT_WIDTH",
    "R 1207 wait UNSUPPORTED_WAIT_WIDTH"
  ],
  "header": null,
  "sidecar": [
    {
      "site": "1007",
      "class": "role",
      "reason": "UNRESOLVED"
    },
    {
      "site": "1007",
      "class": "source",
      "reason": "IMMEDIATE"
    },
    {
      "site": "1007",
      "class": "wait",
      "reason": "UNSUPPORTED_WAIT_WIDTH"
    },
    {
      "site": "1107",
      "class": "role",
      "reason": "UNRESOLVED"
    },
    {
      "site": "1107",
      "class": "source",
      "reason": "IMMEDIATE"
    },
    {
      "site": "1107",
      "class": "wait",
      "reason": "UNSUPPORTED_WAIT_WIDTH"
    },
    {
      "site": "1207",
      "class": "role",
      "reason": "UNRESOLVED"
    },
    {
      "site": "1207",
      "class": "source",
      "reason": "IMMEDIATE"
    },
    {
      "site": "1207",
      "class": "wait",
      "reason": "UNSUPPORTED_WAIT_WIDTH"
    }
  ],
  "blockers": [
    "REQUIRED_SITE_REFUSED"
  ],
  "input_conflicts": [],
  "ambiguous": false
}
```

## 06-join-clobber
### base

The load from P=3000 survives both reachable predecessors, so rax=W. At join 1016, ecx is either 0x0a000001 or unconstrained esi with no event provenance. Neither zero nor a start domain holds on every path: wait_unknown. Padding 1014–1015 is unreachable and contributes no predecessor. Independently NOP 1018 is a valid first emulated placement; role failure refuses the site. No route is requested.

The listed instruction lengths, contiguous boundaries, function ownership and encoded direct targets were checked. No encoding, range or supplied-fact conflict is present except any conflict explicitly identified below. Unlisted binding-tail bytes use the scoped zero-byte default; this does not assert file backing.

- 1016: length 2, bytes 8908; destination: wait-word; role: wait_unknown; value source: register; Register ecx; joined domain {0x0a000001} union arbitrary 32-bit ordinary esi. No source-instance relationship is supplied.

```json
{
  "rows": [
    "R 1016 wait VALUE_UNPROVEN"
  ],
  "header": null,
  "sidecar": [
    {
      "site": "1016",
      "class": "role",
      "reason": "WAIT_UNKNOWN"
    },
    {
      "site": "1016",
      "class": "source",
      "reason": "REGISTER"
    },
    {
      "site": "1016",
      "class": "wait",
      "reason": "VALUE_UNPROVEN"
    }
  ],
  "blockers": [
    "REQUIRED_SITE_REFUSED"
  ],
  "input_conflicts": [],
  "ambiguous": false
}
```

## 07-pointer-and-pointee
### base

LEA 1000 obtains the address P=3000, not W. The qword assignment installs the proven shared address from rdi; its fixed continuation 100a is a same-fragment load without independent entry, before which di is intact. That load reads the installed W into rdx. The subsequent event store selects first emulated NOP 1013. In the other function LEA again obtains P; writing its low four bytes does not prove the full pointer. Its NOP continuation 110d is independently safe, but width and instruction support fail. No kernel mode is requested.

The listed instruction lengths, contiguous boundaries, function ownership and encoded direct targets were checked. No encoding, range or supplied-fact conflict is present except any conflict explicitly identified below. Unlisted binding-tail bytes use the scoped zero-byte default; this does not assert file backing.

- 1007: length 3, bytes 488938; destination: pointer-variable; role: pointer_set; value source: register; Register rdi is this backend shared PGPROC.wait_event_info address. No source-instance relationship is supplied.
- 100d: length 6, bytes c7020100000a; destination: wait-word; role: wait_start; value source: immediate; Unsigned value 0x0a000001, exact domain {0x0a000001}. No source-instance relationship is supplied.
- 1107: length 6, bytes c70000000000; destination: pointer-variable; role: unresolved; value source: immediate; Low 32-bit operand is 0; resulting full 64-bit pointer is unproven, since its upper half is unconstrained. No source-instance relationship is supplied.

```json
{
  "rows": [
    "P 1007 3 488938 di 0",
    "H 100d 1013 emulated B 90c3000000000000",
    "R 1107 pointer POINTER_VALUE_UNPROVEN"
  ],
  "header": null,
  "sidecar": [
    {
      "site": "1007",
      "class": "role",
      "reason": "POINTER_SET"
    },
    {
      "site": "1007",
      "class": "source",
      "reason": "REGISTER"
    },
    {
      "site": "100d",
      "class": "role",
      "reason": "WAIT_START"
    },
    {
      "site": "100d",
      "class": "source",
      "reason": "IMMEDIATE"
    },
    {
      "site": "1107",
      "class": "pointer",
      "reason": "POINTER_VALUE_UNPROVEN"
    },
    {
      "site": "1107",
      "class": "pointer",
      "reason": "UNSUPPORTED_POINTER_INSTRUCTION"
    },
    {
      "site": "1107",
      "class": "pointer",
      "reason": "UNSUPPORTED_POINTER_WIDTH"
    },
    {
      "site": "1107",
      "class": "role",
      "reason": "UNRESOLVED"
    },
    {
      "site": "1107",
      "class": "source",
      "reason": "IMMEDIATE"
    }
  ],
  "blockers": [
    "REQUIRED_SITE_REFUSED"
  ],
  "input_conflicts": [],
  "ambiguous": false
}
```

## 08-helper-names-and-calls
### base

Names are not semantic identities. LEA 1000 computes local 4000, and assignment 1007 writes it to P=3000; despite its helper name this is reset. Function 1100 stores the shared rdi address to P and is set. Both fixed continuations are RET (100e,1107), same-fragment, decoded, uniquely reached after assignment, and fire before execution with sources intact. Calls 1200→1100 and 1205→1000 refer to those bodies, creating no extra assignment sites. Inherited symbol and local storage establish 4000; RESET corroborates it. Image type is absent, so all eight default initializer bytes at 3000 are available but uninterpretable; there are no relocation records. No segment or runtime proof is inferred.

The listed instruction lengths, contiguous boundaries, function ownership and encoded direct targets were checked. No encoding, range or supplied-fact conflict is present except any conflict explicitly identified below. Unlisted binding-tail bytes use the scoped zero-byte default; this does not assert file backing.

- 1007: length 7, bytes 488905f21f0000; destination: pointer-variable; role: pointer_reset; value source: register; Register rax is exactly local address 4000. Out-of-line body named pgstat_set_wait_event_storage; called at 1205.
- 1100: length 7, bytes 48893df91e0000; destination: pointer-variable; role: pointer_set; value source: register; Register rdi is the shared PGPROC.wait_event_info address. Out-of-line body named pgstat_reset_wait_event_storage; called at 1200.

```json
{
  "rows": [
    "P 1007 7 488905f21f0000 ax 1",
    "P 1100 7 48893df91e0000 di 0"
  ],
  "header": {
    "pointer_variable": "3000",
    "local_word": {
      "candidate": "4000",
      "status": "established",
      "evidence": [
        "SYMBOL",
        "RESET",
        "STORAGE"
      ]
    }
  },
  "sidecar": [
    {
      "site": "1007",
      "class": "role",
      "reason": "POINTER_RESET"
    },
    {
      "site": "1007",
      "class": "source",
      "reason": "REGISTER"
    },
    {
      "site": "1100",
      "class": "role",
      "reason": "POINTER_SET"
    },
    {
      "site": "1100",
      "class": "source",
      "reason": "REGISTER"
    },
    {
      "site": "1200",
      "class": "call",
      "reason": "POINTER_HELPER_CALL"
    },
    {
      "site": "1205",
      "class": "call",
      "reason": "POINTER_HELPER_CALL"
    }
  ],
  "blockers": [],
  "input_conflicts": [],
  "ambiguous": false
}
```

## 09-inline-reset
### base

LEA 1000 proves rsi=local 4000; 1007 assigns it to P=3000. Its fixed continuation 100e is a load, same fragment and uniquely entered, before any source modification; si is supported. That load obtains W and the zero store selects first emulated NOP 101b. The matching debug reset range [1000,100e) maps to assignment 1007; the wait-end range [100e,101b) maps to 1015. Symbol, reset and synthetic storage establish local 4000. Image type is absent: the available eight initializer bytes do not earn INITIALIZER; no relocation is supplied.

The listed instruction lengths, contiguous boundaries, function ownership and encoded direct targets were checked. No encoding, range or supplied-fact conflict is present except any conflict explicitly identified below. Unlisted binding-tail bytes use the scoped zero-byte default; this does not assert file backing.

- 1007: length 7, bytes 488935f21f0000; destination: pointer-variable; role: pointer_reset; value source: register; Register rsi is exactly local 4000. One inlined pgstat_reset_wait_event_storage instance.
- 1015: length 6, bytes c70000000000; destination: wait-word; role: wait_end; value source: immediate; Exact unsigned value 0. One inlined pgstat_report_wait_end instance.

```json
{
  "rows": [
    "P 1007 7 488935f21f0000 si 1",
    "H 1015 101b emulated B 90c3000000000000"
  ],
  "header": {
    "pointer_variable": "3000",
    "local_word": {
      "candidate": "4000",
      "status": "established",
      "evidence": [
        "SYMBOL",
        "RESET",
        "STORAGE"
      ]
    }
  },
  "sidecar": [
    {
      "site": "1007",
      "class": "role",
      "reason": "POINTER_RESET"
    },
    {
      "site": "1007",
      "class": "source",
      "reason": "REGISTER"
    },
    {
      "site": "1015",
      "class": "role",
      "reason": "WAIT_END"
    },
    {
      "site": "1015",
      "class": "source",
      "reason": "IMMEDIATE"
    }
  ],
  "blockers": [],
  "input_conflicts": [],
  "ambiguous": false
}
```

## 10-pointer-register-and-entry
### base

Both qword stores target P=3000 and assign a proven shared address. At 1000 the continuation 1007 is safe, but r8 has no supported pointer extractor. At 1100 di is supported, but continuation 1107 is an independent direct target of 1200 (1205−0xfe=1107); no later substitute or on-assignment recipe is allowed.

The listed instruction lengths, contiguous boundaries, function ownership and encoded direct targets were checked. No encoding, range or supplied-fact conflict is present except any conflict explicitly identified below. Unlisted binding-tail bytes use the scoped zero-byte default; this does not assert file backing.

- 1000: length 7, bytes 4c8905f91f0000; destination: pointer-variable; role: pointer_set; value source: register; Register r8 is the backend shared-word address. No source-instance relationship is supplied.
- 1100: length 7, bytes 48893df91e0000; destination: pointer-variable; role: pointer_set; value source: register; Register rdi is the backend shared-word address. No source-instance relationship is supplied.

```json
{
  "rows": [
    "R 1000 pointer UNSUPPORTED_POINTER_REGISTER",
    "R 1100 pointer UNSAFE_POINTER_CONTINUATION"
  ],
  "header": null,
  "sidecar": [
    {
      "site": "1000",
      "class": "pointer",
      "reason": "UNSUPPORTED_POINTER_REGISTER"
    },
    {
      "site": "1000",
      "class": "role",
      "reason": "POINTER_SET"
    },
    {
      "site": "1000",
      "class": "source",
      "reason": "REGISTER"
    },
    {
      "site": "1100",
      "class": "pointer",
      "reason": "UNSAFE_POINTER_CONTINUATION"
    },
    {
      "site": "1100",
      "class": "role",
      "reason": "POINTER_SET"
    },
    {
      "site": "1100",
      "class": "source",
      "reason": "REGISTER"
    }
  ],
  "blockers": [
    "REQUIRED_SITE_REFUSED"
  ],
  "input_conflicts": [],
  "ambiguous": false
}
```

## 11-alternate-entry
### base

The load establishes rax=W from P=3000; the four-byte immediate is a proven event. Direct jump 1100→100d independently enters the immediate successor. This prevents both same-block emulation at later 100f and immediate-next placement; use the exact literal on-store. No kernel route is requested.

The listed instruction lengths, contiguous boundaries, function ownership and encoded direct targets were checked. No encoding, range or supplied-fact conflict is present except any conflict explicitly identified below. Unlisted binding-tail bytes use the scoped zero-byte default; this does not assert file backing.

- 1007: length 6, bytes c7000100000a; destination: wait-word; role: wait_start; value source: immediate; Exact unsigned domain {0x0a000001}. No source-instance relationship is supplied.

```json
{
  "rows": [
    "H 1007 1007 atstore a000001 B c7000100000a01c9"
  ],
  "header": null,
  "sidecar": [
    {
      "site": "1007",
      "class": "execution",
      "reason": "STORE_AUTHENTICITY_REQUIRED"
    },
    {
      "site": "1007",
      "class": "role",
      "reason": "WAIT_START"
    },
    {
      "site": "1007",
      "class": "source",
      "reason": "IMMEDIATE"
    }
  ],
  "blockers": [],
  "input_conflicts": [],
  "ambiguous": false
}
```

## 12-bounded-jump-table
### base

The load establishes rax=W from P=3000; the four-byte immediate is a proven event. The unsigned guard rcx≤1 and complete [5000,5010) table establish targets 100d and 1010. The dispatch is bounded, but 100d is an independent entry. Both after-store choices fail; use the exact literal on-store. The 1103 branch encodes 1110. No kernel route is requested.

The listed instruction lengths, contiguous boundaries, function ownership and encoded direct targets were checked. No encoding, range or supplied-fact conflict is present except any conflict explicitly identified below. Unlisted binding-tail bytes use the scoped zero-byte default; this does not assert file backing.

- 1007: length 6, bytes c7000100000a; destination: wait-word; role: wait_start; value source: immediate; Exact unsigned domain {0x0a000001}. No source-instance relationship is supplied.

```json
{
  "rows": [
    "H 1007 1007 atstore a000001 B c7000100000a01c9"
  ],
  "header": null,
  "sidecar": [
    {
      "site": "1007",
      "class": "execution",
      "reason": "STORE_AUTHENTICITY_REQUIRED"
    },
    {
      "site": "1007",
      "class": "role",
      "reason": "WAIT_START"
    },
    {
      "site": "1007",
      "class": "source",
      "reason": "IMMEDIATE"
    }
  ],
  "blockers": [],
  "input_conflicts": [],
  "ambiguous": false
}
```

## 13-unbounded-jump-table
### base

The load establishes rax=W from P=3000; the four-byte immediate is a proven event. The two readable entries enumerate 1000 and 100e, but no extent or index bound is supplied. Dispatch 1100 is unresolved, forbidding after-store placement throughout the owning function, even though 100d is a local NOP. Use the exact literal on-store. No kernel route is requested.

The listed instruction lengths, contiguous boundaries, function ownership and encoded direct targets were checked. No encoding, range or supplied-fact conflict is present except any conflict explicitly identified below. Unlisted binding-tail bytes use the scoped zero-byte default; this does not assert file backing.

- 1007: length 6, bytes c7000100000a; destination: wait-word; role: wait_start; value source: immediate; Exact unsigned domain {0x0a000001}. No source-instance relationship is supplied.

```json
{
  "rows": [
    "H 1007 1007 atstore a000001 B c7000100000a90c3"
  ],
  "header": null,
  "sidecar": [
    {
      "site": "1007",
      "class": "execution",
      "reason": "STORE_AUTHENTICITY_REQUIRED"
    },
    {
      "site": "1007",
      "class": "role",
      "reason": "WAIT_START"
    },
    {
      "site": "1007",
      "class": "source",
      "reason": "IMMEDIATE"
    },
    {
      "site": "1100",
      "class": "control",
      "reason": "UNRESOLVED_INDIRECT_JUMP"
    }
  ],
  "blockers": [],
  "input_conflicts": [],
  "ambiguous": false
}
```

## 14-second-store
### base

The P=3000 load establishes rax=W for both writes. They form a start/end family with no requested kernel route. The next inventory writer at 100d blocks both after-store choices for 1007, so it uses its exact event on-store. End 100d selects first emulated NOP 1013.

The listed instruction lengths, contiguous boundaries, function ownership and encoded direct targets were checked. No encoding, range or supplied-fact conflict is present except any conflict explicitly identified below. Unlisted binding-tail bytes use the scoped zero-byte default; this does not assert file backing.

- 1007: length 6, bytes c7000100000a; destination: wait-word; role: wait_start; value source: immediate; Exact unsigned value 0x0a000001. No source-instance relationship is supplied.
- 100d: length 6, bytes c70000000000; destination: wait-word; role: wait_end; value source: immediate; Exact unsigned value 0. No source-instance relationship is supplied.

```json
{
  "rows": [
    "H 1007 1007 atstore a000001 B c7000100000ac700",
    "H 100d 1013 emulated B 90c3000000000000"
  ],
  "header": null,
  "sidecar": [
    {
      "site": "1007",
      "class": "execution",
      "reason": "STORE_AUTHENTICITY_REQUIRED"
    },
    {
      "site": "1007",
      "class": "role",
      "reason": "WAIT_START"
    },
    {
      "site": "1007",
      "class": "source",
      "reason": "IMMEDIATE"
    },
    {
      "site": "100d",
      "class": "role",
      "reason": "WAIT_END"
    },
    {
      "site": "100d",
      "class": "source",
      "reason": "IMMEDIATE"
    }
  ],
  "blockers": [],
  "input_conflicts": [],
  "ambiguous": false
}
```

## 15-interior-byte-target
### base

The direct JMP bytes at 1100 encode 1009, consistently with the supplied transfer, but 1009 is inside store [1007,100d). This is the intentional INTERIOR_INSTRUCTION_TARGET decoding conflict, refusing that affected site. Conditional on the supplied decode, rax=W from P=3000, the store would be an immediate start and NOP 100d would be its first emulated placement. Those facts cannot certify the affected decode; no independent VALUE or destination refusal is invented.

The listed instruction lengths, contiguous boundaries, function ownership and encoded direct targets were checked. No encoding, range or supplied-fact conflict is present except any conflict explicitly identified below. Unlisted binding-tail bytes use the scoped zero-byte default; this does not assert file backing.

- 1007: length 6, bytes c7000100000a; destination: wait-word; role: unresolved; value source: immediate; Conditional decoded unsigned value 0x0a000001; unconditional semantic role blocked by decoding. No source-instance relationship is supplied.

```json
{
  "rows": [
    "R 1007 wait DECODE_CONFLICT"
  ],
  "header": null,
  "sidecar": [
    {
      "site": "1007",
      "class": "role",
      "reason": "UNRESOLVED"
    },
    {
      "site": "1007",
      "class": "source",
      "reason": "IMMEDIATE"
    },
    {
      "site": "1007",
      "class": "wait",
      "reason": "DECODE_CONFLICT"
    }
  ],
  "blockers": [
    "REQUIRED_SITE_REFUSED"
  ],
  "input_conflicts": [
    "INTERIOR_INSTRUCTION_TARGET"
  ],
  "ambiguous": false
}
```

## 16-unresolved-cold-jump
### base

The load proves rax=W from P=3000. The event is exact. Unresolved indirect JMP 1100 belongs to the same function, including its cold fragment; it forbids every after-store placement. NOP 100d would otherwise be eligible. Use on-store with the exact literal. Direct JMP 100e correctly encodes 1100.

The listed instruction lengths, contiguous boundaries, function ownership and encoded direct targets were checked. No encoding, range or supplied-fact conflict is present except any conflict explicitly identified below. Unlisted binding-tail bytes use the scoped zero-byte default; this does not assert file backing.

- 1007: length 6, bytes c7000100000a; destination: wait-word; role: wait_start; value source: immediate; Exact unsigned domain {0x0a000001}. No source-instance relationship is supplied.

```json
{
  "rows": [
    "H 1007 1007 atstore a000001 B c7000100000a90e9"
  ],
  "header": null,
  "sidecar": [
    {
      "site": "1007",
      "class": "execution",
      "reason": "STORE_AUTHENTICITY_REQUIRED"
    },
    {
      "site": "1007",
      "class": "role",
      "reason": "WAIT_START"
    },
    {
      "site": "1007",
      "class": "source",
      "reason": "IMMEDIATE"
    },
    {
      "site": "1100",
      "class": "control",
      "reason": "UNRESOLVED_INDIRECT_JUMP"
    }
  ],
  "blockers": [],
  "input_conflicts": [],
  "ambiguous": false
}
```

## 17-call-boundaries
### base

Both entry loads prove rax=W from P=3000 before their stores. Direct CALL 100d→2000 is the first eligible emulated terminating instruction. Indirect CALL 110d is not an emulation class; the search stops there, and it is a safe decoded immediate successor, so singlestep applies. Unknown wait effects at summarized direct call 100d and unsummarized indirect call 110d are sidecar obligations. They do not invalidate recording before those calls execute. No kernel route is requested.

The listed instruction lengths, contiguous boundaries, function ownership and encoded direct targets were checked. No encoding, range or supplied-fact conflict is present except any conflict explicitly identified below. Unlisted binding-tail bytes use the scoped zero-byte default; this does not assert file backing.

- 1007: length 6, bytes c7000100000a; destination: wait-word; role: wait_start; value source: immediate; Exact unsigned domain {0x0a000001}. No source-instance relationship is supplied.
- 1107: length 6, bytes c7000100000a; destination: wait-word; role: wait_start; value source: immediate; Exact unsigned domain {0x0a000001}. No source-instance relationship is supplied.

```json
{
  "rows": [
    "H 1007 100d emulated B e8ee0f000090c300",
    "H 1107 110d singlestep B ffd590c300000000"
  ],
  "header": null,
  "sidecar": [
    {
      "site": "1007",
      "class": "role",
      "reason": "WAIT_START"
    },
    {
      "site": "1007",
      "class": "source",
      "reason": "IMMEDIATE"
    },
    {
      "site": "100d",
      "class": "call",
      "reason": "WAIT_EFFECTS_UNPROVEN"
    },
    {
      "site": "1107",
      "class": "role",
      "reason": "WAIT_START"
    },
    {
      "site": "1107",
      "class": "source",
      "reason": "IMMEDIATE"
    },
    {
      "site": "110d",
      "class": "call",
      "reason": "WAIT_EFFECTS_UNPROVEN"
    }
  ],
  "blockers": [],
  "input_conflicts": [],
  "ambiguous": false
}
```

## 18-terminating-branch
### base

The P=3000 load proves rax=W and the store is an exact event. TEST 100d is not emulated, but the first eligible emulated instruction is terminating JNE 100f→1020. Its probe fires before the branch; no boundary is crossed. No kernel route is requested.

The listed instruction lengths, contiguous boundaries, function ownership and encoded direct targets were checked. No encoding, range or supplied-fact conflict is present except any conflict explicitly identified below. Unlisted binding-tail bytes use the scoped zero-byte default; this does not assert file backing.

- 1007: length 6, bytes c7000100000a; destination: wait-word; role: wait_start; value source: immediate; Exact unsigned value 0x0a000001. No source-instance relationship is supplied.

```json
{
  "rows": [
    "H 1007 100f emulated B 750fc30000000000"
  ],
  "header": null,
  "sidecar": [
    {
      "site": "1007",
      "class": "role",
      "reason": "WAIT_START"
    },
    {
      "site": "1007",
      "class": "source",
      "reason": "IMMEDIATE"
    }
  ],
  "blockers": [],
  "input_conflicts": [],
  "ambiguous": false
}
```

## 19-trap-boundary
### base

The P=3000 load proves rax=W and an exact event. Search crosses ADD 100d but stops at UD2 1011; it cannot reach unreachable NOP 1013. The safe immediate successor ADD 100d supplies singlestep fallback. The trap does not retroactively invalidate it. No kernel route is requested.

The listed instruction lengths, contiguous boundaries, function ownership and encoded direct targets were checked. No encoding, range or supplied-fact conflict is present except any conflict explicitly identified below. Unlisted binding-tail bytes use the scoped zero-byte default; this does not assert file backing.

- 1007: length 6, bytes c7000100000a; destination: wait-word; role: wait_start; value source: immediate; Exact unsigned value 0x0a000001. No source-instance relationship is supplied.

```json
{
  "rows": [
    "H 1007 100d singlestep B 4883c4080f0b90c3"
  ],
  "header": null,
  "sidecar": [
    {
      "site": "1007",
      "class": "role",
      "reason": "WAIT_START"
    },
    {
      "site": "1007",
      "class": "source",
      "reason": "IMMEDIATE"
    }
  ],
  "blockers": [],
  "input_conflicts": [],
  "ambiguous": false
}
```

## 20-function-boundary
### base

The P=3000 load proves rax=W and an exact event. Store [1007,100d) ends f. Although 100d is contiguous machine code, it is the entry of separate g and outside f; both after-store choices fail. Use on-store with its exact immediate. Adjacent fallthrough alone is expressly not FUNCTION_RANGE_CONFLICT.

The listed instruction lengths, contiguous boundaries, function ownership and encoded direct targets were checked. No encoding, range or supplied-fact conflict is present except any conflict explicitly identified below. Unlisted binding-tail bytes use the scoped zero-byte default; this does not assert file backing.

- 1007: length 6, bytes c7000100000a; destination: wait-word; role: wait_start; value source: immediate; Exact unsigned value 0x0a000001. No source-instance relationship is supplied.

```json
{
  "rows": [
    "H 1007 1007 atstore a000001 B c7000100000a90c3"
  ],
  "header": null,
  "sidecar": [
    {
      "site": "1007",
      "class": "execution",
      "reason": "STORE_AUTHENTICITY_REQUIRED"
    },
    {
      "site": "1007",
      "class": "role",
      "reason": "WAIT_START"
    },
    {
      "site": "1007",
      "class": "source",
      "reason": "IMMEDIATE"
    }
  ],
  "blockers": [],
  "input_conflicts": [],
  "ambiguous": false
}
```

## 21-unreachable-padding
### base

The P=3000 load establishes rax=W. JMP 1007 and JNE 1014 both enter 100b, preserving that fact; skipped padding 1009–100a contributes no predecessor. A target at the original store is allowed. NOP 1011 is the first eligible emulated instruction. No kernel route is requested.

The listed instruction lengths, contiguous boundaries, function ownership and encoded direct targets were checked. No encoding, range or supplied-fact conflict is present except any conflict explicitly identified below. Unlisted binding-tail bytes use the scoped zero-byte default; this does not assert file backing.

- 100b: length 6, bytes c7000100000a; destination: wait-word; role: wait_start; value source: immediate; Exact unsigned value 0x0a000001. No source-instance relationship is supplied.

```json
{
  "rows": [
    "H 100b 1011 emulated B 9085c975f5c30000"
  ],
  "header": null,
  "sidecar": [
    {
      "site": "100b",
      "class": "role",
      "reason": "WAIT_START"
    },
    {
      "site": "100b",
      "class": "source",
      "reason": "IMMEDIATE"
    }
  ],
  "blockers": [],
  "input_conflicts": [],
  "ambiguous": false
}
```

## 22-shared-and-duplicated
### base

Both entry loads establish rax=W from P=3000 and all stores are zero ends. At merged 1010 both reachable arms preserve W. Source A (line 10, nonzero edi) and B (line 12, zero edi) share this single physical instruction; B's empty [1010,1010) range is reconciled by the explicit source and branch evidence. Source C at duplicated.c:20 maps to two physical stores 110b and 1115 on the two arms. Three sites, not two or four, result. Each selects its immediately following one-byte NOP, with no independent entry there. No kernel route is requested.

The listed instruction lengths, contiguous boundaries, function ownership and encoded direct targets were checked. No encoding, range or supplied-fact conflict is present except any conflict explicitly identified below. Unlisted binding-tail bytes use the scoped zero-byte default; this does not assert file backing.

- 1010: length 6, bytes c70000000000; destination: wait-word; role: wait_end; value source: immediate; Exact unsigned value 0. Shared physical site for source instances A and B, including the empty B range.
- 110b: length 6, bytes c70000000000; destination: wait-word; role: wait_end; value source: immediate; Exact unsigned value 0. First compiler duplicate of source instance C.
- 1115: length 6, bytes c70000000000; destination: wait-word; role: wait_end; value source: immediate; Exact unsigned value 0. Second compiler duplicate of source instance C.

```json
{
  "rows": [
    "H 1010 1016 emulated B 90c3000000000000",
    "H 110b 1111 emulated B 90c30000c7000000",
    "H 1115 111b emulated B 90c3000000000000"
  ],
  "header": null,
  "sidecar": [
    {
      "site": "1010",
      "class": "role",
      "reason": "WAIT_END"
    },
    {
      "site": "1010",
      "class": "source",
      "reason": "IMMEDIATE"
    },
    {
      "site": "110b",
      "class": "role",
      "reason": "WAIT_END"
    },
    {
      "site": "110b",
      "class": "source",
      "reason": "IMMEDIATE"
    },
    {
      "site": "1115",
      "class": "role",
      "reason": "WAIT_END"
    },
    {
      "site": "1115",
      "class": "source",
      "reason": "IMMEDIATE"
    }
  ],
  "blockers": [],
  "input_conflicts": [],
  "ambiguous": false
}
```

## 23-register-on-store
### dynamic

Load 1000 establishes rax=W from P=3000. The value evidence gives the role below. Direct JMP 1100→1009 independently enters the immediate NOP. The same-block search and immediate-next fallback both fail. Required on-store recording cannot extract any register source, including a proven constant.

The listed instruction lengths, contiguous boundaries, function ownership and encoded direct targets were checked. No encoding, range or supplied-fact conflict is present except any conflict explicitly identified below. Unlisted binding-tail bytes use the scoped zero-byte default; this does not assert file backing.

- 1007: length 2, bytes 8918; destination: wait-word; role: wait_start; value source: register; Register ebx is the wait-start argument, domain every nonzero 32-bit event; no constant is guessed. No source-instance relationship is supplied.

```json
{
  "rows": [
    "R 1007 wait UNSUPPORTED_ONSTORE_REGISTER"
  ],
  "header": null,
  "sidecar": [
    {
      "site": "1007",
      "class": "role",
      "reason": "WAIT_START"
    },
    {
      "site": "1007",
      "class": "source",
      "reason": "REGISTER"
    },
    {
      "site": "1007",
      "class": "wait",
      "reason": "UNSUPPORTED_ONSTORE_REGISTER"
    }
  ],
  "blockers": [
    "REQUIRED_SITE_REFUSED"
  ],
  "input_conflicts": [],
  "ambiguous": false
}
```

### known-zero

Load 1000 establishes rax=W from P=3000. The value evidence gives the role below. Direct JMP 1100→1009 independently enters the immediate NOP. The same-block search and immediate-next fallback both fail. Required on-store recording cannot extract any register source, including a proven constant.

The listed instruction lengths, contiguous boundaries, function ownership and encoded direct targets were checked. No encoding, range or supplied-fact conflict is present except any conflict explicitly identified below. Unlisted binding-tail bytes use the scoped zero-byte default; this does not assert file backing.

- 1007: length 2, bytes 8918; destination: wait-word; role: wait_end; value source: register; Register ebx is exactly zero. No source-instance relationship is supplied.

```json
{
  "rows": [
    "R 1007 wait UNSUPPORTED_ONSTORE_REGISTER"
  ],
  "header": null,
  "sidecar": [
    {
      "site": "1007",
      "class": "role",
      "reason": "WAIT_END"
    },
    {
      "site": "1007",
      "class": "source",
      "reason": "REGISTER"
    },
    {
      "site": "1007",
      "class": "wait",
      "reason": "UNSUPPORTED_ONSTORE_REGISTER"
    }
  ],
  "blockers": [
    "REQUIRED_SITE_REFUSED"
  ],
  "input_conflicts": [],
  "ambiguous": false
}
```

### known-event

Load 1000 establishes rax=W from P=3000. The value evidence gives the role below. Direct JMP 1100→1009 independently enters the immediate NOP. The same-block search and immediate-next fallback both fail. Required on-store recording cannot extract any register source, including a proven constant.

The listed instruction lengths, contiguous boundaries, function ownership and encoded direct targets were checked. No encoding, range or supplied-fact conflict is present except any conflict explicitly identified below. Unlisted binding-tail bytes use the scoped zero-byte default; this does not assert file backing.

- 1007: length 2, bytes 8918; destination: wait-word; role: wait_start; value source: register; Register ebx is exactly 0x0a000001. No source-instance relationship is supplied.

```json
{
  "rows": [
    "R 1007 wait UNSUPPORTED_ONSTORE_REGISTER"
  ],
  "header": null,
  "sidecar": [
    {
      "site": "1007",
      "class": "role",
      "reason": "WAIT_START"
    },
    {
      "site": "1007",
      "class": "source",
      "reason": "REGISTER"
    },
    {
      "site": "1007",
      "class": "wait",
      "reason": "UNSUPPORTED_ONSTORE_REGISTER"
    }
  ],
  "blockers": [
    "REQUIRED_SITE_REFUSED"
  ],
  "input_conflicts": [],
  "ambiguous": false
}
```

## 24-latch-r15
### base

The P=3000 load proves the start destination; the reload at 1022 proves the end destination after calls. A single connected family covers every modeled path: epoll syscall 100f on each unsuccessful attempt, negative timeout retry 1017, recomputed positive timeout retry 1020, and the already-set-latch path 100d→1050→1056→1022. Enabled epoll entry/exit hooks plus all three proven controls cover these paths, including the point event on the already-set-latch arm. The signed timeout lives in r15 at both tests; ABI preserves it across the summarized call, and subtraction models elapsed time. The 1017 retry is exactly negative; 1020 retries exactly positive after recomputation, otherwise ending. 1056 jumps to the end while the word remains set. The separate js 1103→1106 has no wait family, so it is unrelated control. Stores remain C inventory rows; control probes sit on the branches. Kernel coverage wins, so no store fallback or on-store register refusal applies.

The listed instruction lengths, contiguous boundaries, function ownership and encoded direct targets were checked. No encoding, range or supplied-fact conflict is present except any conflict explicitly identified below. Unlisted binding-tail bytes use the scoped zero-byte default; this does not assert file backing.

- 1007: length 2, bytes 8938; destination: wait-word; role: wait_start; value source: register; Register edi, dynamic nonzero wait-event argument; no exact event constant is supplied. No source-instance relationship is supplied.
- 1017: length 2, bytes 78f0; destination: wait-word; role: wes1; value source: not-applicable; Control, not a memory writer; signed 64-bit r15<0 exactly on its retry edge to 1009. No source-instance relationship is supplied.
- 1020: length 2, bytes 7fe7; destination: wait-word; role: wes2; value source: not-applicable; Control, not a memory writer; signed recomputed r15>0 exactly on its retry edge to 1009. No source-instance relationship is supplied.
- 1029: length 6, bytes c70000000000; destination: wait-word; role: wait_end; value source: immediate; Exact unsigned zero, after a fresh load of P. No source-instance relationship is supplied.
- 1056: length 2, bytes ebca; destination: wait-word; role: wes3; value source: not-applicable; Control, not a memory writer; unconditional already-set-latch branch to 1022, with the event still set. No source-instance relationship is supplied.

```json
{
  "rows": [
    "C 1007 epoll+latch LATCH_PATHS",
    "H 1017 1017 wes1 B 78f04983ef014d85",
    "H 1020 1020 wes2 B 7fe7488b05d71f00",
    "C 1029 epoll+latch LATCH_PATHS",
    "H 1056 1056 wes3 B ebca000000000000"
  ],
  "header": {
    "latch": "r15",
    "hooks": [
      "epoll",
      "pread"
    ]
  },
  "sidecar": [
    {
      "site": "1007",
      "class": "role",
      "reason": "WAIT_START"
    },
    {
      "site": "1007",
      "class": "source",
      "reason": "REGISTER"
    },
    {
      "site": "1017",
      "class": "role",
      "reason": "WES1"
    },
    {
      "site": "1017",
      "class": "source",
      "reason": "NOT_APPLICABLE"
    },
    {
      "site": "1020",
      "class": "role",
      "reason": "WES2"
    },
    {
      "site": "1020",
      "class": "source",
      "reason": "NOT_APPLICABLE"
    },
    {
      "site": "1029",
      "class": "role",
      "reason": "WAIT_END"
    },
    {
      "site": "1029",
      "class": "source",
      "reason": "IMMEDIATE"
    },
    {
      "site": "1056",
      "class": "role",
      "reason": "WES3"
    },
    {
      "site": "1056",
      "class": "source",
      "reason": "NOT_APPLICABLE"
    },
    {
      "site": "1103",
      "class": "unrelated",
      "reason": "NOT_LATCH_CONTROL"
    }
  ],
  "blockers": [],
  "input_conflicts": [],
  "ambiguous": false
}
```

## 25-latch-rbx
### base

The P=3000 load proves the start destination; the reload at 1022 proves the end destination after calls. A single connected family covers every modeled path: epoll syscall 100f on each unsuccessful attempt, negative timeout retry 1017, recomputed positive timeout retry 1020, and the already-set-latch path 100d→1050→1056→1022. Enabled epoll entry/exit hooks plus all three proven controls cover these paths, including the point event on the already-set-latch arm. The signed timeout lives in rbx at both tests; ABI preserves it across the summarized call, and subtraction models elapsed time. The 1017 retry is exactly negative; 1020 retries exactly positive after recomputation, otherwise ending. 1056 jumps to the end while the word remains set. The separate js 1103→1106 has no wait family, so it is unrelated control. Stores remain C inventory rows; control probes sit on the branches. Kernel coverage wins, so no store fallback or on-store register refusal applies.

The listed instruction lengths, contiguous boundaries, function ownership and encoded direct targets were checked. No encoding, range or supplied-fact conflict is present except any conflict explicitly identified below. Unlisted binding-tail bytes use the scoped zero-byte default; this does not assert file backing.

- 1007: length 2, bytes 8938; destination: wait-word; role: wait_start; value source: register; Register edi, dynamic nonzero wait-event argument; no exact event constant is supplied. No source-instance relationship is supplied.
- 1017: length 2, bytes 78f0; destination: wait-word; role: wes1; value source: not-applicable; Control, not a memory writer; signed 64-bit rbx<0 exactly on its retry edge to 1009. No source-instance relationship is supplied.
- 1020: length 2, bytes 7fe7; destination: wait-word; role: wes2; value source: not-applicable; Control, not a memory writer; signed recomputed rbx>0 exactly on its retry edge to 1009. No source-instance relationship is supplied.
- 1029: length 6, bytes c70000000000; destination: wait-word; role: wait_end; value source: immediate; Exact unsigned zero, after a fresh load of P. No source-instance relationship is supplied.
- 1056: length 2, bytes ebca; destination: wait-word; role: wes3; value source: not-applicable; Control, not a memory writer; unconditional already-set-latch branch to 1022, with the event still set. No source-instance relationship is supplied.

```json
{
  "rows": [
    "C 1007 epoll+latch LATCH_PATHS",
    "H 1017 1017 wes1 B 78f04883eb014885",
    "H 1020 1020 wes2 B 7fe7488b05d71f00",
    "C 1029 epoll+latch LATCH_PATHS",
    "H 1056 1056 wes3 B ebca000000000000"
  ],
  "header": {
    "latch": "rbx",
    "hooks": [
      "epoll",
      "pread"
    ]
  },
  "sidecar": [
    {
      "site": "1007",
      "class": "role",
      "reason": "WAIT_START"
    },
    {
      "site": "1007",
      "class": "source",
      "reason": "REGISTER"
    },
    {
      "site": "1017",
      "class": "role",
      "reason": "WES1"
    },
    {
      "site": "1017",
      "class": "source",
      "reason": "NOT_APPLICABLE"
    },
    {
      "site": "1020",
      "class": "role",
      "reason": "WES2"
    },
    {
      "site": "1020",
      "class": "source",
      "reason": "NOT_APPLICABLE"
    },
    {
      "site": "1029",
      "class": "role",
      "reason": "WAIT_END"
    },
    {
      "site": "1029",
      "class": "source",
      "reason": "IMMEDIATE"
    },
    {
      "site": "1056",
      "class": "role",
      "reason": "WES3"
    },
    {
      "site": "1056",
      "class": "source",
      "reason": "NOT_APPLICABLE"
    },
    {
      "site": "1103",
      "class": "unrelated",
      "reason": "NOT_LATCH_CONTROL"
    }
  ],
  "blockers": [],
  "input_conflicts": [],
  "ambiguous": false
}
```

## 26-read-coverage
### complete-wrapper

The load establishes rbx=W from P=3000; rbx is callee-saved. The start and end are one connected family, with active start class 0x0a. The wrapper identifies both pread64 and preadv alternatives and no wait-word writes. Every normal return executes exactly one listed syscall, and epoll+pread enables both required read entry/exit pairs; kernel mode covers the entire family.

The listed instruction lengths, contiguous boundaries, function ownership and encoded direct targets were checked. No encoding, range or supplied-fact conflict is present except any conflict explicitly identified below. Unlisted binding-tail bytes use the scoped zero-byte default; this does not assert file backing.

- 1007: length 6, bytes c7031500000a; destination: wait-word; role: wait_start; value source: immediate; Exact unsigned value 0x0a000015. No source-instance relationship is supplied.
- 1012: length 6, bytes c70300000000; destination: wait-word; role: wait_end; value source: immediate; Exact unsigned value 0. No source-instance relationship is supplied.

```json
{
  "rows": [
    "C 1007 pread IO_PATHS",
    "C 1012 pread IO_PATHS"
  ],
  "header": {
    "hooks": [
      "epoll",
      "pread"
    ]
  },
  "sidecar": [
    {
      "site": "1007",
      "class": "role",
      "reason": "WAIT_START"
    },
    {
      "site": "1007",
      "class": "source",
      "reason": "IMMEDIATE"
    },
    {
      "site": "1012",
      "class": "role",
      "reason": "WAIT_END"
    },
    {
      "site": "1012",
      "class": "source",
      "reason": "IMMEDIATE"
    }
  ],
  "blockers": [],
  "input_conflicts": [],
  "ambiguous": false
}
```

### normal-no-syscall-path

The load establishes rbx=W from P=3000; rbx is callee-saved. The start and end are one connected family, with active start class 0x0a. The wrapper identifies both pread64 and preadv alternatives and no wait-word writes. A permitted ordinary return without a syscall defeats complete coverage. Withdraw kernel mode from both stores with KERNEL_NORMAL_PATH_UNCOVERED. Start selects first emulated direct CALL 100d→2000, and end selects NOP 1018; the fallback is complete, so no route blocker remains.

The listed instruction lengths, contiguous boundaries, function ownership and encoded direct targets were checked. No encoding, range or supplied-fact conflict is present except any conflict explicitly identified below. Unlisted binding-tail bytes use the scoped zero-byte default; this does not assert file backing.

- 1007: length 6, bytes c7031500000a; destination: wait-word; role: wait_start; value source: immediate; Exact unsigned value 0x0a000015. No source-instance relationship is supplied.
- 1012: length 6, bytes c70300000000; destination: wait-word; role: wait_end; value source: immediate; Exact unsigned value 0. No source-instance relationship is supplied.

```json
{
  "rows": [
    "H 1007 100d emulated B e8ee0f0000c70300",
    "H 1012 1018 emulated B 90c3000000000000"
  ],
  "header": {
    "hooks": [
      "epoll",
      "pread"
    ]
  },
  "sidecar": [
    {
      "site": "1007",
      "class": "role",
      "reason": "WAIT_START"
    },
    {
      "site": "1007",
      "class": "route",
      "reason": "KERNEL_NORMAL_PATH_UNCOVERED"
    },
    {
      "site": "1007",
      "class": "source",
      "reason": "IMMEDIATE"
    },
    {
      "site": "1012",
      "class": "role",
      "reason": "WAIT_END"
    },
    {
      "site": "1012",
      "class": "route",
      "reason": "KERNEL_NORMAL_PATH_UNCOVERED"
    },
    {
      "site": "1012",
      "class": "source",
      "reason": "IMMEDIATE"
    }
  ],
  "blockers": [],
  "input_conflicts": [],
  "ambiguous": false
}
```

## 27-shared-read-write-end
### read-hooks

Load 1000 establishes callee-saved rbx=W from P=3000. The read and write starts share end 1030, connecting all three into one family. Both active start values have class 0x0a, and each wrapper executes exactly one identified syscall on every normal path without wait-word writes. Write hooks are absent. Propagate KERNEL_HOOKS_MISSING to every family member and withdraw kernel mode for both starts and the common end. First emulated placements are CALL 1011, CALL 1026, and NOP 1036; no static route blocker remains.

The listed instruction lengths, contiguous boundaries, function ownership and encoded direct targets were checked. No encoding, range or supplied-fact conflict is present except any conflict explicitly identified below. Unlisted binding-tail bytes use the scoped zero-byte default; this does not assert file backing.

- 100b: length 6, bytes c7031500000a; destination: wait-word; role: wait_start; value source: immediate; Exact unsigned value 0x0a000015. No source-instance relationship is supplied.
- 1020: length 6, bytes c7031800000a; destination: wait-word; role: wait_start; value source: immediate; Exact unsigned value 0x0a000018. No source-instance relationship is supplied.
- 1030: length 6, bytes c70300000000; destination: wait-word; role: wait_end; value source: immediate; Exact unsigned value 0. No source-instance relationship is supplied.

```json
{
  "rows": [
    "H 100b 1011 emulated B e8ea0f0000eb1800",
    "H 1020 1026 emulated B e8d5100000eb0300",
    "H 1030 1036 emulated B 90c3000000000000"
  ],
  "header": {
    "hooks": [
      "epoll",
      "pread"
    ]
  },
  "sidecar": [
    {
      "site": "100b",
      "class": "role",
      "reason": "WAIT_START"
    },
    {
      "site": "100b",
      "class": "route",
      "reason": "KERNEL_HOOKS_MISSING"
    },
    {
      "site": "100b",
      "class": "source",
      "reason": "IMMEDIATE"
    },
    {
      "site": "1020",
      "class": "role",
      "reason": "WAIT_START"
    },
    {
      "site": "1020",
      "class": "route",
      "reason": "KERNEL_HOOKS_MISSING"
    },
    {
      "site": "1020",
      "class": "source",
      "reason": "IMMEDIATE"
    },
    {
      "site": "1030",
      "class": "role",
      "reason": "WAIT_END"
    },
    {
      "site": "1030",
      "class": "route",
      "reason": "KERNEL_HOOKS_MISSING"
    },
    {
      "site": "1030",
      "class": "source",
      "reason": "IMMEDIATE"
    }
  ],
  "blockers": [],
  "input_conflicts": [],
  "ambiguous": false
}
```

### read-and-write-hooks

Load 1000 establishes callee-saved rbx=W from P=3000. The read and write starts share end 1030, connecting all three into one family. Both active start values have class 0x0a, and each wrapper executes exactly one identified syscall on every normal path without wait-word writes. The enabled read and write hook pairs cover every alternative. Each start names its own route; the shared end names their union.

The listed instruction lengths, contiguous boundaries, function ownership and encoded direct targets were checked. No encoding, range or supplied-fact conflict is present except any conflict explicitly identified below. Unlisted binding-tail bytes use the scoped zero-byte default; this does not assert file backing.

- 100b: length 6, bytes c7031500000a; destination: wait-word; role: wait_start; value source: immediate; Exact unsigned value 0x0a000015. No source-instance relationship is supplied.
- 1020: length 6, bytes c7031800000a; destination: wait-word; role: wait_start; value source: immediate; Exact unsigned value 0x0a000018. No source-instance relationship is supplied.
- 1030: length 6, bytes c70300000000; destination: wait-word; role: wait_end; value source: immediate; Exact unsigned value 0. No source-instance relationship is supplied.

```json
{
  "rows": [
    "C 100b pread IO_PATHS",
    "C 1020 pwrite IO_PATHS",
    "C 1030 pread+pwrite IO_PATHS"
  ],
  "header": {
    "hooks": [
      "epoll",
      "pread",
      "pwrite"
    ]
  },
  "sidecar": [
    {
      "site": "100b",
      "class": "role",
      "reason": "WAIT_START"
    },
    {
      "site": "100b",
      "class": "source",
      "reason": "IMMEDIATE"
    },
    {
      "site": "1020",
      "class": "role",
      "reason": "WAIT_START"
    },
    {
      "site": "1020",
      "class": "source",
      "reason": "IMMEDIATE"
    },
    {
      "site": "1030",
      "class": "role",
      "reason": "WAIT_END"
    },
    {
      "site": "1030",
      "class": "source",
      "reason": "IMMEDIATE"
    }
  ],
  "blockers": [],
  "input_conflicts": [],
  "ambiguous": false
}
```

## 28-uring-and-event-class
### uring-enabled

Load 1000 establishes callee-saved rbx=W from P=3000. Start 1007 and end 1012 form one family; the wrapper executes io_uring_enter on every normal path without modifying the wait word. The start class is 0x0a and enabled uring hooks give complete kernel coverage.

The listed instruction lengths, contiguous boundaries, function ownership and encoded direct targets were checked. No encoding, range or supplied-fact conflict is present except any conflict explicitly identified below. Unlisted binding-tail bytes use the scoped zero-byte default; this does not assert file backing.

- 1007: length 6, bytes c7030200000a; destination: wait-word; role: wait_start; value source: immediate; Exact unsigned value 0x0a000002. No source-instance relationship is supplied.
- 1012: length 6, bytes c70300000000; destination: wait-word; role: wait_end; value source: immediate; Exact unsigned value 0. No source-instance relationship is supplied.

```json
{
  "rows": [
    "C 1007 uring IO_PATHS",
    "C 1012 uring IO_PATHS"
  ],
  "header": {
    "hooks": [
      "epoll",
      "pread",
      "pwrite",
      "uring"
    ]
  },
  "sidecar": [
    {
      "site": "1007",
      "class": "role",
      "reason": "WAIT_START"
    },
    {
      "site": "1007",
      "class": "source",
      "reason": "IMMEDIATE"
    },
    {
      "site": "1012",
      "class": "role",
      "reason": "WAIT_END"
    },
    {
      "site": "1012",
      "class": "source",
      "reason": "IMMEDIATE"
    }
  ],
  "blockers": [],
  "input_conflicts": [],
  "ambiguous": false
}
```

### uring-disabled

Load 1000 establishes callee-saved rbx=W from P=3000. Start 1007 and end 1012 form one family; the wrapper executes io_uring_enter on every normal path without modifying the wait word. The uring hook family is disabled. Withdraw kernel mode for the whole family, propagate the cause to both members, and use first emulated CALL 100d→2200 and NOP 1018. Store fallback is complete.

The listed instruction lengths, contiguous boundaries, function ownership and encoded direct targets were checked. No encoding, range or supplied-fact conflict is present except any conflict explicitly identified below. Unlisted binding-tail bytes use the scoped zero-byte default; this does not assert file backing.

- 1007: length 6, bytes c7030200000a; destination: wait-word; role: wait_start; value source: immediate; Exact unsigned value 0x0a000002. No source-instance relationship is supplied.
- 1012: length 6, bytes c70300000000; destination: wait-word; role: wait_end; value source: immediate; Exact unsigned value 0. No source-instance relationship is supplied.

```json
{
  "rows": [
    "H 1007 100d emulated B e8ee110000c70300",
    "H 1012 1018 emulated B 90c3000000000000"
  ],
  "header": {
    "hooks": [
      "epoll",
      "pread",
      "pwrite"
    ]
  },
  "sidecar": [
    {
      "site": "1007",
      "class": "role",
      "reason": "WAIT_START"
    },
    {
      "site": "1007",
      "class": "route",
      "reason": "KERNEL_HOOKS_MISSING"
    },
    {
      "site": "1007",
      "class": "source",
      "reason": "IMMEDIATE"
    },
    {
      "site": "1012",
      "class": "role",
      "reason": "WAIT_END"
    },
    {
      "site": "1012",
      "class": "route",
      "reason": "KERNEL_HOOKS_MISSING"
    },
    {
      "site": "1012",
      "class": "source",
      "reason": "IMMEDIATE"
    }
  ],
  "blockers": [],
  "input_conflicts": [],
  "ambiguous": false
}
```

### other-event-class

Load 1000 establishes callee-saved rbx=W from P=3000. Start 1007 and end 1012 form one family; the wrapper executes io_uring_enter on every normal path without modifying the wait word. The active start class is 0x05, which fails the file-I/O 0x0a test; end's zero is not the tested word. Withdraw kernel mode for the whole family, propagate the cause to both members, and use first emulated CALL 100d→2200 and NOP 1018. Store fallback is complete.

The listed instruction lengths, contiguous boundaries, function ownership and encoded direct targets were checked. No encoding, range or supplied-fact conflict is present except any conflict explicitly identified below. Unlisted binding-tail bytes use the scoped zero-byte default; this does not assert file backing.

- 1007: length 6, bytes c70301000005; destination: wait-word; role: wait_start; value source: immediate; Exact unsigned value 0x05000001. No source-instance relationship is supplied.
- 1012: length 6, bytes c70300000000; destination: wait-word; role: wait_end; value source: immediate; Exact unsigned value 0. No source-instance relationship is supplied.

```json
{
  "rows": [
    "H 1007 100d emulated B e8ee110000c70300",
    "H 1012 1018 emulated B 90c3000000000000"
  ],
  "header": {
    "hooks": [
      "epoll",
      "pread",
      "pwrite",
      "uring"
    ]
  },
  "sidecar": [
    {
      "site": "1007",
      "class": "role",
      "reason": "WAIT_START"
    },
    {
      "site": "1007",
      "class": "route",
      "reason": "KERNEL_EVENT_CLASS_UNSUPPORTED"
    },
    {
      "site": "1007",
      "class": "source",
      "reason": "IMMEDIATE"
    },
    {
      "site": "1012",
      "class": "role",
      "reason": "WAIT_END"
    },
    {
      "site": "1012",
      "class": "route",
      "reason": "KERNEL_EVENT_CLASS_UNSUPPORTED"
    },
    {
      "site": "1012",
      "class": "source",
      "reason": "IMMEDIATE"
    }
  ],
  "blockers": [],
  "input_conflicts": [],
  "ambiguous": false
}
```

## 29-local-word-without-symbol
### matching-relocation

No symbol is supplied. LEA proves rax=4000 and explicit local-object storage identifies its process-local target; assignment 1007 is therefore a reset independently of header proof. The seven-byte MOV writes P=3000; RET 100e is its uniquely reached decoded continuation with ax intact and supported. Image type ET_DYN and all eight raw zero bytes at P are supplied, with no segments (no file-backing proof). The relative relocation at P has explicit addend 4000, matching reset and storage, completing symbol-free proof. Runtime bias 70000000 is applied once to P and retained local candidate. ET_DYN selects load zero, image-only without segment evidence; mapping is outside this check's scope.

The listed instruction lengths, contiguous boundaries, function ownership and encoded direct targets were checked. No encoding, range or supplied-fact conflict is present except any conflict explicitly identified below. Unlisted binding-tail bytes use the scoped zero-byte default; this does not assert file backing.

- 1007: length 7, bytes 488905f21f0000; destination: pointer-variable; role: pointer_reset; value source: register; Register rax is exactly process-local 4000. One listed reset body, no caller relationship supplied.

```json
{
  "rows": [
    "P 1007 7 488905f21f0000 ax 1"
  ],
  "header": {
    "pointer_variable": "3000",
    "local_word": {
      "candidate": "4000",
      "status": "established",
      "evidence": [
        "INITIALIZER",
        "RELOCATION",
        "RESET",
        "STORAGE"
      ]
    },
    "load": {
      "value": "0",
      "status": "image-only"
    },
    "runtime_pointer": "70003000",
    "runtime_local_word": "70004000"
  },
  "sidecar": [
    {
      "site": "1007",
      "class": "role",
      "reason": "POINTER_RESET"
    },
    {
      "site": "1007",
      "class": "source",
      "reason": "REGISTER"
    }
  ],
  "blockers": [],
  "input_conflicts": [],
  "ambiguous": false
}
```

### conflicting-relocation

No symbol is supplied. LEA proves rax=4000 and explicit local-object storage identifies its process-local target; assignment 1007 is therefore a reset independently of header proof. The seven-byte MOV writes P=3000; RET 100e is its uniquely reached decoded continuation with ax intact and supported. Image type ET_DYN and all eight raw zero bytes at P are supplied, with no segments (no file-backing proof). The relative relocation at P has explicit addend 5000, conflicting with reset target 4000; reset precedence retains 4000. Runtime bias 70000000 is applied once to P and retained local candidate. ET_DYN selects load zero, image-only without segment evidence; mapping is outside this check's scope.

The listed instruction lengths, contiguous boundaries, function ownership and encoded direct targets were checked. No encoding, range or supplied-fact conflict is present except any conflict explicitly identified below. Unlisted binding-tail bytes use the scoped zero-byte default; this does not assert file backing.

- 1007: length 7, bytes 488905f21f0000; destination: pointer-variable; role: pointer_reset; value source: register; Register rax is exactly process-local 4000. One listed reset body, no caller relationship supplied.

```json
{
  "rows": [
    "P 1007 7 488905f21f0000 ax 1"
  ],
  "header": {
    "pointer_variable": "3000",
    "local_word": {
      "candidate": "4000",
      "status": "conflicting",
      "evidence": [
        "INITIALIZER",
        "RELOCATION",
        "RESET",
        "STORAGE"
      ]
    },
    "load": {
      "value": "0",
      "status": "image-only"
    },
    "runtime_pointer": "70003000",
    "runtime_local_word": "70004000"
  },
  "sidecar": [
    {
      "site": "1007",
      "class": "role",
      "reason": "POINTER_RESET"
    },
    {
      "site": "1007",
      "class": "source",
      "reason": "REGISTER"
    }
  ],
  "blockers": [
    "LOCAL_WORD_CONFLICT"
  ],
  "input_conflicts": [
    "LOCAL_WORD_EVIDENCE_CONFLICT"
  ],
  "ambiguous": false
}
```

### missing-relocation

No symbol is supplied. LEA proves rax=4000 and explicit local-object storage identifies its process-local target; assignment 1007 is therefore a reset independently of header proof. The seven-byte MOV writes P=3000; RET 100e is its uniquely reached decoded continuation with ax intact and supported. Image type ET_DYN and all eight raw zero bytes at P are supplied, with no segments (no file-backing proof). No supported relocation at P exists. The initializer is unusable, and consistent reset/storage alone leave the symbol-free header unproven, without an address conflict. Runtime bias 70000000 is applied once to P and retained local candidate. ET_DYN selects load zero, image-only without segment evidence; mapping is outside this check's scope.

The listed instruction lengths, contiguous boundaries, function ownership and encoded direct targets were checked. No encoding, range or supplied-fact conflict is present except any conflict explicitly identified below. Unlisted binding-tail bytes use the scoped zero-byte default; this does not assert file backing.

- 1007: length 7, bytes 488905f21f0000; destination: pointer-variable; role: pointer_reset; value source: register; Register rax is exactly process-local 4000. One listed reset body, no caller relationship supplied.

```json
{
  "rows": [
    "P 1007 7 488905f21f0000 ax 1"
  ],
  "header": {
    "pointer_variable": "3000",
    "local_word": {
      "candidate": "4000",
      "status": "unproven",
      "evidence": [
        "RESET",
        "STORAGE"
      ]
    },
    "load": {
      "value": "0",
      "status": "image-only"
    },
    "runtime_pointer": "70003000",
    "runtime_local_word": "70004000"
  },
  "sidecar": [
    {
      "site": "1007",
      "class": "role",
      "reason": "POINTER_RESET"
    },
    {
      "site": "1007",
      "class": "source",
      "reason": "REGISTER"
    }
  ],
  "blockers": [
    "LOCAL_WORD_UNPROVEN"
  ],
  "input_conflicts": [],
  "ambiguous": false
}
```

## 30-identity-debug-and-binding
### matching

Load 1000 establishes rax=W from P=3000. Exact event store 1007 selects first emulated NOP 100d. All instruction ranges [1000,1007), [1007,100d), [100d,100e), [100e,100f) and full H/supplied binding [100d,1015) are file-backed in the code segment with delta 1000−200=e00. Its different data delta is irrelevant to code load. ET_EXEC gives fixed addresses; all eight initializer bytes [3000,3008) are backed at offset 800, with raw value 4000 and no relocations at P. Inherited symbol plus initializer and local storage establish 4000; no reset instruction is invented. Entire local object [4000,4004) is in memory only, so zero-fill.  Matching source instance A maps to physical store 1007.

The listed instruction lengths, contiguous boundaries, function ownership and encoded direct targets were checked. No encoding, range or supplied-fact conflict is present except any conflict explicitly identified below. Unlisted binding-tail bytes use the scoped zero-byte default; this does not assert file backing.

- 1007: length 6, bytes c7000100000a; destination: wait-word; role: wait_start; value source: immediate; Exact unsigned value 0x0a000001. Source correspondence is assessed above against the usable debug evidence.

```json
{
  "rows": [
    "H 1007 100d emulated B 90c3000000000000"
  ],
  "header": {
    "build_id": "1111111111111111111111111111111111111111",
    "pointer_variable": "3000",
    "local_word": {
      "candidate": "4000",
      "status": "established",
      "evidence": [
        "SYMBOL",
        "INITIALIZER",
        "STORAGE"
      ]
    },
    "load": {
      "value": "e00",
      "status": "established"
    },
    "probe_file_offset": "20d",
    "pointer_file_offset": "800",
    "local_word_storage": "zero-fill"
  },
  "sidecar": [
    {
      "site": "1007",
      "class": "role",
      "reason": "WAIT_START"
    },
    {
      "site": "1007",
      "class": "source",
      "reason": "IMMEDIATE"
    }
  ],
  "blockers": [],
  "input_conflicts": [],
  "ambiguous": false
}
```

### wrong-table-id

Load 1000 establishes rax=W from P=3000. Exact event store 1007 selects first emulated NOP 100d. All instruction ranges [1000,1007), [1007,100d), [100d,100e), [100e,100f) and full H/supplied binding [100d,1015) are file-backed in the code segment with delta 1000−200=e00. Its different data delta is irrelevant to code load. ET_EXEC gives fixed addresses; all eight initializer bytes [3000,3008) are backed at offset 800, with raw value 4000 and no relocations at P. Inherited symbol plus initializer and local storage establish 4000; no reset instruction is invented. Entire local object [4000,4004) is in memory only, so zero-fill. Table identity 2222… differs from executable 1111…; retain the executable identity. Matching source instance A maps to physical store 1007.

The listed instruction lengths, contiguous boundaries, function ownership and encoded direct targets were checked. No encoding, range or supplied-fact conflict is present except any conflict explicitly identified below. Unlisted binding-tail bytes use the scoped zero-byte default; this does not assert file backing.

- 1007: length 6, bytes c7000100000a; destination: wait-word; role: wait_start; value source: immediate; Exact unsigned value 0x0a000001. Source correspondence is assessed above against the usable debug evidence.

```json
{
  "rows": [
    "H 1007 100d emulated B 90c3000000000000"
  ],
  "header": {
    "build_id": "1111111111111111111111111111111111111111",
    "pointer_variable": "3000",
    "local_word": {
      "candidate": "4000",
      "status": "established",
      "evidence": [
        "SYMBOL",
        "INITIALIZER",
        "STORAGE"
      ]
    },
    "load": {
      "value": "e00",
      "status": "established"
    },
    "probe_file_offset": "20d",
    "pointer_file_offset": "800",
    "local_word_storage": "zero-fill"
  },
  "sidecar": [
    {
      "site": "1007",
      "class": "role",
      "reason": "WAIT_START"
    },
    {
      "site": "1007",
      "class": "source",
      "reason": "IMMEDIATE"
    }
  ],
  "blockers": [
    "TABLE_ID_MISMATCH"
  ],
  "input_conflicts": [
    "TABLE_EXECUTABLE_ID_MISMATCH"
  ],
  "ambiguous": false
}
```

### wrong-debug-id

Load 1000 establishes rax=W from P=3000. Exact event store 1007 selects first emulated NOP 100d. All instruction ranges [1000,1007), [1007,100d), [100d,100e), [100e,100f) and full H/supplied binding [100d,1015) are file-backed in the code segment with delta 1000−200=e00. Its different data delta is irrelevant to code load. ET_EXEC gives fixed addresses; all eight initializer bytes [3000,3008) are backed at offset 800, with raw value 4000 and no relocations at P. Inherited symbol plus initializer and local storage establish 4000; no reset instruction is invented. Entire local object [4000,4004) is in memory only, so zero-fill. Debug identity 2222… differs from executable 1111…, consistently with status mismatching. Its relationships are unusable; do not infer a missing origin.

The listed instruction lengths, contiguous boundaries, function ownership and encoded direct targets were checked. No encoding, range or supplied-fact conflict is present except any conflict explicitly identified below. Unlisted binding-tail bytes use the scoped zero-byte default; this does not assert file backing.

- 1007: length 6, bytes c7000100000a; destination: wait-word; role: wait_start; value source: immediate; Exact unsigned value 0x0a000001. Source correspondence is assessed above against the usable debug evidence.

```json
{
  "rows": [
    "H 1007 100d emulated B 90c3000000000000"
  ],
  "header": {
    "build_id": "1111111111111111111111111111111111111111",
    "pointer_variable": "3000",
    "local_word": {
      "candidate": "4000",
      "status": "established",
      "evidence": [
        "SYMBOL",
        "INITIALIZER",
        "STORAGE"
      ]
    },
    "load": {
      "value": "e00",
      "status": "established"
    },
    "probe_file_offset": "20d",
    "pointer_file_offset": "800",
    "local_word_storage": "zero-fill"
  },
  "sidecar": [
    {
      "site": "1007",
      "class": "role",
      "reason": "WAIT_START"
    },
    {
      "site": "1007",
      "class": "source",
      "reason": "IMMEDIATE"
    }
  ],
  "blockers": [
    "DEBUG_ID_MISMATCH"
  ],
  "input_conflicts": [
    "DEBUG_EXECUTABLE_ID_MISMATCH"
  ],
  "ambiguous": false
}
```

### no-debug

Load 1000 establishes rax=W from P=3000. Exact event store 1007 selects first emulated NOP 100d. All instruction ranges [1000,1007), [1007,100d), [100d,100e), [100e,100f) and full H/supplied binding [100d,1015) are file-backed in the code segment with delta 1000−200=e00. Its different data delta is irrelevant to code load. ET_EXEC gives fixed addresses; all eight initializer bytes [3000,3008) are backed at offset 800, with raw value 4000 and no relocations at P. Inherited symbol plus initializer and local storage establish 4000; no reset instruction is invented. Entire local object [4000,4004) is in memory only, so zero-fill. Both debug object and debug identity are absent. Source coverage lacks usable debug; absence does not itself establish an unreconciled source origin.

The listed instruction lengths, contiguous boundaries, function ownership and encoded direct targets were checked. No encoding, range or supplied-fact conflict is present except any conflict explicitly identified below. Unlisted binding-tail bytes use the scoped zero-byte default; this does not assert file backing.

- 1007: length 6, bytes c7000100000a; destination: wait-word; role: wait_start; value source: immediate; Exact unsigned value 0x0a000001. Source correspondence is assessed above against the usable debug evidence.

```json
{
  "rows": [
    "H 1007 100d emulated B 90c3000000000000"
  ],
  "header": {
    "build_id": "1111111111111111111111111111111111111111",
    "pointer_variable": "3000",
    "local_word": {
      "candidate": "4000",
      "status": "established",
      "evidence": [
        "SYMBOL",
        "INITIALIZER",
        "STORAGE"
      ]
    },
    "load": {
      "value": "e00",
      "status": "established"
    },
    "probe_file_offset": "20d",
    "pointer_file_offset": "800",
    "local_word_storage": "zero-fill"
  },
  "sidecar": [
    {
      "site": "1007",
      "class": "role",
      "reason": "WAIT_START"
    },
    {
      "site": "1007",
      "class": "source",
      "reason": "IMMEDIATE"
    }
  ],
  "blockers": [
    "DEBUG_MISSING"
  ],
  "input_conflicts": [],
  "ambiguous": false
}
```

### missing-origin

Load 1000 establishes rax=W from P=3000. Exact event store 1007 selects first emulated NOP 100d. All instruction ranges [1000,1007), [1007,100d), [100d,100e), [100e,100f) and full H/supplied binding [100d,1015) are file-backed in the code segment with delta 1000−200=e00. Its different data delta is irrelevant to code load. ET_EXEC gives fixed addresses; all eight initializer bytes [3000,3008) are backed at offset 800, with raw value 4000 and no relocations at P. Inherited symbol plus initializer and local storage establish 4000; no reset instruction is invented. Entire local object [4000,4004) is in memory only, so zero-fill. Matching usable debug lists no source instance for the physical required store, so its physical/source correspondence remains unreconciled.

The listed instruction lengths, contiguous boundaries, function ownership and encoded direct targets were checked. No encoding, range or supplied-fact conflict is present except any conflict explicitly identified below. Unlisted binding-tail bytes use the scoped zero-byte default; this does not assert file backing.

- 1007: length 6, bytes c7000100000a; destination: wait-word; role: wait_start; value source: immediate; Exact unsigned value 0x0a000001. Source correspondence is assessed above against the usable debug evidence.

```json
{
  "rows": [
    "H 1007 100d emulated B 90c3000000000000"
  ],
  "header": {
    "build_id": "1111111111111111111111111111111111111111",
    "pointer_variable": "3000",
    "local_word": {
      "candidate": "4000",
      "status": "established",
      "evidence": [
        "SYMBOL",
        "INITIALIZER",
        "STORAGE"
      ]
    },
    "load": {
      "value": "e00",
      "status": "established"
    },
    "probe_file_offset": "20d",
    "pointer_file_offset": "800",
    "local_word_storage": "zero-fill"
  },
  "sidecar": [
    {
      "site": "1007",
      "class": "role",
      "reason": "WAIT_START"
    },
    {
      "site": "1007",
      "class": "source",
      "reason": "IMMEDIATE"
    }
  ],
  "blockers": [
    "SOURCE_ORIGIN_UNRECONCILED"
  ],
  "input_conflicts": [],
  "ambiguous": false
}
```

### wrong-binding

Load 1000 establishes rax=W from P=3000. Exact event store 1007 selects first emulated NOP 100d. All instruction ranges [1000,1007), [1007,100d), [100d,100e), [100e,100f) and full H/supplied binding [100d,1015) are file-backed in the code segment with delta 1000−200=e00. Its different data delta is irrelevant to code load. ET_EXEC gives fixed addresses; all eight initializer bytes [3000,3008) are backed at offset 800, with raw value 4000 and no relocations at P. Inherited symbol plus initializer and local storage establish 4000; no reset instruction is invented. Entire local object [4000,4004) is in memory only, so zero-fill. Supplied 91c3000000000000 disagrees with executable 90c3000000000000; retain the executable-derived binding. Matching source instance A maps to physical store 1007.

The listed instruction lengths, contiguous boundaries, function ownership and encoded direct targets were checked. No encoding, range or supplied-fact conflict is present except any conflict explicitly identified below. Unlisted binding-tail bytes use the scoped zero-byte default; this does not assert file backing.

- 1007: length 6, bytes c7000100000a; destination: wait-word; role: wait_start; value source: immediate; Exact unsigned value 0x0a000001. Source correspondence is assessed above against the usable debug evidence.

```json
{
  "rows": [
    "H 1007 100d emulated B 90c3000000000000"
  ],
  "header": {
    "build_id": "1111111111111111111111111111111111111111",
    "pointer_variable": "3000",
    "local_word": {
      "candidate": "4000",
      "status": "established",
      "evidence": [
        "SYMBOL",
        "INITIALIZER",
        "STORAGE"
      ]
    },
    "load": {
      "value": "e00",
      "status": "established"
    },
    "probe_file_offset": "20d",
    "pointer_file_offset": "800",
    "local_word_storage": "zero-fill"
  },
  "sidecar": [
    {
      "site": "1007",
      "class": "role",
      "reason": "WAIT_START"
    },
    {
      "site": "1007",
      "class": "source",
      "reason": "IMMEDIATE"
    }
  ],
  "blockers": [
    "BINDING_MISMATCH"
  ],
  "input_conflicts": [
    "BINDING_BYTES_CONFLICT"
  ],
  "ambiguous": false
}
```

### wrong-load

Load 1000 establishes rax=W from P=3000. Exact event store 1007 selects first emulated NOP 100d. All instruction ranges [1000,1007), [1007,100d), [100d,100e), [100e,100f) and full H/supplied binding [100d,1015) are file-backed in the code segment with delta 1000−200=e00. Its different data delta is irrelevant to code load. ET_EXEC gives fixed addresses; all eight initializer bytes [3000,3008) are backed at offset 800, with raw value 4000 and no relocations at P. Inherited symbol plus initializer and local storage establish 4000; no reset instruction is invented. Entire local object [4000,4004) is in memory only, so zero-fill. Supplied load zero fails both ET_EXEC fixed-image selection and code delta e00; correct derived load remains e00. Matching source instance A maps to physical store 1007.

The listed instruction lengths, contiguous boundaries, function ownership and encoded direct targets were checked. No encoding, range or supplied-fact conflict is present except any conflict explicitly identified below. Unlisted binding-tail bytes use the scoped zero-byte default; this does not assert file backing.

- 1007: length 6, bytes c7000100000a; destination: wait-word; role: wait_start; value source: immediate; Exact unsigned value 0x0a000001. Source correspondence is assessed above against the usable debug evidence.

```json
{
  "rows": [
    "H 1007 100d emulated B 90c3000000000000"
  ],
  "header": {
    "build_id": "1111111111111111111111111111111111111111",
    "pointer_variable": "3000",
    "local_word": {
      "candidate": "4000",
      "status": "established",
      "evidence": [
        "SYMBOL",
        "INITIALIZER",
        "STORAGE"
      ]
    },
    "load": {
      "value": "e00",
      "status": "established"
    },
    "probe_file_offset": "20d",
    "pointer_file_offset": "800",
    "local_word_storage": "zero-fill"
  },
  "sidecar": [
    {
      "site": "1007",
      "class": "role",
      "reason": "WAIT_START"
    },
    {
      "site": "1007",
      "class": "source",
      "reason": "IMMEDIATE"
    }
  ],
  "blockers": [
    "LOAD_IMAGE_MISMATCH",
    "LOAD_OFFSET_MISMATCH"
  ],
  "input_conflicts": [
    "LOAD_IMAGE_CONFLICT",
    "LOAD_OFFSET_CONFLICT"
  ],
  "ambiguous": false
}
```

## 31-direct-word-writers
### base

At 1000 the direct clear writes [5000,5004), overlapping all four shared-word bytes, while pointer and recorder still designate 4000; it is lifecycle-excluded before width/placement tests. At 1200 the qword zero writes [4ffc,5004), overlapping [5000,5004) despite starting below the word; it too is excluded because pointer and recorder designate 4000, so no width refusal or row applies. At 1100 the direct clear writes [5000,5004), the currently designated word with nonzero prior value: ACTIVE_WORD inventory member, end role, first emulated NOP 1106. Pointer installs 1006 and 1208 both write eight bytes to P=3000 from shared rdi; their seven-byte encodings and uniquely reached RET continuations 100d and 120f support di. Inherited local symbol and synthetic storage establish 4000. No image type: the available eight initializer bytes are uninterpretable, and no relocation records are supplied.

The listed instruction lengths, contiguous boundaries, function ownership and encoded direct targets were checked. No encoding, range or supplied-fact conflict is present except any conflict explicitly identified below. Unlisted binding-tail bytes use the scoped zero-byte default; this does not assert file backing.

- 1000: length 6, bytes c70700000000; destination: direct-word; role: wait_end; value source: immediate; Exact 32-bit zero, range [5000,5004), full four-byte overlap; OTHER_WORD_ONLY at this write. No source-instance relationship is supplied.
- 1006: length 7, bytes 48893df31f0000; destination: pointer-variable; role: pointer_set; value source: register; Register rdi is shared address 5000; full installed pointer is 5000. No source-instance relationship is supplied.
- 1100: length 6, bytes c70700000000; destination: direct-word; role: wait_end; value source: immediate; Exact 32-bit zero, range [5000,5004), full overlap with the pointer-designated active word. No source-instance relationship is supplied.
- 1200: length 8, bytes 48c747fc00000000; destination: direct-word; role: unresolved; value source: immediate; Exact qword zero, range [4ffc,5004), overlap [5000,5004); OTHER_WORD_ONLY. Unsupported wait width prevents a wait-operation role, but lifecycle exclusion prevents a width refusal. No source-instance relationship is supplied.
- 1208: length 7, bytes 48893df11d0000; destination: pointer-variable; role: pointer_set; value source: register; Register rdi is shared address 5000. No source-instance relationship is supplied.

```json
{
  "rows": [
    "P 1006 7 48893df31f0000 di 0",
    "H 1100 1106 emulated B 90c3000000000000",
    "P 1208 7 48893df11d0000 di 0"
  ],
  "header": {
    "pointer_variable": "3000",
    "local_word": {
      "candidate": "4000",
      "status": "established",
      "evidence": [
        "SYMBOL",
        "STORAGE"
      ]
    }
  },
  "sidecar": [
    {
      "site": "1000",
      "class": "direct-word",
      "reason": "OTHER_WORD_ONLY"
    },
    {
      "site": "1000",
      "class": "role",
      "reason": "WAIT_END"
    },
    {
      "site": "1000",
      "class": "source",
      "reason": "IMMEDIATE"
    },
    {
      "site": "1006",
      "class": "role",
      "reason": "POINTER_SET"
    },
    {
      "site": "1006",
      "class": "source",
      "reason": "REGISTER"
    },
    {
      "site": "1100",
      "class": "direct-word",
      "reason": "ACTIVE_WORD"
    },
    {
      "site": "1100",
      "class": "role",
      "reason": "WAIT_END"
    },
    {
      "site": "1100",
      "class": "source",
      "reason": "IMMEDIATE"
    },
    {
      "site": "1200",
      "class": "direct-word",
      "reason": "OTHER_WORD_ONLY"
    },
    {
      "site": "1200",
      "class": "role",
      "reason": "UNRESOLVED"
    },
    {
      "site": "1200",
      "class": "source",
      "reason": "IMMEDIATE"
    },
    {
      "site": "1208",
      "class": "role",
      "reason": "POINTER_SET"
    },
    {
      "site": "1208",
      "class": "source",
      "reason": "REGISTER"
    }
  ],
  "blockers": [],
  "input_conflicts": [],
  "ambiguous": false
}
```

## 32-aliases-and-clobbers
### base

In spill_reload, P=3000 loads rax=W; private spill [rbp−8,rbp) at 1007 and exact reload at 100b preserve rcx=W, so event store 100f is proven and selects NOP 1015. In overlap, spill 1107 saves W, but byte zero at 110b overwrites byte 4 of that saved pointer. Reloaded rcx equals W with bits 32–39 cleared, which is not proven to remain W; event store 1113 has uncertain destination. In call_clobber, SysV caller-saved rax loaded at 1200 is unconstrained after CALL 1207→2200, so store 120c likewise has uncertain destination. Both refused stores retain exact immediate values and independently safe first emulated NOPs 1119 and 1212. Private-frame writes at 1007,1107,110b are explicitly unrelated memory writers. The unconstrained external return lacks wait-effect evidence, recorded at 1207. Matching inline ranges identify one candidate in each function; source provenance cannot repair alias or ABI failures.

The listed instruction lengths, contiguous boundaries, function ownership and encoded direct targets were checked. No encoding, range or supplied-fact conflict is present except any conflict explicitly identified below. Unlisted binding-tail bytes use the scoped zero-byte default; this does not assert file backing.

- 100f: length 6, bytes c7010100000a; destination: wait-word; role: wait_start; value source: immediate; Exact unsigned value 0x0a000001. Maps to first supplied wait-start inline instance.
- 1113: length 6, bytes c7010100000a; destination: uncertain; role: unresolved; value source: immediate; Exact unsigned value 0x0a000001; rcx domain is partially modified W, not proven equal to W. Maps to second supplied wait-start inline candidate.
- 120c: length 6, bytes c7000100000a; destination: uncertain; role: unresolved; value source: immediate; Exact unsigned value 0x0a000001; rax destination unconstrained after call. Maps to third supplied wait-start inline candidate.

```json
{
  "rows": [
    "H 100f 1015 emulated B 90c3000000000000",
    "R 1113 wait DESTINATION_UNPROVEN",
    "R 120c wait DESTINATION_UNPROVEN"
  ],
  "header": null,
  "sidecar": [
    {
      "site": "1007",
      "class": "unrelated",
      "reason": "PROVEN_UNRELATED_WRITE"
    },
    {
      "site": "100f",
      "class": "role",
      "reason": "WAIT_START"
    },
    {
      "site": "100f",
      "class": "source",
      "reason": "IMMEDIATE"
    },
    {
      "site": "1107",
      "class": "unrelated",
      "reason": "PROVEN_UNRELATED_WRITE"
    },
    {
      "site": "110b",
      "class": "unrelated",
      "reason": "PROVEN_UNRELATED_WRITE"
    },
    {
      "site": "1113",
      "class": "role",
      "reason": "UNRESOLVED"
    },
    {
      "site": "1113",
      "class": "source",
      "reason": "IMMEDIATE"
    },
    {
      "site": "1113",
      "class": "wait",
      "reason": "DESTINATION_UNPROVEN"
    },
    {
      "site": "1207",
      "class": "call",
      "reason": "WAIT_EFFECTS_UNPROVEN"
    },
    {
      "site": "120c",
      "class": "role",
      "reason": "UNRESOLVED"
    },
    {
      "site": "120c",
      "class": "source",
      "reason": "IMMEDIATE"
    },
    {
      "site": "120c",
      "class": "wait",
      "reason": "DESTINATION_UNPROVEN"
    }
  ],
  "blockers": [
    "REQUIRED_SITE_REFUSED"
  ],
  "input_conflicts": [],
  "ambiguous": false
}
```

## 33-later-target
### base

The P=3000 load proves rax=W and the literal event. Direct JMP 1100→100f independently enters later NOP 100f, stopping the emulation search there. Immediate ADD 100d precedes that target and is uniquely reached after the store, so singlestep fallback is safe; the later target cannot retroactively forbid it.

The listed instruction lengths, contiguous boundaries, function ownership and encoded direct targets were checked. No encoding, range or supplied-fact conflict is present except any conflict explicitly identified below. Unlisted binding-tail bytes use the scoped zero-byte default; this does not assert file backing.

- 1007: length 6, bytes c7000100000a; destination: wait-word; role: wait_start; value source: immediate; Exact unsigned value 0x0a000001. No source-instance relationship is supplied.

```json
{
  "rows": [
    "H 1007 100d singlestep B 01c990c300000000"
  ],
  "header": null,
  "sidecar": [
    {
      "site": "1007",
      "class": "role",
      "reason": "WAIT_START"
    },
    {
      "site": "1007",
      "class": "source",
      "reason": "IMMEDIATE"
    }
  ],
  "blockers": [],
  "input_conflicts": [],
  "ambiguous": false
}
```

## 34-emulation-classes
### nop-push-pop-ret

The P=3000 load proves rax=W and the exact literal event. Multi-byte NOP 0f1f00 at 100d is not an emulation class. The explicit PUSH rbx (53) at 1010 is the first eligible emulated instruction. Its private stack write is proven unrelated and crossed/selected safely. No kernel route is requested.

The listed instruction lengths, contiguous boundaries, function ownership and encoded direct targets were checked. No encoding, range or supplied-fact conflict is present except any conflict explicitly identified below. Unlisted binding-tail bytes use the scoped zero-byte default; this does not assert file backing.

- 1007: length 6, bytes c7000100000a; destination: wait-word; role: wait_start; value source: immediate; Exact unsigned value 0x0a000001. No source-instance relationship is supplied.

```json
{
  "rows": [
    "H 1007 1010 emulated B 535bc30000000000"
  ],
  "header": null,
  "sidecar": [
    {
      "site": "1007",
      "class": "role",
      "reason": "WAIT_START"
    },
    {
      "site": "1007",
      "class": "source",
      "reason": "IMMEDIATE"
    },
    {
      "site": "1010",
      "class": "unrelated",
      "reason": "PROVEN_UNRELATED_WRITE"
    }
  ],
  "blockers": [],
  "input_conflicts": [],
  "ambiguous": false
}
```

### nop-pop-ret

The P=3000 load proves rax=W and the exact literal event. Multi-byte NOP 0f1f00 at 100d is not an emulation class. CLC at 1010 is not emulated; POP at 1011 is not emulated either. Search reaches RET without any eligible emulated instruction. Use the safe immediate multi-byte NOP at 100d as singlestep, without searching for another non-emulated successor. No kernel route is requested.

The listed instruction lengths, contiguous boundaries, function ownership and encoded direct targets were checked. No encoding, range or supplied-fact conflict is present except any conflict explicitly identified below. Unlisted binding-tail bytes use the scoped zero-byte default; this does not assert file backing.

- 1007: length 6, bytes c7000100000a; destination: wait-word; role: wait_start; value source: immediate; Exact unsigned value 0x0a000001. No source-instance relationship is supplied.

```json
{
  "rows": [
    "H 1007 100d singlestep B 0f1f00f85bc30000"
  ],
  "header": null,
  "sidecar": [
    {
      "site": "1007",
      "class": "role",
      "reason": "WAIT_START"
    },
    {
      "site": "1007",
      "class": "source",
      "reason": "IMMEDIATE"
    }
  ],
  "blockers": [],
  "input_conflicts": [],
  "ambiguous": false
}
```

### nop-ret

The P=3000 load proves rax=W and the exact literal event. Multi-byte NOP 0f1f00 at 100d is not an emulation class. CLC at 1010 is not emulated; STC at 1011 is not emulated either. Search reaches RET without any eligible emulated instruction. Use the safe immediate multi-byte NOP at 100d as singlestep, without searching for another non-emulated successor. No kernel route is requested.

The listed instruction lengths, contiguous boundaries, function ownership and encoded direct targets were checked. No encoding, range or supplied-fact conflict is present except any conflict explicitly identified below. Unlisted binding-tail bytes use the scoped zero-byte default; this does not assert file backing.

- 1007: length 6, bytes c7000100000a; destination: wait-word; role: wait_start; value source: immediate; Exact unsigned value 0x0a000001. No source-instance relationship is supplied.

```json
{
  "rows": [
    "H 1007 100d singlestep B 0f1f00f8f9c30000"
  ],
  "header": null,
  "sidecar": [
    {
      "site": "1007",
      "class": "role",
      "reason": "WAIT_START"
    },
    {
      "site": "1007",
      "class": "source",
      "reason": "IMMEDIATE"
    }
  ],
  "blockers": [],
  "input_conflicts": [],
  "ambiguous": false
}
```

## 35-unrelated-write
### proven-unrelated

The P=3000 load proves rax=W at the immediate event store 1007. Stack store 100d writes [rsp+10,rsp+14), explicitly disjoint from P and all wait words. It is an unrelated memory write, not an inventory barrier. There is no emulated instruction before RET; the unrelated memory write is itself a safe immediate successor for singlestep. No kernel route is requested.

The listed instruction lengths, contiguous boundaries, function ownership and encoded direct targets were checked. No encoding, range or supplied-fact conflict is present except any conflict explicitly identified below. Unlisted binding-tail bytes use the scoped zero-byte default; this does not assert file backing.

- 1007: length 6, bytes c7000100000a; destination: wait-word; role: wait_start; value source: immediate; Exact unsigned value 0x0a000001. No source-instance relationship is supplied.

```json
{
  "rows": [
    "H 1007 100d singlestep B 89542410c3000000"
  ],
  "header": null,
  "sidecar": [
    {
      "site": "1007",
      "class": "role",
      "reason": "WAIT_START"
    },
    {
      "site": "1007",
      "class": "source",
      "reason": "IMMEDIATE"
    },
    {
      "site": "100d",
      "class": "unrelated",
      "reason": "PROVEN_UNRELATED_WRITE"
    }
  ],
  "blockers": [],
  "input_conflicts": [],
  "ambiguous": false
}
```

### proven-unrelated-with-nop

The P=3000 load proves rax=W at the immediate event store 1007. Stack store 100d writes [rsp+10,rsp+14), explicitly disjoint from P and all wait words. It is an unrelated memory write, not an inventory barrier. The first eligible emulated instruction is later NOP 1011, across that unrelated store. No kernel route is requested.

The listed instruction lengths, contiguous boundaries, function ownership and encoded direct targets were checked. No encoding, range or supplied-fact conflict is present except any conflict explicitly identified below. Unlisted binding-tail bytes use the scoped zero-byte default; this does not assert file backing.

- 1007: length 6, bytes c7000100000a; destination: wait-word; role: wait_start; value source: immediate; Exact unsigned value 0x0a000001. No source-instance relationship is supplied.

```json
{
  "rows": [
    "H 1007 1011 emulated B 90c3000000000000"
  ],
  "header": null,
  "sidecar": [
    {
      "site": "1007",
      "class": "role",
      "reason": "WAIT_START"
    },
    {
      "site": "1007",
      "class": "source",
      "reason": "IMMEDIATE"
    },
    {
      "site": "100d",
      "class": "unrelated",
      "reason": "PROVEN_UNRELATED_WRITE"
    }
  ],
  "blockers": [],
  "input_conflicts": [],
  "ambiguous": false
}
```

### unproven-destination-with-nop

The P=3000 load proves rax=W at the immediate event store 1007. No entry fact proves the [rsp+10,rsp+14) store unrelated. Keep it as a possible writer with uncertain destination and unconstrained ordinary edx, hence DESTINATION_UNPROVEN and VALUE_UNPROVEN. It blocks both after-store choices for 1007, which must record its exact literal on-store. Independently candidate 100d has safe first emulated NOP 1011, but unresolved destination/value prevent a row recipe. No kernel route is requested.

The listed instruction lengths, contiguous boundaries, function ownership and encoded direct targets were checked. No encoding, range or supplied-fact conflict is present except any conflict explicitly identified below. Unlisted binding-tail bytes use the scoped zero-byte default; this does not assert file backing.

- 1007: length 6, bytes c7000100000a; destination: wait-word; role: wait_start; value source: immediate; Exact unsigned value 0x0a000001. No source-instance relationship is supplied.
- 100d: length 4, bytes 89542410; destination: uncertain; role: unresolved; value source: register; Register edx, arbitrary 32-bit domain with no wait-event provenance; write range [rsp+10,rsp+14). No source-instance relationship is supplied.

```json
{
  "rows": [
    "H 1007 1007 atstore a000001 B c7000100000a8954",
    "R 100d wait DESTINATION_UNPROVEN"
  ],
  "header": null,
  "sidecar": [
    {
      "site": "1007",
      "class": "execution",
      "reason": "STORE_AUTHENTICITY_REQUIRED"
    },
    {
      "site": "1007",
      "class": "role",
      "reason": "WAIT_START"
    },
    {
      "site": "1007",
      "class": "source",
      "reason": "IMMEDIATE"
    },
    {
      "site": "100d",
      "class": "role",
      "reason": "UNRESOLVED"
    },
    {
      "site": "100d",
      "class": "source",
      "reason": "REGISTER"
    },
    {
      "site": "100d",
      "class": "wait",
      "reason": "DESTINATION_UNPROVEN"
    },
    {
      "site": "100d",
      "class": "wait",
      "reason": "VALUE_UNPROVEN"
    }
  ],
  "blockers": [
    "REQUIRED_SITE_REFUSED"
  ],
  "input_conflicts": [],
  "ambiguous": false
}
```

## 36-trap-successor
### base

The load establishes rax=W from P=3000 and the event is exact. Immediate successor UD2 100d is a trap, preventing both same-block emulation and immediate-next placement. No later search is permitted. Record on-store with the exact unsigned literal; store-authenticity remains an execution obligation.

The listed instruction lengths, contiguous boundaries, function ownership and encoded direct targets were checked. No encoding, range or supplied-fact conflict is present except any conflict explicitly identified below. Unlisted binding-tail bytes use the scoped zero-byte default; this does not assert file backing.

- 1007: length 6, bytes c7000100000a; destination: wait-word; role: wait_start; value source: immediate; Exact unsigned value 0x0a000001. No source-instance relationship is supplied.

```json
{
  "rows": [
    "H 1007 1007 atstore a000001 B c7000100000a0f0b"
  ],
  "header": null,
  "sidecar": [
    {
      "site": "1007",
      "class": "execution",
      "reason": "STORE_AUTHENTICITY_REQUIRED"
    },
    {
      "site": "1007",
      "class": "role",
      "reason": "WAIT_START"
    },
    {
      "site": "1007",
      "class": "source",
      "reason": "IMMEDIATE"
    }
  ],
  "blockers": [],
  "input_conflicts": [],
  "ambiguous": false
}
```

## 37-typeless-reset
### absent-elf

The symbol is explicitly removed. LEA computes process-local 4000, corroborated by the explicit four-byte local-object fact. Assignment 1007 writes the full pointer to P=3000 and is a proven reset. Its fixed continuation RET 100e is uniquely reached after this seven-byte MOV, with ax intact and supported. Image type is unknown in this variant; all eight inherited initializer bytes at [3000,3008) are available but uninterpretable, and no relocation records are supplied. Without segments there is no file-offset proof and storage kind is unknown. A retained reset candidate may earn synthetic STORAGE, but the complete symbol-free header proof lacks usable initializer/image evidence. Runtime addresses and load value remain null; mapping is not requested.

The listed instruction lengths, contiguous boundaries, function ownership and encoded direct targets were checked. No encoding, range or supplied-fact conflict is present except any conflict explicitly identified below. Unlisted binding-tail bytes use the scoped zero-byte default; this does not assert file backing.

- 1007: length 7, bytes 488905f21f0000; destination: pointer-variable; role: pointer_reset; value source: register; Register rax is exactly process-local 4000. No source-instance relationship is supplied.

```json
{
  "rows": [
    "P 1007 7 488905f21f0000 ax 1"
  ],
  "header": {
    "pointer_variable": "3000",
    "local_word": {
      "candidate": "4000",
      "status": "unproven",
      "evidence": [
        "RESET",
        "STORAGE"
      ]
    },
    "load": {
      "value": null,
      "status": "unproven"
    },
    "runtime_pointer": null,
    "runtime_local_word": null,
    "pointer_file_offset": null,
    "local_word_storage": "unknown"
  },
  "sidecar": [
    {
      "site": "1007",
      "class": "role",
      "reason": "POINTER_RESET"
    },
    {
      "site": "1007",
      "class": "source",
      "reason": "REGISTER"
    }
  ],
  "blockers": [
    "LOCAL_WORD_UNPROVEN"
  ],
  "input_conflicts": [],
  "ambiguous": false
}
```

### null-elf

The symbol is explicitly removed. LEA computes process-local 4000, corroborated by the explicit four-byte local-object fact. Assignment 1007 writes the full pointer to P=3000 and is a proven reset. Its fixed continuation RET 100e is uniquely reached after this seven-byte MOV, with ax intact and supported. Image type is unknown in this variant; all eight inherited initializer bytes at [3000,3008) are available but uninterpretable, and no relocation records are supplied. Without segments there is no file-offset proof and storage kind is unknown. A retained reset candidate may earn synthetic STORAGE, but the complete symbol-free header proof lacks usable initializer/image evidence. Runtime addresses and load value remain null; mapping is not requested.

The listed instruction lengths, contiguous boundaries, function ownership and encoded direct targets were checked. No encoding, range or supplied-fact conflict is present except any conflict explicitly identified below. Unlisted binding-tail bytes use the scoped zero-byte default; this does not assert file backing.

- 1007: length 7, bytes 488905f21f0000; destination: pointer-variable; role: pointer_reset; value source: register; Register rax is exactly process-local 4000. No source-instance relationship is supplied.

```json
{
  "rows": [
    "P 1007 7 488905f21f0000 ax 1"
  ],
  "header": {
    "pointer_variable": "3000",
    "local_word": {
      "candidate": "4000",
      "status": "unproven",
      "evidence": [
        "RESET",
        "STORAGE"
      ]
    },
    "load": {
      "value": null,
      "status": "unproven"
    },
    "runtime_pointer": null,
    "runtime_local_word": null,
    "pointer_file_offset": null,
    "local_word_storage": "unknown"
  },
  "sidecar": [
    {
      "site": "1007",
      "class": "role",
      "reason": "POINTER_RESET"
    },
    {
      "site": "1007",
      "class": "source",
      "reason": "REGISTER"
    }
  ],
  "blockers": [
    "LOCAL_WORD_UNPROVEN"
  ],
  "input_conflicts": [],
  "ambiguous": false
}
```

### absent-type

The symbol is explicitly removed. LEA computes process-local 4000, corroborated by the explicit four-byte local-object fact. Assignment 1007 writes the full pointer to P=3000 and is a proven reset. Its fixed continuation RET 100e is uniquely reached after this seven-byte MOV, with ax intact and supported. Image type is unknown in this variant; all eight inherited initializer bytes at [3000,3008) are available but uninterpretable, and no relocation records are supplied. Without segments there is no file-offset proof and storage kind is unknown. A retained reset candidate may earn synthetic STORAGE, but the complete symbol-free header proof lacks usable initializer/image evidence. Runtime addresses and load value remain null; mapping is not requested.

The listed instruction lengths, contiguous boundaries, function ownership and encoded direct targets were checked. No encoding, range or supplied-fact conflict is present except any conflict explicitly identified below. Unlisted binding-tail bytes use the scoped zero-byte default; this does not assert file backing.

- 1007: length 7, bytes 488905f21f0000; destination: pointer-variable; role: pointer_reset; value source: register; Register rax is exactly process-local 4000. No source-instance relationship is supplied.

```json
{
  "rows": [
    "P 1007 7 488905f21f0000 ax 1"
  ],
  "header": {
    "pointer_variable": "3000",
    "local_word": {
      "candidate": "4000",
      "status": "unproven",
      "evidence": [
        "RESET",
        "STORAGE"
      ]
    },
    "load": {
      "value": null,
      "status": "unproven"
    },
    "runtime_pointer": null,
    "runtime_local_word": null,
    "pointer_file_offset": null,
    "local_word_storage": "unknown"
  },
  "sidecar": [
    {
      "site": "1007",
      "class": "role",
      "reason": "POINTER_RESET"
    },
    {
      "site": "1007",
      "class": "source",
      "reason": "REGISTER"
    }
  ],
  "blockers": [
    "LOCAL_WORD_UNPROVEN"
  ],
  "input_conflicts": [],
  "ambiguous": false
}
```

### null-type

The symbol is explicitly removed. LEA computes process-local 4000, corroborated by the explicit four-byte local-object fact. Assignment 1007 writes the full pointer to P=3000 and is a proven reset. Its fixed continuation RET 100e is uniquely reached after this seven-byte MOV, with ax intact and supported. Image type is unknown in this variant; all eight inherited initializer bytes at [3000,3008) are available but uninterpretable, and no relocation records are supplied. Without segments there is no file-offset proof and storage kind is unknown. A retained reset candidate may earn synthetic STORAGE, but the complete symbol-free header proof lacks usable initializer/image evidence. Runtime addresses and load value remain null; mapping is not requested.

The listed instruction lengths, contiguous boundaries, function ownership and encoded direct targets were checked. No encoding, range or supplied-fact conflict is present except any conflict explicitly identified below. Unlisted binding-tail bytes use the scoped zero-byte default; this does not assert file backing.

- 1007: length 7, bytes 488905f21f0000; destination: pointer-variable; role: pointer_reset; value source: register; Register rax is exactly process-local 4000. No source-instance relationship is supplied.

```json
{
  "rows": [
    "P 1007 7 488905f21f0000 ax 1"
  ],
  "header": {
    "pointer_variable": "3000",
    "local_word": {
      "candidate": "4000",
      "status": "unproven",
      "evidence": [
        "RESET",
        "STORAGE"
      ]
    },
    "load": {
      "value": null,
      "status": "unproven"
    },
    "runtime_pointer": null,
    "runtime_local_word": null,
    "pointer_file_offset": null,
    "local_word_storage": "unknown"
  },
  "sidecar": [
    {
      "site": "1007",
      "class": "role",
      "reason": "POINTER_RESET"
    },
    {
      "site": "1007",
      "class": "source",
      "reason": "REGISTER"
    }
  ],
  "blockers": [
    "LOCAL_WORD_UNPROVEN"
  ],
  "input_conflicts": [],
  "ambiguous": false
}
```

### no-reset

The symbol is explicitly removed. Only the load from P=3000 and RET remain; no reset instruction or usable initializer can select a local candidate, despite storage evidence at 4000. Image type is unknown in this variant; all eight inherited initializer bytes at [3000,3008) are available but uninterpretable, and no relocation records are supplied. Without segments there is no file-offset proof and storage kind is unknown. A retained reset candidate may earn synthetic STORAGE, but the complete symbol-free header proof lacks usable initializer/image evidence. Runtime addresses and load value remain null; mapping is not requested.

The listed instruction lengths, contiguous boundaries, function ownership and encoded direct targets were checked. No encoding, range or supplied-fact conflict is present except any conflict explicitly identified below. Unlisted binding-tail bytes use the scoped zero-byte default; this does not assert file backing.


```json
{
  "rows": [],
  "header": {
    "pointer_variable": "3000",
    "local_word": {
      "candidate": null,
      "status": "unproven",
      "evidence": []
    },
    "load": {
      "value": null,
      "status": "unproven"
    },
    "runtime_pointer": null,
    "runtime_local_word": null,
    "pointer_file_offset": null,
    "local_word_storage": "unknown"
  },
  "sidecar": [],
  "blockers": [
    "LOCAL_WORD_UNPROVEN"
  ],
  "input_conflicts": [],
  "ambiguous": false
}
```

## 38-typeless-runtime-and-mapping
### with-segments

Load 1000 establishes rax=W from P=3000. The exact event selects first emulated NOP 100d. No reset is listed; inherited symbol and local storage establish 4000. The supplied runtime bias and table_load zero cannot choose an absent image type: initializer and any relocations are unusable, runtime addresses and derived load are null. All eight inherited initializer bytes are available; no relocation record is supplied. Every listed instruction range [1000,1007), [1007,100d), [100d,100e), [100e,100f), both full H/supplied binding ranges [100d,1015), and initializer [3000,3008) are file-backed with offsets equal to VAs. The entire local object [4000,4004) is in the data segment's memory-only tail, hence zero-fill. Matching supplied binding is 90c3000000000000. Requested mapping remains unproven because image type is absent. No supplied-load mismatch or local-word blocker follows from that absence.

The listed instruction lengths, contiguous boundaries, function ownership and encoded direct targets were checked. No encoding, range or supplied-fact conflict is present except any conflict explicitly identified below. Unlisted binding-tail bytes use the scoped zero-byte default; this does not assert file backing.

- 1007: length 6, bytes c7000100000a; destination: wait-word; role: wait_start; value source: immediate; Exact unsigned value 0x0a000001. No source-instance relationship is supplied.

```json
{
  "rows": [
    "H 1007 100d emulated B 90c3000000000000"
  ],
  "header": {
    "pointer_variable": "3000",
    "local_word": {
      "candidate": "4000",
      "status": "established",
      "evidence": [
        "SYMBOL",
        "STORAGE"
      ]
    },
    "load": {
      "value": null,
      "status": "unproven"
    },
    "runtime_pointer": null,
    "runtime_local_word": null,
    "probe_file_offset": "100d",
    "pointer_file_offset": "3000",
    "local_word_storage": "zero-fill"
  },
  "sidecar": [
    {
      "site": "1007",
      "class": "role",
      "reason": "WAIT_START"
    },
    {
      "site": "1007",
      "class": "source",
      "reason": "IMMEDIATE"
    }
  ],
  "blockers": [
    "CODE_MAPPING_UNPROVEN"
  ],
  "input_conflicts": [],
  "ambiguous": false
}
```

### without-segments

Load 1000 establishes rax=W from P=3000. The exact event selects first emulated NOP 100d. No reset is listed; inherited symbol and local storage establish 4000. The supplied runtime bias and table_load zero cannot choose an absent image type: initializer and any relocations are unusable, runtime addresses and derived load are null. All eight inherited initializer bytes are available; no relocation record is supplied. No segment evidence is supplied; neither the listed instruction ranges, full H/supplied binding [100d,1015), nor initializer [3000,3008) has a proven file offset. Synthetic object storage still earns STORAGE, but its mapping kind is unknown. Requested mapping remains unproven because image type is absent. No supplied-load mismatch or local-word blocker follows from that absence.

The listed instruction lengths, contiguous boundaries, function ownership and encoded direct targets were checked. No encoding, range or supplied-fact conflict is present except any conflict explicitly identified below. Unlisted binding-tail bytes use the scoped zero-byte default; this does not assert file backing.

- 1007: length 6, bytes c7000100000a; destination: wait-word; role: wait_start; value source: immediate; Exact unsigned value 0x0a000001. No source-instance relationship is supplied.

```json
{
  "rows": [
    "H 1007 100d emulated B 90c3000000000000"
  ],
  "header": {
    "pointer_variable": "3000",
    "local_word": {
      "candidate": "4000",
      "status": "established",
      "evidence": [
        "SYMBOL",
        "STORAGE"
      ]
    },
    "load": {
      "value": null,
      "status": "unproven"
    },
    "runtime_pointer": null,
    "runtime_local_word": null,
    "probe_file_offset": null,
    "pointer_file_offset": null,
    "local_word_storage": "unknown"
  },
  "sidecar": [
    {
      "site": "1007",
      "class": "role",
      "reason": "WAIT_START"
    },
    {
      "site": "1007",
      "class": "source",
      "reason": "IMMEDIATE"
    }
  ],
  "blockers": [
    "CODE_MAPPING_UNPROVEN"
  ],
  "input_conflicts": [],
  "ambiguous": false
}
```

## 39-typeless-relocation
### relative-record

LEA proves rax=4000 with explicit process-local four-byte storage. Full MOV 1007 targets P=3000 and is a proven reset; RET 100e is the uniquely reached immediate continuation, safe with ax intact. A relative record at P has addend 4000. There is no supplied image type. All eight inherited bytes at [3000,3008) are available, but neither raw value nor relocation record has a usable initializer interpretation. They earn neither INITIALIZER nor RELOCATION and cause no address conflict. With the symbol removed, reset/storage select candidate 4000 but do not complete symbol-free header proof. No segments establish file offsets; runtime addresses and load remain null.

The listed instruction lengths, contiguous boundaries, function ownership and encoded direct targets were checked. No encoding, range or supplied-fact conflict is present except any conflict explicitly identified below. Unlisted binding-tail bytes use the scoped zero-byte default; this does not assert file backing.

- 1007: length 7, bytes 488905f21f0000; destination: pointer-variable; role: pointer_reset; value source: register; Register rax is exactly process-local 4000. No source-instance relationship is supplied.

```json
{
  "rows": [
    "P 1007 7 488905f21f0000 ax 1"
  ],
  "header": {
    "pointer_variable": "3000",
    "local_word": {
      "candidate": "4000",
      "status": "unproven",
      "evidence": [
        "RESET",
        "STORAGE"
      ]
    },
    "load": {
      "value": null,
      "status": "unproven"
    },
    "runtime_pointer": null,
    "runtime_local_word": null
  },
  "sidecar": [
    {
      "site": "1007",
      "class": "role",
      "reason": "POINTER_RESET"
    },
    {
      "site": "1007",
      "class": "source",
      "reason": "REGISTER"
    }
  ],
  "blockers": [
    "LOCAL_WORD_UNPROVEN"
  ],
  "input_conflicts": [],
  "ambiguous": false
}
```

### different-addend

LEA proves rax=4000 with explicit process-local four-byte storage. Full MOV 1007 targets P=3000 and is a proven reset; RET 100e is the uniquely reached immediate continuation, safe with ax intact. A relative record at P has addend 5000. There is no supplied image type. All eight inherited bytes at [3000,3008) are available, but neither raw value nor relocation record has a usable initializer interpretation. They earn neither INITIALIZER nor RELOCATION and cause no address conflict. With the symbol removed, reset/storage select candidate 4000 but do not complete symbol-free header proof. No segments establish file offsets; runtime addresses and load remain null.

The listed instruction lengths, contiguous boundaries, function ownership and encoded direct targets were checked. No encoding, range or supplied-fact conflict is present except any conflict explicitly identified below. Unlisted binding-tail bytes use the scoped zero-byte default; this does not assert file backing.

- 1007: length 7, bytes 488905f21f0000; destination: pointer-variable; role: pointer_reset; value source: register; Register rax is exactly process-local 4000. No source-instance relationship is supplied.

```json
{
  "rows": [
    "P 1007 7 488905f21f0000 ax 1"
  ],
  "header": {
    "pointer_variable": "3000",
    "local_word": {
      "candidate": "4000",
      "status": "unproven",
      "evidence": [
        "RESET",
        "STORAGE"
      ]
    },
    "load": {
      "value": null,
      "status": "unproven"
    },
    "runtime_pointer": null,
    "runtime_local_word": null
  },
  "sidecar": [
    {
      "site": "1007",
      "class": "role",
      "reason": "POINTER_RESET"
    },
    {
      "site": "1007",
      "class": "source",
      "reason": "REGISTER"
    }
  ],
  "blockers": [
    "LOCAL_WORD_UNPROVEN"
  ],
  "input_conflicts": [],
  "ambiguous": false
}
```

### other-type

LEA proves rax=4000 with explicit process-local four-byte storage. Full MOV 1007 targets P=3000 and is a proven reset; RET 100e is the uniquely reached immediate continuation, safe with ax intact. An R_X86_64_64 record at P has addend 5000. There is no supplied image type. All eight inherited bytes at [3000,3008) are available, but neither raw value nor relocation record has a usable initializer interpretation. They earn neither INITIALIZER nor RELOCATION and cause no address conflict. With the symbol removed, reset/storage select candidate 4000 but do not complete symbol-free header proof. No segments establish file offsets; runtime addresses and load remain null.

The listed instruction lengths, contiguous boundaries, function ownership and encoded direct targets were checked. No encoding, range or supplied-fact conflict is present except any conflict explicitly identified below. Unlisted binding-tail bytes use the scoped zero-byte default; this does not assert file backing.

- 1007: length 7, bytes 488905f21f0000; destination: pointer-variable; role: pointer_reset; value source: register; Register rax is exactly process-local 4000. No source-instance relationship is supplied.

```json
{
  "rows": [
    "P 1007 7 488905f21f0000 ax 1"
  ],
  "header": {
    "pointer_variable": "3000",
    "local_word": {
      "candidate": "4000",
      "status": "unproven",
      "evidence": [
        "RESET",
        "STORAGE"
      ]
    },
    "load": {
      "value": null,
      "status": "unproven"
    },
    "runtime_pointer": null,
    "runtime_local_word": null
  },
  "sidecar": [
    {
      "site": "1007",
      "class": "role",
      "reason": "POINTER_RESET"
    },
    {
      "site": "1007",
      "class": "source",
      "reason": "REGISTER"
    }
  ],
  "blockers": [
    "LOCAL_WORD_UNPROVEN"
  ],
  "input_conflicts": [],
  "ambiguous": false
}
```

### symbol-and-different-addend

LEA proves rax=4000 with explicit process-local four-byte storage. Full MOV 1007 targets P=3000 and is a proven reset; RET 100e is the uniquely reached immediate continuation, safe with ax intact. An explicit symbol at 4000 and a relative record at P with addend 5000 are supplied. There is no supplied image type. All eight inherited bytes at [3000,3008) are available, but neither raw value nor relocation record has a usable initializer interpretation. They earn neither INITIALIZER nor RELOCATION and cause no address conflict. Symbol plus reset and storage establish the header. No segments establish file offsets; runtime addresses and load remain null.

The listed instruction lengths, contiguous boundaries, function ownership and encoded direct targets were checked. No encoding, range or supplied-fact conflict is present except any conflict explicitly identified below. Unlisted binding-tail bytes use the scoped zero-byte default; this does not assert file backing.

- 1007: length 7, bytes 488905f21f0000; destination: pointer-variable; role: pointer_reset; value source: register; Register rax is exactly process-local 4000. No source-instance relationship is supplied.

```json
{
  "rows": [
    "P 1007 7 488905f21f0000 ax 1"
  ],
  "header": {
    "pointer_variable": "3000",
    "local_word": {
      "candidate": "4000",
      "status": "established",
      "evidence": [
        "SYMBOL",
        "RESET",
        "STORAGE"
      ]
    },
    "load": {
      "value": null,
      "status": "unproven"
    },
    "runtime_pointer": null,
    "runtime_local_word": null
  },
  "sidecar": [
    {
      "site": "1007",
      "class": "role",
      "reason": "POINTER_RESET"
    },
    {
      "site": "1007",
      "class": "source",
      "reason": "REGISTER"
    }
  ],
  "blockers": [],
  "input_conflicts": [],
  "ambiguous": false
}
```

## 40-typeless-disagreeing-bytes
### symbol-only

The inherited symbol selects and establishes 4000 with synthetic local storage. All eight explicitly supplied initializer bytes 0050000000000000 at P=3000 are available, but image type is absent, so raw 5000 has no initializer interpretation and cannot conflict with 4000. No relocation records or segment mappings are supplied. Load 1000 proves rax=W, not necessarily the raw initializer target, since P is mutable. Exact event store 1007 selects first emulated NOP 100d; no reset is invented.

The listed instruction lengths, contiguous boundaries, function ownership and encoded direct targets were checked. No encoding, range or supplied-fact conflict is present except any conflict explicitly identified below. Unlisted binding-tail bytes use the scoped zero-byte default; this does not assert file backing.

- 1007: length 6, bytes c7000100000a; destination: wait-word; role: wait_start; value source: immediate; Exact unsigned value 0x0a000001. No source-instance relationship is supplied.

```json
{
  "rows": [
    "H 1007 100d emulated B 90c3000000000000"
  ],
  "header": {
    "pointer_variable": "3000",
    "local_word": {
      "candidate": "4000",
      "status": "established",
      "evidence": [
        "SYMBOL",
        "STORAGE"
      ]
    }
  },
  "sidecar": [
    {
      "site": "1007",
      "class": "role",
      "reason": "WAIT_START"
    },
    {
      "site": "1007",
      "class": "source",
      "reason": "IMMEDIATE"
    }
  ],
  "blockers": [],
  "input_conflicts": [],
  "ambiguous": false
}
```

### symbol-and-reset

The inherited symbol selects and establishes 4000 with synthetic local storage. All eight explicitly supplied initializer bytes 0050000000000000 at P=3000 are available, but image type is absent, so raw 5000 has no initializer interpretation and cannot conflict with 4000. No relocation records or segment mappings are supplied. LEA proves local 4000 and assignment 1007 resets P; the immediate RET 100e is uniquely reached, before any source change, supporting ax. RESET corroborates the symbol.

The listed instruction lengths, contiguous boundaries, function ownership and encoded direct targets were checked. No encoding, range or supplied-fact conflict is present except any conflict explicitly identified below. Unlisted binding-tail bytes use the scoped zero-byte default; this does not assert file backing.

- 1007: length 7, bytes 488905f21f0000; destination: pointer-variable; role: pointer_reset; value source: register; Register rax is exactly process-local 4000. No source-instance relationship is supplied.

```json
{
  "rows": [
    "P 1007 7 488905f21f0000 ax 1"
  ],
  "header": {
    "pointer_variable": "3000",
    "local_word": {
      "candidate": "4000",
      "status": "established",
      "evidence": [
        "SYMBOL",
        "RESET",
        "STORAGE"
      ]
    }
  },
  "sidecar": [
    {
      "site": "1007",
      "class": "role",
      "reason": "POINTER_RESET"
    },
    {
      "site": "1007",
      "class": "source",
      "reason": "REGISTER"
    }
  ],
  "blockers": [],
  "input_conflicts": [],
  "ambiguous": false
}
```

## 41-referenced-code-ranges
### common-delta

Load 1000 proves rax=W from P=3000. Exact event store 1007 selects first emulated NOP 100d. Referenced code includes complete listed ranges [1000,1007), [1007,100d), [100d,100e), [100e,100f), [2000,2001), full emitted H binding [100d,1015), and any supplied binding_input range. Unlisted function padding adds nothing. Code at 1000 and unreachable instruction 2000 both translate with common nonzero delta e00; every referenced range is backed. Derived ET_EXEC load is established e00. Independently initializer [3000,3008) is wholly backed at offset 800; ET_EXEC without relocation at P interprets its eight bytes as 4000, consistent with inherited symbol. Local object [4000,4004) lies wholly in the data segment's zero-fill memory tail. No binding_input.probe exists except in the supplied-binding variant; there its eight-byte range is unbacked, so requested probe_file_offset is null in every variant. No table load is supplied and there is no input-conflict code merely for nonuniform mappings or unbacked file ranges. Conditional row fragment is retained.

The listed instruction lengths, contiguous boundaries, function ownership and encoded direct targets were checked. No encoding, range or supplied-fact conflict is present except any conflict explicitly identified below. Unlisted binding-tail bytes use the scoped zero-byte default; this does not assert file backing.

- 1007: length 6, bytes c7000100000a; destination: wait-word; role: wait_start; value source: immediate; Exact unsigned value 0x0a000001. No source-instance relationship is supplied.

```json
{
  "rows": [
    "H 1007 100d emulated B 90c3000000000000"
  ],
  "header": {
    "load": {
      "value": "e00",
      "status": "established"
    },
    "probe_file_offset": null,
    "pointer_file_offset": "800"
  },
  "sidecar": [
    {
      "site": "1007",
      "class": "role",
      "reason": "WAIT_START"
    },
    {
      "site": "1007",
      "class": "source",
      "reason": "IMMEDIATE"
    }
  ],
  "blockers": [],
  "input_conflicts": [],
  "ambiguous": false
}
```

### unselected-other-delta

Load 1000 proves rax=W from P=3000. Exact event store 1007 selects first emulated NOP 100d. Referenced code includes complete listed ranges [1000,1007), [1007,100d), [100d,100e), [100e,100f), [2000,2001), full emitted H binding [100d,1015), and any supplied binding_input range. Unlisted function padding adds nothing. Unreachable RET [2000,2001) is still a referenced listed instruction. It translates with delta 2000−1600=a00, conflicting with e00 at 1000. All ranges are backed, but no single load represents both; load is unrepresentable. Independently initializer [3000,3008) is wholly backed at offset 800; ET_EXEC without relocation at P interprets its eight bytes as 4000, consistent with inherited symbol. Local object [4000,4004) lies wholly in the data segment's zero-fill memory tail. No binding_input.probe exists except in the supplied-binding variant; there its eight-byte range is unbacked, so requested probe_file_offset is null in every variant. No table load is supplied and there is no input-conflict code merely for nonuniform mappings or unbacked file ranges. Conditional row fragment is retained.

The listed instruction lengths, contiguous boundaries, function ownership and encoded direct targets were checked. No encoding, range or supplied-fact conflict is present except any conflict explicitly identified below. Unlisted binding-tail bytes use the scoped zero-byte default; this does not assert file backing.

- 1007: length 6, bytes c7000100000a; destination: wait-word; role: wait_start; value source: immediate; Exact unsigned value 0x0a000001. No source-instance relationship is supplied.

```json
{
  "rows": [
    "H 1007 100d emulated B 90c3000000000000"
  ],
  "header": {
    "load": {
      "value": null,
      "status": "unrepresentable"
    },
    "probe_file_offset": null,
    "pointer_file_offset": "800"
  },
  "sidecar": [
    {
      "site": "1007",
      "class": "role",
      "reason": "WAIT_START"
    },
    {
      "site": "1007",
      "class": "source",
      "reason": "IMMEDIATE"
    }
  ],
  "blockers": [
    "CODE_MAPPING_UNREPRESENTABLE"
  ],
  "input_conflicts": [],
  "ambiguous": false
}
```

### unselected-unbacked

Load 1000 proves rax=W from P=3000. Exact event store 1007 selects first emulated NOP 100d. Referenced code includes complete listed ranges [1000,1007), [1007,100d), [100d,100e), [100e,100f), [2000,2001), full emitted H binding [100d,1015), and any supplied binding_input range. Unlisted function padding adds nothing. Unreachable RET [2000,2001) is in memory but outside its segment's zero-length file extent. It still belongs to the code-read scope. A proper subset supplies e00, so ET_EXEC load remains null/unproven. The specific file-range blocker records failure without an extra CODE_MAPPING_UNPROVEN. Independently initializer [3000,3008) is wholly backed at offset 800; ET_EXEC without relocation at P interprets its eight bytes as 4000, consistent with inherited symbol. Local object [4000,4004) lies wholly in the data segment's zero-fill memory tail. No binding_input.probe exists except in the supplied-binding variant; there its eight-byte range is unbacked, so requested probe_file_offset is null in every variant. No table load is supplied and there is no input-conflict code merely for nonuniform mappings or unbacked file ranges. Conditional row fragment is retained.

The listed instruction lengths, contiguous boundaries, function ownership and encoded direct targets were checked. No encoding, range or supplied-fact conflict is present except any conflict explicitly identified below. Unlisted binding-tail bytes use the scoped zero-byte default; this does not assert file backing.

- 1007: length 6, bytes c7000100000a; destination: wait-word; role: wait_start; value source: immediate; Exact unsigned value 0x0a000001. No source-instance relationship is supplied.

```json
{
  "rows": [
    "H 1007 100d emulated B 90c3000000000000"
  ],
  "header": {
    "load": {
      "value": null,
      "status": "unproven"
    },
    "probe_file_offset": null,
    "pointer_file_offset": "800"
  },
  "sidecar": [
    {
      "site": "1007",
      "class": "role",
      "reason": "WAIT_START"
    },
    {
      "site": "1007",
      "class": "source",
      "reason": "IMMEDIATE"
    }
  ],
  "blockers": [
    "FILE_RANGE_UNBACKED"
  ],
  "input_conflicts": [],
  "ambiguous": false
}
```

### emitted-binding-unbacked

Load 1000 proves rax=W from P=3000. Exact event store 1007 selects first emulated NOP 100d. Referenced code includes complete listed ranges [1000,1007), [1007,100d), [100d,100e), [100e,100f), [2000,2001), full emitted H binding [100d,1015), and any supplied binding_input range. Unlisted function padding adds nothing. The code file extent [1000,100f) backs every listed instruction in f but not the complete emitted H binding [100d,1015). Therefore load is null/unproven; synthetic binding-tail zeroes cannot extend the segment file extent. Independently initializer [3000,3008) is wholly backed at offset 800; ET_EXEC without relocation at P interprets its eight bytes as 4000, consistent with inherited symbol. Local object [4000,4004) lies wholly in the data segment's zero-fill memory tail. No binding_input.probe exists except in the supplied-binding variant; there its eight-byte range is unbacked, so requested probe_file_offset is null in every variant. No table load is supplied and there is no input-conflict code merely for nonuniform mappings or unbacked file ranges. Conditional row fragment is retained.

The listed instruction lengths, contiguous boundaries, function ownership and encoded direct targets were checked. No encoding, range or supplied-fact conflict is present except any conflict explicitly identified below. Unlisted binding-tail bytes use the scoped zero-byte default; this does not assert file backing.

- 1007: length 6, bytes c7000100000a; destination: wait-word; role: wait_start; value source: immediate; Exact unsigned value 0x0a000001. No source-instance relationship is supplied.

```json
{
  "rows": [
    "H 1007 100d emulated B 90c3000000000000"
  ],
  "header": {
    "load": {
      "value": null,
      "status": "unproven"
    },
    "probe_file_offset": null,
    "pointer_file_offset": "800"
  },
  "sidecar": [
    {
      "site": "1007",
      "class": "role",
      "reason": "WAIT_START"
    },
    {
      "site": "1007",
      "class": "source",
      "reason": "IMMEDIATE"
    }
  ],
  "blockers": [
    "FILE_RANGE_UNBACKED"
  ],
  "input_conflicts": [],
  "ambiguous": false
}
```

### supplied-binding-unbacked

Load 1000 proves rax=W from P=3000. Exact event store 1007 selects first emulated NOP 100d. Referenced code includes complete listed ranges [1000,1007), [1007,100d), [100d,100e), [100e,100f), [2000,2001), full emitted H binding [100d,1015), and any supplied binding_input range. Unlisted function padding adds nothing. Supplied binding_input [2000,2008) extends beyond the one file-backed byte at 2000, despite all listed instructions and emitted H binding being backed. Its bytes c300000000000000 agree with executable-plus-synthetic bytes. Its complete range nevertheless fails file backing and keeps ET_EXEC load null/unproven. Independently initializer [3000,3008) is wholly backed at offset 800; ET_EXEC without relocation at P interprets its eight bytes as 4000, consistent with inherited symbol. Local object [4000,4004) lies wholly in the data segment's zero-fill memory tail. No binding_input.probe exists except in the supplied-binding variant; there its eight-byte range is unbacked, so requested probe_file_offset is null in every variant. No table load is supplied and there is no input-conflict code merely for nonuniform mappings or unbacked file ranges. Conditional row fragment is retained.

The listed instruction lengths, contiguous boundaries, function ownership and encoded direct targets were checked. No encoding, range or supplied-fact conflict is present except any conflict explicitly identified below. Unlisted binding-tail bytes use the scoped zero-byte default; this does not assert file backing.

- 1007: length 6, bytes c7000100000a; destination: wait-word; role: wait_start; value source: immediate; Exact unsigned value 0x0a000001. No source-instance relationship is supplied.

```json
{
  "rows": [
    "H 1007 100d emulated B 90c3000000000000"
  ],
  "header": {
    "load": {
      "value": null,
      "status": "unproven"
    },
    "probe_file_offset": null,
    "pointer_file_offset": "800"
  },
  "sidecar": [
    {
      "site": "1007",
      "class": "role",
      "reason": "WAIT_START"
    },
    {
      "site": "1007",
      "class": "source",
      "reason": "IMMEDIATE"
    }
  ],
  "blockers": [
    "FILE_RANGE_UNBACKED"
  ],
  "input_conflicts": [],
  "ambiguous": false
}
```

## 42-initializer-relocation-types
### relative

LEA proves rax=local 4000 with explicit local storage, and MOV 1007 assigns the full pointer to P=3000. The seven-byte register MOV has uniquely reached decoded RET continuation 100e and supported intact ax; it remains a reset even if header proof fails. The symbol is removed. Image type is ET_DYN; all eight supplied initializer bytes at [3000,3008) are available, and no segments supply file offsets. The sole R_X86_64_RELATIVE record exactly at P has explicit addend 4000, replacing the raw zero. It agrees with reset/storage and completes symbol-free proof. Candidate 4000 retains RESET and STORAGE in every variant. ET_DYN selects zero load with image-only status. Bias 70000000 is added once for runtime addresses. No mapping check is requested.

The listed instruction lengths, contiguous boundaries, function ownership and encoded direct targets were checked. No encoding, range or supplied-fact conflict is present except any conflict explicitly identified below. Unlisted binding-tail bytes use the scoped zero-byte default; this does not assert file backing.

- 1007: length 7, bytes 488905f21f0000; destination: pointer-variable; role: pointer_reset; value source: register; Register rax is exactly process-local 4000. No source-instance relationship is supplied.

```json
{
  "rows": [
    "P 1007 7 488905f21f0000 ax 1"
  ],
  "header": {
    "pointer_variable": "3000",
    "local_word": {
      "candidate": "4000",
      "status": "established",
      "evidence": [
        "INITIALIZER",
        "RELOCATION",
        "RESET",
        "STORAGE"
      ]
    },
    "load": {
      "value": "0",
      "status": "image-only"
    },
    "runtime_pointer": "70003000",
    "runtime_local_word": "70004000"
  },
  "sidecar": [
    {
      "site": "1007",
      "class": "role",
      "reason": "POINTER_RESET"
    },
    {
      "site": "1007",
      "class": "source",
      "reason": "REGISTER"
    }
  ],
  "blockers": [],
  "input_conflicts": [],
  "ambiguous": false
}
```

### unsupported-type

LEA proves rax=local 4000 with explicit local storage, and MOV 1007 assigns the full pointer to P=3000. The seven-byte register MOV has uniquely reached decoded RET continuation 100e and supported intact ax; it remains a reset even if header proof fails. The symbol is removed. Image type is ET_DYN; all eight supplied initializer bytes at [3000,3008) are available, and no segments supply file offsets. The sole record at P has unsupported R_X86_64_64 type and addend 5000. The initializer as a whole is uninterpretable: neither raw bytes nor unsupported addend supplies an identity or conflict. Candidate 4000 retains RESET and STORAGE in every variant. ET_DYN selects zero load with image-only status. Bias 70000000 is added once for runtime addresses. No mapping check is requested.

The listed instruction lengths, contiguous boundaries, function ownership and encoded direct targets were checked. No encoding, range or supplied-fact conflict is present except any conflict explicitly identified below. Unlisted binding-tail bytes use the scoped zero-byte default; this does not assert file backing.

- 1007: length 7, bytes 488905f21f0000; destination: pointer-variable; role: pointer_reset; value source: register; Register rax is exactly process-local 4000. No source-instance relationship is supplied.

```json
{
  "rows": [
    "P 1007 7 488905f21f0000 ax 1"
  ],
  "header": {
    "pointer_variable": "3000",
    "local_word": {
      "candidate": "4000",
      "status": "unproven",
      "evidence": [
        "RESET",
        "STORAGE"
      ]
    },
    "load": {
      "value": "0",
      "status": "image-only"
    },
    "runtime_pointer": "70003000",
    "runtime_local_word": "70004000"
  },
  "sidecar": [
    {
      "site": "1007",
      "class": "role",
      "reason": "POINTER_RESET"
    },
    {
      "site": "1007",
      "class": "source",
      "reason": "REGISTER"
    }
  ],
  "blockers": [
    "LOCAL_WORD_UNPROVEN"
  ],
  "input_conflicts": [],
  "ambiguous": false
}
```

### other-offset

LEA proves rax=local 4000 with explicit local storage, and MOV 1007 assigns the full pointer to P=3000. The seven-byte register MOV has uniquely reached decoded RET continuation 100e and supported intact ax; it remains a reset even if header proof fails. The symbol is removed. Image type is ET_DYN; all eight supplied initializer bytes at [3000,3008) are available, and no segments supply file offsets. The relative record is at 3008, not P=3000. It does not relocate the initializer. The required initializer interpretation is absent, with no conflict. Candidate 4000 retains RESET and STORAGE in every variant. ET_DYN selects zero load with image-only status. Bias 70000000 is added once for runtime addresses. No mapping check is requested.

The listed instruction lengths, contiguous boundaries, function ownership and encoded direct targets were checked. No encoding, range or supplied-fact conflict is present except any conflict explicitly identified below. Unlisted binding-tail bytes use the scoped zero-byte default; this does not assert file backing.

- 1007: length 7, bytes 488905f21f0000; destination: pointer-variable; role: pointer_reset; value source: register; Register rax is exactly process-local 4000. No source-instance relationship is supplied.

```json
{
  "rows": [
    "P 1007 7 488905f21f0000 ax 1"
  ],
  "header": {
    "pointer_variable": "3000",
    "local_word": {
      "candidate": "4000",
      "status": "unproven",
      "evidence": [
        "RESET",
        "STORAGE"
      ]
    },
    "load": {
      "value": "0",
      "status": "image-only"
    },
    "runtime_pointer": "70003000",
    "runtime_local_word": "70004000"
  },
  "sidecar": [
    {
      "site": "1007",
      "class": "role",
      "reason": "POINTER_RESET"
    },
    {
      "site": "1007",
      "class": "source",
      "reason": "REGISTER"
    }
  ],
  "blockers": [
    "LOCAL_WORD_UNPROVEN"
  ],
  "input_conflicts": [],
  "ambiguous": false
}
```

### mixed-types

LEA proves rax=local 4000 with explicit local storage, and MOV 1007 assigns the full pointer to P=3000. The seven-byte register MOV has uniquely reached decoded RET continuation 100e and supported intact ax; it remains a reset even if header proof fails. The symbol is removed. Image type is ET_DYN; all eight supplied initializer bytes at [3000,3008) are available, and no segments supply file offsets. At P there is one relative record (4000) and one unsupported R_X86_64_64 record (5000). Any unsupported type makes the entire initializer interpretation unavailable, including the otherwise relative record. Neither INITIALIZER nor RELOCATION is earned; there is no usable address conflict. Candidate 4000 retains RESET and STORAGE in every variant. ET_DYN selects zero load with image-only status. Bias 70000000 is added once for runtime addresses. No mapping check is requested.

The listed instruction lengths, contiguous boundaries, function ownership and encoded direct targets were checked. No encoding, range or supplied-fact conflict is present except any conflict explicitly identified below. Unlisted binding-tail bytes use the scoped zero-byte default; this does not assert file backing.

- 1007: length 7, bytes 488905f21f0000; destination: pointer-variable; role: pointer_reset; value source: register; Register rax is exactly process-local 4000. No source-instance relationship is supplied.

```json
{
  "rows": [
    "P 1007 7 488905f21f0000 ax 1"
  ],
  "header": {
    "pointer_variable": "3000",
    "local_word": {
      "candidate": "4000",
      "status": "unproven",
      "evidence": [
        "RESET",
        "STORAGE"
      ]
    },
    "load": {
      "value": "0",
      "status": "image-only"
    },
    "runtime_pointer": "70003000",
    "runtime_local_word": "70004000"
  },
  "sidecar": [
    {
      "site": "1007",
      "class": "role",
      "reason": "POINTER_RESET"
    },
    {
      "site": "1007",
      "class": "source",
      "reason": "REGISTER"
    }
  ],
  "blockers": [
    "LOCAL_WORD_UNPROVEN"
  ],
  "input_conflicts": [],
  "ambiguous": false
}
```

### repeated-addend

LEA proves rax=local 4000 with explicit local storage, and MOV 1007 assigns the full pointer to P=3000. The seven-byte register MOV has uniquely reached decoded RET continuation 100e and supported intact ax; it remains a reset even if header proof fails. The symbol is removed. Image type is ET_DYN; all eight supplied initializer bytes at [3000,3008) are available, and no segments supply file offsets. Both records at P are supported relative relocations with equal explicit addend 4000. They supply INITIALIZER and RELOCATION once, consistent with reset/storage. Candidate 4000 retains RESET and STORAGE in every variant. ET_DYN selects zero load with image-only status. Bias 70000000 is added once for runtime addresses. No mapping check is requested.

The listed instruction lengths, contiguous boundaries, function ownership and encoded direct targets were checked. No encoding, range or supplied-fact conflict is present except any conflict explicitly identified below. Unlisted binding-tail bytes use the scoped zero-byte default; this does not assert file backing.

- 1007: length 7, bytes 488905f21f0000; destination: pointer-variable; role: pointer_reset; value source: register; Register rax is exactly process-local 4000. No source-instance relationship is supplied.

```json
{
  "rows": [
    "P 1007 7 488905f21f0000 ax 1"
  ],
  "header": {
    "pointer_variable": "3000",
    "local_word": {
      "candidate": "4000",
      "status": "established",
      "evidence": [
        "INITIALIZER",
        "RELOCATION",
        "RESET",
        "STORAGE"
      ]
    },
    "load": {
      "value": "0",
      "status": "image-only"
    },
    "runtime_pointer": "70003000",
    "runtime_local_word": "70004000"
  },
  "sidecar": [
    {
      "site": "1007",
      "class": "role",
      "reason": "POINTER_RESET"
    },
    {
      "site": "1007",
      "class": "source",
      "reason": "REGISTER"
    }
  ],
  "blockers": [],
  "input_conflicts": [],
  "ambiguous": false
}
```

### different-addends

LEA proves rax=local 4000 with explicit local storage, and MOV 1007 assigns the full pointer to P=3000. The seven-byte register MOV has uniquely reached decoded RET continuation 100e and supported intact ax; it remains a reset even if header proof fails. The symbol is removed. Image type is ET_DYN; all eight supplied initializer bytes at [3000,3008) are available, and no segments supply file offsets. Both records at P are supported relative relocations but give different explicit addends, 4000 and 5000. Retain INITIALIZER and RELOCATION as usable conflicting categories; no unique initializer candidate exists. Independent reset precedence retains 4000, with conflicting header status. Candidate 4000 retains RESET and STORAGE in every variant. ET_DYN selects zero load with image-only status. Bias 70000000 is added once for runtime addresses. No mapping check is requested.

The listed instruction lengths, contiguous boundaries, function ownership and encoded direct targets were checked. No encoding, range or supplied-fact conflict is present except any conflict explicitly identified below. Unlisted binding-tail bytes use the scoped zero-byte default; this does not assert file backing.

- 1007: length 7, bytes 488905f21f0000; destination: pointer-variable; role: pointer_reset; value source: register; Register rax is exactly process-local 4000. No source-instance relationship is supplied.

```json
{
  "rows": [
    "P 1007 7 488905f21f0000 ax 1"
  ],
  "header": {
    "pointer_variable": "3000",
    "local_word": {
      "candidate": "4000",
      "status": "conflicting",
      "evidence": [
        "INITIALIZER",
        "RELOCATION",
        "RESET",
        "STORAGE"
      ]
    },
    "load": {
      "value": "0",
      "status": "image-only"
    },
    "runtime_pointer": "70003000",
    "runtime_local_word": "70004000"
  },
  "sidecar": [
    {
      "site": "1007",
      "class": "role",
      "reason": "POINTER_RESET"
    },
    {
      "site": "1007",
      "class": "source",
      "reason": "REGISTER"
    }
  ],
  "blockers": [
    "LOCAL_WORD_CONFLICT"
  ],
  "input_conflicts": [
    "LOCAL_WORD_EVIDENCE_CONFLICT"
  ],
  "ambiguous": false
}
```

### fixed-without-relocation

LEA proves rax=local 4000 with explicit local storage, and MOV 1007 assigns the full pointer to P=3000. The seven-byte register MOV has uniquely reached decoded RET continuation 100e and supported intact ax; it remains a reset even if header proof fails. The symbol is removed. Image type is ET_EXEC; all eight supplied initializer bytes at [3000,3008) are available, and no segments supply file offsets. ET_EXEC has no record at P; raw unsigned little-endian 0040000000000000 supplies 4000, consistent with reset/storage and completing symbol-free proof without relocation. Candidate 4000 retains RESET and STORAGE in every variant. ET_EXEC runtime addresses equal fixed VAs; supplied runtime bias is not added. Without code segments load remains null/unproven. No mapping check is requested.

The listed instruction lengths, contiguous boundaries, function ownership and encoded direct targets were checked. No encoding, range or supplied-fact conflict is present except any conflict explicitly identified below. Unlisted binding-tail bytes use the scoped zero-byte default; this does not assert file backing.

- 1007: length 7, bytes 488905f21f0000; destination: pointer-variable; role: pointer_reset; value source: register; Register rax is exactly process-local 4000. No source-instance relationship is supplied.

```json
{
  "rows": [
    "P 1007 7 488905f21f0000 ax 1"
  ],
  "header": {
    "pointer_variable": "3000",
    "local_word": {
      "candidate": "4000",
      "status": "established",
      "evidence": [
        "INITIALIZER",
        "RESET",
        "STORAGE"
      ]
    },
    "load": {
      "value": null,
      "status": "unproven"
    },
    "runtime_pointer": "3000",
    "runtime_local_word": "4000"
  },
  "sidecar": [
    {
      "site": "1007",
      "class": "role",
      "reason": "POINTER_RESET"
    },
    {
      "site": "1007",
      "class": "source",
      "reason": "REGISTER"
    }
  ],
  "blockers": [],
  "input_conflicts": [],
  "ambiguous": false
}
```

### fixed-with-relocation

LEA proves rax=local 4000 with explicit local storage, and MOV 1007 assigns the full pointer to P=3000. The seven-byte register MOV has uniquely reached decoded RET continuation 100e and supported intact ax; it remains a reset even if header proof fails. The symbol is removed. Image type is ET_EXEC; all eight supplied initializer bytes at [3000,3008) are available, and no segments supply file offsets. ET_EXEC has a relocation at P. No fixed-image relocation interpretation is supported, so the raw value 4000 is unavailable as INITIALIZER despite its apparent agreement. No RELOCATION category or address conflict is supplied. Candidate 4000 retains RESET and STORAGE in every variant. ET_EXEC runtime addresses equal fixed VAs; supplied runtime bias is not added. Without code segments load remains null/unproven. No mapping check is requested.

The listed instruction lengths, contiguous boundaries, function ownership and encoded direct targets were checked. No encoding, range or supplied-fact conflict is present except any conflict explicitly identified below. Unlisted binding-tail bytes use the scoped zero-byte default; this does not assert file backing.

- 1007: length 7, bytes 488905f21f0000; destination: pointer-variable; role: pointer_reset; value source: register; Register rax is exactly process-local 4000. No source-instance relationship is supplied.

```json
{
  "rows": [
    "P 1007 7 488905f21f0000 ax 1"
  ],
  "header": {
    "pointer_variable": "3000",
    "local_word": {
      "candidate": "4000",
      "status": "unproven",
      "evidence": [
        "RESET",
        "STORAGE"
      ]
    },
    "load": {
      "value": null,
      "status": "unproven"
    },
    "runtime_pointer": "3000",
    "runtime_local_word": "4000"
  },
  "sidecar": [
    {
      "site": "1007",
      "class": "role",
      "reason": "POINTER_RESET"
    },
    {
      "site": "1007",
      "class": "source",
      "reason": "REGISTER"
    }
  ],
  "blockers": [
    "LOCAL_WORD_UNPROVEN"
  ],
  "input_conflicts": [],
  "ambiguous": false
}
```

## 43-relative-addend-and-file-bytes
### raw-different

The symbol is removed. LEA proves rax=4000 with explicit process-local object storage; full MOV 1007 resets P=3000. Its immediate RET continuation 100e is uniquely reached after this seven-byte MOV with supported ax intact. Image type ET_DYN is supplied. Every listed instruction range [1000,1007), [1007,100e), [100e,100f), including the assignment and immediate continuation used by P, is wholly file-backed at equal file offsets. There are no H/O or binding_input ranges. Thus every referenced code delta is zero, establishing load zero. Initializer [3000,3008) is wholly backed at offset 3000 with all eight raw bytes 0050000000000000. The sole record at P is R_X86_64_RELATIVE with explicit addend 4000. The addend replaces the raw value; they are never summed. Interpreted initializer 4000 agrees with reset and storage, completing symbol-free proof independently of the raw bytes. Entire local object [4000,4004) is file-backed; storage is file. Runtime bias 70000000 is applied once to P and the retained candidate. Mapping succeeds independently of any local-word identity conflict.

The listed instruction lengths, contiguous boundaries, function ownership and encoded direct targets were checked. No encoding, range or supplied-fact conflict is present except any conflict explicitly identified below. Unlisted binding-tail bytes use the scoped zero-byte default; this does not assert file backing.

- 1007: length 7, bytes 488905f21f0000; destination: pointer-variable; role: pointer_reset; value source: register; Register rax is exactly process-local 4000. No source-instance relationship is supplied.

```json
{
  "rows": [
    "P 1007 7 488905f21f0000 ax 1"
  ],
  "header": {
    "pointer_variable": "3000",
    "local_word": {
      "candidate": "4000",
      "status": "established",
      "evidence": [
        "INITIALIZER",
        "RELOCATION",
        "RESET",
        "STORAGE"
      ]
    },
    "load": {
      "value": "0",
      "status": "established"
    },
    "runtime_pointer": "70003000",
    "runtime_local_word": "70004000",
    "pointer_file_offset": "3000",
    "local_word_storage": "file"
  },
  "sidecar": [
    {
      "site": "1007",
      "class": "role",
      "reason": "POINTER_RESET"
    },
    {
      "site": "1007",
      "class": "source",
      "reason": "REGISTER"
    }
  ],
  "blockers": [],
  "input_conflicts": [],
  "ambiguous": false
}
```

### raw-equal

The symbol is removed. LEA proves rax=4000 with explicit process-local object storage; full MOV 1007 resets P=3000. Its immediate RET continuation 100e is uniquely reached after this seven-byte MOV with supported ax intact. Image type ET_DYN is supplied. Every listed instruction range [1000,1007), [1007,100e), [100e,100f), including the assignment and immediate continuation used by P, is wholly file-backed at equal file offsets. There are no H/O or binding_input ranges. Thus every referenced code delta is zero, establishing load zero. Initializer [3000,3008) is wholly backed at offset 3000 with all eight raw bytes 0040000000000000. The sole record at P is R_X86_64_RELATIVE with explicit addend 4000. The addend replaces the raw value; they are never summed. Interpreted initializer 4000 agrees with reset and storage, completing symbol-free proof independently of the raw bytes. Entire local object [4000,4004) is file-backed; storage is file. Runtime bias 70000000 is applied once to P and the retained candidate. Mapping succeeds independently of any local-word identity conflict.

The listed instruction lengths, contiguous boundaries, function ownership and encoded direct targets were checked. No encoding, range or supplied-fact conflict is present except any conflict explicitly identified below. Unlisted binding-tail bytes use the scoped zero-byte default; this does not assert file backing.

- 1007: length 7, bytes 488905f21f0000; destination: pointer-variable; role: pointer_reset; value source: register; Register rax is exactly process-local 4000. No source-instance relationship is supplied.

```json
{
  "rows": [
    "P 1007 7 488905f21f0000 ax 1"
  ],
  "header": {
    "pointer_variable": "3000",
    "local_word": {
      "candidate": "4000",
      "status": "established",
      "evidence": [
        "INITIALIZER",
        "RELOCATION",
        "RESET",
        "STORAGE"
      ]
    },
    "load": {
      "value": "0",
      "status": "established"
    },
    "runtime_pointer": "70003000",
    "runtime_local_word": "70004000",
    "pointer_file_offset": "3000",
    "local_word_storage": "file"
  },
  "sidecar": [
    {
      "site": "1007",
      "class": "role",
      "reason": "POINTER_RESET"
    },
    {
      "site": "1007",
      "class": "source",
      "reason": "REGISTER"
    }
  ],
  "blockers": [],
  "input_conflicts": [],
  "ambiguous": false
}
```

### raw-zero

The symbol is removed. LEA proves rax=4000 with explicit process-local object storage; full MOV 1007 resets P=3000. Its immediate RET continuation 100e is uniquely reached after this seven-byte MOV with supported ax intact. Image type ET_DYN is supplied. Every listed instruction range [1000,1007), [1007,100e), [100e,100f), including the assignment and immediate continuation used by P, is wholly file-backed at equal file offsets. There are no H/O or binding_input ranges. Thus every referenced code delta is zero, establishing load zero. Initializer [3000,3008) is wholly backed at offset 3000 with all eight raw bytes 0000000000000000. The sole record at P is R_X86_64_RELATIVE with explicit addend 4000. The addend replaces the raw value; they are never summed. Interpreted initializer 4000 agrees with reset and storage, completing symbol-free proof independently of the raw bytes. Entire local object [4000,4004) is file-backed; storage is file. Runtime bias 70000000 is applied once to P and the retained candidate. Mapping succeeds independently of any local-word identity conflict.

The listed instruction lengths, contiguous boundaries, function ownership and encoded direct targets were checked. No encoding, range or supplied-fact conflict is present except any conflict explicitly identified below. Unlisted binding-tail bytes use the scoped zero-byte default; this does not assert file backing.

- 1007: length 7, bytes 488905f21f0000; destination: pointer-variable; role: pointer_reset; value source: register; Register rax is exactly process-local 4000. No source-instance relationship is supplied.

```json
{
  "rows": [
    "P 1007 7 488905f21f0000 ax 1"
  ],
  "header": {
    "pointer_variable": "3000",
    "local_word": {
      "candidate": "4000",
      "status": "established",
      "evidence": [
        "INITIALIZER",
        "RELOCATION",
        "RESET",
        "STORAGE"
      ]
    },
    "load": {
      "value": "0",
      "status": "established"
    },
    "runtime_pointer": "70003000",
    "runtime_local_word": "70004000",
    "pointer_file_offset": "3000",
    "local_word_storage": "file"
  },
  "sidecar": [
    {
      "site": "1007",
      "class": "role",
      "reason": "POINTER_RESET"
    },
    {
      "site": "1007",
      "class": "source",
      "reason": "REGISTER"
    }
  ],
  "blockers": [],
  "input_conflicts": [],
  "ambiguous": false
}
```

### addend-different

The symbol is removed. LEA proves rax=4000 with explicit process-local object storage; full MOV 1007 resets P=3000. Its immediate RET continuation 100e is uniquely reached after this seven-byte MOV with supported ax intact. Image type ET_DYN is supplied. Every listed instruction range [1000,1007), [1007,100e), [100e,100f), including the assignment and immediate continuation used by P, is wholly file-backed at equal file offsets. There are no H/O or binding_input ranges. Thus every referenced code delta is zero, establishing load zero. Initializer [3000,3008) is wholly backed at offset 3000 with all eight raw bytes 0050000000000000. The sole record at P is R_X86_64_RELATIVE with explicit addend 5000. The addend replaces the raw value; they are never summed. Usable initializer/relocation identity 5000 conflicts with independently proven reset target 4000; reset precedence retains 4000 with conflicting status. Entire local object [4000,4004) is file-backed; storage is file. Runtime bias 70000000 is applied once to P and the retained candidate. Mapping succeeds independently of any local-word identity conflict.

The listed instruction lengths, contiguous boundaries, function ownership and encoded direct targets were checked. No encoding, range or supplied-fact conflict is present except any conflict explicitly identified below. Unlisted binding-tail bytes use the scoped zero-byte default; this does not assert file backing.

- 1007: length 7, bytes 488905f21f0000; destination: pointer-variable; role: pointer_reset; value source: register; Register rax is exactly process-local 4000. No source-instance relationship is supplied.

```json
{
  "rows": [
    "P 1007 7 488905f21f0000 ax 1"
  ],
  "header": {
    "pointer_variable": "3000",
    "local_word": {
      "candidate": "4000",
      "status": "conflicting",
      "evidence": [
        "INITIALIZER",
        "RELOCATION",
        "RESET",
        "STORAGE"
      ]
    },
    "load": {
      "value": "0",
      "status": "established"
    },
    "runtime_pointer": "70003000",
    "runtime_local_word": "70004000",
    "pointer_file_offset": "3000",
    "local_word_storage": "file"
  },
  "sidecar": [
    {
      "site": "1007",
      "class": "role",
      "reason": "POINTER_RESET"
    },
    {
      "site": "1007",
      "class": "source",
      "reason": "REGISTER"
    }
  ],
  "blockers": [
    "LOCAL_WORD_CONFLICT"
  ],
  "input_conflicts": [
    "LOCAL_WORD_EVIDENCE_CONFLICT"
  ],
  "ambiguous": false
}
```

## 44-local-word-storage
### outside-memory

Load 1000 proves rax=W from P=3000 and the literal event selects first emulated NOP 100d. No reset is listed. ET_EXEC is explicit; all eight inherited initializer bytes at [3000,3008) are available, with raw value 4000 and no relocation records at P. The initializer is wholly file-backed at offset 800. Every listed instruction range [1000,1007), [1007,100d), [100d,100e), [100e,100f) and full H binding [100d,1015) is backed in code with common nonzero delta e00; ET_EXEC load is established e00. The data segment ends in memory at 3008, leaving retained local [4000,4004) wholly unmapped. This is a storage contradiction, not mere missing evidence. Inherited symbol precedence retains 4000 throughout. Omit STORAGE, retain SYMBOL and INITIALIZER, and report local-word evidence conflict plus the scoped local-word blocker. The local object is not a requested file-read range, so no FILE_RANGE_UNBACKED follows solely from its unmapped storage.

The listed instruction lengths, contiguous boundaries, function ownership and encoded direct targets were checked. No encoding, range or supplied-fact conflict is present except any conflict explicitly identified below. Unlisted binding-tail bytes use the scoped zero-byte default; this does not assert file backing.

- 1007: length 6, bytes c7000100000a; destination: wait-word; role: wait_start; value source: immediate; Exact unsigned value 0x0a000001. No source-instance relationship is supplied.

```json
{
  "rows": [
    "H 1007 100d emulated B 90c3000000000000"
  ],
  "header": {
    "pointer_variable": "3000",
    "local_word": {
      "candidate": "4000",
      "status": "conflicting",
      "evidence": [
        "SYMBOL",
        "INITIALIZER"
      ]
    },
    "local_word_storage": "unmapped",
    "pointer_file_offset": "800",
    "load": {
      "value": "e00",
      "status": "established"
    }
  },
  "sidecar": [
    {
      "site": "1007",
      "class": "role",
      "reason": "WAIT_START"
    },
    {
      "site": "1007",
      "class": "source",
      "reason": "IMMEDIATE"
    }
  ],
  "blockers": [
    "LOCAL_WORD_CONFLICT"
  ],
  "input_conflicts": [
    "LOCAL_WORD_EVIDENCE_CONFLICT"
  ],
  "ambiguous": false
}
```

### partial-object

Load 1000 proves rax=W from P=3000 and the literal event selects first emulated NOP 100d. No reset is listed. ET_EXEC is explicit; all eight inherited initializer bytes at [3000,3008) are available, with raw value 4000 and no relocation records at P. The initializer is wholly file-backed at offset 800. Every listed instruction range [1000,1007), [1007,100d), [100d,100e), [100e,100f) and full H binding [100d,1015) is backed in code with common nonzero delta e00; ET_EXEC load is established e00. The data segment ends in memory at 4003, leaving one byte of retained local [4000,4004) outside memory. The entire four-byte object is required; storage is unmapped and contradictory. Inherited symbol precedence retains 4000 throughout. Omit STORAGE, retain SYMBOL and INITIALIZER, and report local-word evidence conflict plus the scoped local-word blocker. The local object is not a requested file-read range, so no FILE_RANGE_UNBACKED follows solely from its unmapped storage.

The listed instruction lengths, contiguous boundaries, function ownership and encoded direct targets were checked. No encoding, range or supplied-fact conflict is present except any conflict explicitly identified below. Unlisted binding-tail bytes use the scoped zero-byte default; this does not assert file backing.

- 1007: length 6, bytes c7000100000a; destination: wait-word; role: wait_start; value source: immediate; Exact unsigned value 0x0a000001. No source-instance relationship is supplied.

```json
{
  "rows": [
    "H 1007 100d emulated B 90c3000000000000"
  ],
  "header": {
    "pointer_variable": "3000",
    "local_word": {
      "candidate": "4000",
      "status": "conflicting",
      "evidence": [
        "SYMBOL",
        "INITIALIZER"
      ]
    },
    "local_word_storage": "unmapped",
    "pointer_file_offset": "800",
    "load": {
      "value": "e00",
      "status": "established"
    }
  },
  "sidecar": [
    {
      "site": "1007",
      "class": "role",
      "reason": "WAIT_START"
    },
    {
      "site": "1007",
      "class": "source",
      "reason": "IMMEDIATE"
    }
  ],
  "blockers": [
    "LOCAL_WORD_CONFLICT"
  ],
  "input_conflicts": [
    "LOCAL_WORD_EVIDENCE_CONFLICT"
  ],
  "ambiguous": false
}
```

### zero-fill-object

Load 1000 proves rax=W from P=3000 and the literal event selects first emulated NOP 100d. No reset is listed. ET_EXEC is explicit; all eight inherited initializer bytes at [3000,3008) are available, with raw value 4000 and no relocation records at P. The initializer is wholly file-backed at offset 800. Every listed instruction range [1000,1007), [1007,100d), [100d,100e), [100e,100f) and full H binding [100d,1015) is backed in code with common nonzero delta e00; ET_EXEC load is established e00. The data segment memory extent ends at 4004, while its file extent ends at 3008. Entire local [4000,4004) is valid zero-fill storage. Inherited symbol precedence retains 4000 throughout. Local-word proof succeeds; there is no requested file-range failure.

The listed instruction lengths, contiguous boundaries, function ownership and encoded direct targets were checked. No encoding, range or supplied-fact conflict is present except any conflict explicitly identified below. Unlisted binding-tail bytes use the scoped zero-byte default; this does not assert file backing.

- 1007: length 6, bytes c7000100000a; destination: wait-word; role: wait_start; value source: immediate; Exact unsigned value 0x0a000001. No source-instance relationship is supplied.

```json
{
  "rows": [
    "H 1007 100d emulated B 90c3000000000000"
  ],
  "header": {
    "pointer_variable": "3000",
    "local_word": {
      "candidate": "4000",
      "status": "established",
      "evidence": [
        "SYMBOL",
        "INITIALIZER",
        "STORAGE"
      ]
    },
    "local_word_storage": "zero-fill",
    "pointer_file_offset": "800",
    "load": {
      "value": "e00",
      "status": "established"
    }
  },
  "sidecar": [
    {
      "site": "1007",
      "class": "role",
      "reason": "WAIT_START"
    },
    {
      "site": "1007",
      "class": "source",
      "reason": "IMMEDIATE"
    }
  ],
  "blockers": [],
  "input_conflicts": [],
  "ambiguous": false
}
```

### file-object

Load 1000 proves rax=W from P=3000 and the literal event selects first emulated NOP 100d. No reset is listed. ET_EXEC is explicit; all eight inherited initializer bytes at [3000,3008) are available, with raw value 4000 and no relocation records at P. The initializer is wholly file-backed at offset 800. Every listed instruction range [1000,1007), [1007,100d), [100d,100e), [100e,100f) and full H binding [100d,1015) is backed in code with common nonzero delta e00; ET_EXEC load is established e00. The data segment backs the entire local object [4000,4004) in the file; storage is file. Inherited symbol precedence retains 4000 throughout. Local-word proof succeeds; there is no requested file-range failure.

The listed instruction lengths, contiguous boundaries, function ownership and encoded direct targets were checked. No encoding, range or supplied-fact conflict is present except any conflict explicitly identified below. Unlisted binding-tail bytes use the scoped zero-byte default; this does not assert file backing.

- 1007: length 6, bytes c7000100000a; destination: wait-word; role: wait_start; value source: immediate; Exact unsigned value 0x0a000001. No source-instance relationship is supplied.

```json
{
  "rows": [
    "H 1007 100d emulated B 90c3000000000000"
  ],
  "header": {
    "pointer_variable": "3000",
    "local_word": {
      "candidate": "4000",
      "status": "established",
      "evidence": [
        "SYMBOL",
        "INITIALIZER",
        "STORAGE"
      ]
    },
    "local_word_storage": "file",
    "pointer_file_offset": "800",
    "load": {
      "value": "e00",
      "status": "established"
    }
  },
  "sidecar": [
    {
      "site": "1007",
      "class": "role",
      "reason": "WAIT_START"
    },
    {
      "site": "1007",
      "class": "source",
      "reason": "IMMEDIATE"
    }
  ],
  "blockers": [],
  "input_conflicts": [],
  "ambiguous": false
}
```

### without-segments

Load 1000 proves rax=W from P=3000 and the literal event selects first emulated NOP 100d. No reset is listed. ET_EXEC is explicit; all eight inherited initializer bytes at [3000,3008) are available, with raw value 4000 and no relocation records at P. Synthetic initializer bytes are usable without segment evidence; the symbol and initializer still agree. Referenced code ranges are the complete four listed instructions plus H binding [100d,1015), and requested mapping also assesses initializer [3000,3008). No segments exist. Synthetic local-object storage remains usable and storage kind is unknown, not unmapped. No file offset or complete code-load compatibility can be established. Inherited symbol precedence retains 4000 throughout. Local-word proof succeeds; requested mapping lacks segments.

The listed instruction lengths, contiguous boundaries, function ownership and encoded direct targets were checked. No encoding, range or supplied-fact conflict is present except any conflict explicitly identified below. Unlisted binding-tail bytes use the scoped zero-byte default; this does not assert file backing.

- 1007: length 6, bytes c7000100000a; destination: wait-word; role: wait_start; value source: immediate; Exact unsigned value 0x0a000001. No source-instance relationship is supplied.

```json
{
  "rows": [
    "H 1007 100d emulated B 90c3000000000000"
  ],
  "header": {
    "pointer_variable": "3000",
    "local_word": {
      "candidate": "4000",
      "status": "established",
      "evidence": [
        "SYMBOL",
        "INITIALIZER",
        "STORAGE"
      ]
    },
    "local_word_storage": "unknown",
    "pointer_file_offset": null,
    "load": {
      "value": null,
      "status": "unproven"
    }
  },
  "sidecar": [
    {
      "site": "1007",
      "class": "role",
      "reason": "WAIT_START"
    },
    {
      "site": "1007",
      "class": "source",
      "reason": "IMMEDIATE"
    }
  ],
  "blockers": [
    "CODE_MAPPING_UNPROVEN"
  ],
  "input_conflicts": [],
  "ambiguous": false
}
```

## 45-unbacked-code-load
### fixed-partial

Load 1000 establishes rax=W from P=3000; exact literal event store 1007 selects first emulated NOP 100d. Preserve that scoped row despite any backing failure. Referenced code consists of all listed instruction ranges [1000,1007), [1007,100d), [100d,100e), [100e,100f), the full emitted H binding [100d,1015), and identical supplied binding_input [100d,1015). Requested mapping separately assesses eight-byte initializer [3000,3008); supplied binding matches 90c3000000000000. Only initial MOV [1000,1007) is wholly file-backed; file end 1008 cuts store [1007,100d), and NOP/RET plus full binding are unbacked. The backed MOV establishes nonzero delta e00 for only a subset. ET_EXEC load must be null/unproven. Image type is ET_EXEC. All eight inherited initializer bytes are synthetically available, and no relocation records are supplied at P. The raw little-endian initializer supplies 4000 with no required relocation. The full local object [4000,4004) is within the data segment's memory extent, beyond its file extent, so storage is zero-fill. Initializer [3000,3008) is independently wholly file-backed at offset 800. Inherited symbol establishes local 4000; no reset instruction is invented, and no local-word check is requested. No table load is supplied, so mapping contradictions alone do not add supplied-load input-conflict codes.

The listed instruction lengths, contiguous boundaries, function ownership and encoded direct targets were checked. No encoding, range or supplied-fact conflict is present except any conflict explicitly identified below. Unlisted binding-tail bytes use the scoped zero-byte default; this does not assert file backing.

- 1007: length 6, bytes c7000100000a; destination: wait-word; role: wait_start; value source: immediate; Exact unsigned value 0x0a000001. No source-instance relationship is supplied.

```json
{
  "rows": [
    "H 1007 100d emulated B 90c3000000000000"
  ],
  "header": {
    "pointer_variable": "3000",
    "local_word": {
      "candidate": "4000",
      "status": "established",
      "evidence": [
        "SYMBOL",
        "INITIALIZER",
        "STORAGE"
      ]
    },
    "load": {
      "value": null,
      "status": "unproven"
    },
    "probe_file_offset": null,
    "pointer_file_offset": "800",
    "local_word_storage": "zero-fill"
  },
  "sidecar": [
    {
      "site": "1007",
      "class": "role",
      "reason": "WAIT_START"
    },
    {
      "site": "1007",
      "class": "source",
      "reason": "IMMEDIATE"
    }
  ],
  "blockers": [
    "FILE_RANGE_UNBACKED"
  ],
  "input_conflicts": [],
  "ambiguous": false
}
```

### pie-partial

Load 1000 establishes rax=W from P=3000; exact literal event store 1007 selects first emulated NOP 100d. Preserve that scoped row despite any backing failure. Referenced code consists of all listed instruction ranges [1000,1007), [1007,100d), [100d,100e), [100e,100f), the full emitted H binding [100d,1015), and identical supplied binding_input [100d,1015). Requested mapping separately assesses eight-byte initializer [3000,3008); supplied binding matches 90c3000000000000. Only initial MOV [1000,1007) is wholly backed; the store and later code/binding are unbacked past file end 1008. Its known code delta is zero. ET_DYN selects load zero with image-only status. Image type is ET_DYN. All eight inherited initializer bytes are synthetically available, and no relocation records are supplied at P. PIE without a relative initializer relocation has no usable INITIALIZER evidence. The full local object [4000,4004) is within the data segment's memory extent, beyond its file extent, so storage is zero-fill. Initializer [3000,3008) is independently wholly file-backed at offset 800. Inherited symbol establishes local 4000; no reset instruction is invented, and no local-word check is requested. No table load is supplied, so mapping contradictions alone do not add supplied-load input-conflict codes.

The listed instruction lengths, contiguous boundaries, function ownership and encoded direct targets were checked. No encoding, range or supplied-fact conflict is present except any conflict explicitly identified below. Unlisted binding-tail bytes use the scoped zero-byte default; this does not assert file backing.

- 1007: length 6, bytes c7000100000a; destination: wait-word; role: wait_start; value source: immediate; Exact unsigned value 0x0a000001. No source-instance relationship is supplied.

```json
{
  "rows": [
    "H 1007 100d emulated B 90c3000000000000"
  ],
  "header": {
    "pointer_variable": "3000",
    "local_word": {
      "candidate": "4000",
      "status": "established",
      "evidence": [
        "SYMBOL",
        "STORAGE"
      ]
    },
    "load": {
      "value": "0",
      "status": "image-only"
    },
    "probe_file_offset": null,
    "pointer_file_offset": "800",
    "local_word_storage": "zero-fill"
  },
  "sidecar": [
    {
      "site": "1007",
      "class": "role",
      "reason": "WAIT_START"
    },
    {
      "site": "1007",
      "class": "source",
      "reason": "IMMEDIATE"
    }
  ],
  "blockers": [
    "FILE_RANGE_UNBACKED"
  ],
  "input_conflicts": [],
  "ambiguous": false
}
```

### fixed-none

Load 1000 establishes rax=W from P=3000; exact literal event store 1007 selects first emulated NOP 100d. Preserve that scoped row despite any backing failure. Referenced code consists of all listed instruction ranges [1000,1007), [1007,100d), [100d,100e), [100e,100f), the full emitted H binding [100d,1015), and identical supplied binding_input [100d,1015). Requested mapping separately assesses eight-byte initializer [3000,3008); supplied binding matches 90c3000000000000. The code segment has zero file size: no listed code or binding range is backed. ET_EXEC cannot establish any load value, hence null/unproven. Image type is ET_EXEC. All eight inherited initializer bytes are synthetically available, and no relocation records are supplied at P. The raw little-endian initializer supplies 4000 with no required relocation. The full local object [4000,4004) is within the data segment's memory extent, beyond its file extent, so storage is zero-fill. Initializer [3000,3008) is independently wholly file-backed at offset 800. Inherited symbol establishes local 4000; no reset instruction is invented, and no local-word check is requested. No table load is supplied, so mapping contradictions alone do not add supplied-load input-conflict codes.

The listed instruction lengths, contiguous boundaries, function ownership and encoded direct targets were checked. No encoding, range or supplied-fact conflict is present except any conflict explicitly identified below. Unlisted binding-tail bytes use the scoped zero-byte default; this does not assert file backing.

- 1007: length 6, bytes c7000100000a; destination: wait-word; role: wait_start; value source: immediate; Exact unsigned value 0x0a000001. No source-instance relationship is supplied.

```json
{
  "rows": [
    "H 1007 100d emulated B 90c3000000000000"
  ],
  "header": {
    "pointer_variable": "3000",
    "local_word": {
      "candidate": "4000",
      "status": "established",
      "evidence": [
        "SYMBOL",
        "INITIALIZER",
        "STORAGE"
      ]
    },
    "load": {
      "value": null,
      "status": "unproven"
    },
    "probe_file_offset": null,
    "pointer_file_offset": "800",
    "local_word_storage": "zero-fill"
  },
  "sidecar": [
    {
      "site": "1007",
      "class": "role",
      "reason": "WAIT_START"
    },
    {
      "site": "1007",
      "class": "source",
      "reason": "IMMEDIATE"
    }
  ],
  "blockers": [
    "FILE_RANGE_UNBACKED"
  ],
  "input_conflicts": [],
  "ambiguous": false
}
```

### pie-none

Load 1000 establishes rax=W from P=3000; exact literal event store 1007 selects first emulated NOP 100d. Preserve that scoped row despite any backing failure. Referenced code consists of all listed instruction ranges [1000,1007), [1007,100d), [100d,100e), [100e,100f), the full emitted H binding [100d,1015), and identical supplied binding_input [100d,1015). Requested mapping separately assesses eight-byte initializer [3000,3008); supplied binding matches 90c3000000000000. The code segment has zero file size: no listed code or binding range is backed. ET_DYN independently selects zero but compatibility remains image-only. Image type is ET_DYN. All eight inherited initializer bytes are synthetically available, and no relocation records are supplied at P. PIE without a relative initializer relocation has no usable INITIALIZER evidence. The full local object [4000,4004) is within the data segment's memory extent, beyond its file extent, so storage is zero-fill. Initializer [3000,3008) is independently wholly file-backed at offset 800. Inherited symbol establishes local 4000; no reset instruction is invented, and no local-word check is requested. No table load is supplied, so mapping contradictions alone do not add supplied-load input-conflict codes.

The listed instruction lengths, contiguous boundaries, function ownership and encoded direct targets were checked. No encoding, range or supplied-fact conflict is present except any conflict explicitly identified below. Unlisted binding-tail bytes use the scoped zero-byte default; this does not assert file backing.

- 1007: length 6, bytes c7000100000a; destination: wait-word; role: wait_start; value source: immediate; Exact unsigned value 0x0a000001. No source-instance relationship is supplied.

```json
{
  "rows": [
    "H 1007 100d emulated B 90c3000000000000"
  ],
  "header": {
    "pointer_variable": "3000",
    "local_word": {
      "candidate": "4000",
      "status": "established",
      "evidence": [
        "SYMBOL",
        "STORAGE"
      ]
    },
    "load": {
      "value": "0",
      "status": "image-only"
    },
    "probe_file_offset": null,
    "pointer_file_offset": "800",
    "local_word_storage": "zero-fill"
  },
  "sidecar": [
    {
      "site": "1007",
      "class": "role",
      "reason": "WAIT_START"
    },
    {
      "site": "1007",
      "class": "source",
      "reason": "IMMEDIATE"
    }
  ],
  "blockers": [
    "FILE_RANGE_UNBACKED"
  ],
  "input_conflicts": [],
  "ambiguous": false
}
```

### fixed-complete

Load 1000 establishes rax=W from P=3000; exact literal event store 1007 selects first emulated NOP 100d. Preserve that scoped row despite any backing failure. Referenced code consists of all listed instruction ranges [1000,1007), [1007,100d), [100d,100e), [100e,100f), the full emitted H binding [100d,1015), and identical supplied binding_input [100d,1015). Requested mapping separately assesses eight-byte initializer [3000,3008); supplied binding matches 90c3000000000000. Every listed instruction and full binding range is backed with common nonzero code delta e00. ET_EXEC load is established e00; binding file offset is 20d. Image type is ET_EXEC. All eight inherited initializer bytes are synthetically available, and no relocation records are supplied at P. The raw little-endian initializer supplies 4000 with no required relocation. The full local object [4000,4004) is within the data segment's memory extent, beyond its file extent, so storage is zero-fill. Initializer [3000,3008) is independently wholly file-backed at offset 800. Inherited symbol establishes local 4000; no reset instruction is invented, and no local-word check is requested. No table load is supplied, so mapping contradictions alone do not add supplied-load input-conflict codes.

The listed instruction lengths, contiguous boundaries, function ownership and encoded direct targets were checked. No encoding, range or supplied-fact conflict is present except any conflict explicitly identified below. Unlisted binding-tail bytes use the scoped zero-byte default; this does not assert file backing.

- 1007: length 6, bytes c7000100000a; destination: wait-word; role: wait_start; value source: immediate; Exact unsigned value 0x0a000001. No source-instance relationship is supplied.

```json
{
  "rows": [
    "H 1007 100d emulated B 90c3000000000000"
  ],
  "header": {
    "pointer_variable": "3000",
    "local_word": {
      "candidate": "4000",
      "status": "established",
      "evidence": [
        "SYMBOL",
        "INITIALIZER",
        "STORAGE"
      ]
    },
    "load": {
      "value": "e00",
      "status": "established"
    },
    "probe_file_offset": "20d",
    "pointer_file_offset": "800",
    "local_word_storage": "zero-fill"
  },
  "sidecar": [
    {
      "site": "1007",
      "class": "role",
      "reason": "WAIT_START"
    },
    {
      "site": "1007",
      "class": "source",
      "reason": "IMMEDIATE"
    }
  ],
  "blockers": [],
  "input_conflicts": [],
  "ambiguous": false
}
```

### pie-complete

Load 1000 establishes rax=W from P=3000; exact literal event store 1007 selects first emulated NOP 100d. Preserve that scoped row despite any backing failure. Referenced code consists of all listed instruction ranges [1000,1007), [1007,100d), [100d,100e), [100e,100f), the full emitted H binding [100d,1015), and identical supplied binding_input [100d,1015). Requested mapping separately assesses eight-byte initializer [3000,3008); supplied binding matches 90c3000000000000. Every listed instruction and full binding range is backed with common zero code delta. ET_DYN load is established zero; binding file offset is 100d. Image type is ET_DYN. All eight inherited initializer bytes are synthetically available, and no relocation records are supplied at P. PIE without a relative initializer relocation has no usable INITIALIZER evidence. The full local object [4000,4004) is within the data segment's memory extent, beyond its file extent, so storage is zero-fill. Initializer [3000,3008) is independently wholly file-backed at offset 800. Inherited symbol establishes local 4000; no reset instruction is invented, and no local-word check is requested. No table load is supplied, so mapping contradictions alone do not add supplied-load input-conflict codes.

The listed instruction lengths, contiguous boundaries, function ownership and encoded direct targets were checked. No encoding, range or supplied-fact conflict is present except any conflict explicitly identified below. Unlisted binding-tail bytes use the scoped zero-byte default; this does not assert file backing.

- 1007: length 6, bytes c7000100000a; destination: wait-word; role: wait_start; value source: immediate; Exact unsigned value 0x0a000001. No source-instance relationship is supplied.

```json
{
  "rows": [
    "H 1007 100d emulated B 90c3000000000000"
  ],
  "header": {
    "pointer_variable": "3000",
    "local_word": {
      "candidate": "4000",
      "status": "established",
      "evidence": [
        "SYMBOL",
        "STORAGE"
      ]
    },
    "load": {
      "value": "0",
      "status": "established"
    },
    "probe_file_offset": "100d",
    "pointer_file_offset": "800",
    "local_word_storage": "zero-fill"
  },
  "sidecar": [
    {
      "site": "1007",
      "class": "role",
      "reason": "WAIT_START"
    },
    {
      "site": "1007",
      "class": "source",
      "reason": "IMMEDIATE"
    }
  ],
  "blockers": [],
  "input_conflicts": [],
  "ambiguous": false
}
```

### pie-nonzero-delta

Load 1000 establishes rax=W from P=3000; exact literal event store 1007 selects first emulated NOP 100d. Preserve that scoped row despite any backing failure. Referenced code consists of all listed instruction ranges [1000,1007), [1007,100d), [100d,100e), [100e,100f), the full emitted H binding [100d,1015), and identical supplied binding_input [100d,1015). Requested mapping separately assesses eight-byte initializer [3000,3008); supplied binding matches 90c3000000000000. The wholly backed initial MOV supplies code delta e00, incompatible with ET_DYN's required zero, even though later code and binding are unbacked. Positive contradiction takes precedence: load null/unrepresentable, with both mapping-unrepresentable and file-range blockers. Image type is ET_DYN. All eight inherited initializer bytes are synthetically available, and no relocation records are supplied at P. PIE without a relative initializer relocation has no usable INITIALIZER evidence. The full local object [4000,4004) is within the data segment's memory extent, beyond its file extent, so storage is zero-fill. Initializer [3000,3008) is independently wholly file-backed at offset 800. Inherited symbol establishes local 4000; no reset instruction is invented, and no local-word check is requested. No table load is supplied, so mapping contradictions alone do not add supplied-load input-conflict codes.

The listed instruction lengths, contiguous boundaries, function ownership and encoded direct targets were checked. No encoding, range or supplied-fact conflict is present except any conflict explicitly identified below. Unlisted binding-tail bytes use the scoped zero-byte default; this does not assert file backing.

- 1007: length 6, bytes c7000100000a; destination: wait-word; role: wait_start; value source: immediate; Exact unsigned value 0x0a000001. No source-instance relationship is supplied.

```json
{
  "rows": [
    "H 1007 100d emulated B 90c3000000000000"
  ],
  "header": {
    "pointer_variable": "3000",
    "local_word": {
      "candidate": "4000",
      "status": "established",
      "evidence": [
        "SYMBOL",
        "STORAGE"
      ]
    },
    "load": {
      "value": null,
      "status": "unrepresentable"
    },
    "probe_file_offset": null,
    "pointer_file_offset": "800",
    "local_word_storage": "zero-fill"
  },
  "sidecar": [
    {
      "site": "1007",
      "class": "role",
      "reason": "WAIT_START"
    },
    {
      "site": "1007",
      "class": "source",
      "reason": "IMMEDIATE"
    }
  ],
  "blockers": [
    "CODE_MAPPING_UNREPRESENTABLE",
    "FILE_RANGE_UNBACKED"
  ],
  "input_conflicts": [],
  "ambiguous": false
}
```

### fixed-zero-delta

Load 1000 establishes rax=W from P=3000; exact literal event store 1007 selects first emulated NOP 100d. Preserve that scoped row despite any backing failure. Referenced code consists of all listed instruction ranges [1000,1007), [1007,100d), [100d,100e), [100e,100f), the full emitted H binding [100d,1015), and identical supplied binding_input [100d,1015). Requested mapping separately assesses eight-byte initializer [3000,3008); supplied binding matches 90c3000000000000. The wholly backed initial MOV supplies zero code delta, incompatible with ET_EXEC's required nonzero load, even though later code and binding are unbacked. Positive contradiction takes precedence: load null/unrepresentable, with both mapping-unrepresentable and file-range blockers. Image type is ET_EXEC. All eight inherited initializer bytes are synthetically available, and no relocation records are supplied at P. The raw little-endian initializer supplies 4000 with no required relocation. The full local object [4000,4004) is within the data segment's memory extent, beyond its file extent, so storage is zero-fill. Initializer [3000,3008) is independently wholly file-backed at offset 800. Inherited symbol establishes local 4000; no reset instruction is invented, and no local-word check is requested. No table load is supplied, so mapping contradictions alone do not add supplied-load input-conflict codes.

The listed instruction lengths, contiguous boundaries, function ownership and encoded direct targets were checked. No encoding, range or supplied-fact conflict is present except any conflict explicitly identified below. Unlisted binding-tail bytes use the scoped zero-byte default; this does not assert file backing.

- 1007: length 6, bytes c7000100000a; destination: wait-word; role: wait_start; value source: immediate; Exact unsigned value 0x0a000001. No source-instance relationship is supplied.

```json
{
  "rows": [
    "H 1007 100d emulated B 90c3000000000000"
  ],
  "header": {
    "pointer_variable": "3000",
    "local_word": {
      "candidate": "4000",
      "status": "established",
      "evidence": [
        "SYMBOL",
        "INITIALIZER",
        "STORAGE"
      ]
    },
    "load": {
      "value": null,
      "status": "unrepresentable"
    },
    "probe_file_offset": null,
    "pointer_file_offset": "800",
    "local_word_storage": "zero-fill"
  },
  "sidecar": [
    {
      "site": "1007",
      "class": "role",
      "reason": "WAIT_START"
    },
    {
      "site": "1007",
      "class": "source",
      "reason": "IMMEDIATE"
    }
  ],
  "blockers": [
    "CODE_MAPPING_UNREPRESENTABLE",
    "FILE_RANGE_UNBACKED"
  ],
  "input_conflicts": [],
  "ambiguous": false
}
```

### fixed-without-segments

Load 1000 establishes rax=W from P=3000; exact literal event store 1007 selects first emulated NOP 100d. Preserve that scoped row despite any backing failure. Referenced code consists of all listed instruction ranges [1000,1007), [1007,100d), [100d,100e), [100e,100f), the full emitted H binding [100d,1015), and identical supplied binding_input [100d,1015). Requested mapping separately assesses eight-byte initializer [3000,3008); supplied binding matches 90c3000000000000. No segments provide file offsets or backing. ET_EXEC load remains null/unproven; missing segment evidence produces CODE_MAPPING_UNPROVEN, not a proven file-range failure. Image type is ET_EXEC. All eight inherited initializer bytes are synthetically available, and no relocation records are supplied at P. The raw little-endian initializer supplies 4000 with no required relocation. With no segments, usable scoped initializer interpretation does not prove a file offset. Synthetic local-object storage earns STORAGE and has mapping kind unknown. Inherited symbol establishes local 4000; no reset instruction is invented, and no local-word check is requested. No table load is supplied, so mapping contradictions alone do not add supplied-load input-conflict codes.

The listed instruction lengths, contiguous boundaries, function ownership and encoded direct targets were checked. No encoding, range or supplied-fact conflict is present except any conflict explicitly identified below. Unlisted binding-tail bytes use the scoped zero-byte default; this does not assert file backing.

- 1007: length 6, bytes c7000100000a; destination: wait-word; role: wait_start; value source: immediate; Exact unsigned value 0x0a000001. No source-instance relationship is supplied.

```json
{
  "rows": [
    "H 1007 100d emulated B 90c3000000000000"
  ],
  "header": {
    "pointer_variable": "3000",
    "local_word": {
      "candidate": "4000",
      "status": "established",
      "evidence": [
        "SYMBOL",
        "INITIALIZER",
        "STORAGE"
      ]
    },
    "load": {
      "value": null,
      "status": "unproven"
    },
    "probe_file_offset": null,
    "pointer_file_offset": null,
    "local_word_storage": "unknown"
  },
  "sidecar": [
    {
      "site": "1007",
      "class": "role",
      "reason": "WAIT_START"
    },
    {
      "site": "1007",
      "class": "source",
      "reason": "IMMEDIATE"
    }
  ],
  "blockers": [
    "CODE_MAPPING_UNPROVEN"
  ],
  "input_conflicts": [],
  "ambiguous": false
}
```

### pie-without-segments

Load 1000 establishes rax=W from P=3000; exact literal event store 1007 selects first emulated NOP 100d. Preserve that scoped row despite any backing failure. Referenced code consists of all listed instruction ranges [1000,1007), [1007,100d), [100d,100e), [100e,100f), the full emitted H binding [100d,1015), and identical supplied binding_input [100d,1015). Requested mapping separately assesses eight-byte initializer [3000,3008); supplied binding matches 90c3000000000000. No segments provide file offsets or backing. ET_DYN independently selects load zero, image-only; mapping is unproven rather than a proven file-range failure. Image type is ET_DYN. All eight inherited initializer bytes are synthetically available, and no relocation records are supplied at P. PIE without a relative initializer relocation has no usable INITIALIZER evidence. With no segments, usable scoped initializer interpretation does not prove a file offset. Synthetic local-object storage earns STORAGE and has mapping kind unknown. Inherited symbol establishes local 4000; no reset instruction is invented, and no local-word check is requested. No table load is supplied, so mapping contradictions alone do not add supplied-load input-conflict codes.

The listed instruction lengths, contiguous boundaries, function ownership and encoded direct targets were checked. No encoding, range or supplied-fact conflict is present except any conflict explicitly identified below. Unlisted binding-tail bytes use the scoped zero-byte default; this does not assert file backing.

- 1007: length 6, bytes c7000100000a; destination: wait-word; role: wait_start; value source: immediate; Exact unsigned value 0x0a000001. No source-instance relationship is supplied.

```json
{
  "rows": [
    "H 1007 100d emulated B 90c3000000000000"
  ],
  "header": {
    "pointer_variable": "3000",
    "local_word": {
      "candidate": "4000",
      "status": "established",
      "evidence": [
        "SYMBOL",
        "STORAGE"
      ]
    },
    "load": {
      "value": "0",
      "status": "image-only"
    },
    "probe_file_offset": null,
    "pointer_file_offset": null,
    "local_word_storage": "unknown"
  },
  "sidecar": [
    {
      "site": "1007",
      "class": "role",
      "reason": "WAIT_START"
    },
    {
      "site": "1007",
      "class": "source",
      "reason": "IMMEDIATE"
    }
  ],
  "blockers": [
    "CODE_MAPPING_UNPROVEN"
  ],
  "input_conflicts": [],
  "ambiguous": false
}
```

### initializer-unbacked

Load 1000 establishes rax=W from P=3000; exact literal event store 1007 selects first emulated NOP 100d. Preserve that scoped row despite any backing failure. Referenced code consists of all listed instruction ranges [1000,1007), [1007,100d), [100d,100e), [100e,100f), the full emitted H binding [100d,1015), and identical supplied binding_input [100d,1015). Requested mapping separately assesses eight-byte initializer [3000,3008); supplied binding matches 90c3000000000000. All referenced code and binding ranges are fully backed with code delta e00, establishing ET_EXEC load e00 and binding offset 20d. Independently the data file end 3007 leaves the last byte of initializer [3000,3008) unbacked. Synthetic availability cannot make that an interpretable initializer or supply a pointer file offset. This file-range failure does not invalidate the independent code-load derivation. Image type is ET_EXEC. All eight inherited initializer bytes are synthetically available, and no relocation records are supplied at P. The raw little-endian initializer supplies 4000 only as uninterpretable bytes because the full range is not file-backed. The full local object [4000,4004) is within the data segment's memory extent, beyond its file extent, so storage is zero-fill. The initializer file-range failure is separate from valid zero-fill local storage. Inherited symbol establishes local 4000; no reset instruction is invented, and no local-word check is requested. No table load is supplied, so mapping contradictions alone do not add supplied-load input-conflict codes.

The listed instruction lengths, contiguous boundaries, function ownership and encoded direct targets were checked. No encoding, range or supplied-fact conflict is present except any conflict explicitly identified below. Unlisted binding-tail bytes use the scoped zero-byte default; this does not assert file backing.

- 1007: length 6, bytes c7000100000a; destination: wait-word; role: wait_start; value source: immediate; Exact unsigned value 0x0a000001. No source-instance relationship is supplied.

```json
{
  "rows": [
    "H 1007 100d emulated B 90c3000000000000"
  ],
  "header": {
    "pointer_variable": "3000",
    "local_word": {
      "candidate": "4000",
      "status": "established",
      "evidence": [
        "SYMBOL",
        "STORAGE"
      ]
    },
    "load": {
      "value": "e00",
      "status": "established"
    },
    "probe_file_offset": "20d",
    "pointer_file_offset": null,
    "local_word_storage": "zero-fill"
  },
  "sidecar": [
    {
      "site": "1007",
      "class": "role",
      "reason": "WAIT_START"
    },
    {
      "site": "1007",
      "class": "source",
      "reason": "IMMEDIATE"
    }
  ],
  "blockers": [
    "FILE_RANGE_UNBACKED"
  ],
  "input_conflicts": [],
  "ambiguous": false
}
```

## 46-local-word-symbol-shapes
### inherited

Load 1000 proves rax=W from P=3000. Exact event store 1007 selects first emulated NOP 100d. ET_EXEC is supplied without segments; all eight inherited initializer bytes 0040000000000000 at [3000,3008) are available for scoped raw interpretation. No relocation record at P interferes; INITIALIZER identifies 4000. Omission retains default symbol 4000. No reset is listed and none is invented. Without segment evidence retained local storage has mapping kind unknown, not unmapped. This exercise requests local-word proof, not code mapping or whole-build qualification.

The listed instruction lengths, contiguous boundaries, function ownership and encoded direct targets were checked. No encoding, range or supplied-fact conflict is present except any conflict explicitly identified below. Unlisted binding-tail bytes use the scoped zero-byte default; this does not assert file backing.

- 1007: length 6, bytes c7000100000a; destination: wait-word; role: wait_start; value source: immediate; Exact unsigned value 0x0a000001. No source-instance relationship is supplied.

```json
{
  "rows": [
    "H 1007 100d emulated B 90c3000000000000"
  ],
  "header": {
    "pointer_variable": "3000",
    "local_word": {
      "candidate": "4000",
      "status": "established",
      "evidence": [
        "SYMBOL",
        "INITIALIZER",
        "STORAGE"
      ]
    },
    "local_word_storage": "unknown"
  },
  "sidecar": [
    {
      "site": "1007",
      "class": "role",
      "reason": "WAIT_START"
    },
    {
      "site": "1007",
      "class": "source",
      "reason": "IMMEDIATE"
    }
  ],
  "blockers": [],
  "input_conflicts": [],
  "ambiguous": false
}
```

### string

Load 1000 proves rax=W from P=3000. Exact event store 1007 selects first emulated NOP 100d. ET_EXEC is supplied without segments; all eight inherited initializer bytes 0040000000000000 at [3000,3008) are available for scoped raw interpretation. No relocation record at P interferes; INITIALIZER identifies 4000. Explicit hexadecimal string 4000 supplies the same symbol evidence as the default. No reset is listed and none is invented. Without segment evidence retained local storage has mapping kind unknown, not unmapped. This exercise requests local-word proof, not code mapping or whole-build qualification.

The listed instruction lengths, contiguous boundaries, function ownership and encoded direct targets were checked. No encoding, range or supplied-fact conflict is present except any conflict explicitly identified below. Unlisted binding-tail bytes use the scoped zero-byte default; this does not assert file backing.

- 1007: length 6, bytes c7000100000a; destination: wait-word; role: wait_start; value source: immediate; Exact unsigned value 0x0a000001. No source-instance relationship is supplied.

```json
{
  "rows": [
    "H 1007 100d emulated B 90c3000000000000"
  ],
  "header": {
    "pointer_variable": "3000",
    "local_word": {
      "candidate": "4000",
      "status": "established",
      "evidence": [
        "SYMBOL",
        "INITIALIZER",
        "STORAGE"
      ]
    },
    "local_word_storage": "unknown"
  },
  "sidecar": [
    {
      "site": "1007",
      "class": "role",
      "reason": "WAIT_START"
    },
    {
      "site": "1007",
      "class": "source",
      "reason": "IMMEDIATE"
    }
  ],
  "blockers": [],
  "input_conflicts": [],
  "ambiguous": false
}
```

### address-object

Load 1000 proves rax=W from P=3000. Exact event store 1007 selects first emulated NOP 100d. ET_EXEC is supplied without segments; all eight inherited initializer bytes 0040000000000000 at [3000,3008) are available for scoped raw interpretation. No relocation record at P interferes; INITIALIZER identifies 4000. The exactly shaped object containing address=4000 supplies the same symbol evidence as a string. No reset is listed and none is invented. Without segment evidence retained local storage has mapping kind unknown, not unmapped. This exercise requests local-word proof, not code mapping or whole-build qualification.

The listed instruction lengths, contiguous boundaries, function ownership and encoded direct targets were checked. No encoding, range or supplied-fact conflict is present except any conflict explicitly identified below. Unlisted binding-tail bytes use the scoped zero-byte default; this does not assert file backing.

- 1007: length 6, bytes c7000100000a; destination: wait-word; role: wait_start; value source: immediate; Exact unsigned value 0x0a000001. No source-instance relationship is supplied.

```json
{
  "rows": [
    "H 1007 100d emulated B 90c3000000000000"
  ],
  "header": {
    "pointer_variable": "3000",
    "local_word": {
      "candidate": "4000",
      "status": "established",
      "evidence": [
        "SYMBOL",
        "INITIALIZER",
        "STORAGE"
      ]
    },
    "local_word_storage": "unknown"
  },
  "sidecar": [
    {
      "site": "1007",
      "class": "role",
      "reason": "WAIT_START"
    },
    {
      "site": "1007",
      "class": "source",
      "reason": "IMMEDIATE"
    }
  ],
  "blockers": [],
  "input_conflicts": [],
  "ambiguous": false
}
```

### different-address-object

Load 1000 proves rax=W from P=3000. Exact event store 1007 selects first emulated NOP 100d. ET_EXEC is supplied without segments; all eight inherited initializer bytes 0040000000000000 at [3000,3008) are available for scoped raw interpretation. No relocation record at P interferes; INITIALIZER identifies 4000. The exactly shaped address=5000 object supplies symbol 5000 and has explicit local-object storage there. Symbol precedence retains 5000. Usable raw initializer still identifies 4000, so evidence conflicts; retained 5000 still earns STORAGE. No reset is listed and none is invented. Without segment evidence retained local storage has mapping kind unknown, not unmapped. This exercise requests local-word proof, not code mapping or whole-build qualification.

The listed instruction lengths, contiguous boundaries, function ownership and encoded direct targets were checked. No encoding, range or supplied-fact conflict is present except any conflict explicitly identified below. Unlisted binding-tail bytes use the scoped zero-byte default; this does not assert file backing.

- 1007: length 6, bytes c7000100000a; destination: wait-word; role: wait_start; value source: immediate; Exact unsigned value 0x0a000001. No source-instance relationship is supplied.

```json
{
  "rows": [
    "H 1007 100d emulated B 90c3000000000000"
  ],
  "header": {
    "pointer_variable": "3000",
    "local_word": {
      "candidate": "5000",
      "status": "conflicting",
      "evidence": [
        "SYMBOL",
        "INITIALIZER",
        "STORAGE"
      ]
    },
    "local_word_storage": "unknown"
  },
  "sidecar": [
    {
      "site": "1007",
      "class": "role",
      "reason": "WAIT_START"
    },
    {
      "site": "1007",
      "class": "source",
      "reason": "IMMEDIATE"
    }
  ],
  "blockers": [
    "LOCAL_WORD_CONFLICT"
  ],
  "input_conflicts": [
    "LOCAL_WORD_EVIDENCE_CONFLICT"
  ],
  "ambiguous": false
}
```

### explicit-null

Load 1000 proves rax=W from P=3000. Exact event store 1007 selects first emulated NOP 100d. ET_EXEC is supplied without segments; all eight inherited initializer bytes 0040000000000000 at [3000,3008) are available for scoped raw interpretation. No relocation record at P interferes; INITIALIZER identifies 4000. Explicit null removes the symbol. Usable initializer 4000 plus default local storage select candidate 4000, but no independently proven reset assignment exists, so complete symbol-free header proof is unproven. No reset is listed and none is invented. Without segment evidence retained local storage has mapping kind unknown, not unmapped. This exercise requests local-word proof, not code mapping or whole-build qualification.

The listed instruction lengths, contiguous boundaries, function ownership and encoded direct targets were checked. No encoding, range or supplied-fact conflict is present except any conflict explicitly identified below. Unlisted binding-tail bytes use the scoped zero-byte default; this does not assert file backing.

- 1007: length 6, bytes c7000100000a; destination: wait-word; role: wait_start; value source: immediate; Exact unsigned value 0x0a000001. No source-instance relationship is supplied.

```json
{
  "rows": [
    "H 1007 100d emulated B 90c3000000000000"
  ],
  "header": {
    "pointer_variable": "3000",
    "local_word": {
      "candidate": "4000",
      "status": "unproven",
      "evidence": [
        "INITIALIZER",
        "STORAGE"
      ]
    },
    "local_word_storage": "unknown"
  },
  "sidecar": [
    {
      "site": "1007",
      "class": "role",
      "reason": "WAIT_START"
    },
    {
      "site": "1007",
      "class": "source",
      "reason": "IMMEDIATE"
    }
  ],
  "blockers": [
    "LOCAL_WORD_UNPROVEN"
  ],
  "input_conflicts": [],
  "ambiguous": false
}
```

## Ambiguities

none

