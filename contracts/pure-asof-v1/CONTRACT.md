# pure-asof-v1

Revision r4. Refs #1007.

This contract defines checkpoint-relative figures and observations. It changes neither the recorder, storage format, nor its four upstream contracts. All executable r4 claims remain NOT_RUN.

The owner's 2026-12-02 decision controls: withdraw contradicted live certificates and stop live certification immediately; after an accepted whole-recording finish, return the full finished result with a prominent warning identifying the contradicted checkpoint. The completion request's O01–O05 rulings remain applicable except where explicitly superseded here.

| Alias | Supplied filename | Fixed source |
|---|---|---|
| S | STREAM-CONTRACT.md | pure-stream-v1 r3, `origin/master:contracts/pure-stream-v1/CONTRACT.md` |
| W | WAITS-CONTRACT.md | pure-waits-v1 r2, `origin/master:contracts/pure-waits-v1/CONTRACT.md` |
| A | ACCOUNTING-CONTRACT.md | pure-accounting-v1 r2, `tests/results/pure-mvp/u1c/bundle-r2/CONTRACT.md` |
| K | CHECKPOINT-CONTRACT.md | pure-checkpoint-v1 r4, `tests/results/pure-mvp/u1d/ckpt/bundle-r4/CONTRACT.md` |

“Final” means finalized recorded evidence, not complete physical population coverage or exact scheduler timing.

## R01 — Input and selectors

Input consists of one immutable container snapshot; its accepted header, descriptor, ordered accepted blocks and accepted FINAL evidence; the corresponding complete K result; a selector; query windows; harness indices; and optional `source_disposition`.

Evidence and K result must describe the same bytes. Mismatched runtime objects are outside the interface domain. Evaluation is a pure function of the supplied inputs, without retained state, clock reads, process probes or hidden checkpoint caches.

`source_disposition` is exactly `live`, `closed` or `unknown`. Omission means `unknown`.

A concrete selector is:

- A positive checkpoint attempt ordinal naming an accepted CLEAN frame, including a subsequently invalidated or semantically defective CLEAN.
- `finished`.
- Null, denoting that no result has been selected.

Attempt ordinals are K's one-based physical ordinals: CLEAN and FAILED both count. Selecting a FAILED frame or a nonexistent ordinal is outside the runtime domain.

Historical selectors use all contradictions known in the supplied snapshot. They do not consume later records as part of the selected cut. To reproduce an earlier reader's knowledge, supply the earlier snapshot.

The convenience selector `current` resolves before query-window validation:

1. Select `finished` if its window-independent status under R03 is FINISHED_OK, including when it carries LIVE_CHECKPOINT_CONTRADICTED.
2. Otherwise select the greatest attempt ordinal whose window-independent status is OK.
3. Otherwise resolve to null.

The resolved concrete selector is used in outputs and keys. No literal `current` key is emitted. `current_checkpoint` records this resolution in every observation object.

An accepted whole-recording finish takes priority even when a live checkpoint was contradicted. Its warning does not cause fallback. Before that acceptance, a failed or incomplete latest attempt never substitutes uncertified tail figures for an earlier successful result.

## R02 — Fixtures, enumeration and canonical keys

A scenario has exactly mandatory `id`, `description`, `container`, `snapshots`, `windows`, and optional `source_disposition`.

- `id` and `description` are strings. Descriptions supply no evidence.
- `container` uses K R19, including its defaults and transformations.
- `snapshots` is a nonempty, strictly increasing array of nonnegative integer original block-prefix counts.
- When `container.blocks` is an array, each snapshot count must be no greater than its length.
- `windows` is a nonempty ordered array of arbitrary JSON values, independently validated under A R03.
- Outer structure violations are harness errors, not numerical answers.

Expand and encode the entire container under K R19, retaining its original header and block-end offsets. Apply duplicate, corruption and truncation in K's order. Snapshot n ends at the original end of block n, or the original header end for n=0, capped at the transformed byte-string length.

K's duplicate operation replaces an equal-length original target block. It inserts no block, changes no original extent and renumbers no snapshot count. Corruption likewise preserves extents; truncation can make a requested snapshot end inside an original block.

For K R19 fixture ring targets, enumerate all preceding process records across preceding DATA blocks in physical record order. Use S's process-kind classification, including kind 65 and unsequenced process kinds. Count them before semantic eligibility or checkpoint-cut filtering; run kinds consume no ring bytes. Assign each process record once, round-robin in descriptor ring order, beginning with the first ring, at 72 bytes per record. These are fixture targets only. This interpretation does not change K or invent runtime ring provenance.

Run K on each immutable snapshot. Enumerate concrete selectors:

1. Every accepted CLEAN frame's attempt ordinal, ascending.
2. Then `finished` if the accepted prefix contains a locally well-formed actual kind 78 or accepted FINAL.
3. If this list is empty, null once.

Emit one window-independent observation object per enumerated `(snapshot_index, selector)`, and one figure object per `(snapshot_index, selector, window_index)`. `current_checkpoint` identifies the current choice without duplicating an enumerated successful selector. If current resolves to null while other selectors exist, that field reports the absence of a current successful result; callers requesting current receive the ordinary null-selector refusal.

Indices are zero-based. Decimal index and ordinal strings have no sign or leading zeros, except zero itself.

Within a scenario:

- Selector token is the ordinal's decimal string, exactly `finished`, or exactly `null`.
- Observation key is `snapshot_index + "/" + selector_token`.
- Evaluation key is `observation_key + "/" + window_index`.

For example, snapshot 0, attempt 3, window 2 has observation key `0/3` and evaluation key `0/3/2`. The first window of a finished evaluation has key `0/finished/0`; a null selection has `0/null/0`. These strings, together with `scenario`, are the canonical identities used by answer files, evaluators and comparisons.

If container expansion is MALFORMED_FIXTURE, use K's initial MALFORMED_FIXTURE result for every requested snapshot; no original byte offsets are needed. Emit exactly one null-selector observation object per requested snapshot and one NO_CHECKPOINT figure object for each of its windows, including invalid windows. Thus S snapshots and Q windows produce S observation objects and S×Q figure objects. Scenario 79 pins this behavior.

The eight original witnesses remain unchanged. Scenario files contain inputs only.

## R03 — Evaluation and status precedence

First establish actual byte facts, K diagnostics and surviving usable K history. Build R04's derived streams, apply R06's history checks, and resolve selectors. Validate each window only after resolving its selector.

The following list is ordered. The first applicable entry wins:

1. Null selector: NO_CHECKPOINT, reason NO_USABLE_CHECKPOINT.
2. An ordinal excluded by K reader invalidation: CERTIFICATE_INVALID with K's selected certificate reason and first affected attempt.
3. An ordinal at or after R06's checkpoint retrospective stop: CERTIFICATE_INVALID, reason RETROACTIVE_EVIDENCE, naming that stopping attempt.
4. An ordinal at or after the first surviving-history R04 eligibility failure: ASOF_INELIGIBLE with that first eligibility reason and attempt.
5. `finished` with actual S INVALID: FINISHED_INVALID with S's selected reason.
6. `finished` with actual S VALID but failing R04's as-of point-pair admission guard: FINISHED_INVALID, reason FIELD_COMBINATION.
7. A figure object's invalid window: INVALID_WINDOW, reason INVALID_WINDOW.
8. An ordinal selector: OK.
9. `finished`: FINISHED_OK.

