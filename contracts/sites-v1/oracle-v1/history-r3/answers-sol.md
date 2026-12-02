# Hand-derived expected answers

These are scoped fragments. Numeric addresses and constants are hexadecimal; instruction lengths are decimal. Binding strings include the supplied bytes and the contract’s zero-filled binding-only data where instructions are unlisted. Such zero bytes do not create instructions or control-flow edges. The default local symbol and local storage remain available unless explicitly removed. No whole-build prerequisite is imported into an ordinary fragment. All variants below are independent.

## 01-immediate-start
### base

`1007`: length 6, bytes `c7000100000a`; destination: wait-word; role: wait_start; value source: immediate; value/domain: exactly `0x0a000001`. The 7-byte load at `1000` reads P=`3000` into rax, so the store uses W rather than P. The first eligible emulated instruction is the immediate successor, `100d` (`90`); choose it. No kernel route or source-instance relationship is supplied. Instruction lengths, RIP displacement and function ownership agree; there are no direct transfers or input conflicts.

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

`1007`: length 6, bytes `c70000000000`; destination: wait-word; role: wait_end; value source: immediate; value/domain: exactly zero. The load at `1000` obtains W from P=`3000`. The 4-byte `4883c408` at `100d` is not emulated, and the next instruction `1011` is RET, so the emulated search finds nothing before its boundary. The safe immediate successor `100d` receives a singlestep probe. No route or source relationship is supplied. Lengths, RIP calculation and ranges agree; no input conflict.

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

`1009`: length 2, bytes `8908`; destination: wait-word; role: wait_end; value source: register; value/register and domain: ecx, exactly zero from `31c9` at `1007`. The load at `1000` supplies W in rax on the only path. Zero-extension of ecx also clears rcx, without affecting rax. The first eligible emulated instruction is `100b` (`90`), also the safe immediate successor. This remains a register-source end. No route or source-instance relation is supplied. Lengths, RIP reference and ranges agree; no input conflict.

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

`100c`: length 2, bytes `8908`; destination: wait-word; role: wait_start; value source: register; value/register and domain: ecx, exactly `0x0a000001` from the 5-byte `b90100000a` at `1007`. There is no intervening clobber or alternative predecessor; rax still holds W loaded from P. The first emulated instruction is the safe immediate successor `100e` (`90`). Do not change the source category to immediate. No route or source relationship is supplied. Lengths, RIP reference and ownership agree; no input conflict.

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

Each function loads W from P=`3000` into rax with a 7-byte RIP-relative load.

- `1007`: length 3, bytes `c60001`; destination: wait-word; role: unresolved; value source: immediate; value/domain: byte `1`, written range `[W,W+1)`.
- `1107`: length 5, bytes `66c7000100`; destination: wait-word; role: unresolved; value source: immediate; value/domain: 16-bit `1`, written range `[W,W+2)`.
- `1207`: length 7, bytes `48c7000100000a`; destination: wait-word; role: unresolved; value source: immediate; value/domain: sign-extended qword `0x000000000a000001`, written range `[W,W+8)`.

All overlap the underlying four-byte word, but none is a supported four-byte wait store. No VALUE_UNPROVEN reason applies merely because of width. Independently, the first emulated instructions and safe immediate successors are `100a`, `110c`, `120e`, respectively, each `90`. No kernel coverage or source mapping is supplied. All lengths, displacements and separate function ranges agree; no input conflict.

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

`1016`: length 2, bytes `8908`; destination: wait-word; role: wait_unknown; value source: register; value/register and domain: ecx, unknown ordinary 32-bit value at the join. The taken edge from `100e` preserves `0x0a000001`, but the path through `1010` copies unconstrained esi into ecx. Thus neither zero nor a wait-start argument/constant is established on every predecessor. Rax remains W on both paths. The NOPs `1014`/`1015` are unreachable padding and supply no facts. Independently, `1018` (`90`) is the first emulated instruction and safe immediate successor. VALUE_UNPROVEN refuses the site despite that placement. No route or source mapping is supplied. The encoded targets of `7406` and `eb02` both equal `1016`; lengths and ranges agree; no input conflict.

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

`1007`: length 3, bytes `488938`; destination: pointer-variable; role: pointer_set; value source: register; value/register and domain: rdi, the backend shared PGPROC wait-word address from the entry fact. LEA at `1000` obtains P=`3000`, not W. The fixed continuation `100a` is a decoded 3-byte read `488b10`, has no independent entry, and leaves rdi intact; extractor di is supported. It loads the newly installed W into rdx.

`100d`: length 6, bytes `c7020100000a`; destination: wait-word; role: wait_start; value source: immediate; value/domain: exactly `0x0a000001`. Its first emulated instruction and safe successor are `1013` (`90`).

`1107`: length 6, bytes `c70000000000`; destination: pointer-variable; role: unresolved; value source: immediate; value/domain: low 32 bits zero, with the resulting full 64-bit pointer unproven. LEA at `1100` obtains P, so this is not an end store through W. Its write covers `[3000,3004)`. POINTER_VALUE_UNPROVEN precedes its width and immediate-to-memory instruction refusals. It has no register, so no extractor refusal applies. Independently its fixed successor `110d` is a safe decoded NOP; that does not repair the assignment recipe. No source-instance or kernel relationships are supplied. Lengths, RIP calculations and ownership agree; no input conflict.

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

`1007`: length 7, bytes `488905f21f0000`; destination: pointer-variable; role: pointer_reset; value source: register; value/register and domain: rax, exactly local address `4000`, computed by LEA at `1000`. Its supported extractor is ax; the fixed continuation `100e` is RET and is safe before execution. The name containing “set” does not override the local target.

`1100`: length 7, bytes `48893df91e0000`; destination: pointer-variable; role: pointer_set; value source: register; value/register and domain: rdi, proven shared PGPROC word address at entry. Extractor di and the fixed RET continuation `1107` are supported. The name containing “reset” does not override the shared target.

Both stores address P=`3000`. Calls `1200` and `1205` encode targets `1100` and `1000`; these listed bodies supply their pointer effects. Record helper-call relationships, without caller P rows. The caller first sets and then resets. The requested local header candidate `4000` is established by the inherited symbol, corroborated by the independently proven reset and default local storage. With no image type supplied, the raw initializer does not supply an image-appropriate INITIALIZER category. No kernel family is requested. All instruction lengths, transfers and owning ranges agree; no input conflict.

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

`1007`: length 7, bytes `488935f21f0000`; destination: pointer-variable; role: pointer_reset; value source: register; value/register and domain: rsi, exactly local address `4000` from LEA `1000`. The fixed continuation `100e` is a 7-byte pointer load, with no independent entry or writer barrier and rsi intact; extractor si is supported.

`1015`: length 6, bytes `c70000000000`; destination: wait-word; role: wait_end; value source: immediate; value/domain: exactly zero. The load at `100e` obtains the installed local W from P=`3000`. First emulated instruction and safe immediate successor: `101b` (`90`).

The matching inline instances map reset `[1000,100e)` to the physical assignment and wait-end `[100e,101b)` to the physical end. This is an inline assignment, not a helper call or an extra caller probe. The inherited symbol, independently proven reset and default storage establish local header candidate `4000`; no image type permits an INITIALIZER category. No kernel route is supplied. Lengths, RIP references and ranges agree; no input conflict.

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

