# As-of contract (pure-asof-v1, revision r4): boundary scenarios for the owner

This handout reproduces CONTRACT.md's “Boundary scenarios for the owner.” Item 7 implements the owner's 2026-12-02 decision and supersedes the r2 handout's reserved choice.

1. A session remains blocked on a row lock after its last returned call. The screen shows the returned evidence under its wait name, then “pending, no record since” without inventing a name for the invisible call. When that call returns, its recorded time and observed completion can be added to the older window.

2. Three sessions are idle, running CPU work and blocked; without another record the screen cannot tell them apart. With many idle sessions, their pending time can dominate: the challenge's last-second pending shares had median-of-medians 38.3% and maximum 99.5% for 15 sleep-heavy/small streams, versus 2.15% and 82.6% for 12 workload streams. These are the scoped replay measurements and limits in REVISION-r2.md, not field rates.

3. A store-timed wait remains open across several checks. Its name and opening observation remain visible as pending, without completed duration or count; a same-word store does not restart it. A later zero or different-word store closes the old fragment under the ordinary recorded-evidence rules.

4. The DBA reads an old window twice and later sees more named time or another session. Returned spans and newly appearing lifetimes can add that content, so running totals remain “so far.” Final class durations and final counts only grow; pending amounts may shrink.

5. The current screen selects the finished result when this path accepts it, otherwise the latest usable checkpoint with an OK as-of result. If records are lost after that checkpoint, it retains the earlier figures and reports the conservative checked boundary and reason; an invisible in-flight call gets no new name from the uncertified tail. Nothing later is checked, and the recording must be restarted.

6. The writer is killed or power fails, and reopening with a closed source shows “recording ended without a terminal record,” retaining at least the last published boundary under the successful-sync assumptions. Unknown source disposition says only that terminal evidence is absent. Even an apparently clean stop with a terminal supplies no finished figures without final writer evidence; the current screen retains the last accepted checkpoint.

7. Recording stops with a known-word call still open: the finished result shows its name and “open at stop, end unknown,” without completed duration or completed-wait count. If a checkpoint is contradicted, withdraw affected live figures and stop live certification immediately. After a clean stop where the whole recording validates with its final writer evidence, select and show the full finished result, even if it differs from figures shown live. Show a prominent warning naming the first contradicted checkpoint, its validated W and reason: “A live check at HH:MM:SS was contradicted; figures shown live after that checkpoint were not reliable.” If that checkpoint's W is not trustworthy, identify its ordinal and reason without inventing a time. This finished result does not reopen live certification or restore a contradicted historical certificate.

8. A missed wake-up stamp leaves wait checking active but stops advancement of the checked scheduler split. A check that merely cannot complete reports its streak and may recover later. A failed barrier audit ends checking persistently and displays CHECKING_ENDED with its reason.

9. A requested ten-second window extends one second beyond the checked boundary. The screen keeps the full window, identifying nine checked seconds and one unchecked second; it does not scale figures to fill the missing part. The checked portion may itself contain pending sessions.

10. A session exits before the next checkpoint. Its occupation, counts and facts through exit are final, and the last segment may publish its split when the cursor and endpoint evidence permit it. Other sessions and future first observations still keep the recording's combined live totals “so far.”
