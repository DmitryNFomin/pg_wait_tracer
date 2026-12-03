# Open points and evidence limits

Revision r2. Refs #1007.

## Qualification remains a landing prerequisite

The exact Ubuntu 6.8 and OL9/UEK 6.12 qualification evidence is still required. Saved EL8 experiments establish neither those kernels nor the new container writer, audit error handling or sync-before-publication protocol.

The qualification dossier must bind the actual recorder, loader, kernel, site table, barrier/audit mechanism and settings applicability. A raw recording uses the explicit unqualified descriptor and has no checkpoint attempts.

No owner question remains about recoverable incomplete checks, missing-wake delivery policy, strict stamp comparison or publication ordering. Those decisions are incorporated in r2.

## Writer and persistence protocol needs implementation evidence

The frozen loader demonstrates the underlying barrier, audit, counters and drain construction. It does not implement the r2 container, compact evidence, recoverable failure classes or post-close FINAL protocol.

Required implementation evidence includes:

- One terminal block for each ordinary checkpoint attempt.
- Audit failure distinguished from map-update call failure.
- Incomplete-check failures not converted into persistent data-path error counts.
- Drain exclusion released after dependency writes.
- One checkpoint-covering sync before live publication.
- Directory persistence for newly created files.
- Actual close evidence in FINAL.
- Correct behavior after failed append, flush, sync and close.

Power-loss testing must use a stated storage model. A byte fixture cannot prove successful persistence.

## Compact evidence has explicit trust boundaries

The descriptor contains immutable identities; checkpoints reference its slots and carry inventory status. The writer must establish that status against retained bindings. A dishonest writer can fabricate matching status or counter values; CRCs do not authenticate them.

Six loss/refusal families are summed independently using u128. Program skips and missing-wake values remain individual because nonzero baselines permit cancellation in sums.

Online CPU state is informational. Possible-CPU/ring coverage, not an unchanged online mask, is the invariant requiring qualification.

## Stream and certificate validity remain separate

A semantically faulty checkpoint does not discard intact later DATA or FINAL. The reader can report an S-VALID extracted stream alongside CERTIFICATE_INVALID.

Conversely, an honest later stream failure may leave an earlier checkpoint sound. These two behaviors require separate assertions and mutants.

The byte validator does not determine whether the recording process is alive or whether visible bytes have been synced. The live publisher requires the writer's actual sync completion in addition to reader usability.

## Observational limits are settled

Matching setting samples cannot reveal an off/on cycle entirely between reads. Counters cannot reveal hooks that never reached a counted path. Removing a complete suffix is indistinguishable from an earlier snapshot.

Unavailable missing-wake evidence conservatively stops future split advancement under R10; it does not make delivery evidence unclean. Baseline comparisons remain immutable, including when pre-recording missing-wake baselines are nonzero.

## Independent answers and claim evidence remain outstanding

The r2 scenarios, properties and mutants are supplied for independent answer writing and subsequent implementation validation. No r2 expected-answer comparison, reader execution or mutant catch is claimed here.

Every CLAIMS.tsv row remains NOT_RUN. The replay figures in REVISION-r2.md are attributed historical research with stated limits, not r2 test results.

## Next increment

pure-asof-v1 will define derived finished streams, per-lifetime horizons, pending work, retroactive semantic evidence, windows and labels.

This bundle returns evidence boundaries and record membership only. It does not compute waits, accounting or in-flight estimates.
