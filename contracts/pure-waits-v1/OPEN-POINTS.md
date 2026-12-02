# Open points and evidence limits

Revision r2. Refs #1007.

The reconstruction choices below are settled for this revision. Remaining physical ambiguity is represented explicitly. Only point 1's optional alternative requires a future owner decision.

Measurements below are the challenger's saved measurements, not fresh qualification results. Their scripts are unreviewed research tools. They cover 86 retained k22 streams under `K/j15/evidence` and `K/j19/evidence`, including repeat attempts and retained mutant/control recordings, not 86 independent production runs.

Here `K` has the meaning defined in CONTRACT.md.

## 1. First nonzero store

The saved census reports:

- 2,861 sequenced lifetimes.
- 2,567 lifetimes with stores.
- All 2,567 first stores were nonzero.
- 4,238,965 store records.
- 2,119,416 fragments closed by zero.
- Zero observed redundant same-word nonzero stores and zero fragments closed by a changed nonzero word.
- Under r1, 2,567 starts were withheld, including 52 of 125 fragments in j19 `qualified-R1-sel.b` and 56 of 260,808 in j19 `qualified-R0-tpcb.b`.
- 2,398 first-store lifetimes had some earlier sequenced record carrying a different known word.
- 169 had no earlier word read; their store was sequence 1.

Sources: `tests/results/pure-mvp/u1b/fable-scratch/measure-all.txt`; `first-store-anchor.txt:1–4`; the challenge's finding 6. Summing the saved per-stream summaries gives the totals above. No raw-stream measurement was rerun for this revision.

The 2,398 figure is a candidate count, not a measured r2 recovery count. `first_store_anchor.py` searches for any earlier different word and does not implement r2's latest-read, exact-read-stamp and barrier conditions.

R15 adopts recovery when an earlier exact memory read proves a transition under the store-coverage assumption. It rejects a stale different-word anchor if a newer read already contains the store's word, or if loss/unknown evidence intervenes.

For the first-evidence case, two histories still fit:

1. The store starts a new wait.
2. It repeats a word whose wait started before observation.

Current policy: unknown start and no duration. The only future owner switch is the labelled sentence in R15. Replacing it with the supplied alternative reports a start at that store and declares possible lateness for same-word re-stores. No other rule or schema field changes.

The absence of redundant stores in this sample does not prove that the alternative is universally exact.

## 2. Trailing store at exit

Exit bounds the unknown end. R17 therefore emits a store diagnostic with `end_upper=exit_stamp`, `end_status=unobserved_bounded`, and notes `terminated` and `trailing_store_at_exit`.

The two unresolved physical readings are an active store-owned wait at exit and a wait whose end was not observed earlier. Neither supplies an observed end or duration.

This is not evidence that decision C occurred. Hot sites relevant to C have no store probe in the frozen route. Zero trailing store fragments were reported in the saved census.

## 3. Missing or ambiguous failure provenance

An exceptional outcome can pass upstream grammar without a unique failure relation. R07 retains its word/timing evidence and records missing or ambiguous provenance.

Kind 20/53 still proves epoll syscall 232. File outcomes generally cannot identify their precise opcode without the failure payload. Kind 66 follows its narrower family rules.

This is a deterministic projection choice, not an owner decision or a new stream-invalid condition.

## 4. Store/call overlap and the direct-zero limit

The saved exact-overlap analysis reports:

- 27,859,715 call supports.
- 2,119,416 store fragments.
- Zero overlapping call supports.
- Zero call ends touching a fragment start in those saved streams.

Source: `tests/results/pure-mvp/u1b/fable-scratch/overlap-exact.txt:1–2`, interpreted with `overlap_exact.py`, which prints nonzero counter entries only. These figures are saved research measurements, not a new execution or proof of universal absence.

Source inspection explains the invariant: known store ownership suppresses kernel-call output (`B:369`, `B:407`); store probes first close retained calls at the probe stamp (`B:232–233`, `B:256`, `B:489`, `B:506`).

R19 treats overlap as nonconformant input and makes both sides' ownership unknown. Scenarios 49/50 exercise this response. They are not two possible physical interpretations of a conformant recorder output.

The unprobed direct zero instead leaves stale store ownership, suppresses the subsequent call, and can produce an over-long store-timed wait with store ownership. The stream cannot reveal that missing transition. R27 states this limit; it does not claim overlap makes it visible.

## 5. Class-10 kind-66 family

Without flag 4 or uniquely matched failure evidence, a class-10 kind-66 word can come from epoll or a file call. R07 reports unknown family and null syscall.

A known non-class-10 kind-66 word proves epoll because the file-entry filter retains only class 10 (`B:373`, `B:412`). This part is no longer open.

## 6. Retry episodes with unknown words

Two call outcomes with unknown words need not be the same PostgreSQL wait. R12 therefore requires known equal words and kernel ownership to join ordinary call episodes.

That restriction does not apply to attaching a latch completion to the call already annotated by the immediately preceding retry. R13 attaches without changing the call word. When no such call was observed, the point explicitly has `no_kernel_wait=false`.

The saved orphan-marker analysis classified 48 such retry/latch patterns: 40 recognised bounded triples and 8 lifetime-start retry/latch patterns. Source: `tests/results/pure-mvp/u1b/fable-scratch/orphan30-classes.txt:1–2`.

## 7. Same-number double loss

Identical stream bytes can represent one call or an undetected recorder association spanning a lost exit and same-number lost entry. Reconstruction cannot distinguish those histories. Scenarios 02/61 deliberately have identical execution inputs.

## 8. Threads and continuous delivery

Thread-hit counters do not identify waits. Equal endpoint tracing settings do not prove uninterrupted hook delivery. Neither permits reconstruction of missing populations.

These are retained limits, not unresolved schema questions.
