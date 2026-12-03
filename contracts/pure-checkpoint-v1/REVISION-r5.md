# Revision r5

Refs #1007.

This revision adds one declared limitation to the section that lists what checkpoints cannot detect. No rule, scenario, claim, mutant or answer changes: all 137 scenarios keep their r4 expected values.

## The sentence

> Ring binding is established by the writer's exclusive control of its private map; a privileged external rebinding during capture is not observed at checkpoints, is observed at stop unless a later barrier rewrote that slot, and receipts issued before then stand.

## Why

Measured on EL8 kernel 4.18.0-553.190.1.el8_10 (`tests/results/pure-mvp/impl/P8-qualification-2/el8-rcu-microtest/`): a userspace lookup in the recorder's map of rings performs one RCU grace period per call (about 6 ms), like the barrier update itself; on Ubuntu 6.8 the same lookup takes about 4 microseconds. Reading every ring slot at each checkpoint therefore added incidental grace periods on EL8 that acted as a barrier: the no-barrier negative control could not fire and the barrier audit could not show whether the barrier update itself had run. The checkpoint writer (branch agent/1007-pipeline-p8, commit a99633dd) therefore keeps the installed ring identities as its own state and reads the actual slots only at start and at stop. Both advisers found no cheap per-checkpoint alternative on 4.18, and noted that no sampling can observe a rebinding that is undone between two checkpoints (`tests/results/pure-mvp/impl/ADVISER-p8-binding-astra.md`, `ADVISER-p8-binding-opus.md`).

In plain words: someone with root who rebinds the recorder's ring buffers while it records goes undetected until stop; a CPU 0 rebind is silently undone by the next barrier, so stop sees it only if it happened after the last barrier; already published checkpoints stay published.

## Owner decision

Issue 1007, comment 7390593166 (2026-12-03): "Q3: Yes — approved. Land the one-sentence declared limitation in the checkpoint contract as its own commit (with the exact CPU 0 detail as written), keep the current 3-kernel qualification running, and do not build a separate BPF helper."
