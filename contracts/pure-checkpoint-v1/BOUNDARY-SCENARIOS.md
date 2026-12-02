# Checkpoint contract (pure-checkpoint-v1, revision r2): its own boundary scenarios for the owner's review

Copied verbatim from the last section of tests/results/pure-mvp/u1d/ckpt/bundle-r2/CONTRACT.md on 2026-12-02.
These are about the recording file and its checkpoints; the nine screen-level scenarios the owner already
accepted are in tests/results/pure-mvp/u1d/BOUNDARY-SCENARIOS-for-owner.md.


1. A normal check completes, even while a call is still in flight; on an idle system it still writes one checkpoint block each second. The product advances the checked boundary only after the block is synced, and it certifies records strictly before that boundary without claiming the call has ended.

2. A loss or refusal counter rises between checks. The product retains the last sound boundary, with up to about a second before the loss still unchecked under the normal schedule, and nothing later is checked until recording restarts.

3. A counter or setting cannot be read, the barrier call fails, or draining times out. The product retains its boundary and reports how long checks have not completed, how many in a row and the latest reason; a later complete check at baseline can resume checking.

4. The barrier call returns but its audit does not rise, or the audit cannot be read. The product reports a persistent barrier-audit failure and does not silently retry its way back into certification.

5. New missing-wake evidence appears. Delivery checking continues, but the scheduler split remains checked only through the last clean baseline checkpoint and is unavailable from that boundary onward.

6. A process is killed during a block write, or power fails before the new checkpoint's sync completes. The new boundary had not been published, and reopening uses the surviving valid prefix while retaining the previously published boundary under successful-sync storage guarantees.

7. A late record disproves a checkpoint that was already shown as checked. The affected figures already shown as checked are withdrawn, the last earlier sound boundary is retained if one exists, and checking does not resume in that recording.

8. A checkpoint has an invalid body or a clean label inconsistent with its evidence, but the data after it is intact. The product reports the checkpoint defect and stops later certification while preserving those data and the final stream verdict; a failed final writer close is likewise reported rather than inferred successful from the terminal.

9. The kernel has no qualified barrier. The product records a valid raw file with no live checked boundary and validates the unchanged stream after recording stops.

10. Tracing is switched off and back on between two checks whose observed settings match. The product cannot detect that hidden interval from these checks, and it does not claim that matching settings prove uninterrupted hook delivery.