`1000`: length 7, bytes `4c8905f91f0000`; destination: pointer-variable; role: pointer_set; value source: register; value/register and domain: r8, the proven shared PGPROC wait-word address. Its fixed continuation `1007` is a safe NOP and r8 is intact, but the frozen extractor set excludes r8. Refuse UNSUPPORTED_POINTER_REGISTER only.

`1100`: length 7, bytes `48893df91e0000`; destination: pointer-variable; role: pointer_set; value source: register; value/register and domain: rdi, the proven shared word address. Extractor di is supported, but fixed continuation `1107` is independently entered by the direct jump at `1200`; refuse UNSAFE_POINTER_CONTINUATION. Both assignments address P=`3000`. Neither recipe may move to a later instruction or onto its assignment. No source mapping or kernel route is supplied. The 5-byte jump encodes `1107`; lengths and function ranges agree; no input conflict.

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

`1007`: length 6, bytes `c7000100000a`; destination: wait-word; role: wait_start; value source: immediate; value/domain: exactly `0x0a000001`. Rax holds W from the 7-byte load of P. The 5-byte jump at `1100` encodes target `100d`, so the immediate successor is an independent entry. The search cannot cross it to reach NOP `100f`, and immediate-next fallback is forbidden. Use on-store with the exact constant; record the separate store-authenticity obligation. No route or source mapping is supplied. Lengths, target, RIP reference and owning ranges agree; no input conflict.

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

`1007`: length 6, bytes `c7000100000a`; destination: wait-word; role: wait_start; value source: immediate; value/domain: exactly `0x0a000001`. The load at `1000` establishes rax=W. Zero-extended rcx plus unsigned `cmp $1`/`ja` bounds dispatch `1105` to two eight-byte entries within `[5000,5010)`, containing targets `100d` and `1010`. The guard’s encoded target is `1110`. This is a resolved bounded table, so there is no unresolved-jump record; both table targets nevertheless count as independent entries. The entry at immediate successor `100d` prevents both after-store choices and searching to `100f`. Use on-store with the exact literal and its authenticity obligation. No route or source mapping is supplied. Instruction sizes, encoded guard target, data extent and function fragments agree; no input conflict.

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

`1007`: length 6, bytes `c7000100000a`; destination: wait-word; role: wait_start; value source: immediate; value/domain: exactly `0x0a000001`. Rax is W loaded from P. Dispatch `1100` has readable targets `1000` and `100e`, but neither full extent nor an index bound. Those targets count, and the unresolved dispatch forbids after-store placement throughout this owning function’s fragments. Thus even the local NOP at immediate successor `100d` cannot carry a probe. Use on-store and retain store-authenticity and unresolved-indirect obligations. No source mapping or kernel route is supplied. Listed lengths, bytes and ranges agree; incomplete table evidence is missing evidence, not an input conflict.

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

`1007`: length 6, bytes `c7000100000a`; destination: wait-word; role: wait_start; value source: immediate; value/domain: exactly `0x0a000001`.

`100d`: length 6, bytes `c70000000000`; destination: wait-word; role: wait_end; value source: immediate; value/domain: exactly zero.

Both address the unchanged W in rax loaded from P. They form one reachable start/end family; absent requested hooks, both use store probes. The end store is an inventory-write barrier immediately following the start, so neither after-store choice is allowed for `1007`; use its exact on-store constant. For `100d`, the first emulated instruction and safe immediate successor are `1013` (`90`). No source mappings are supplied. Lengths, RIP reference and function ownership agree; no input conflict.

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

`1007`: supplied length 6, bytes `c7000100000a`; destination: wait-word conditional on the supplied decode; role: unresolved because the decoding region is conflicted; value source: immediate; conditional value/domain: exactly `0x0a000001`. On the supplied normal path the 7-byte load obtains W from P, and the first emulated instruction and safe immediate successor would be `100d` (`90`). Preserve these conditional facts without certifying a production placement. The 5-byte `e904ffffff` at `1100` really targets `1009`, matching its operand/transfer but entering the store’s immediate bytes. Thus INTERIOR_INSTRUCTION_TARGET and wait DECODE_CONFLICT apply, with REQUIRED_SITE_REFUSED; there is no encoded-target mismatch. Other lengths and declared ownership agree. No source mappings or kernel route are supplied. The intentional conflict is determined, not contract ambiguity.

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

`1007`: length 6, bytes `c7000100000a`; destination: wait-word; role: wait_start; value source: immediate; value/domain: exactly `0x0a000001`, through rax=W loaded from P. The local successor `100d` is a one-byte NOP, but the owning function includes cold fragment `[1100,1103)` with unresolved `41ffe3` at `1100`. This forbids both after-store mechanisms throughout the function; no local NOP exception applies. Use the exact on-store literal and retain its authenticity obligation. The direct jump at `100e` encodes `1100` and the cold ownership is explicit. No source mapping or kernel route is supplied. Lengths, targets and ranges agree; unresolved target evidence is not an input conflict or an additional static blocker.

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

`1007`: length 6, bytes `c7000100000a`; destination: wait-word; role: wait_start; value source: immediate; value/domain: exactly `0x0a000001`, with rax=W from P. First eligible emulated instruction: immediate successor `100d`, the 5-byte direct CALL `e8ee0f0000` to `2000`. The probe fires before this terminating call, so do not search past it.

`1107`: length 6, bytes `c7000100000a`; destination: wait-word; role: wait_start; value source: immediate; value/domain: exactly the same event, with rax=W from the local load. Immediate successor `110d` is indirect CALL `ffd5`. It is not emulated and terminates search, but is a safe non-emulated immediate-next probe before execution. NOP `110f` is beyond the call boundary.

The external direct summary explicitly has unknown wait effects; the indirect call has no wait summary. Record WAIT_EFFECTS_UNPROVEN at both call sites, without adding out-of-scope interprocedural blockers. No source mapping or kernel route is supplied. All lengths, encoded direct target, RIP references and ranges agree; no input conflict.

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

`1007`: length 6, bytes `c7000100000a`; destination: wait-word; role: wait_start; value source: immediate; value/domain: exactly `0x0a000001`. The pointer load establishes rax=W. Search crosses the non-emulated 2-byte TEST at `100d` and selects the first eligible emulated instruction, the terminating `750f` JNE at `100f`, whose encoded target is `1020`. The immediate TEST would independently be safe, but the ordered emulated choice wins. No source mapping or kernel route is supplied. Lengths, RIP reference, direct target and function fragments agree; no input conflict.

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

`1007`: length 6, bytes `c7000100000a`; destination: wait-word; role: wait_start; value source: immediate; value/domain: exactly `0x0a000001`, with rax=W from P. Search crosses the 4-byte non-emulated ADD at `100d` and stops at UD2 `1011` (`0f0b`); the NOP `1013` after the trap is unreachable and cannot be selected. No emulated candidate exists. The immediate successor `100d` is safe, so choose singlestep before the ADD. No source mapping or kernel route is supplied. Lengths, RIP reference and ranges agree; no input conflict.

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

`1007`: length 6, bytes `c7000100000a`; destination: wait-word; role: wait_start; value source: immediate; value/domain: exactly `0x0a000001`, through W loaded into rax. The store ends f at `100d`; the adjacent NOP is g’s entry and outside f’s fragment. Both after-store mechanisms are forbidden. Use on-store with the literal and a store-authenticity obligation. Adjacent machine fallthrough does not contradict the supplied placement boundary. No source mapping or kernel route is supplied. Lengths, RIP reference and ownership agree; no FUNCTION_RANGE_CONFLICT or other input conflict.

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