Observation objects omit step 7 because they have no window.

For `finished`, a combined K/R06 certificate diagnostic is not a refusal. Every reader-assigned K reason and RETROACTIVE_EVIDENCE follows this rule. An accepted finished result uses all accepted actual DATA and actual final writer evidence under O6, retains the certificate diagnostics, and carries O7's closed warning. It does not repair or reopen any historical checkpoint certificate.

The finished acceptance prerequisite is actual S VALID with actual accepted FINAL writer evidence and the as-of admission guard. Do not additionally require K R15's stronger “successful finished container” condition of no reader certificate invalidation. K's own result and that definition remain unchanged.

CHECKPOINT_UNUSABLE is removed. K R11 makes a CLEAN after persistent failure a CHECKPOINT_EVIDENCE invalidation; other excluded accepted CLEAN claims also have K's explicit reader invalidation. FAILED frames are not selectable.

An earlier selector may remain OK while later certification or actual finishing fails. Diagnostics still describe the whole supplied snapshot. Refused concrete selectors never silently fall back; only `current` performs the explicit selection in R01.

Before an accepted finish, contradictions retain r2 behavior: withdraw the affected checkpoint and later claims immediately, retain only earlier surviving OK selectors, and do not resume live certification. Terminal presence, caller disposition or a warning cannot substitute for accepted final writer evidence.

R11 gives null boundaries and no figures for every refusal, including INVALID_WINDOW. A successful finished result has null `reason` and `refusal_checkpoint`; the historical failure belongs in its diagnostic and warning fields.

## R04 — Derived stream and eligibility

For a usable checkpoint C with stamp Wc and frame-start offset B:

- Select process records whose complete bytes precede B and whose observation stamp is strictly less than Wc.
- Select run records whose complete bytes precede B.
- Observation stamp is `end` for kinds 20,22,53,54,61,62,63,66,68 and `ts` for other process kinds.
- Merge selected records in increasing global DATA-record ordinal.

Make exactly these internal substitutions:

1. Remove selected actual kind-73 records and append one kind 73 with flags 16 and every other field zero.
2. Append one kind 78 with flags 16, `ts=end=pre1=Wc`, and every other field zero.
3. Supply `writer_close_status=OK`, `writer_write_errors=0`.

No other selected record is deleted or rewritten. Retain actual terminals and stop-dependent records even if synthetic closure makes the derived stream invalid.

Run S unchanged. On INVALID, retain its reason as ASOF_INELIGIBLE; do not calculate partial W/A figures.

This as-of interface additionally requires equality of the duplicated point-pair halves: `pre0=pre1` and `slp0=slp1` for kinds 1,30,31,32,50,67 and kind 68 with reason 1 or 2. Check the records in the selected derived stream, or all accepted actual DATA for finished selection. If S returned VALID despite unequal halves, refuse this as-of projection with FIELD_COMBINATION: ASOF_INELIGIBLE for a checkpoint, FINISHED_INVALID for finished selection. Do not choose one half, average the halves, manufacture two snapshots, or publish unaffected-looking partial figures.

This is an as-of admission guard implementing the fail-closed reading of S's point-pair requirement. It does not change S/K outputs, their reason priorities or their implementations. When S itself is INVALID, its selected refusal takes precedence. Actual `stream_status` and `stream_reason` continue to report K's actual S result.

Eligibility is S VALID plus this guard. K usability itself remains unchanged.

The zero missing-wake record permits candidate A scheduler calculations; K's split cursor controls their publication. It is not an observed counter. Likewise, synthetic terminal and writer inputs assert no actual stop or successful close.

The unconditional theorem is only:

> A K-usable checkpoint whose exact derived stream is S VALID and passes the as-of admission guard supplies an admitted projection to W and A.

For K's prescribed writer schedule, no derived refusal is expected: K R08 performs the applicable S checks, and K R14 step 1 stops checkpoint attempts before stop-phase DATA. Introducing the synthetic terminal can otherwise expose stop-dependent FIELD_COMBINATION or TERMINAL_DUPLICATE; scenarios 01, 02 and 80 exercise these cases. This protocol argument is not evidence that a production checkpoint-integrated writer has been qualified.

## R05 — Lifetimes, horizons and closure

Use S identities unchanged. Lifetime assignment uses raw `ts`, not the observation stamp used for sequencing and cut membership. For a pid, the lifetime index is the number of its exit stamps strictly below `ts`, subject to S's ambiguity rules. A span starting before an exit and ending after it belongs to the ending lifetime and fails S's LIFETIME_STRUCTURE check; do not move it to the successor lifetime to make it admissible.

For each derived lifetime:

- h is the observation stamp of its greatest positive-sequence record, or null without sequenced records.
- b is the earlier of Wc and selected exit, or Wc without exit.
- a is A R05's accounting start.
- With null a the envelope is empty; otherwise it is `[a,b)`.
- Unsequenced kinds 2,40,41,42,64 do not advance h.

A selected exit closes the lifetime. Its sequenced evidence is complete through that exit: occupation, counts, endpoint/duration facts and annotation finality use the exit exception in R08. The last scheduler segment is no longer withheld merely because it ends at h. Missing snapshots, bad arithmetic, loss and the split cursor still restrict publication.

This uses S's final-sequence exit rule together with K's strict delivery rule. Closure does not turn an unknown wait end into an observed return.

Construct W observations, A supports, original loss masks and snapshot sets before overrides. An open-store support is a store-probe observation whose derived end status is unknown_at_stop; its support starts at `observed_at`, even with null start, and ends at b. Same-word stores do not move that beginning.

For this projection, W R15's “lifetime's first kind-1 record” means the first by `(ts,seq)` among all kind-1 records assigned to that lifetime, including raw-only records inside loss intervals. Identify it before store-eligibility filtering. A raw-only first kind-1 record prevents a later eligible store from acquiring the special first-store anchor. Later ordinary zero-to-nonzero transitions remain governed by W. Apply this reading consistently to checkpoint and finished projections without changing W.

An idle, CPU-bound or blocked session may have identical pending evidence until its next sequenced record.

## R06 — Retrospective checks and preservation

Process surviving usable K checkpoints in attempt order. Only eligible, not previously stopped as-of states supply trusted comparisons.

For successive trusted C1 and candidate C2, match lifetimes by retained global process-record ordinals and S identities. For each newly selected process record in a previously present lifetime with non-null h1:

1. Use raw `ts` for the support-start test, including diagnostic and point records.
2. `ts<h1` is RETROACTIVE_EVIDENCE, except a kind 61 whose `ts` equals an already selected kind-60 hook-4 stamp in that lifetime.
3. That exception waives only the support-start test.

Using A R11's snapshot roles, let H be the set of already supplied pairs at h1. If H is nonempty, a newly supplied pair at h1 is retrospective exactly when it is not a member of H. Equality with any member is permitted, including when H already contains conflicting pairs. If H is empty, acquisition of a first pair is not by itself a changed-pair contradiction.

Also perform this finite, window-independent preservation check:

