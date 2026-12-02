# Revision r2

Refs #1007.

This bundle contains the complete revised contract, the 75 retained r1 scenarios, 10 renumbered challenge scenarios, and 10 additional scenarios. Scenarios contain inputs only. Claims remain NOT_RUN.

Work was source inspection and writing under the supplied research-only brief. The supplied brief states that the lead already passed its exact-content brief check. No gate, build, SSH operation, raw-stream replay or implementation test is claimed here.

Source abbreviations are defined in CONTRACT.md.

## Finding-by-finding disposition

1. **Adopted.** R13 now uses the nearest positive-sequence predecessor after skipping only hooks 1/2/5/6. A retry-following latch attaches to the call that retry annotated without word or ownership substitution. If no such call exists, its nonzero point has `no_kernel_wait=false`, `retry_without_observed_call`, and retry provenance. Corrected C21/M21; added 76/77 and 86/87. Evidence: `D:7`; `B:459–482`; `K/j20/declared.py:95–104`; saved `orphan30-classes.txt:1–2`.

2. **Adopted with the lead's symmetric qualification.** R19 states the recorder invariant and marks both call and fragment ownership unknown on overlap. Call endpoints/durations remain recorded evidence; store duration is withheld. R27 and OPEN-POINTS 4 replace the false visibility claim with the actual missing-call/over-long-store limit. Scenarios 49/50 remain as explicit nonconformant-input witnesses; their descriptions state only record contents. Evidence: `B:369`, `B:407`, `B:232–233`, `B:256`, `B:489`, `B:506`.

3. **Adopted.** R07 retains syscall 232 for kinds 20/53 even without matched failure provenance, and infers epoll/232 from known non-class-10 kind 66 without flag 4. Class-10 uncertainty remains. M32 changed; scenario 92 added. Evidence: `B:371–397`, `B:409–424`; SC section 5.1.

4. **Preserved.** The checked A/D/E meanings remain: 53/54 have neither duration nor return upper bound; 66 has an unknown end and recorded bound; the exact narrow triple remains; 62/63 create no wait; exit reads and flag 512 retain their distinct meanings. They are now also explicit in the all-fields table. Evidence: `K/j10/LAYOUT.txt:5–21`, `K/j15/LAYOUT.txt:4–9`, `B:390–397`, `B:437–444`, `K/j20/declared.py:15–30`.

5. **Adopted.** R05 now defines duration as recorded interval evidence and states the ownership prerequisite beside the schema. Overlapping unknown-owned calls keep their recorded durations. Scenario 67/M67 distinguishes duration preservation from owned time.

6. **Adopted with a stricter anchor condition.** R15 permits an observed first-store start from exact earlier known-word evidence, lists every relevant read kind and its actual read stamp, and excludes loss/unknown/refusal evidence. It requires the latest earlier read to differ, rather than accepting any historical different word. A later same-word read would otherwise defeat the asserted transition; scenario 91 separates that case. Sources: entry reads `B:371–378`, `B:409–424`; exit reads `B:390–397`, `B:437–444`; latch `B:482`; witness `B:522–523`; retained words `B:232–233`; stream meanings SC sections 5.1/5.3. Scenarios 76,89,90,91 exercise recovery and withholding. OPEN-POINTS 1 includes the saved figures and labels 2,398 as candidates, because `fable-scratch/first_store_anchor.py` tests any earlier different word rather than r2's full conditions. The first-evidence case stays fail-closed, with one labelled owner-switch sentence.

7. **Adopted.** R17/table column X gives a trailing store at exit an unknown end bounded by kind-50 `ts`, with `terminated`; no completed duration or synthetic call. Scenario 47/M47 updated. Decision C's hot-site scope is distinguished using `H:99–108`, `H:222–224`; process-exit bounding agrees with `K/j10/LAYOUT.txt:8–10`.

8. **Adopted after emitter inspection.** R18 accepts flag-64 stores inside address loss because `B:502–512` obtains their word from the site table without a memory read. After-store records there remain raw-only: `B:323` returns before a memory read when the pointer is absent, and `B:491–498` emits only on success. Scenario 52 is retained as a synthetic after-store contradiction; 80 preserves challenge f05; 93 separately exercises exact zero followed by a timed on-store fragment inside the extent.

9. **Adopted.** R12 explicitly resets armed state after every kind 20, whether it joins or not. Scenario 78/M78 preserves challenge f03.

10. **Adopted.** R14 clears pending/armed at the recognised kind 66, consumes its two markers, and leaves state clear. Scenario 79/M79 preserves challenge f04.

11. **Adopted.** Table column Z explicitly uses ownership none without conflict, unknown with conflict. All other fields are explicit. Scenario 75/M75 distinguishes the former ambiguity.

12. **Adopted.** R05 supplies one table covering all 20 fields for ten observation variants. Kinds 53/54 have explicit word status. Store exit, stop, loss and stop-before-observation variants have explicit identity, family, source, note and ownership rules. No output fields rely on omission defaults.

13. **Adopted.** Removed the general provenance heuristic. R06–R14 enumerate call/failure/marker sources; R15–R18 enumerate fragment, anchor, close, barrier and exit sources; R19–R20 enumerate conflict sources without recursive copying. Ambiguous failures add no matched-failure sequences. Post-loss fragments do not inherit prior barriers. Scenarios 33,49,51,71,89,95 and their mutants cover these distinctions.