`100b`: length 6, bytes `c7000100000a`; destination: wait-word; role: wait_start; value source: immediate; value/domain: exactly `0x0a000001`. The entry load establishes rax=W; the jump `1007` goes directly to `100b`. The loop edge `1014` also targets `100b` and preserves rax. NOPs `1009`/`100a` are unreachable padding, not unknown predecessors. A target at the original store is allowed. The first eligible emulated instruction and safe immediate successor are `1011` (`90`). No source mapping or kernel route is supplied. Both short displacements (`eb02`, `75f5`) encode the listed targets, and lengths/ranges agree; no input conflict.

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

`1010`: length 6, bytes `c70000000000`; destination: wait-word; role: wait_end; value source: immediate; value/domain: exactly zero. Both reachable arms preserve rax=W loaded at `1000`. The matching source instance A at merged.c:10 has range `[1010,1016)`. Instance B at merged.c:12 has an empty range `[1010,1010)`, but the independent source facts and the two arms establish that both source end operations share this one physical store. Empty B does not add a store or erase its reconciliation obligation. First emulated instruction and safe successor: `1016` (`90`).

`110b`: length 6, bytes `c70000000000`; destination: wait-word; role: wait_end; value source: immediate; value/domain: exactly zero. Source instance C at duplicated.c:20 maps this physical copy and the copy at `1115`; the zero-edi arm reaches this one with rax=W. First emulated instruction and safe successor: `1111` (`90`). Its binding includes zero-filled binding-only bytes at `1113` and `1114`.

`1115`: length 6, bytes `c70000000000`; destination: wait-word; role: wait_end; value source: immediate; value/domain: exactly zero. The nonzero-edi arm reaches this separate copy of C, preserving rax=W. First emulated instruction and safe successor: `111b` (`90`). The branch target at the store itself is allowed. Thus two merged source instances produce one site, and one duplicated source instance produces two sites, with no duplicate attachment. No kernel route is requested. Encoded targets `1010`, `1010`, `1115`, instruction lengths and owning fragments agree; no input conflict.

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

`1007`: length 2, bytes `8918`; destination: wait-word; role: wait_start; value source: register; value/register and domain: ebx is the wait-start argument, restricted to any nonzero 32-bit event; its source-operation origin is retained and no constant is guessed. The 7-byte load at `1000` establishes rax=W from P=`3000`. Direct jump `1100` (`e904ffffff`, length 5) targets immediate successor `1009`. That independent entry stops emulated search before the NOP and forbids immediate-next fallback. On-store recording is therefore required, but the recorder cannot extract ebx, including when its value is proven constant. Refuse UNSUPPORTED_ONSTORE_REGISTER; do not emit a literal substitute or a production atstore/authenticity record. No source-instance mapping or kernel route is supplied. Lengths, encoded target, RIP reference and owning ranges agree; no input conflict.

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

`1007`: length 2, bytes `8918`; destination: wait-word; role: wait_end; value source: register; value/register and domain: ebx is exactly zero on entry and has no intervening clobber. The 7-byte load at `1000` establishes rax=W from P=`3000`. Direct jump `1100` (`e904ffffff`, length 5) targets immediate successor `1009`. That independent entry stops emulated search before the NOP and forbids immediate-next fallback. On-store recording is therefore required, but the recorder cannot extract ebx, including when its value is proven constant. Refuse UNSUPPORTED_ONSTORE_REGISTER; do not emit a literal substitute or a production atstore/authenticity record. No source-instance mapping or kernel route is supplied. Lengths, encoded target, RIP reference and owning ranges agree; no input conflict.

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

`1007`: length 2, bytes `8918`; destination: wait-word; role: wait_start; value source: register; value/register and domain: ebx is exactly `0x0a000001` on entry and has no intervening clobber. The 7-byte load at `1000` establishes rax=W from P=`3000`. Direct jump `1100` (`e904ffffff`, length 5) targets immediate successor `1009`. That independent entry stops emulated search before the NOP and forbids immediate-next fallback. On-store recording is therefore required, but the recorder cannot extract ebx, including when its value is proven constant. Refuse UNSUPPORTED_ONSTORE_REGISTER; do not emit a literal substitute or a production atstore/authenticity record. No source-instance mapping or kernel route is supplied. Lengths, encoded target, RIP reference and owning ranges agree; no input conflict.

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

`1007`: length 2, bytes `8938`; destination: wait-word; role: wait_start; value source: register; value/register and domain: edi, the nonzero 32-bit wait-event argument at entry. The 7-byte load at `1000` establishes rax=W from P.

`1029`: length 6, bytes `c70000000000`; destination: wait-word; role: wait_end; value source: immediate; value/domain: exactly zero. The 7-byte reload at `1022` reestablishes W after calls.

`1017`: length 2, bytes `78f0`; destination: uncertain in the memory-writer classification because this is a control, not a memory writer; role: wes1; value source: not-applicable; value/register and proven domain: signed 64-bit r15, negative exactly on its retry edge to `1009`. The preceding TEST uses r15, which is ABI-preserved across the unsuccessful wait call.

`1020`: length 2, bytes `7fe7`; destination: uncertain in the memory-writer classification because this is a control, not a memory writer; role: wes2; value source: not-applicable; value/register and proven domain: signed 64-bit current timeout in r15, positive exactly on the retry edge to `1009`, after the elapsed-time subtraction and TEST. A nonpositive timeout reaches the end without another kernel wait in that iteration.

`1056`: length 2, bytes `ebca`; destination: uncertain in the memory-writer classification because this is a control, not a memory writer; role: wes3; value source: not-applicable; value/register and proven domain: no stored operand or extractor; the branch unconditionally reaches common end path `1022` with the wait word still set. The `1050` path was selected by the latch-is-set test and returns one event via r8d=1.

The start and end form one connected latch family. Every ordinary wait attempt at `100f` invokes the summarized `__x64_sys_epoll_wait` and returns no events; both fentry and fexit hooks are enabled by epoll. Negative timeouts retry through wes1, positive recomputed timeouts through wes2, and the already-set-latch no-kernel path uses the specified point-event control wes3. All three controls qualify, so choose kernel mode for both stores, with route epoll+latch. No fallback is required; independently, the start could use terminating branch `100d` as its first emulated instruction, and the end could use immediate RET `102f` as singlestep. Control probes remain directly on their branches. The chosen header register is r15, derived from both retry TESTs; unrelated values do not change it. The separate function’s sign branch `1103` has no wait family and is NOT_LATCH_CONTROL. No inline/source-instance relationship is supplied beyond the loop/path source facts. All lengths, encoded direct targets (`1050`, `2000`, `1009`, `1009`, `1022`, `1106`) and function ranges agree; no input conflict.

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

`1007`: length 2, bytes `8938`; destination: wait-word; role: wait_start; value source: register; value/register and domain: edi, the nonzero 32-bit wait-event argument at entry. The 7-byte load at `1000` establishes rax=W from P.

`1029`: length 6, bytes `c70000000000`; destination: wait-word; role: wait_end; value source: immediate; value/domain: exactly zero. The 7-byte reload at `1022` reestablishes W after calls.

`1017`: length 2, bytes `78f0`; destination: uncertain in the memory-writer classification because this is a control, not a memory writer; role: wes1; value source: not-applicable; value/register and proven domain: signed 64-bit rbx, negative exactly on its retry edge to `1009`. The preceding TEST uses rbx, which is ABI-preserved across the unsuccessful wait call.