- Compare partition cells on the union of boundaries. Every previously final interval retains its class and numeric named word.
- Every previously final counted observation retains its lifetime, observation identity, category, count stamp and applicable word.
- Every previously final endpoint or duration fact remains present with the same value.
- Every previously published scheduler segment retains its lifetime, boundaries, class, word and endpoint-derived triple.
- A retained record changing lifetime identity fails preservation.

Previously pending open-store occupation is excluded from final-interval comparison. Annotation changes in an unclosed lifetime are excluded. Closed-lifetime annotations must remain equal.

A preservation failure is RETROACTIVE_EVIDENCE even if neither direct test detects it. Scenario 69 is the concrete witness for this backstop.

At the first failing comparison, C2 and later checkpoints become unavailable to this contract. Earlier surviving states remain selectable and use their own cuts.

Determine the witness as follows:

1. A newly selected process record supplies its zero-based global DATA-record ordinal when it fails the support-start test above (subject to the hook-4 exception) or supplies at h1 a pair that is not a member of a nonempty H. These are the two direct tests; nothing else supplies an ordinal.
2. A preservation failure supplies no ordinal.
3. The witness is the lowest ordinal supplied by either direct test across all lifetimes in this comparison, or null when neither direct test fails.
4. A contradiction detected only by preservation remains RETROACTIVE_EVIDENCE with a null witness; simultaneous preservation failure does not erase a direct-test witness.

A non-null R06 witness identifies a record that fails a direct test. A direct-test failure at ordinal 7 together with preservation failure and a lowest newly selected process-record ordinal of 5 therefore selects 7 unless another direct-test failure supplies a lower ordinal. This is deterministic diagnostic selection, not a claim that the selected record alone caused every preservation failure.

The combined certificate diagnostic selects the earliest affected attempt among K reader invalidation and R06. K wins a tie. A final-tail-only contradiction sorts after every attempt. K's own diagnostic selection remains unchanged.

A K semantic fault is associated with its physical attempt ordinal, including a fault on a FAILED frame. Do not infer the responsible ordinal solely from the first element of `invalidated_checkpoints`; that list contains CLEAN claims and can be empty.

At a derived eligibility failure, stop the as-of history: that attempt and later checkpoint selectors return ASOF_INELIGIBLE using its original reason. Do not silently skip it to obtain a new baseline.

If the actual finished stream is admitted, compare the actual finished projection against the last trusted checkpoint, unless an earlier R06 retrospective stop already exists. An eligibility stop does not suppress this final-tail comparison: use the last trusted checkpoint before that stop. Without a trusted checkpoint there is no retrospective comparison.

Use the same direct tests and preservation obligations. Actual tail evidence may resolve pending support. A change to previously finalized values creates RETROACTIVE_EVIDENCE; under r4 it warns on an accepted finish rather than refusing that finish. For scheduler comparison, verify actual endpoint arithmetic before restoration; copying an old triple is not evidence of preservation.

An existing retrospective stop remains the diagnostic even if later actual finish validates. Do not restart the live history or erase its stop. O6 separately establishes whether an individual old scheduler triple can safely be restored against the actual finished evidence.

## R07 — Scheduler cursor

For historical C, reconstruct K R10 through that attempt, applying reader invalidations known in the supplied snapshot. Sc is the greatest surviving split-eligible W at or before C, or null.

K R10 is authoritative:

- An unavailable descriptor missing-wake baseline starts the latch stopped.
- An unavailable current component or one differing from its baseline permanently stops it.
- A locally well-formed positive kind 73 stops it when encountered.
- NOT_COMPLETED and PERSISTENT attempts do not advance the cursor.
- A return to baseline does not reopen the latch.
- Later evidence does not erase an earlier sound cursor value.

K's width checks reject unencodable values. No as-of rule sums missing-wake components into a u64 counter. K's limitation concerning an unobserved native wrap remains.

For finished evaluation, retain the cursor of the last trusted checkpoint. If there is no trusted checkpoint, this cursor is null, including when K has usable checkpoints that fail as-of eligibility. Do not substitute K's last usable cursor. Scenario 80 pins this distinction.

Separately reconstruct the final latch state in physical evidence order, starting with the descriptor baselines. Include the missing-wake samples of every semantically valid CLEAN and FAILED attempt, both NOT_COMPLETED and PERSISTENT, and every accepted locally well-formed positive kind-73 record anywhere in accepted DATA. Do not stop this reconstruction merely because as-of history stopped. Ignore semantically invalid checkpoint bodies as sample evidence, as K requires; they cannot reopen the latch. A final zero counter cannot reopen it either.

## R08 — Closed numbered override list

These seven items are the only semantic changes or additions to the admitted S/W/A projection. R04's admission guard and R02/R05's explicit upstream interpretations apply before this list.

### O1 — Pending partition

Replace coverage end-kind stop with checkpoint; preserve exit.

Add h, when inside the envelope, to A's segmentation boundaries. Open-store support boundaries also belong to segmentation. There are no base_start_ns or base_end_ns fields and no snapshots are invented at h.

For each segment apply the first matching rule:

1. Original A loss mask: uncovered.
2. Open-store support: pending, cause OPEN_STORE_FRAGMENT.
3. Unclosed lifetime with null h, or segment in `[h,b)`: pending, cause NO_RECORD_SINCE_H.
4. Otherwise retain A's class, word and selected uncertainty cause.

For open-store pending, the segment word is the common numeric word of all covering open-store supports, or null if they disagree. NO_RECORD_SINCE_H has null word.

For an unclosed lifetime, a segment is final exactly when it is not pending, h is non-null and its end is at most h. A loss-masked tail after h remains uncovered but nonfinal. For a selected exited lifetime, every envelope segment is final.

Recompute row occupation and final occupation from these segments. Pending is support occupation, never completed-wait duration. Outside-wait has no intersection with `[h,b)`.

### O2 — Scheduler figures

Recompute A R14 candidate reasons and endpoint arithmetic on the segmentation containing h, using the synthetic counter. For A's class-dependent reasons retain the underlying A class before O1's pending replacement.

A segment carries every applicable A reason for both of its evidence endpoints, including SNAPSHOT_CONFLICT at its start stamp. A missing end pair does not suppress a conflicting start pair, and pending replacement does not suppress either reason. A conflicted endpoint is not missing. Evaluate arithmetic reasons only when both endpoint pairs are unique, as A requires. Accumulate all other applicable reasons without short-circuiting.

Add every applicable reason:

- ASOF_PENDING: public segment class is pending.
- ASOF_HORIZON: the lifetime is unclosed and h is null or segment end is at or after h.
- ASOF_SPLIT_NOT_CHECKED: Sc is null or segment end is at or after Sc.

An exited lifetime has no ASOF_HORIZON reason. It still requires segment end strictly before Sc.

A triple is published exactly when the reason set is empty. Query clipping retains A's WINDOW_CUT rule: a positive partial segment never receives an interpolated triple.

Recompute row and total scheduler objects using A R15. Empty occupation produces empty-set zeros; positive occupation with no split produces null measured components.

Making h a segmentation boundary changes no previously publishable figure: an original segment containing an interior h was already ineligible by the horizon rule; its newly created piece ending at h remains ineligible. Segments ending strictly before h are unchanged. The missing-snapshot and reason descriptions of withheld pieces may change.

