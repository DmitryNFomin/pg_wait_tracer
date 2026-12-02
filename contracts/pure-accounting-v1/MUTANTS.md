# Required mutants

Revision r2. Refs #1007.

A mutant counts as caught only if it builds, reaches its named scenario and fails the intended accounting assertion. Compilation failure, upstream rejection of an otherwise valid target case, unrelated mismatch or an unexecuted path does not count.

Scenario labels supply no execution evidence. Assertions below are not expected values inside fixtures.

- **M01 / 01:** Omit mandatory fields or emit no answer because there are no lifetimes.
- **M02 / 02:** Include a return at r, exclude a return at l, or apportion a clipped scheduler total.
- **M03 / 03:** Use closing cumulative values without subtracting the baseline.
- **M04 / 04:** Merge calls across their gap or omit outside-wait occupation.
- **M05 / 05:** Begin named store occupation at the earlier zero store.
- **M06 / 06:** Convert the first nonzero store into an observed start, or drop its word from its uncertainty subrow.
- **M07 / 07:** Sort words lexically or merge their completion counts.
- **M08 / 08:** Count a redundant same-word store as another wait or discard its snapshot boundary.
- **M09 / 09:** Treat exit as an observed store close or publish the bounded support's split.
- **M10 / 10:** Complete a trailing store at stop.
- **M11 / 11:** Treat kind 66's bound as a return or assign its support to named_wait.
- **M12 / 12:** Count a terminated kind 66 as both a completion and an unknown-end disposition.
- **M13 / 13:** Require an earlier process record for a sole kind 53, or erase its known word.
- **M14 / 14:** Publish kind-54 endpoint deltas as named-wait scheduler time.
- **M15 / 15:** Ignore flag 512 in occupation or completion categorization.
- **M16 / 16:** Turn flag-256 occupation into known word zero or outside_wait.
- **M17 / 17:** Exclude unclassified_call from uncertainty supports, or delete its unclassified count.
- **M18 / 18:** Treat flag 128 as unknown word or stamp completion at entry.
- **M19 / 19:** Count kind 62 as a wait or ignore its cumulative endpoints.
- **M20 / 20:** Create named occupation from kind 63's non-I/O word.
- **M21 / 21:** Give a point duration, move its count to exit, or omit its named-row point count.
- **M22 / 22:** Count every raw kind 32.
- **M23 / 23:** Count one completion per episode.
- **M24 / 24:** Count the retry-attached latch as a second point or substitute its word.
- **M25 / 25:** Drop a point because no_kernel_wait is false.
- **M26 / 26:** Complete a bounded continuation or count its consumed latch marker.
- **M27 / 27:** Sum overlapping uncertain supports or choose one word for their conflicting intersection.
- **M28 / 28:** Give either the store or call ownership priority, or restore their remainders to named_wait.
- **M29 / 29:** Leave the raw kind-62 remainder in outside_wait despite its W-supported conflict.
- **M30 / 30:** Use kind-61 counters as snapshots or add loss as an overlay without reclassification.
- **M31 / 31:** Attach the kind-68 reason-1 pair to ts as well as end.
- **M32 / 32:** Treat kind-68 reason-3 zero fields as a snapshot.
- **M33 / 33:** Sum overlapping mask lengths.
- **M34 / 34:** Restore the portion of a qualified call before loss to named_wait.
- **M35 / 35:** Retain a named completed-wait count for the masked store, erase the completion entirely, or test mask intersection only inside the query.
- **M36 / 36:** Reconstruct after-store records inside address loss or omit their qualification.
- **M37 / 37:** Discard an empty loss barrier before fragment interpretation or assign it positive occupation.
- **M38 / 38:** Ignore a hook-4 coverage interruption because no kind 61 follows.
- **M39 / 39:** Include kind-60 errno or syscall payload in snapshot arithmetic.
- **M40 / 40:** Start the envelope at a witness or scheduler diagnostic.
- **M41 / 41:** Use diagnostic switch/wake timestamps to publish an arbitrary subwindow split.
- **M42 / 42:** Interpret terminal pre1 as a process cumulative total or carry totals forward to stop.
- **M43 / 43:** Ignore retry or timeout snapshots because they create no wait observation.
- **M44 / 44:** Replace measured zero components with null or force positive asleep time.
- **M45 / 45:** Wrap or clamp a negative P difference, or remove the completion when its split fails.
- **M46 / 46:** Check only P monotonicity.
- **M47 / 47:** Clamp negative CPU without reporting the off-CPU inequality failure.
- **M48 / 48:** Choose first, last, minimum or maximum at a conflicting stamp.
- **M49 / 49:** Treat agreeing repeated snapshots as a conflict.
- **M50 / 50:** Check only a call's outer endpoints.
- **M51 / 51:** Default absent kind 73 to zero, or apply unavailable triples to an empty occupation set.
- **M52 / 52:** Limit a positive run-level count to one pid, one segment or one local window.
- **M53 / 53:** Sum counters, select one, or discard a second matching withholding reason.
- **M54 / 54:** Accept ordinary records without flag 16, or let invalid-window handling mask stream refusal.
- **M55 / 55:** Salvage accounting without a terminal or prioritize the invalid query.
- **M56 / 56:** Trust terminal success over the external close result.
- **M57 / 57:** Default missing writer_write_errors to zero.
- **M58 / 58:** Coerce a boolean, string or fraction, truncate an oversized bound, or accept malformed shape.
- **M59 / 59:** Accept equal window edges.
- **M60 / 60:** Swap reversed edges.
- **M61 / 61:** Assign records by delivery order or combine predecessor and successor cumulative totals.
- **M62 / 62:** Carry zero store state across pid reuse or allocate the inter-lifetime gap.
- **M63 / 63:** Convert cumulative values through binary64 before subtraction.
- **M64 / 64:** Convert stamps through binary64 or overflow boundary calculations.
- **M65 / 65:** Interpret exit totals as occupation from timestamp zero.
- **M66 / 66:** Extend stop to later process evidence or count its post-boundary disposition.
- **M67 / 67:** Require positive duration or positive envelope occupation for a completion.
- **M68 / 68:** Coalesce across the existing interior snapshot or invent a snapshot at a new query edge.
- **M69 / 69:** Give uncertainty priority over loss, discard secondary reasons, or count clipped length twice.
- **M70 / 70:** Extend a first kind-67 support to timestamp zero or invent a completed/unclassified call.
- **M71 / 71:** Treat kind-77 hits as thread waits, create thread lifetimes, or qualify post-stop scheduler diagnostics as accounting evidence beyond the boundary.
- **M72 / 02 and 72:** Use labels to infer a missing call or apply an unsupported timing correction. After removing the scenario label, answer sequences must agree.
- **M73 / 73:** Use kind 61's end instead of ts for interrupted support or disposition count.
- **M74 / 74:** Use a closed right edge for address-loss membership.
- **M75 / 75:** Remove conflicted snapshot stamps before adjacency checks and compare the stamps on either side.
- **M76 / 76:** Compute lifetime qualifications only in the query, or apply an earlier arithmetic failure to an otherwise eligible later segment.
- **M77 / 77:** Omit the reason-2 snapshot at end or also attach it to ts.
- **M78 / 78:** Count the masked store completion as named, or silently remove its unattributed completion.
- **M79 / 79:** Erase the open call's word, place its support in named_wait, publish its split, or count it as completed.
- **M80 / 80:** Publish CPU alone when kind 73 is positive because ΔP+ΔS is unaffected.
- **M81 / 81:** Classify the pre-kind-67 stretch as outside_wait, or begin it at the unsequenced witness.
- **M82 / 82:** Process the same-stamp store before the hook-4 barrier, or discard the barrier because its mask is empty.
- **M83 / 83:** Guess a word for flag 256, or choose open_at_stop instead of ownership_conflict for the flag-512 open call.
- **M84 / 84:** Select open_at_stop over start_unknown, or omit the open disposition because start_unknown won the occupation cause.
- **M85 / 85:** Derive lifetime counts independently while leaving named counts empty, put all counts on one word, or count only one completion per word.
- **M86 / 86:** Route a zero-support completion to unattributed merely because its stamp lies inside loss.
- **M87 / 87:** Require a W observation for every raw-only conflict and leave the two supports outside_wait.
- **M88 / 88:** Use the preceding span's ts rather than its observation stamp end as the kind-67 support boundary.
- **M89 / 89:** Prefer end_bounded over ownership_conflict, erase a unanimous known word, or sum the overlapping supports.
- **M90 / 90:** Prefer start_unknown over end_unobserved or turn the loss barrier into an end_upper bound.
- **M91 / 02:** Mutate either runtime input while producing otherwise correct JSON. The integration harness snapshots both input objects before evaluation and compares them afterward; an input-mutation assertion must fail.

For each listed alternative, a concrete mutant must reach the intended assertion. Listing alternatives does not claim that one mutant tests every alternative.

The nonmutation check is an integration assertion, not an expected JSON field. No mutant catch is asserted by this bundle.