`1020`: length 2, bytes `7fe7`; destination: uncertain in the memory-writer classification because this is a control, not a memory writer; role: wes2; value source: not-applicable; value/register and proven domain: signed 64-bit current timeout in rbx, positive exactly on the retry edge to `1009`, after the elapsed-time subtraction and TEST. A nonpositive timeout reaches the end without another kernel wait in that iteration.

`1056`: length 2, bytes `ebca`; destination: uncertain in the memory-writer classification because this is a control, not a memory writer; role: wes3; value source: not-applicable; value/register and proven domain: no stored operand or extractor; the branch unconditionally reaches common end path `1022` with the wait word still set. The `1050` path was selected by the latch-is-set test and returns one event via r8d=1.

The start and end form one connected latch family. Every ordinary wait attempt at `100f` invokes the summarized `__x64_sys_epoll_wait` and returns no events; both fentry and fexit hooks are enabled by epoll. Negative timeouts retry through wes1, positive recomputed timeouts through wes2, and the already-set-latch no-kernel path uses the specified point-event control wes3. All three controls qualify, so choose kernel mode for both stores, with route epoll+latch. No fallback is required; independently, the start could use terminating branch `100d` as its first emulated instruction, and the end could use immediate RET `102f` as singlestep. Control probes remain directly on their branches. The chosen header register is rbx, derived from both retry TESTs; unrelated values do not change it. The separate function’s sign branch `1103` has no wait family and is NOT_LATCH_CONTROL. No inline/source-instance relationship is supplied beyond the loop/path source facts. All lengths, encoded direct targets (`1050`, `2000`, `1009`, `1009`, `1022`, `1106`) and function ranges agree; no input conflict.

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

`1007`: length 6, bytes `c7031500000a`; destination: wait-word; role: wait_start; value source: immediate; value/domain: exactly `0x0a000015`.

`1012`: length 6, bytes `c70300000000`; destination: wait-word; role: wait_end; value source: immediate; value/domain: exactly zero.

The 7-byte load at `1000` establishes rbx=W from P. SysV preserves rbx across the call, and the explicit summary excludes wait-word writes. These two stores bracket that call and form one connected family. Every normal return executes exactly one of `__x64_sys_pread64` or `__x64_sys_preadv`. Both entry and exit hooks for both alternatives are enabled by pread, and the active start class is `0x0a`. Kernel coverage is complete for the whole family, so both stores are C with route pread. The first eligible emulated instruction after the start is its immediate successor `100d`, the 5-byte direct CALL `e8ee0f0000` to `2000`. After the end it is immediate successor `1018` (`90`). These placements are independently safe; they are used only when store fallback is required. The summary supplies relevant wait behavior, so no unknown-call record applies. The requested header records enabled atoms epoll and pread. No source-instance mapping is supplied. Lengths, target, RIP reference and function ownership agree; no input conflict.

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

`1007`: length 6, bytes `c7031500000a`; destination: wait-word; role: wait_start; value source: immediate; value/domain: exactly `0x0a000015`.

`1012`: length 6, bytes `c70300000000`; destination: wait-word; role: wait_end; value source: immediate; value/domain: exactly zero.

The 7-byte load at `1000` establishes rbx=W from P. SysV preserves rbx across the call, and the explicit summary excludes wait-word writes. These two stores bracket that call and form one connected family. The wrapper may return normally without any syscall. This ordinary path lacks recording, so withdraw requested kernel mode for the entire connected family and put KERNEL_NORMAL_PATH_UNCOVERED on both stores. Both supported store probes remain, with no route blocker. The first eligible emulated instruction after the start is its immediate successor `100d`, the 5-byte direct CALL `e8ee0f0000` to `2000`. After the end it is immediate successor `1018` (`90`). These placements are independently safe; they are used only when store fallback is required. The summary supplies relevant wait behavior, so no unknown-call record applies. The requested header records enabled atoms epoll and pread. No source-instance mapping is supplied. Lengths, target, RIP reference and function ownership agree; no input conflict.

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

`100b`: length 6, bytes `c7031500000a`; destination: wait-word; role: wait_start; value source: immediate; value/domain: exactly `0x0a000015` on the read arm.

`1020`: length 6, bytes `c7031800000a`; destination: wait-word; role: wait_start; value source: immediate; value/domain: exactly `0x0a000018` on the write arm.

`1030`: length 6, bytes `c70300000000`; destination: wait-word; role: wait_end; value source: immediate; value/domain: exactly zero on both incoming arms.

The 7-byte load at `1000` sets rbx=W; it survives both summarized calls, which exclude wait-word writes. The shared end connects the two start/end relations into one family. Read call `1011` selects exactly one of pread64/preadv; write call `1026` selects exactly one of pwrite64/pwritev, on every normal path. Only pread’s scalar/vector entry/exit pairs are enabled; pwrite’s pairs are missing. That failure on the write arm withdraws kernel mode for every member, including the read start. Put KERNEL_HOOKS_MISSING on both starts and the common end; all three supported store fallbacks succeed, so no blocker remains. Independently, the first emulated instructions and safe immediate successors are direct CALL `1011` (`e8ea0f0000`, target `2000`), direct CALL `1026` (`e8d5100000`, target `2100`), and NOP `1036` (`90`), respectively. A target at original write start `1020` or common end `1030` is permitted. The header records the enabled hook set. No source-instance mapping is supplied. Lengths, all direct targets (`1020`, `2000`, `1030`, `2100`, `1030`), and owning fragments agree; no input conflict.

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

`100b`: length 6, bytes `c7031500000a`; destination: wait-word; role: wait_start; value source: immediate; value/domain: exactly `0x0a000015` on the read arm.

`1020`: length 6, bytes `c7031800000a`; destination: wait-word; role: wait_start; value source: immediate; value/domain: exactly `0x0a000018` on the write arm.

`1030`: length 6, bytes `c70300000000`; destination: wait-word; role: wait_end; value source: immediate; value/domain: exactly zero on both incoming arms.

The 7-byte load at `1000` sets rbx=W; it survives both summarized calls, which exclude wait-word writes. The shared end connects the two start/end relations into one family. Read call `1011` selects exactly one of pread64/preadv; write call `1026` selects exactly one of pwrite64/pwritev, on every normal path. Enabled pread and pwrite atoms supply entry/exit hooks for both scalar and vector syscall alternatives on their respective arms. All paths have one listed syscall and start class `0x0a`, so choose kernel mode throughout: read start pread, write start pwrite, shared end pread+pwrite. Independently, the first emulated instructions and safe immediate successors are direct CALL `1011` (`e8ea0f0000`, target `2000`), direct CALL `1026` (`e8d5100000`, target `2100`), and NOP `1036` (`90`), respectively. A target at original write start `1020` or common end `1030` is permitted. The header records the enabled hook set. No source-instance mapping is supplied. Lengths, all direct targets (`1020`, `2000`, `1030`, `2100`, `1030`), and owning fragments agree; no input conflict.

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

`1007`: length 6, bytes `c7030200000a`; destination: wait-word; role: wait_start; value source: immediate; value/domain: exactly `0x0a000002`.

`1012`: length 6, bytes `c70300000000`; destination: wait-word; role: wait_end; value source: immediate; value/domain: exactly zero.