### O3 — Window-independent observations and facts

Emit observations only in the observation object for the selector.

Project W observations under R11. At a checkpoint, replace W open_at_stop by pending_at_checkpoint, end status unknown_at_checkpoint, preserving start evidence and word and retaining null end and duration. Remove only its synthetic `may_still_be_open` note.

For an unclosed checkpoint lifetime:

- A non-null endpoint fact is FINAL exactly when its stamp is strictly below h; otherwise PENDING.
- A non-null completed duration is FINAL exactly when both observed endpoints are strictly below h; otherwise PENDING.
- Null facts are UNAVAILABLE.
- `annotation_state` is PENDING for the lifetime; episode, sources and notes remain provisional.

For a selected exited lifetime, every non-null fact through exit and its annotation state are FINAL. Unknown facts remain UNAVAILABLE.

Annotation state is stored once per observation lifetime, not repeated in each annotation. ANNOTATION_PENDING is an annotation-only pending cause and allocates no occupation.

### O4 — Counts

Use A R17–R21's candidates, original supports, qualifications and count stamps.

- `observed` includes candidates selected by the query, excluding synthetic-stop open_at_stop contributions.
- In an unclosed checkpoint lifetime, `final` includes those candidates only when the prescribed count stamp is strictly below h.
- In an exited checkpoint lifetime, candidates through exit are final, including those stamped exactly at exit.
- Named-row counts use the same filters.
- Pending states create neither completed counts nor open_at_stop counts.

All counts describe recorded observations; physical population totals remain uncertified. Constant `basis`, `population_totals` and population `reason` fields are omitted from this projection.

### O5 — Cross-lifetime totals

Sum class-row occupation, final occupation and count objects once across lifetime identities.

Checkpoint totals always have state SO_FAR, including when all visible lifetimes have exited. A later first span may add another lifetime and historical content.

Never sum outside_envelope_ns or query-coordinate lengths across lifetimes.

### O6 — Actual finish

For `finished`, concatenate all accepted DATA records unchanged. Use actual accepted FINAL writer inputs, or UNKNOWN/null without FINAL. Run S unchanged, apply the R04 admission guard, then run W and A using R05's interpretation.

On FINISHED_OK, with or without a checkpoint warning:

- Return the full projection of the actual recording for the requested windows; do not cut it at a checkpoint or discard evidence that contradicted a checkpoint.
- Use actual T and A envelopes and ordinary A segmentation.
- Do not apply pending replacement.
- All recorded partition cells, count candidates and non-null endpoint/duration facts are final.
- Actual open_at_stop remains open_at_stop with null end and duration.
- Its disposition count remains distinct from completed waits.
- Every observation lifetime has annotation_state FINAL.
- Totals have state FINISHED_RECORDED.
- Retain whole-snapshot diagnostics and apply O7's warning.

“Full” preserves ordinary uncertainty, missing evidence and scheduler restrictions. It does not manufacture unavailable measurements or certify physical population totals.

For scheduler figures:

1. Begin with ordinary finished A segment results, including all applicable endpoint reasons.
2. Consider matching triples publishable at earlier trusted checkpoints. A source must survive K invalidation and precede any as-of history stop. Establish preservation for the individual candidate against actual finished evidence: retained lifetime identity, exact segment boundaries, class and word must match; actual endpoint pairs must be unique and yield the same nonnegative triple. A missing, conflicting or arithmetically invalid actual pair cannot be repaired by copying an old triple.
3. Restore only candidates satisfying that comparison. Perform it even when an earlier R06 stop prevented the general final-tail comparison. A contradiction elsewhere is neither proof of this segment's preservation nor a blanket permission to copy old figures.
4. Restoration is independent of requested windows: a segment qualifies if its complete evidence segment could have been published. A clipped current query still adds WINDOW_CUT and publishes no partial triple.
5. On other segments use ordinary A results, unless this container contains checkpoint attempts and K's final split latch is stopped; then add ASOF_SPLIT_NOT_CHECKED and withhold the triple.
6. Unrestored segments retain ordinary A reasons for absent, multiple or positive actual missing-wake evidence.
7. A complete restored segment uses its independently preserved certified triple and no superseded run-wide missing-wake reasons.

“Contains checkpoint attempts” means at least one accepted CLEAN or FAILED frame, including a semantically defective frame and a container containing only FAILED frames. Rejected framing does not count. Use R07's final latch; do not infer an open latch from the absence of a trusted checkpoint.

A raw finished recording with no accepted checkpoint attempts uses ordinary A scheduler policy exactly.

“Complete by the tail” means reconstruct from the actual cut plus actual remaining evidence, validate actual finish, resolve pending supports and annotations and apply O6. It is not arithmetic addition of `[Wc,T)` totals: a returned call can reach into an older pending window and must count once.

A warned finish may replace values previously shown live. The warning records that the live guarantee failed; it is not a reason to force the finished result to equal those values.

### O7 — Evidence labels and contradicted-checkpoint warning

Expose actual terminal presence and accepted FINAL presence independently of synthetic calculations.

Choose exactly one recording label in this order:

1. FINAL present: RECORDING_COMPLETE if actual S is VALID; otherwise RECORDING_FAILED. This includes FINAL without terminal, independently of source disposition.
2. Terminal present without FINAL: FINAL_WRITER_EVIDENCE_NOT_PRESENT.
3. Neither present: PENDING_TAIL for live, ENDED_WITHOUT_TERMINAL for closed, TERMINAL_EVIDENCE_NOT_PRESENT for unknown.

Source disposition affects only its own field and the label selected by item 3. It changes no figure, status, cursor, selection or diagnostic.

An O object whose status is FINISHED_OK and whose combined certificate diagnostic is non-null additionally carries:

- The label LIVE_CHECKPOINT_CONTRADICTED.
- Exactly one `live_checkpoint_warning` object, defined below.

Other O objects omit this field entirely; they do not carry a null placeholder. Q objects never contain the payload. A successful finished Q referring to that O carries the same warning label and obtains its payload through `observation_key`. This conditional extension leaves unaffected r2 objects unchanged.

Select the warning's checkpoint deterministically:

1. If the combined diagnostic has a responsible attempt ordinal, use that physical ordinal. This is the first affected checkpoint under R06/K precedence, not the latest attempt, current selector or witness-record ordinal.
2. For a final-tail-only RETROACTIVE_EVIDENCE diagnostic, whose `certificate_checkpoint` remains null, use the last trusted checkpoint against which the failed final-tail comparison was made.

For an R06 checkpoint stop, the warning uses the stopping attempt, consistently with `certificate_checkpoint`; it does not relabel the retained earlier historical selector as CERTIFICATE_INVALID. For a final-tail-only contradiction it explicitly names the comparison's checkpoint because no later checkpoint attempt exists.

`reason` is the combined diagnostic's selected reason, exactly one of CHECKPOINT_SCHEMA, CHECKPOINT_EVIDENCE, LATE_RECORD, ADDRESS_GAP, STREAM_PREFIX_INVALID or RETROACTIVE_EVIDENCE.

Obtain `W_ns` from the identified accepted frame:

- A K-schema-valid frame supplies its W with `W_state=VALIDATED`.
- A schema-invalid frame with at least the first 16 payload bytes supplies the raw little-endian u64 at payload offset 8 with `W_state=UNTRUSTED`.
- If those bytes are absent, use `W_ns=null` and `W_state=UNAVAILABLE`.

UNTRUSTED W is diagnostic data only. It must not enter cut selection, cursor history, arithmetic or civil-time formatting. Do not substitute an earlier valid W for the faulty checkpoint's W.

The warning identifies a checkpoint boundary, not the time at which a reader discovered the contradiction. A product can prominently say, using a VALIDATED W and the descriptor clock anchor: “A live check at HH:MM:SS was contradicted; figures shown live after that checkpoint were not reliable. These are the validated finished figures.” When W is not validated, name the checkpoint ordinal and reason and say its time is unavailable; do not fabricate HH:MM:SS.

The warning does not replace CHECKPOINT_EVIDENCE_INVALID or the existing certificate fields. It persists on every successful finished evaluation of that immutable evidence. It does not assert that a particular consumer actually displayed the affected live figures.

## R09 — Windows

A valid window is A R03's two-integer array `[l,r]`, with `0<=l<r<=18446744073709551615`. Preserve the original JSON value even when invalid.

For success, with boundary B equal to Wc or actual T:

- `checked_window_ns=max(0,min(r,B)-l)`.
- `unchecked_window_ns=(r-l)-checked_window_ns`.

These are coordinate lengths, not summed backend time. All refusal lengths are null.

A wholly historical window can contain pending support. A crossing window retains its full requested extent; no scaling fills the unchecked portion. A window after Wc has no checkpoint occupation, without asserting zero physical activity.

Process records stamped exactly Wc are excluded on either physical side. A count at an actual exit or stop boundary follows A R21 and may count in a window beginning there.

A finished certificate warning does not precede or replace INVALID_WINDOW. Its O object remains FINISHED_OK with the warning; an invalid related Q is INVALID_WINDOW with null figure fields and no labels.

## R10 — Closed labels

Observation-object labels are sorted distinct strings determined by:

| Label | Predicate |
|---|---|
| CHECKED | Selector status OK |
| SO_FAR | Selector status OK |
| NO_CHECKPOINT | K has no usable checkpoint |
| CHECKPOINT_EVIDENCE_INVALID | Combined K/R06 certificate diagnostic exists |
| LIVE_CHECKPOINT_CONTRADICTED | Selector status FINISHED_OK and combined certificate diagnostic exists |
| ASOF_INELIGIBLE | Selector status ASOF_INELIGIBLE |
| CHECKS_NOT_COMPLETING | K trailing incomplete count is positive |
| CHECKING_ENDED | K failure object is non-null |
| DATA_LOST | K failure reasons intersect the loss set below |
| SPLIT_NOT_CHECKED | Selector status OK and Sc is null or Sc<Wc |
| Recording label | Exactly O7's selected label |

The loss set is RECORD_LOSS, ADMISSION_REFUSED, STORE_SITE_MISSING, POINTER_COVERAGE_UNKNOWN, POINTER_ZERO_GUARD, POINTER_TRACKING_FAILED, PROGRAM_SKIPPED.

CHECKING_ENDED means checking has ended for this recording; `failure_reasons` supplies the reason. It does not assert data loss. It can coexist with DATA_LOST.

SPLIT_NOT_CHECKED is checkpoint-relative. A healthy checkpoint's pending tail does not raise it. Finished unavailability is expressed by scheduler reasons; comparing the last checkpoint cursor with T does not itself produce this label.

Figure-object labels are the sorted distinct union of:

- UNCHECKED_WINDOW on success with positive unchecked_window_ns.
- LIVE_CHECKPOINT_CONTRADICTED on FINISHED_OK when its referenced O has `live_checkpoint_warning`.

Every refused Q has `labels=[]`.

Observation labels are sorted distinct members of:

- ANNOTATION_PENDING when the containing lifetime's annotation_state is PENDING.
- OPEN_AT_STOP_END_UNKNOWN for kind open_at_stop.
- PENDING_AT_CHECKPOINT for kind pending_at_checkpoint.
- START_NOT_OBSERVED for store_probe with null start.
- WORD_UNKNOWN for null word.

Figure-lifetime labels are sorted distinct NO_RECORD_SINCE_H and OPEN_STORE_FRAGMENT, present when positive query-clipped pending occupation has that cause.

No label contains formatted civil time. Consumers use validated supplied stamps and the descriptor clock anchor. The warning payload's reason vocabulary is closed independently of display wording.

## R11 — Closed schema and status-by-field matrix

Every listed key is mandatory whenever its object exists, except the explicitly conditional O.live_checkpoint_warning field: it is required exactly under O7's predicate and forbidden otherwise. No extra keys are allowed. Arrays are never null. Empty collections are `[]`.

N is a nonnegative mathematical integer JSON token, not a boolean, string, fraction or exponent-form token. U64 is N at most 18446744073709551615; U32 is N at most 4294967295. Durations and cross-lifetime sums never wrap.

Imported vocabularies mean the exact fixed upstream revisions.

### Single field table

O denotes the window-independent observation object; Q denotes a window figure object.