14. **Adopted.** Preserved-only evidence is called “raw-only.” `kind:"diagnostic"` names reconstructed store observations only. R05 specifies ascending ASCII note order; R11 fixes episode meaning separately from sources.

15. **Adopted correction.** R21/R22 enumerate every accepted kind, including kind 2's narrowly added first-store-anchor use. Scenario 51 already coalesces a hook-4 failure and kind-61 barrier at stamp 20; this is no longer listed as unexercised. Its mutant now checks retention of both barrier sequences.

16. **Adopted.** OPEN-POINTS 1–8 are rewritten around the settled rules and remaining evidence limits. Only the optional first-evidence start policy is reserved for an owner decision. Points 2–8 require no owner action. Points 1 and 4 include the requested measured figures and their scope.

17. **Adopted.** R04/R25 and TASK.md remove raw/run copies from answers. Authors write status, lifetime identity and wait observations. The integration harness checks original-stream pass-through by identity and nonmutation outside answer JSON. C96/M96 names this separate assertion.

18. **Adopted.** Challenge f01–f08c map in order to scenarios 76–85. Additional cases 86/87 cover unequal and zero latch values after kind-20 retry; 88 covers a store at loss start. Scenario 81 tests touching support, 82 tests store state across PID reuse, and 83–85 test clearing/transparency between retry and the next call. Additional 89–95 exercise new first-store rules, family inference, on-store recovery, repeated retry and one-failure/two-outcome ambiguity.

19. **Adopted according to the lead's override, rather than deleting descriptions.** Every scenario retains `id` and `description`; descriptions are neutral statements of input contents, not expected outcomes or validator verdicts. The lead explicitly required retained neutral descriptions in `REVISION-REQUEST.md`, LEAD'S RULING item (6). Existing filenames/ids are retained for stable references, but R25 and TASK.md exclude them from execution inputs.

## Challenge-scenario mapping

- f01 → 76-retry-latch-at-lifetime-start
- f02 → 77-unknown-word-call-retry-latch
- f03 → 78-nonjoining-call-then-latch
- f04 → 79-triple-inside-armed-episode
- f05 → 80-on-store-inside-address-loss
- f06 → 81-call-bound-touches-store-start
- f07 → 82-pid-reuse-store-state
- f08a → 83-retry-latch-read-failure-next-call
- f08b → 84-retry-entry-failure-exit-word-next-call
- f08c → 85-retry-zero-store-next-call

The challenge records and writer inputs are preserved; ids/descriptions are replaced.

## Evidence interpretation

Saved `measure-all.txt` contains 86 per-stream summaries. Summing their printed counters gives 4,238,965 stores, 2,861 sequenced lifetimes, 2,567 first nonzero stores and 2,119,416 zero-closed fragments. The saved first-store report gives 2,398 earlier-different-word candidates and 169 seq-1 stores. The saved overlap report gives 27,859,715 supports and 2,119,416 fragments; its script prints only nonzero counters, and prints no overlap or touching count.

These are reported measurements from the supplied research files, not implementation passes. This revision does not promote CLAIMS.tsv status.

## Known unexercised rules

The rule families R01–R27 have witnesses, but these narrower branches do not yet have separating scenario assertions:

- First-store anchors specifically supplied by known kind 22, kind 63, or retained kind 53/54/66; 89 exercises entry/exit kind 20, kind 62, kind 32 and kind 2.
- A separating first-store case with evidence between call entry and exit that catches using `ts` instead of `end` for an exit-read word. M89 lists this required variant but it cannot yet be counted as caught.
- First-store anchor rejection specifically from flag 512, kind 67, hook-5 failure, or an implicit flag-128 entry failure with missing kind 60.
- Equal-stamp contradictory first-store read candidates, and the strict anchor/extent-end equality boundary.
- A new first-store read strictly after a loss interval restoring eligibility.
- R13 attachment with a pending kind-20 call whose ownership is unknown; 77 exercises unknown word, while 21 exercises a rejected bounded triple.
- Skipped hook-2/5/6 failures specifically between retry and latch; 84 exercises hook-1 transparency before the next call.
- A retry followed by an unknown-word kind 53.
- Overlapping loss extents with active store fragments or calls. Scenario 53 contains overlapping extents but no active fragment or call to qualify.
- Store/call conflict caused specifically by raw kinds 62/63 or 53/54.
- A completed zero-length call inside a store fragment.
- Flag-64 stores inside a kind-61 interval, and simultaneous store/address-loss intervals where kind 61 takes precedence.
- Store conflict specifically on the stop-before-observation variant.
- Natural read-error codes other than -14.
- Exhaustive uint64 boundary arithmetic.
- Identity/nonmutation is specified by M96 but requires integration-harness execution; answer JSON alone cannot prove it.
- The alternative owner-switch sentence is inactive and has no current expected-answer mode.
- Undetectable same-number double loss, transient tracing-off loss and the unprobed direct-zero history cannot have a positive detection witness from identical input bytes.

These gaps do not permit implementation shortcuts or passing claim statuses.