The load at `1000` gives rbx=W from P; rbx is callee-preserved, and the call summary excludes wait-word writes. Both stores belong to one connected family around direct CALL `100d` (`e8ee110000`, length 5, target `2200`). Its wrapper executes exactly one `__x64_sys_io_uring_enter` on every normal path. The active start class is `0x0a` and uring enables both entry and exit hooks, so complete kernel coverage applies to both stores with route uring. Independently, the first emulated instructions and safe immediate successors are that direct CALL and NOP `1018` (`90`), respectively. When kernel mode is withdrawn those supported placements are emitted, leaving no route blocker. The requested header lists the enabled hooks in canonical order. No source-instance mapping is supplied. Instruction lengths, direct target, RIP reference and ownership agree; no input conflict.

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

`1007`: length 6, bytes `c7030200000a`; destination: wait-word; role: wait_start; value source: immediate; value/domain: exactly `0x0a000002`.

`1012`: length 6, bytes `c70300000000`; destination: wait-word; role: wait_end; value source: immediate; value/domain: exactly zero.

The load at `1000` gives rbx=W from P; rbx is callee-preserved, and the call summary excludes wait-word writes. Both stores belong to one connected family around direct CALL `100d` (`e8ee110000`, length 5, target `2200`). Its wrapper executes exactly one `__x64_sys_io_uring_enter` on every normal path. The active start class is `0x0a`, but the uring entry/exit pair is disabled. Withdraw kernel mode for the entire family and record KERNEL_HOOKS_MISSING at both stores. Independently, the first emulated instructions and safe immediate successors are that direct CALL and NOP `1018` (`90`), respectively. When kernel mode is withdrawn those supported placements are emitted, leaving no route blocker. The requested header lists the enabled hooks in canonical order. No source-instance mapping is supplied. Instruction lengths, direct target, RIP reference and ownership agree; no input conflict.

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

`1007`: length 6, bytes `c70301000005`; destination: wait-word; role: wait_start; value source: immediate; value/domain: exactly `0x05000001`.

`1012`: length 6, bytes `c70300000000`; destination: wait-word; role: wait_end; value source: immediate; value/domain: exactly zero.

The load at `1000` gives rbx=W from P; rbx is callee-preserved, and the call summary excludes wait-word writes. Both stores belong to one connected family around direct CALL `100d` (`e8ee110000`, length 5, target `2200`). Its wrapper executes exactly one `__x64_sys_io_uring_enter` on every normal path. The uring entry/exit hooks are enabled, but the active start class is `0x05`, failing the required `0x0a` test. Withdraw kernel mode for both stores and record KERNEL_EVENT_CLASS_UNSUPPORTED at each. The end operand zero is not the event-class test input. Independently, the first emulated instructions and safe immediate successors are that direct CALL and NOP `1018` (`90`), respectively. When kernel mode is withdrawn those supported placements are emitted, leaving no route blocker. The requested header lists the enabled hooks in canonical order. No source-instance mapping is supplied. Instruction lengths, direct target, RIP reference and ownership agree; no input conflict.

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

`1007`: length 7, bytes `488905f21f0000`; destination: pointer-variable; role: pointer_reset; value source: register; value/register and domain: rax, exactly local-object VA `4000` from 7-byte LEA `488d05f92f0000` at `1000`, corroborated by the explicit process-local object. The store addresses P=`3000`. Fixed continuation `100e` is a decoded RET, with no independent entry and rax intact; extractor ax is supported. Thus the assignment gets a P row even if the header cannot qualify.

The local symbol is explicitly removed. The applicable R_X86_64_RELATIVE at P has addend `4000`, so the zero file initializer is interpreted with its required relocation as local VA `4000`. That agrees with the independent reset and explicit process-local four-byte storage. The complete symbol-free proof succeeds. ET_DYN independently selects load `0`; absent segments make its status image-only, and no mapping check is requested. Runtime bias `70000000` yields pointer address `70003000` and retained local candidate runtime address `70004000`, without promoting candidate status. No file offset or storage-file classification is requested. No helper-call, source-instance or kernel relationships are supplied. Instruction lengths, RIP computations and function ownership agree; there are no direct transfers. The stated local-evidence assessment accounts for all conflicts; there is no contract ambiguity.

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

`1007`: length 7, bytes `488905f21f0000`; destination: pointer-variable; role: pointer_reset; value source: register; value/register and domain: rax, exactly local-object VA `4000` from 7-byte LEA `488d05f92f0000` at `1000`, corroborated by the explicit process-local object. The store addresses P=`3000`. Fixed continuation `100e` is a decoded RET, with no independent entry and rax intact; extractor ax is supported. Thus the assignment gets a P row even if the header cannot qualify.

The local symbol is explicitly removed. The applicable R_X86_64_RELATIVE has addend `5000`, so the usable relocated initializer identifies `5000`, conflicting with independently proven local reset/storage at `4000`. Retain candidate `4000` selected by the reset with local-object evidence. All four available categories remain listed despite disagreement. This header conflict does not erase the site-level reset classification. ET_DYN independently selects load `0`; absent segments make its status image-only, and no mapping check is requested. Runtime bias `70000000` yields pointer address `70003000` and retained local candidate runtime address `70004000`, without promoting candidate status. No file offset or storage-file classification is requested. No helper-call, source-instance or kernel relationships are supplied. Instruction lengths, RIP computations and function ownership agree; there are no direct transfers. The stated local-evidence assessment accounts for all conflicts; there is no contract ambiguity.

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

`1007`: length 7, bytes `488905f21f0000`; destination: pointer-variable; role: pointer_reset; value source: register; value/register and domain: rax, exactly local-object VA `4000` from 7-byte LEA `488d05f92f0000` at `1000`, corroborated by the explicit process-local object. The store addresses P=`3000`. Fixed continuation `100e` is a decoded RET, with no independent entry and rax intact; extractor ax is supported. Thus the assignment gets a P row even if the header cannot qualify.

The local symbol is explicitly removed. The required PIE relocation is absent. The raw zero file initializer is not a usable INITIALIZER and earns neither INITIALIZER nor RELOCATION. Reset and local storage retain candidate `4000`, but cannot complete the symbol-free header proof. The explicit fail-closed rule applies. A null initializer without relocation can coexist with a later nonnull reset, so this is not an input conflict. ET_DYN independently selects load `0`; absent segments make its status image-only, and no mapping check is requested. Runtime bias `70000000` yields pointer address `70003000` and retained local candidate runtime address `70004000`, without promoting candidate status. No file offset or storage-file classification is requested. No helper-call, source-instance or kernel relationships are supplied. Instruction lengths, RIP computations and function ownership agree; there are no direct transfers. The stated local-evidence assessment accounts for all conflicts; there is no contract ambiguity.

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

`1007`: length 6, bytes `c7000100000a`; destination: wait-word; role: wait_start; value source: immediate; value/domain: exactly `0x0a000001`. The 7-byte load at `1000` reads P=`3000` and establishes rax=W. First eligible emulated instruction and safe immediate successor: `100d` (`90`). No kernel family or pointer helper is fabricated.

The inherited local symbol selects `4000`. ET_EXEC makes the eight-byte initializer `0040000000000000` at P usable without relocation; it agrees with that symbol. RW segment `[3000,4004)` supplies valid zero-filled local-object storage at `[4000,4004)` beyond its file-backed `[3000,3008)`. There is no reset instruction, so local evidence is exactly SYMBOL, INITIALIZER, STORAGE. Absence of optional debug does not remove those independent defaults.