| Object | Field | Representation |
|---|---|---|
| O, Q | key | Canonical R02 observation/evaluation key string respectively |
| Q | observation_key | Canonical key of its O object |
| O, Q | scenario | Input id string |
| O, Q | snapshot_index | N, zero-based |
| O, Q | checkpoint | Positive attempt ordinal, `finished`, or null |
| O | current_checkpoint | R01's resolved current ordinal, `finished`, or null |
| Q | window_index | N, zero-based |
| Q | window | Original window JSON value |
| O, Q | status | OK, FINISHED_OK, NO_CHECKPOINT, CERTIFICATE_INVALID, ASOF_INELIGIBLE, FINISHED_INVALID; Q additionally INVALID_WINDOW |
| O, Q | reason | Null on success; R03's single closed reason string otherwise |
| O, Q | refusal_checkpoint | Responsible positive attempt ordinal, or null under R03 |
| O, Q | boundary_ns | Wc for OK, actual T for FINISHED_OK; null otherwise |
| O, Q | split_checked_ns | Historical Sc for OK; last trusted cursor for FINISHED_OK, null without a trusted checkpoint; null otherwise |
| Q | checked_window_ns | R09 N on success; null otherwise |
| Q | unchecked_window_ns | R09 N on success; null otherwise |
| O | source_disposition | live, closed, unknown |
| O | terminal_present | Boolean: accepted locally well-formed actual kind 78 exists |
| O | final_writer_evidence_present | Boolean: K accepted FINAL |
| O | stream_status | Actual K stream status VALID/INVALID; null without accepted header |
| O | stream_reason | Actual K S refusal; null for VALID or absent stream |
| O | scan_stop | Exact K prefix.stop string, including MALFORMED_FIXTURE |
| O | certificate_reason | Combined K/R06 reason or null |
| O | certificate_checkpoint | Earliest affected attempt or null for no diagnostic/final-tail-only contradiction |
| O | witness_record | Zero-based global DATA-record ordinal or null, supplied by the diagnostic selected under R06's combined K/R06 precedence; K diagnostics retain K's witness rules, while RETROACTIVE_EVIDENCE uses R06's lowest direct-test ordinal or null |`
| O | failure_checkpoint | K first persistent failure's attempt ordinal, or null |
| O | failure_reasons | K first failure reasons in K order; [] without failure |
| O | incomplete_count | K trailing incomplete count, N |
| O | incomplete_since_ns | K streak start W, U64, or null |
| O | incomplete_reason | K streak reason or null |
| O | live_checkpoint_warning | Conditional LiveCheckpointWarning under O7; otherwise absent, never null |
| O, Q | labels | Their respective R10 sorted distinct arrays |
| O | lifetimes | ObservationLifetime array on success; [] otherwise |
| Q | lifetimes | FigureLifetime array on success; [] otherwise |
| Q | totals | Totals object on success; null otherwise |
| LiveCheckpointWarning | checkpoint | Positive physical attempt ordinal selected by O7 |
| LiveCheckpointWarning | W_ns | Identified frame's W under O7, U64 or null |
| LiveCheckpointWarning | W_state | VALIDATED, UNTRUSTED or UNAVAILABLE; W_ns is null exactly for UNAVAILABLE |
| LiveCheckpointWarning | reason | CHECKPOINT_SCHEMA, CHECKPOINT_EVIDENCE, LATE_RECORD, ADDRESS_GAP, STREAM_PREFIX_INVALID or RETROACTIVE_EVIDENCE |
| ObservationLifetime, FigureLifetime | pid | Positive U32, preserved S pid |
| ObservationLifetime, FigureLifetime | lifetime_index | N, zero-based S index |
| ObservationLifetime | horizon_ns | Greatest-sequence observation stamp, U64 or null; never an invented stop snapshot |
| ObservationLifetime | exit_ns | S exit stamp, U64 or null |
| ObservationLifetime | qualifications | Sorted distinct A R22 strings for this evaluation |
| ObservationLifetime | annotation_state | PENDING for an unclosed checkpoint lifetime; FINAL for an exited checkpoint lifetime or FINISHED_OK |
| ObservationLifetime | observations | All projected W observations, sorted by id, independent of windows |
| FigureLifetime | coverage | Coverage |
| FigureLifetime | labels | R10 pending-support labels |
| FigureLifetime | rows | Ordered Row array |
| FigureLifetime | segments | Ordered positive query-intersection Segment array |
| FigureLifetime | counts | Counts |
| Coverage | start_ns | A a, U64 or null |
| Coverage | end_ns | b, U64 |
| Coverage | end_kind | checkpoint, exit or stop |
| Coverage | window_ns | N, envelope/window intersection length |
| Coverage | outside_envelope_ns | N, query length minus window_ns |
| Coverage | reason | NO_ACCOUNTING_EVIDENCE if start null; null otherwise |
| Row | class | named_wait, unclassified_kernel_call, ownership_not_established, outside_wait, uncovered, pending |
| Row | word | U32 for named_wait; null otherwise |
| Row | ns | N, sum of clipped segment lengths in row |
| Row | final_ns | N, sum of final clipped segment lengths in row |
| Row | scheduler | Scheduler |
| Row | counts | NamedCounts for named_wait; null otherwise |
| Segment | start_ns | U64, evidence segment start before query clipping |
| Segment | end_ns | U64, evidence segment end before query clipping |
| Segment | clipped_start_ns | U64, max(start,l) |
| Segment | clipped_end_ns | U64, min(end,r), greater than clipped_start |
| Segment | class | Row class vocabulary |
| Segment | word | Numeric named word, selected uncertainty candidate word, open-store pending word, or null |
| Segment | cause | A R07 selected uncertainty cause, O1 pending cause, or null |
| Segment | final | Boolean under O1/O6 |
| Segment | split | Triple with three integers if publishable; null otherwise |
| Segment | split_reasons | Sorted distinct A R14 reasons plus O2/O6 reasons; [] exactly when split is present |
| Scheduler | split_ns | N, published whole-segment occupation |
| Scheduler | not_split_ns | N, remaining clipped occupation |
| Scheduler | measured | Triple with A R15 null/zero semantics |
| Scheduler | total | Triple with A R15 null/zero semantics |
| Scheduler | reasons | Sorted distinct union of contributing split_reasons |
| Triple | on_cpu_ns | N or null |
| Triple | run_queue_ns | N or null |
| Triple | asleep_ns | N or null |
| Counts | observed | SixCounts |
| Counts | final | SixCounts |
| NamedCounts | observed | PairCounts |
| NamedCounts | final | PairCounts |
| PairCounts | completed_waits | N |
| PairCounts | point_events | N |
| SixCounts | completed_waits | N, sum of named-row completed counts |
| SixCounts | point_events | N, sum of named-row point counts |
| SixCounts | unclassified_calls | N under A R19 and O4/O6 |
| SixCounts | ends_not_observed | N under A R20 and O4/O6 |
| SixCounts | open_at_stop | N; zero for checkpoint evaluation |
| SixCounts | unattributed_completions | N under A R17 and O4/O6 |
| Observation | id | Positive lifetime sequence, W id |
| Observation | kind | completed_kernel_call, unclassified_call, end_not_observed, open_at_stop, point, store_wait, diagnostic, pending_at_checkpoint |
| Observation | word | W numeric U32 word, or null for unknown |
| Observation | word_status | entry, exit, unknown, latch, store |
| Observation | timing_source | kernel_call, point, store_probe |
| Observation | ownership | kernel, store, unknown, none |
| Observation | call_family | epoll, file, unknown, none |
| Observation | syscall | Null or 17,18,232,295,296,426 |
| Observation | observed_at_ns | W observed_at, U64 |
| Observation | start | Fact from W start |
| Observation | end | Fact from W end |
| Observation | end_upper | Fact from W end_upper |
| Observation | duration | Fact from W duration_ns |
| Observation | end_status | observed, unobserved_bounded, unknown_at_stop, unknown_at_checkpoint, unobserved |
| Observation | annotation | Annotation |
| Observation | labels | R10 observation labels |
| Fact | value | U64 or null |
| Fact | state | FINAL, PENDING, UNAVAILABLE; value null iff UNAVAILABLE |
| Annotation | episode | Positive W episode sequence |
| Annotation | source_seqs | Ascending distinct positive W source sequences |
| Annotation | notes | Ascending distinct W notes after O3 |
| Totals | state | SO_FAR or FINISHED_RECORDED |
| Totals | rows | Ordered Row array summed across lifetimes |
| Totals | counts | Counts summed across lifetimes |

All scheduler figures have measured basis. All counts have observed basis; their final subset is finalized recorded evidence, not a physical population estimate.

The top-level refusal vocabulary is S section 7, K reader reasons, NO_USABLE_CHECKPOINT, RETROACTIVE_EVIDENCE and INVALID_WINDOW. R04's local admission refusal uses FIELD_COMBINATION from that vocabulary. No arbitrary implementation message is a reason.

### Status-by-field matrix

This matrix applies separately to O and Q using that object's status. O never has INVALID_WINDOW. An O object may succeed when a related Q object has INVALID_WINDOW.

