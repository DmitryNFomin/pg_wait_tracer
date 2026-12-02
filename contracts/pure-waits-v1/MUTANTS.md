# Required mutants

These are future mutation specifications, not test results.

A mutant counts as caught only if it builds, reaches its named case and fails the intended assertion. A fixture-loading error, unrelated rejection or crash is not detection of the named reconstruction defect.

For VALID witnesses, upstream validation must first return VALID. Invalid-input witnesses exercise the fixture-to-stream-to-waits composition and preserve upstream reason priority.

Each semicolon-separated variant in a row is independently required. Compare complete closed answers; M96 additionally uses the integration identity assertion.

| Mutant | Deliberate fault | Witness |
|---|---|---|
| M01 | Add a synthetic empty lifetime. | 01 |
| M02 | Change completed duration from end minus start. | 02 |
| M03 | Guess syscall 17 for every known kind 22. | 03 |
| M04 | Convert a zero-length call to a no-kernel point. | 04 |
| M05 | Sort observations by word. | 05 |
| M06 | Join equal-word calls without retry evidence. | 06 |
| M07 | Merge retry calls; extend a call through its timeout marker. | 07 |
| M08 | Emit a point for an attached latch completion. | 08 |
| M09 | Attach a latch without retry evidence. | 09 |
| M10 | Give a point numerical duration. | 10 |
| M11 | Emit a named zero-word latch point. | 11 |
| M12 | Create a call from orphan retry or timeout markers. | 12 |
| M13 | Replace a bounded unknown end with the bound; merge with the next call. | 13 |
| M14 | Turn a zero-width bound into observed duration zero. | 14 |
| M15 | Treat termination as return; infer a file opcode from flag 4. | 15 |
| M16 | Give kind 53 an end bound; invent process exit; label its known word unknown. | 16 |
| M17 | Give kind 54 duration through stop; label its known word unknown. | 17 |
| M18 | Let an unsequenced witness break the exact triple. | 18 |
| M19 | Ignore the triple's word equality; label the resulting orphan-retry point no-kernel. | 19 |
| M20 | Allow tolerance on triple bound equality. | 20 |
| M21 | Accept flag 512 in the narrow triple; label its separate retry-following point no-kernel. | 21 |
| M22 | Substitute known zero for unknown word; omit matched failure source. | 22 |
| M23 | Drop matched opcode 17. | 23 |
| M24 | Replace opcode 295 with 17. | 24 |
| M25 | Replace opcode 18 with 17. | 25 |
| M26 | Replace opcode 296 with 295. | 26 |
| M27 | Replace opcode 426 with 17. | 27 |
| M28 | Erase failure provenance after an exit read. | 28 |
| M29 | Label an exit-read word as entry-read. | 29 |
| M30 | Turn kind 62 into a wait observation. | 30 |
| M31 | Turn kind 63's non-I/O word into a timed wait. | 31 |
| M32 | Null the epoll syscall when no failure matches; omit the missing-failure note. | 32 |
| M33 | Choose the latest candidate failure; include ambiguous candidate sequences as matched provenance. | 33 |
| M34 | Require adjacent failure; substitute hook 6 for hook 2. | 34 |
| M35 | Match failures by nearest timestamp. | 35 |
| M36 | Create waits from non-call failures. | 36 |
| M37 | Let unknown-word classification override open-at-stop. | 37 |
| M38 | Let unknown-word classification override bounded kind; discard matched syscall. | 38 |
| M39 | Ignore flag-512 ownership uncertainty. | 39 |
| M40 | Let flag 256 erase flag-512 qualification. | 40 |
| M41 | Use a store address as a time endpoint. | 41 |
| M42 | Keep the prior word active through a changed-word store. | 42 |
| M43 | Restart on a redundant same-word store. | 43 |
| M44 | Assert an observed start from first nonzero store alone. | 44 |
| M45 | Invent a wait preceding the first zero store. | 45 |
| M46 | Drop flag-64 store evidence. | 46 |
| M47 | Omit the exit upper bound; treat exit as observed store end; invent a decision-C call. | 47 |
| M48 | Give a trailing store duration through stop. | 48 |
| M49 | Give the overlapping call kernel ownership; retain store duration; omit symmetric conflict provenance. | 49 |
| M50 | Insert a zero store at call entry; retain diagnostic ownership none despite conflict. | 50 |
| M51 | Bridge the loss; discard one coalesced barrier source; copy old barriers into the new fragment. | 51 |
| M52 | Use an after-store record inside address loss as exact state evidence. | 52 |
| M53 | Convert loss counters or lengths into missing-wait observations. | 53 |
| M54 | Create waits from scheduler/pointer records; omit the raw-only lifetime from the answer. | 54 |
| M55 | Invent entries for unmatched exits. | 55 |
| M56 | Modify call endpoints using run counters; include raw or run copies in the waits answer. | 56 |
| M57 | Infer waits or change calls from absent optional metadata. | 57 |
| M58 | Combine lifetimes by PID alone. | 58 |
| M59 | Preserve delivery order instead of sequence order; deduplicate same-stamp evidence. | 59 |
| M60 | Convert ignored-thread hits into waits. | 60 |
| M61 | Let scenario id or description cause a double-loss split. | 02,61 |
| M62 | Salvage waits from input without a terminal. | 62 |
| M63 | Ignore writer-close ERROR. | 63 |
| M64 | Salvage a lifetime after admission refusal. | 64 |
| M65 | Return waits despite the upstream skip rejection. | 65 |
| M66 | Replace the upstream selected invalid reason. | 66 |
| M67 | Give overlapping calls certified ownership; null their recorded completed durations. | 67 |
| M68 | Erase the loss qualification because other uncertainty already exists. | 68 |
| M69 | Create a call from an orphan entry failure. | 69 |
| M70 | Merge completed and open calls; lose their explicit episode connection. | 70 |
| M71 | Ignore a zero-length barrier; copy that barrier into the subsequent fragment's sources. | 71 |
| M72 | Join different-word calls after retry. | 72 |
| M73 | Treat an exit-read word as repairing ownership. | 73 |
| M74 | Default missing writer count to zero. | 74 |
| M75 | Use ownership unknown instead of none for the no-conflict Z variant; fabricate a stop endpoint. | 75 |
| M76 | Mark the retry-following point no-kernel; omit its retry source; withhold the subsequently anchored first-store start. | 76 |
| M77 | Emit a point after an unknown-word pending call; transfer the latch word to that call. | 77 |
| M78 | Preserve armed state after a nonjoining kind 20 and attach the following latch. | 78 |
| M79 | Preserve the earlier pending episode across a recognised triple; process consumed markers again. | 79 |
| M80 | Drop flag-64 stores inside address loss. | 80 |
| M81 | Use non-strict overlap and mark touching supports conflicting. | 81 |
| M82 | Carry predecessor zero store state across PID reuse. | 82 |
| M83 | Treat a hook-3 failure as transparent to retry state. | 83 |
| M84 | Clear retry state on a hook-1 failure. | 84 |
| M85 | Treat a zero store as transparent to retry state. | 85 |
| M86 | Require word equality for ordinary retry-latch attachment; overwrite the call word. | 86 |
| M87 | Skip attachment when the latch word is zero. | 87 |
| M88 | Exclude the loss-start stamp from its interval; process the store before the barrier. | 88 |
| M89 | Ignore earlier exact word reads; reject zero anchors; stamp exit-read evidence at entry; treat kind-2 seq zero as a positive source. | 89 |
| M90 | Allow a first-store anchor across unknown-word evidence; across store loss; across a word-read failure; across address loss. | 90 |
| M91 | Use any old different word despite a newer same-word read. | 91 |
| M92 | Infer file from a class-10 kind-66 word; fail to infer epoll from a non-class-10 word; null the known epoll syscall of kind 53. | 92 |
| M93 | Reapply an address-loss barrier at every on-store record; discard exact zero established by flag 64. | 93 |
| M94 | Drop repeated retry provenance; create a second episode at the second retry. | 94 |
| M95 | Match one failure independently to two outcomes; include its sequence in either matched-failure source set. | 95 |
| M96 | Pass a clone instead of the original stream object; mutate or drop retained diagnostics/run facts. | 54,56 |

For M89's exit-stamp variant, the expected source/start result alone may coincide when no event lies between entry and exit. It must therefore be combined with a separating added witness before this particular variant can be counted as caught; it is listed as unexercised in REVISION-r2.md. The other M89 variants have separating witnesses in 89.

All rows remain NOT_RUN. The schema comparison must reject missing/extra keys, omitted nulls, unknown vocabulary, unsorted notes/sources and reassigned identities.

The 02/61 control proves only input indistinguishability. It cannot demonstrate physical double-loss detection. These mutants do not qualify physical timestamp accuracy, recorder completeness, platform support, overhead or later accounting.