RX segment VA `1000`, file offset `200` has code delta `e00` and wholly backs the instructions and eight-byte probe binding. Thus fixed nonzero load `e00` satisfies image selection and every referenced code translation. Probe file offset is `200 + 100d - 1000 = 20d`. The entire pointer initializer maps to `[800,808)`; local zero-fill is not requested file data and causes no FILE_RANGE_UNBACKED. Requested headers contain only the seven requested facts. Executable, table and debug identities all equal `1111111111111111111111111111111111111111`. Matching debug reconciles physical store `1007` with inline source instance A `[1007,100d)`. Supplied probe binding and load both agree. All requested checks pass for this scoped fragment.

Instruction lengths, RIP calculation and declared ownership agree; there are no direct transfers. All conflicts and blockers are the specific ones stated above; no whole-build completeness assumption or contract ambiguity is introduced.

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

`1007`: length 6, bytes `c7000100000a`; destination: wait-word; role: wait_start; value source: immediate; value/domain: exactly `0x0a000001`. The 7-byte load at `1000` reads P=`3000` and establishes rax=W. First eligible emulated instruction and safe immediate successor: `100d` (`90`). No kernel family or pointer helper is fabricated.

The inherited local symbol selects `4000`. ET_EXEC makes the eight-byte initializer `0040000000000000` at P usable without relocation; it agrees with that symbol. RW segment `[3000,4004)` supplies valid zero-filled local-object storage at `[4000,4004)` beyond its file-backed `[3000,3008)`. There is no reset instruction, so local evidence is exactly SYMBOL, INITIALIZER, STORAGE. Absence of optional debug does not remove those independent defaults.

RX segment VA `1000`, file offset `200` has code delta `e00` and wholly backs the instructions and eight-byte probe binding. Thus fixed nonzero load `e00` satisfies image selection and every referenced code translation. Probe file offset is `200 + 100d - 1000 = 20d`. The entire pointer initializer maps to `[800,808)`; local zero-fill is not requested file data and causes no FILE_RANGE_UNBACKED. Requested headers contain only the seven requested facts. The executable and debug identities are `1111111111111111111111111111111111111111`, while the supplied table identity is `2222222222222222222222222222222222222222`. Report TABLE_EXECUTABLE_ID_MISMATCH and TABLE_ID_MISMATCH. Debug remains matching and source instance A reconciles the store. Binding and load agree. The table identity does not replace the executable header identity.

Instruction lengths, RIP calculation and declared ownership agree; there are no direct transfers. All conflicts and blockers are the specific ones stated above; no whole-build completeness assumption or contract ambiguity is introduced.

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

`1007`: length 6, bytes `c7000100000a`; destination: wait-word; role: wait_start; value source: immediate; value/domain: exactly `0x0a000001`. The 7-byte load at `1000` reads P=`3000` and establishes rax=W. First eligible emulated instruction and safe immediate successor: `100d` (`90`). No kernel family or pointer helper is fabricated.

The inherited local symbol selects `4000`. ET_EXEC makes the eight-byte initializer `0040000000000000` at P usable without relocation; it agrees with that symbol. RW segment `[3000,4004)` supplies valid zero-filled local-object storage at `[4000,4004)` beyond its file-backed `[3000,3008)`. There is no reset instruction, so local evidence is exactly SYMBOL, INITIALIZER, STORAGE. Absence of optional debug does not remove those independent defaults.

RX segment VA `1000`, file offset `200` has code delta `e00` and wholly backs the instructions and eight-byte probe binding. Thus fixed nonzero load `e00` satisfies image selection and every referenced code translation. Probe file offset is `200 + 100d - 1000 = 20d`. The entire pointer initializer maps to `[800,808)`; local zero-fill is not requested file data and causes no FILE_RANGE_UNBACKED. Requested headers contain only the seven requested facts. The executable and table identities are `1111111111111111111111111111111111111111`; debug identity is `2222222222222222222222222222222222222222`. Report DEBUG_EXECUTABLE_ID_MISMATCH and DEBUG_ID_MISMATCH. The descriptive mismatching status agrees with that comparison. Inline instance A belongs to unusable debug, so it cannot certify source correspondence; do not add SOURCE_ORIGIN_UNRECONCILED or DEBUG_MISSING. Binding and load agree.

Instruction lengths, RIP calculation and declared ownership agree; there are no direct transfers. All conflicts and blockers are the specific ones stated above; no whole-build completeness assumption or contract ambiguity is introduced.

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

`1007`: length 6, bytes `c7000100000a`; destination: wait-word; role: wait_start; value source: immediate; value/domain: exactly `0x0a000001`. The 7-byte load at `1000` reads P=`3000` and establishes rax=W. First eligible emulated instruction and safe immediate successor: `100d` (`90`). No kernel family or pointer helper is fabricated.

The inherited local symbol selects `4000`. ET_EXEC makes the eight-byte initializer `0040000000000000` at P usable without relocation; it agrees with that symbol. RW segment `[3000,4004)` supplies valid zero-filled local-object storage at `[4000,4004)` beyond its file-backed `[3000,3008)`. There is no reset instruction, so local evidence is exactly SYMBOL, INITIALIZER, STORAGE. Absence of optional debug does not remove those independent defaults.

RX segment VA `1000`, file offset `200` has code delta `e00` and wholly backs the instructions and eight-byte probe binding. Thus fixed nonzero load `e00` satisfies image selection and every referenced code translation. Probe file offset is `200 + 100d - 1000 = 20d`. The entire pointer initializer maps to `[800,808)`; local zero-fill is not requested file data and causes no FILE_RANGE_UNBACKED. Requested headers contain only the seven requested facts. Executable and table identities match `1111111111111111111111111111111111111111`, and both the debug object and debug identity are explicitly absent. Report DEBUG_MISSING for the requested check. There is no contradictory debug-presence claim and no usable source correspondence from which to infer SOURCE_ORIGIN_UNRECONCILED. The byte-backed candidate and inherited local symbol survive. Binding and load agree.

Instruction lengths, RIP calculation and declared ownership agree; there are no direct transfers. All conflicts and blockers are the specific ones stated above; no whole-build completeness assumption or contract ambiguity is introduced.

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

`1007`: length 6, bytes `c7000100000a`; destination: wait-word; role: wait_start; value source: immediate; value/domain: exactly `0x0a000001`. The 7-byte load at `1000` reads P=`3000` and establishes rax=W. First eligible emulated instruction and safe immediate successor: `100d` (`90`). No kernel family or pointer helper is fabricated.

The inherited local symbol selects `4000`. ET_EXEC makes the eight-byte initializer `0040000000000000` at P usable without relocation; it agrees with that symbol. RW segment `[3000,4004)` supplies valid zero-filled local-object storage at `[4000,4004)` beyond its file-backed `[3000,3008)`. There is no reset instruction, so local evidence is exactly SYMBOL, INITIALIZER, STORAGE. Absence of optional debug does not remove those independent defaults.

RX segment VA `1000`, file offset `200` has code delta `e00` and wholly backs the instructions and eight-byte probe binding. Thus fixed nonzero load `e00` satisfies image selection and every referenced code translation. Probe file offset is `200 + 100d - 1000 = 20d`. The entire pointer initializer maps to `[800,808)`; local zero-fill is not requested file data and causes no FILE_RANGE_UNBACKED. Requested headers contain only the seven requested facts. All three explicit identities match `1111111111111111111111111111111111111111`, and debug remains present and usable, but its inline-instance list is empty. The required physical wait store has no reconciled source origin; report SOURCE_ORIGIN_UNRECONCILED. This missing evidence is not an input conflict. Binding and load agree.