Abbreviations: OK = OK; FIN = FINISHED_OK; NONE = NO_CHECKPOINT; CERT = CERTIFICATE_INVALID; ELIG = ASOF_INELIGIBLE; BADFIN = FINISHED_INVALID; WIN = INVALID_WINDOW.

- I: exact R02 identity/input projection.
- E: exact R11 projection of actual snapshot evidence, independent of selected status.
- C: R01 current resolution.
- L: exact R10 labels for the object's status and evidence.
- kK: K's first responsible invalidating attempt.
- kR: R06 checkpoint stopping attempt.
- kE: first eligibility-failure attempt.
- B, Sc: successful selected boundary and cursor; Sc may be null.
- Qc, Qu: R09 lengths.
- OL, QL, T: successful observation lifetimes, figure lifetimes and totals.
- D: combined K/R06 certificate diagnostic.
- WARN: O7's complete warning object, present exactly when D exists.
- Absent: the key must not occur; this is not JSON null.

| Top-level field(s), with applicable object | OK | FIN | NONE | CERT | ELIG | BADFIN | WIN |
|---|---|---|---|---|---|---|---|
| O/Q key, scenario, snapshot_index, checkpoint | I | I | I | I | I | I | I |
| Q observation_key, window_index, window | I | I | I | I | I | I | I |
| O current_checkpoint | C | C | C | C | C | C | Not applicable |
| O/Q status | OK | FINISHED_OK | NO_CHECKPOINT | CERTIFICATE_INVALID | ASOF_INELIGIBLE | FINISHED_INVALID | INVALID_WINDOW |
| O/Q reason | null | null | NO_USABLE_CHECKPOINT | Selected K reason or RETROACTIVE_EVIDENCE | First S eligibility reason or local FIELD_COMBINATION | Actual S reason or local FIELD_COMBINATION | INVALID_WINDOW |
| O/Q refusal_checkpoint | null | null | null | kK or kR as selected by R03 | kE | null | null |
| O/Q boundary_ns | B=Wc | B=T | null | null | null | null | null |
| O/Q split_checked_ns | Sc | Sc, null without trusted checkpoint | null | null | null | null | null |
| Q checked_window_ns | Qc | Qc | null | null | null | null | null |
| Q unchecked_window_ns | Qu | Qu | null | null | null | null | null |
| O source_disposition, terminal_present, final_writer_evidence_present | E | E | E | E | E | E | Not applicable |
| O stream_status, stream_reason, scan_stop | E | E | E | E | E | E | Not applicable |
| O certificate_reason, certificate_checkpoint, witness_record | E | E | E | E | E | E | Not applicable |
| O failure_checkpoint, failure_reasons | E | E | E | E | E | E | Not applicable |
| O incomplete_count, incomplete_since_ns, incomplete_reason | E | E | E | E | E | E | Not applicable |
| O live_checkpoint_warning | Absent | WARN if D exists; otherwise Absent | Absent | Absent | Absent | Absent | Not applicable |
| O labels | L | L, including warning label iff D exists | L | L | L | L | Not applicable |
| Q labels | L | L, including warning label iff D exists | [] | [] | [] | [] | [] |
| O lifetimes | OL | Full actual OL | [] | [] | [] | [] | Not applicable |
| Q lifetimes | QL | Full actual QL for requested window | [] | [] | [] | [] | [] |
| Q totals | T | Full actual T for requested window | null | null | null | null | null |

CERTIFICATE_INVALID is now an ordinal-selector refusal only. A finished certificate contradiction retains its selected certificate_reason and the mandatory certificate_checkpoint and witness_record fields, including null values required by their diagnostic rules, while its successful top-level reason and refusal_checkpoint are null. A combined diagnostic exists exactly when certificate_reason is non-null; certificate_checkpoint and witness_record may both be null on an existing diagnostic.

The matrix covers every top-level field. Nested objects exist only in their specified cells and follow the single field table without additional status-specific omissions.

## R12 — Ordering, aggregation and omitted projections

Sort lifetimes by numeric `(pid,lifetime_index)`.

For each lifetime emit named rows for every numeric word in W observations, including zero-occupation rows, ascending by word. Follow them with exactly one row each of unclassified_kernel_call, ownership_not_established, outside_wait, uncovered, pending.

Totals use the union of named keys and the same five structural rows. Empty successful recordings still have those five zero structural total rows.

Segments sort by `(start_ns,end_ns)`. Do not coalesce adjacent segments. Observations sort by W id.

Row ns and final_ns are sums over emitted intersections. Named completion/point counts are computed once and summed into lifetime counts. Scheduler totals operate on the union of contributing segments, not arithmetic on null child totals.

This projection omits A's missing_wake object and uncertainty subrow objects, W's start_status, call_seq and no_kernel_wait, and constant basis/population fields. It preserves uncertainty cause and candidate word on segments. A known-word actual open-at-stop observation therefore keeps its name in Observation.word and Segment.word while its support remains in ownership_not_established, without being counted again as named occupation.

Null never becomes zero because a wait word is known. No output contains raw records, copied upstream objects or synthetic counter/writer observations. The explicitly identified warning W is diagnostic metadata and does not authorize exposing a raw checkpoint body.

## R13 — Differential oracle

For checkpoint selectors, construct R04 exactly, run fixed S/W/A with the stated as-of admission and interpretation rules, reconstruct A's specified pre-window supports, masks, segmentation and snapshots, then apply only O1–O7 and R11/R12 projection.

Compare every field of both output objects:

- Identities and exits equal S under R05's explicit distinction between assignment and ordering stamps.
- Coverage and qualifications equal A except the stated boundary-kind/pending changes.
- Classes, causes, words, snapshots and arithmetic equal A before the listed overrides.
- Observation values and annotations equal W under the first-kind-1 interpretation, except unknown-word representation, O3's synthetic-stop changes and stated finality.
- Counts equal A's candidate rules with O4's finality and synthetic-stop suppression.
- Rows, scheduler objects and totals equal the exact specified sums.
- Keys, statuses, diagnostics, warning payloads and labels equal R02/R03/R10/R11.

For finished selection use actual S/W/A with the admission and interpretation rules, O6/O7 and projection. Independently reconstruct actual finished values even when a certificate diagnostic exists. Never use an earlier checkpoint's values as expected finished answers.

An oracle may independently reconstruct contract-defined intermediate segments when an upstream evaluator does not expose them. It must not use product output as truth.

## R14 — Checkable properties

P01. Every O and Q field equals the R13 differential projection, ignoring only JSON object-key order and whitespace.

P02. For each successful lifetime/window, segments are disjoint and cover the envelope/window intersection. Row ns sums to coverage.window_ns. Annotation pending creates no occupation.

P03. For checkpoint evaluation, outside-wait has no intersection with `[h,b)`. Open-store support is pending from its opening observation except where loss masks win.

P04. Across trusted checkpoints, previously final class values remain equal on their previous final support. Compare values on a common refinement, excluding previously pending open-store support.

P05. Across trusted checkpoint evaluations for a fixed window and matched lifetime, each row's final_ns, each counts.final field and each named-row final count is nondecreasing. Match absent named rows as zero. Corresponding cross-lifetime sums are nondecreasing. Pending amounts, observed counts, row sets, annotations, labels, qualifications and availability are excluded. Accepted finish is governed by P12; a warned finish is not a trusted checkpoint continuation.

