# sites-v1 revision r5

Refs #1007.

## Owner decisions

CONTROLLING SCOPE DECISION: #1007 comment 7374098306 "Sites guarantee wording: (a) — follow my_wait_event_info and every typed PGPROC access (including loops and memset-style startup calls), print the explicit no-stray/type-punned-write assumption with its count, and back it with the runtime watchpoint check per kernel (if virtualized gate boxes lack debug registers, run the watchpoint check on the dedicated qualification box)."

CONTROLLING SCOPE DECISION: #1007 comment 7377008483 "sites-v1 r5 is thorough, so keep it strictly time-boxed to the lead's planned scope (one limited-round contract revision + one implementer round + the watchpoint run), and make sure it doesn't turn daily minor-release site-table updates (<24 h CI) into a heavy manual process."

CONTROLLING SCOPE DECISION: #1007 comment 7377008483 "(a) — Approved: carry the three additional printed premises (array bounds, stack frame, declared lifecycle) alongside A1, each printed with its exact count and corroborated by the watchpoint check as drafted. Proceed with sites-v1 r5 (using the limited answer round as with as-of), and keep it bounded so sites doesn't grow into a bottleneck on the core MVP path or break the automated <24 h minor-release table workflow."

Source: https://github.com/DmitryNFomin/pg_wait_tracer/issues/1007#issuecomment-7374098306
Source: https://github.com/DmitryNFomin/pg_wait_tracer/issues/1007#issuecomment-7377008483

These quotations were checked against live comments during completion authoring. They authorize the bounded work, not a claim that its checks have passed.

## Changes

r5 adds an exhaustive executable write/transfer census, offset-preserving typed roots, complete loop/string/bulk extents, explicit residual-location reconciliation, counted A1/A2/frame/A3 premises and independent runtime corroboration.

It fixes the census denominator, transfer/stack/dispatch membership, direct-writer refusal applicability, role/source projection, fixed-address disjointness, assumption/unrelated/call sidecar membership and unknown-rooted-call obligations.

A stored rooted pointer is classified by the store's destination and retained as a counted ROOT_COPIES_STORED dependency of A1. A later untracked untyped reload is covered only by A1's exclusion of protected writes through untracked addresses. Known-root propagation failures remain blocking.

Lifecycle and residual-location records use versioned source keys. Declaration matching uses write-statement and anchor hashes, not whole-function hashes. W compares source/effect sets, excluding machine addresses, multiplicity and unrelated/assumed/frame counts. Reuse preserves printed premises and does not describe old samples as observations of a new binary.

## Limited round

Retain the original 46 scenario files. Add ten files containing 52 evaluations, for 56 files and 157 evaluations overall. Keep numbering gaps 55 and 56.

Each of two isolated writers answers exactly the 59 keys in oracle-v1/PERMITTED-r5.tsv. Seven are selected r4 evaluations; the remaining 98 original objects retain their serialized value bytes. Compare complete objects and key sets, then the independent reference. A semantic effect outside the allowlist or unresolved disagreement stops the limited round.

The answer packet contains only the twenty files listed in TASK-r5.md and its self-excluding hash manifest. This revision note is not an answer input.

## Deferred runtime cases

The ten watchpoint cases are mapped observations, unseen writer, same-value control, observation gap, dedicated-box run, unavailable registers, startup learning, pointer-stream gap, ambiguous REP sample and absent declared-site exercise.

The three external-code cases are external inline writer, library writer with CALL-chain evidence and library writer reached through a tail transfer.

They are excluded from this independent-answer corpus. The single implementer round owns the offline watchpoint verifier, collection script and synthetic tests covering all thirteen cases. The Linux watchpoint run owns collection and execution of that harness. Static completion never substitutes for runtime qualification.

M109, M110, M116 and M119, and M108's runtime alternative, belong to that runtime unit. No deferred alternative is marked passing here.

The first real reuse certificate requires both a completed watchpoint run and a second matching minor build. It is not a Done condition of the first implementer round.

## Artifact placement

The normative content of Amendment A is incorporated into CONTRACT.md and PREMISES-r5.md. Amendment B's scope and deferral decisions are recorded here and in the isolated task.

AMENDMENT-A-r5.md, AMENDMENT-B-r5.md, REVISION-r5-source.md and UNITS-r5.md are excluded from the repository landing and answer packet. Keep the historical authoring documents and final UNITS-r5.md in the external dispatch/evidence archive. Do not place copies under contracts/sites-v1/.

No product result, expected answer, runtime pass or acquired source-package hash is supplied by this revision note.