Instruction lengths, RIP calculation and declared ownership agree; there are no direct transfers. All conflicts and blockers are the specific ones stated above; no whole-build completeness assumption or contract ambiguity is introduced.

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

`1007`: length 6, bytes `c7000100000a`; destination: wait-word; role: wait_start; value source: immediate; value/domain: exactly `0x0a000001`. The 7-byte load at `1000` reads P=`3000` and establishes rax=W. First eligible emulated instruction and safe immediate successor: `100d` (`90`). No kernel family or pointer helper is fabricated.

The inherited local symbol selects `4000`. ET_EXEC makes the eight-byte initializer `0040000000000000` at P usable without relocation; it agrees with that symbol. RW segment `[3000,4004)` supplies valid zero-filled local-object storage at `[4000,4004)` beyond its file-backed `[3000,3008)`. There is no reset instruction, so local evidence is exactly SYMBOL, INITIALIZER, STORAGE. Absence of optional debug does not remove those independent defaults.

RX segment VA `1000`, file offset `200` has code delta `e00` and wholly backs the instructions and eight-byte probe binding. Thus fixed nonzero load `e00` satisfies image selection and every referenced code translation. Probe file offset is `200 + 100d - 1000 = 20d`. The entire pointer initializer maps to `[800,808)`; local zero-fill is not requested file data and causes no FILE_RANGE_UNBACKED. Requested headers contain only the seven requested facts. All three identities match `1111111111111111111111111111111111111111`, and matching debug instance A reconciles `[1007,100d)`. Supplied binding `91c3000000000000` differs from executable binding `90c3000000000000` at its first byte. Report BINDING_BYTES_CONFLICT and BINDING_MISMATCH. Preserve the executable-derived row and header. Load agrees.

Instruction lengths, RIP calculation and declared ownership agree; there are no direct transfers. All conflicts and blockers are the specific ones stated above; no whole-build completeness assumption or contract ambiguity is introduced.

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

`1007`: length 6, bytes `c7000100000a`; destination: wait-word; role: wait_start; value source: immediate; value/domain: exactly `0x0a000001`. The 7-byte load at `1000` reads P=`3000` and establishes rax=W. First eligible emulated instruction and safe immediate successor: `100d` (`90`). No kernel family or pointer helper is fabricated.

The inherited local symbol selects `4000`. ET_EXEC makes the eight-byte initializer `0040000000000000` at P usable without relocation; it agrees with that symbol. RW segment `[3000,4004)` supplies valid zero-filled local-object storage at `[4000,4004)` beyond its file-backed `[3000,3008)`. There is no reset instruction, so local evidence is exactly SYMBOL, INITIALIZER, STORAGE. Absence of optional debug does not remove those independent defaults.

RX segment VA `1000`, file offset `200` has code delta `e00` and wholly backs the instructions and eight-byte probe binding. Thus fixed nonzero load `e00` satisfies image selection and every referenced code translation. Probe file offset is `200 + 100d - 1000 = 20d`. The entire pointer initializer maps to `[800,808)`; local zero-fill is not requested file data and causes no FILE_RANGE_UNBACKED. Requested headers contain only the seven requested facts. All three identities match `1111111111111111111111111111111111111111`, and matching debug instance A reconciles the store. The supplied table load `0` would select position-independent addressing for this ET_EXEC image and subtract the wrong code offset. Report LOAD_IMAGE_CONFLICT plus LOAD_OFFSET_CONFLICT, with both corresponding mismatch blockers. The independently derived representable load remains `e00`, established. Binding agrees.

Instruction lengths, RIP calculation and declared ownership agree; there are no direct transfers. All conflicts and blockers are the specific ones stated above; no whole-build completeness assumption or contract ambiguity is introduced.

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

`1000`: length 6, bytes `c70700000000`; destination: direct-word; role: wait_end; value source: immediate; value/domain: exactly zero. Entire write `[5000,5004)` overlaps all of underlying shared word `[5000,5004)`. Entry evidence says pointer and recorder both designate local `4000`, with neither holding `5000`, until the following installation. Exclude this direct writer before width/placement tests; retain OTHER_WORD_ONLY, its value role and source. Independently the immediate successor is the pointer assignment barrier `1006`, so no after-store placement could cross it; that unused placement does not create a refusal for an excluded writer.

`1006`: length 7, bytes `48893df31f0000`; destination: pointer-variable; role: pointer_set; value source: register; value/register and domain: rdi, exactly shared address `5000`. It stores to P=`3000`; fixed successor `100d` is RET, with no independent entry and rdi intact. Extractor di is supported.

`1100`: length 6, bytes `c70700000000`; destination: direct-word; role: wait_end; value source: immediate; value/domain: exactly zero. Entire write `[5000,5004)` covers the underlying word. Entry evidence proves pointer and recorder currently designate `5000` with a nonzero active value; emit ACTIVE_WORD and a primary row. The first emulated instruction and safe immediate successor are `1106` (`90`), giving the supported store recipe.

`1200`: length 8, bytes `48c747fc00000000`; destination: direct-word; role: unresolved as an unsupported-width wait operation; value source: immediate; value/domain: sign-extended qword zero. Entire write `[4ffc,5004)` overlaps all of `[5000,5004)`, including the overlap beginning four bytes above the effective destination. At this write the pointer and recorder designate local `4000` and do not hold `5000`. Exclude before width refusal; retain OTHER_WORD_ONLY without an UNSUPPORTED_WAIT_WIDTH or primary row. Independently the immediate successor is pointer-assignment barrier `1208`; it cannot be crossed for store placement, but no excluded-site refusal is added.

`1208`: length 7, bytes `48893df11d0000`; destination: pointer-variable; role: pointer_set; value source: register; value/register and domain: rdi, exactly shared address `5000`. It addresses P=`3000`; supported extractor di observes the completed assignment at fixed safe RET continuation `120f`.

No kernel coverage or source-instance mapping is supplied. The header pointer is `3000`; inherited symbol and local storage establish local `4000`. No image type supplies an INITIALIZER category, and neither shared installation supplies RESET. All lengths, RIP calculations and separate function ranges agree; no input conflict.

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

`100f`: length 6, bytes `c7010100000a`; destination: wait-word; role: wait_start; value source: immediate; value/domain: exactly `0x0a000001`. The 7-byte load at `1000` obtains W in rax. The 4-byte spill `488945f8` at `1007` saves all eight pointer bytes in private `[rbp-8,rbp)`, and `100b` reloads the intact value into rcx. Thus the destination at `100f` is W on its only path. First emulated instruction and safe immediate successor: `1015` (`90`). Matching inline source range `[1000,1015)` reconciles this physical start.

`1113`: length 6, bytes `c7010100000a`; destination: uncertain; role: unresolved; value source: immediate; value/domain: exactly `0x0a000001`. At `1107`, the 4-byte instruction `488945f8` spills all eight W bytes. The 4-byte instruction `c645fc00` at `110b` then writes one zero byte at rbp-4, overlapping byte 4 of that saved pointer, not an actual wait word. The 4-byte reload `488b4df8` at `110f` therefore yields `W & 0xffffff00ffffffff`, with no proof this still equals W. Refuse DESTINATION_UNPROVEN; the immediate value is independently known, so no VALUE_UNPROVEN. Its first emulated instruction and safe immediate successor would be `1119` (`90`), and that fact is retained despite refusal. Matching inline source range `[1100,1119)` explains the physical candidate but cannot repair dataflow.