P06. Every published checkpoint segment ends strictly before Sc. For an unclosed lifetime it also ends strictly before h; for an exited lifetime it may end exactly at exit. Null Sc permits no positive checkpoint scheduler contribution.

P07. Every published triple is nonnegative and sums to the complete segment length. A query cut never proportionally divides it.

P08. Counts obey A's `[l,r)` and `t<=b` predicates. Final checkpoint counts additionally require `t<h` unless exit closes the lifetime. Synthetic stop states never count.

P09. Stateless evaluation and an incremental reader given exactly the same immutable prefix, selector, windows and source disposition agree at every block boundary.

P10. Rebatching unchanged records while preserving their side of each checkpoint and regenerating container references preserves logical numerical results, global record-ordinal witnesses and warning checkpoint identity/W. Snapshot indices/offset metadata may differ.

P11. Changing source disposition affects only its field and O7's no-terminal/no-FINAL label. With FINAL present, recording labels and warning data are disposition-independent.

P12. For a FINISHED_OK snapshot without a combined certificate diagnostic, every value final at an earlier checkpoint still OK in that snapshot equals its finished counterpart on the same support or observation identity: class occupation, final count candidates, endpoint/duration facts and previously publishable triples. Record refusals outside this precondition explicitly. O6's re-evaluation definition alone is not evidence for this preservation property.

For a FINISHED_OK snapshot with a combined certificate diagnostic, instead require the full independently derived actual finished projection, retained diagnostics, the exact warning and no restoration of a triple failing O6's individual preservation test. Do not require contradicted live values to remain equal, and do not count this branch as a preservation success.

P13. Ordinary later loss or close failure preserves earlier sound selectors and cannot resolve their pending support using uncertified tail records.

P14. New lifetimes may add content to an old window without changing earlier lifetimes' final values.

P15. Inputs and upstream objects are not mutated; all arithmetic preserves exact integers.

P16. A K-usable but as-of-ineligible derived cut yields a refusal, never partial figures.

P17. All mandatory and conditionally mandatory fields, vocabularies, ordering and null/empty/absent distinctions satisfy R11.

P18. If a concrete checkpoint selector is OK in prefix P1 and longer prefix P2 of the same file, its numerical projection is identical: boundary/cursor, query lengths, complete figure lifetimes/totals and complete observation lifetimes. Snapshot identity, current selection and snapshot-wide diagnostics are not selector figures and may change.

P19. Current equals finished when FINISHED_OK, including a warned finish; otherwise it is the greatest OK attempt, or null. It never advances to a FAILED, excluded or ineligible attempt. Window validity does not change that selection.

P20. Each snapshot/selector has exactly one observation object, regardless of window count. Every Q key and observation reference follows R02; refusals obey the status matrix. A finished warning payload occurs once in O, and successful related Q objects carry its label.

## R15 — Worked calculations

1. A zero store at 100 and checkpoint at 200 give h=100. `[100,200)` is 100 ns pending, not outside-wait. With Sc=200 this healthy pending tail does not produce SPLIT_NOT_CHECKED.

2. A later call `[150,300)` followed by a zero store at 350 before checkpoint 400 can finalize `[100,150)` as outside-wait and `[150,200)` as named occupation in the old window. Both were previously pending.

3. Stores at 90 zero, 100 nonzero and 150 the same nonzero word leave pending support `[100,200)` at checkpoint 200. Its beginning remains 100; it creates no completed duration or count.

4. For segment `[100,150)`, ΔP=4 and ΔS=18 give candidate triple `(28,4,18)`. An unclosed h=150 withholds it; h=180 and Sc=200 permit it if no other reason applies. A selected exit at 150 also removes the horizon restriction, while query `[110,150)` still withholds the split.

5. A zero-length completed call at 100 has an observed count in `[100,101)`. It is not final at unclosed h=100; a later sequenced record or selected exit closes the relevant finality condition.

6. In scenario 77, the pending segment `[150,200)` starts at a conflicted snapshot stamp and ends without a snapshot. Its reasons include both SNAPSHOT_CONFLICT and MISSING_SNAPSHOT, together with the applicable as-of reasons. The fact that the conflict is at the start does not remove it.

7. In scenario 78, attempt 2 at W=400 has the RETROACTIVE_EVIDENCE stop. Before actual finish it remains refused. With accepted final evidence, finished is FINISHED_OK, current is finished, and its warning names attempt 2 and W=400. Its historical selectors retain their own r2 statuses and figures.

## R16 — Replay obligation

Before implementation qualification, replay all 86 kept recordings from the supplied manifest, plus the kept J21–J23 checkpoint streams using their real W and B.

Record exact paths/hashes, contract/evaluator revisions, deterministic seed and generation algorithm, selected checkpoints/windows, transformation provenance, applicability, refusals and smallest failure witnesses.

Legacy replay must mark synthetic checkpoints and counter baselines explicitly. Preserve records and within-cut order; do not claim a production barrier. Include random increasing cuts, stamp equality and neighboring stamps, long spans, old/crossing/after-boundary windows, exit closure, identical/conflicting horizon pairs and actual-tail completion.

For J21–J23 preserve real checkpoint stamps and byte boundaries through a documented adapter. Record which counter, writer or container evidence is absent or assumed; real W/B alone do not supply the new container's entire certificate.

Exercise P01–P20 where applicable. Do not remove refusals from denominators. Extend to every block-boundary prefix and rebatching separately.

Include warned finishes, the same bytes cut before FINAL, each K reader reason that can coexist with actual S VALID, final-tail-only retrospective contradictions, invalid finished windows and untrusted or unavailable warning W. Report a grammar-impossible combination as such with its derivation; do not manufacture a passing witness.

Raw replay cannot prove successful-sync publication, persistence, inventory completeness or platform barrier behavior. Ubuntu 6.8 and OL9/UEK 6.12 qualification remains required.

The prior challenge's measurements and exact limits are reproduced in REVISION-r2.md; they are not r4 execution.

## R17 — Limits and publication precondition

All S/W/A/K limits remain, including undetected same-number lost exit plus lost entry, invisible direct zero writes, unknown first-store starts, unreconstructed pre-kernel announcements, excluded non-leader calls, hidden settings changes, missing snapshots, non-exact scheduler measurements and hidden native-counter wrap/reset.

No record distinguishes an idle, CPU-bound or blocked silent session. New lifetimes and returned spans can add historical content. A live preview of an invisible long call remains outside this increment.

K's prescribed stop order excludes the identified synthetic-closure faults; production integration and barrier qualification remain execution obligations. Frozen store paths close a gap before emitting a successful store, supporting the non-producibility of scenario 69's delayed extent, but the grammar-level preservation backstop remains mandatory.

A complete usable checkpoint in bytes does not prove its sync completed. Live publication additionally requires K R17's successful-sync notification and directory-persistence conditions. Under those storage assumptions, recovery retains at least the last published boundary.

A validated finished result does not retroactively certify live displays. The warning is required even if no live display history is available to this pure evaluator.

## Boundary scenarios for the owner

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