`120c`: length 6, bytes `c7000100000a`; destination: uncertain; role: unresolved; value source: immediate; value/domain: exactly `0x0a000001`. The load at `1200` puts W in caller-saved rax, but the 5-byte CALL `e8f40f0000` at `1207` to `2200` has unconstrained return registers. Rax at the store is unproven, so refuse DESTINATION_UNPROVEN without a value refusal. Its first emulated instruction and safe immediate successor would be `1212` (`90`). Matching source range `[1200,1212)` reconciles the candidate. The call lacks wait-effect evidence, so record WAIT_EFFECTS_UNPROVEN.

The private-frame writes at `1007`, `1107` and `110b` are explicitly nonoverlapping with P and wait words and each receives PROVEN_UNRELATED_WRITE; the last still clobbers the spill fact. None is a direct writer to an underlying wait word. No kernel route is supplied. All instruction lengths, RIP references, encoded call target and function ranges agree; no input conflict.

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

`1007`: length 6, bytes `c7000100000a`; destination: wait-word; role: wait_start; value source: immediate; value/domain: exactly `0x0a000001`. The 7-byte load at `1000` gives rax=W from P. Search crosses the 2-byte ADD `01c9` at `100d`, but cannot select NOP `100f` because it is an independent direct target of the 5-byte `e90affffff` at `1100`. There is no earlier emulated instruction. Immediate successor `100d` itself has no independent entry or writer barrier and is safe; the later target does not retroactively invalidate it. Choose singlestep at `100d`. No kernel route or source-instance mapping is supplied. Lengths, encoded target `100f`, RIP reference and ranges agree; no input conflict.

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

`1007`: length 6, bytes `c7000100000a`; destination: wait-word; role: wait_start; value source: immediate; value/domain: exactly `0x0a000001`. The 7-byte pointer load at `1000` gives rax=W from P. The 3-byte `0f1f00` NOP at `100d` is not in the byte-defined emulation list. The next instruction `1010` is register PUSH `53`, the first eligible emulated instruction. Its eight-byte stack write is proven disjoint from P and every wait word, so it is crossed/selected without an inventory barrier and receives PROVEN_UNRELATED_WRITE. POP `5b` at `1011` and RET at `1012` do not become emulated. Private stack evidence excludes overlap for all listed stack accesses. The immediate successor is safe independently of whether a later emulated PUSH wins in the ordered search. No kernel route or source-instance mapping is supplied. All instruction lengths, RIP reference and the function range agree; there are no direct transfers or input conflicts.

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

`1007`: length 6, bytes `c7000100000a`; destination: wait-word; role: wait_start; value source: immediate; value/domain: exactly `0x0a000001`. The 7-byte pointer load at `1000` gives rax=W from P. The 3-byte `0f1f00` NOP at `100d`, CLC `f8` at `1010`, POP `5b` at `1011` and RET at `1012` supply no eligible emulated instruction before the return boundary. No PUSH remains. The immediate successor `100d` is a safe decoded non-emulated instruction, so select singlestep there. Private stack evidence excludes overlap for all listed stack accesses. The immediate successor is safe independently of whether a later emulated PUSH wins in the ordered search. No kernel route or source-instance mapping is supplied. All instruction lengths, RIP reference and the function range agree; there are no direct transfers or input conflicts.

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

`1007`: length 6, bytes `c7000100000a`; destination: wait-word; role: wait_start; value source: immediate; value/domain: exactly `0x0a000001`. The 7-byte pointer load at `1000` gives rax=W from P. The 3-byte `0f1f00` NOP at `100d`, CLC `f8` at `1010`, STC `f9` at `1011` and RET at `1012` supply no eligible emulated instruction before the return boundary. Neither PUSH nor POP remains. The immediate successor `100d` is a safe decoded non-emulated instruction, so select singlestep there. Private stack evidence excludes overlap for all listed stack accesses. The immediate successor is safe independently of whether a later emulated PUSH wins in the ordered search. No kernel route or source-instance mapping is supplied. All instruction lengths, RIP reference and the function range agree; there are no direct transfers or input conflicts.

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

`1007`: length 6, bytes `c7000100000a`; destination: wait-word; role: wait_start; value source: immediate; value/domain: exactly `0x0a000001`. The 7-byte load at `1000` gives rax=W. Instruction `100d`, length 4, bytes `89542410`, stores unconstrained edx to private range `[rsp+10,rsp+14)`; explicit entry evidence proves that range overlaps neither P nor a wait word. Exclude it with PROVEN_UNRELATED_WRITE. It is not an inventory-write barrier. The search crosses it but finds only terminating RET `1011`, which is not emulated. Thus use the safe immediate successor `100d` as singlestep, even though it is an unrelated memory writer. No direct overlap, kernel route or source-instance mapping is supplied. All lengths, RIP reference and function ownership agree; no direct transfers or input conflicts.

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

`1007`: length 6, bytes `c7000100000a`; destination: wait-word; role: wait_start; value source: immediate; value/domain: exactly `0x0a000001`. The 7-byte load at `1000` gives rax=W. Instruction `100d`, length 4, bytes `89542410`, writes unconstrained edx to private `[rsp+10,rsp+14)`, proven disjoint from P and every wait word. Record PROVEN_UNRELATED_WRITE without a primary row. Search may cross this unrelated memory write and selects the first eligible emulated instruction, NOP `1011` (`90`). The immediate successor `100d` is also independently safe but loses to the ordered emulated choice. The replacement instruction list and function extent end at `1013`, containing RET `1012`. No kernel route or source-instance mapping is supplied. Lengths, RIP reference and ownership agree; no direct transfers or input conflicts.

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

`1007`: length 6, bytes `c7000100000a`; destination: wait-word; role: wait_start; value source: immediate; value/domain: exactly `0x0a000001`. The pointer load at `1000` gives rax=W. The next writer cannot be proved unrelated, so it is an inventory-write barrier: search stops before `100d` and immediate-next fallback is forbidden. Use on-store with the exact literal and its authenticity obligation.

`100d`: length 4, bytes `89542410`; destination: uncertain; role: unresolved; value source: register; value/register and domain: edx, unconstrained 32-bit value. With entry facts removed, effective range `[rsp+10,rsp+14)` has no proven relationship to P or W and is not proved disjoint. Retain the suspected wait writer with DESTINATION_UNPROVEN and independently VALUE_UNPROVEN; the former determines its primary refusal. No established underlying-word address/overlap supports classifying it as a proven direct-word writer. Its first eligible emulated instruction and safe immediate successor would be NOP `1011` (`90`); thus on-store register recording is not required for this refused candidate, and UNSUPPORTED_ONSTORE_REGISTER does not apply. The unresolved destination prevents an unconditional wait_unknown role. No unrelated-write exclusion is emitted.

No kernel route or source-instance mapping is supplied. The replacement list, instruction lengths, RIP reference and function extent `[1000,1013)` agree. There are no direct transfers or input conflicts; absent evidence is a determined refusal.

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

`1007`: length 6, bytes `c7000100000a`; destination: wait-word; role: wait_start; value source: immediate; value/domain: exactly `0x0a000001`. The 7-byte load at `1000` obtains W in rax from P. The immediate successor `100d` is length-2 UD2, bytes `0f0b`. It terminates the emulated search and cannot itself carry an immediate-next probe. Thus neither after-store mechanism is available; select on-store with exact constant `a000001` and preserve STORE_AUTHENTICITY_REQUIRED. No kernel route or source-instance mapping is supplied. All instruction lengths, RIP reference and owning range agree; there are no direct transfers or input conflicts.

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

## Ambiguities

none
