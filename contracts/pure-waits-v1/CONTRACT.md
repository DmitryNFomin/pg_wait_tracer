# pure-waits-v1

Revision r2. Refs #1007.

Consumer: wait reconstruction in U6.

This contract consumes the section-9 output of **pure-stream-v1 revision r3**, supplied as `STREAM-CONTRACT.md`. It changes neither that contract nor the frozen recorder. Accounting, windows, aggregation, storage and display are excluded.

## 1. Authority and source notation

Decisions A–E and the lead's revision ruling control this contract.

Source abbreviations:

- `K` = `tests/results/session-20261122-killtest/flagtest-20261123/killtest16`
- `B` = `K/j15/k22.bpf.c`
- `U` = `K/j15/k22.c`
- `D` = `K/DECISIONS-A-E-comment.md`
- `H` = `docs/PURE_TRACING_MVP_HANDOVER_2026-11-28-v2.md`
- `SC` = `tests/results/pure-mvp/u1/bundle-r3/CONTRACT.md`

Thus `B:369` denotes that file and line. Citations explain evidence construction; answer-writers need only this contract and STREAM-CONTRACT.md.

“Observed” describes the recorded probe or call stamp under the frozen recorder's declared limits. It does not assert that a probe stamp equals PostgreSQL's instruction-completion time.

## 2. Input and evaluation order

### R01 — Interface

The runtime input is exactly one STREAM-CONTRACT.md section-9 object.

For INVALID input, return exactly:

    {"status":"INVALID","reason":"<unchanged upstream reason>"}

Do not return lifetimes or salvage observations.

All fields required by the upstream runtime interface are mandatory. There is no default for a missing runtime field. An object outside that interface is outside this function's domain; it is not a partially populated VALID object.

### R02 — Fixture defaults and absent evidence

For fixture records, omitted wire fields are zero under STREAM-CONTRACT.md. An omitted `text` shorthand performs no transformation. There is no default for either writer input; upstream rules determine the result when one is absent.

Optional run records remain absent. In particular, absence of kinds 70, 71, 73 or 77 establishes neither zero counts nor continuously safe settings. Absence of the nice opt-in record establishes no successful nice adjustment. Absence of kind 50 establishes no exit. Absence of kind 60 establishes no successful word read.

All output fields in R04–R05 are mandatory. Null, false and empty arrays are explicit values.

### R03 — Precedence

Apply these stages in order:

1. Upstream INVALID handling.
2. Lifetime-local failure matching and identification of call supports, word-read evidence and loss barriers.
3. Individual call construction.
4. Store-fragment construction.
5. Ownership qualifications.
6. Episode construction and marker attachment.
7. Final sorting.

For call kind selection: 53/54 takes precedence over word uncertainty and produces `open_at_stop`; 66 produces `end_not_observed`; 20/22 with flag 256 produces `unclassified_call`; other 20/22 produces `completed_kernel_call`.

Word uncertainty, endpoint uncertainty and ownership uncertainty are independent. None erases another. An upstream VALID stream remains VALID here, including when its observations contradict a recorder invariant. Such contradictions receive the qualifications specified below, without new invalid-reason codes.

## 3. Closed answer schema

### R04 — Top-level object and stream preservation

A VALID answer has exactly:

    {
      "status":"VALID",
      "lifetimes":[
        {
          "pid":7,
          "lifetime_index":0,
          "exit_stamp":null,
          "observations":[]
        }
      ]
    }

Copy each lifetime's `pid`, `lifetime_index` and `exit_stamp` unchanged. Retain every input lifetime, including one with no reconstructed observations. Preserve numeric `(pid,lifetime_index)` order.

The answer contains neither `raw` nor `run`.

The integration interface retains the original stream object separately. The harness checks pass-through by object identity, outside the answer comparison: the downstream stream reference must be the same object supplied to reconstruction, and reconstruction must not mutate it. Authors do not reproduce its records or run facts.

“Raw-only” below means retained in that original stream object, with no separate wait observation. It is distinct from the reconstructed `kind:"diagnostic"` variant.

### R05 — Every field of every variant

There are exactly 20 fields per observation. The following table specifies every field; there are no omitted fields or prose defaults.

Column definitions:

- **C**: completed known-word call, raw kind 20/22 without 256.
- **U**: completed unknown-word call, raw kind 20/22 with 256.
- **B**: bounded call, raw kind 66.
- **O**: open kernel call, raw kind 53/54.
- **P**: standalone nonzero kind-32 point.
- **S**: store fragment closed by a store.
- **X**: store fragment still active at process exit.
- **T**: store fragment still active at stop, with stop at or after its first observation.
- **L**: store fragment interrupted by a loss barrier.
- **Z**: trailing store fragment whose first observation is after stop.

Symbols:

- `r`: primary raw call or point record; `q=r.seq`.
- `f`: fragment's opening nonzero store; `i=f.seq`, `t=f.ts`, `w=f.val`.
- `s`: fragment start determined by R15, either `t` or null.
- `SS`: `observed` when `s!=null`, otherwise `unobserved`.
- `c`: closing store's `ts`; `x`: process exit's `ts`.
- `W(r)`: `"unknown"` with flag 256, otherwise `r.val`.
- `WS(r)`: `unknown` with 256; otherwise `exit` with 128; otherwise `entry`.
- `F(r),Y(r)`: family and syscall from R07.
- `KO(r)`: `unknown` if any R19/R20 call qualification applies, otherwise `kernel`.
- `SO`: `store` exactly when `s!=null` and no R19 conflict applies; otherwise `unknown`.
- `XO`: `unknown` when an R19 conflict applies, otherwise `none`.
- `E(r)`: episode assigned by R11–R14.
- `CP(r)`: call source set specified in R06–R14 and R19–R20.
- `CN(r)`: union of call notes specified in those rules.
- `SP`: store source set specified in R15–R19.
- `SN`: `{first_store_start_unknown}` when `s=null`, union `{store_call_overlap}` when R19 applies; otherwise the empty set.
- `LN`: labels of the barrier that interrupts this fragment.
- `RP`: true exactly when R13 finds a preceding retry for this point.
- `PP`: `{q}` if `RP=false`; `{q, preceding_retry.seq}` if `RP=true`.

Every set-valued cell is emitted as a sorted, duplicate-free array: notes in ascending ASCII order, sequences in ascending numeric order.

| Field | C | U | B | O | P | S | X | T | L | Z |
|---|---|---|---|---|---|---|---|---|---|---|
| `id` | q | q | q | q | q | i | i | i | i | i |
| `kind` | completed_kernel_call | unclassified_call | end_not_observed | open_at_stop | point | store_wait | diagnostic | open_at_stop | diagnostic | diagnostic |
| `word` | r.val | unknown | W(r) | W(r) | r.val | w | w | w | w | w |
| `word_status` | WS(r) | unknown | WS(r) | WS(r) | latch | store | store | store | store | store |
| `timing_source` | kernel_call | kernel_call | kernel_call | kernel_call | point | store_probe | store_probe | store_probe | store_probe | store_probe |
| `call_family` | F(r) | F(r) | F(r) | F(r) | none | none | none | none | none | none |
| `syscall` | Y(r) | Y(r) | Y(r) | Y(r) | null | null | null | null | null | null |
| `observed_at` | r.ts | r.ts | r.ts | r.ts | r.ts | t | t | t | t | t |
| `start` | r.ts | r.ts | r.ts | r.ts | r.ts | s | s | s | s | s |
| `start_status` | observed | observed | observed | observed | observed | SS | SS | SS | SS | SS |
| `end` | r.end | r.end | null | null | r.ts | c | null | null | null | null |
| `end_status` | observed | observed | unobserved_bounded | unknown_at_stop | observed | observed | unobserved_bounded | unknown_at_stop | unobserved | unobserved |
| `end_upper` | null | null | r.end | null | null | null | x | null | null | null |
| `duration_ns` | r.end-r.ts | r.end-r.ts | null | null | null | c-s if SO=store; otherwise null | null | null | null | null |
| `ownership` | KO(r) | KO(r) | KO(r) | KO(r) | none | SO | XO | unknown | unknown | XO |
| `episode` | E(r) | E(r) | E(r) | E(r) | q | i | i | i | i | i |
| `call_seq` | q | q | q | q | null | null | null | null | null | null |
| `no_kernel_wait` | false | false | false | false | not RP | false | false | false | false | false |
| `source_seqs` | CP(r) | CP(r) | CP(r) | CP(r) | PP | SP | SP | SP | SP | SP |
| `notes` | CN(r) | CN(r) | CN(r) | CN(r) ∪ {may_still_be_open} | {retry_without_observed_call} if RP; otherwise empty | SN | SN ∪ {terminated,trailing_store_at_exit} | SN ∪ {may_still_be_open} | SN ∪ LN | SN ∪ {stop_precedes_observation} |

Unquoted vocabulary in the table denotes JSON strings. `unknown` in the `word` row is the string `"unknown"`, never zero or null.

Closed vocabularies are exactly the strings appearing in their table rows, plus these call notes: `address_coverage_lost`, `ambiguous_entry_failure`, `call_overlap`, `latch_completion`, `missing_entry_failure`, `ownership_unknown`, `retry`, `store_call_overlap`, `store_coverage_lost`, `terminated`, `timeout_completion`, `word_read_at_exit`, `word_unknown`. No other notes are permitted.

`word` is uint32 or `"unknown"`. `syscall` is null or one of 17, 18, 232, 295, 296, 426. `id`, `episode` and non-null `call_seq` are positive lifetime sequence numbers. Timestamps and durations are exact uint64 integers or the specified nulls. `no_kernel_wait` is boolean.

Sort observations by numeric `id`. Do not sort by timestamp or word. `id` is unique within a lifetime.

A completed call's `duration_ns` describes its recorded kernel interval even when ownership is unknown. It is not, by itself, certified named-wait time. Only a non-null duration with ownership `kernel` or `store` asserts owned interval time; a known word is additionally required to identify a named wait. Owned intervals do not overlap within a lifetime under these rules.

Do not round timestamps, convert them through floating point, saturate arithmetic or subtract through null.

## 4. Calls and failure provenance

### R06 — Decision A

Every kind 20/22 creates exactly one observation using column C or U.

`CP` initially contains only the outcome's sequence. `CN` initially contains `word_unknown` for flag 256, `word_read_at_exit` for flag 128, or neither when neither flag is present. Subsequent rules add only their explicitly listed sources and notes.

A zero-length completed call has duration zero and remains a call. Never include preceding stores, following markers or gaps between calls in its duration. Never combine delivered call records into one interval.

### R07 — Exact failure matching and call identity

A kind-60 failure has hook `val&255` and stage `(val>>8)&255`.

Exceptional outcomes are:

- 20/22 with 128 or 256;
- 53/54/66 with 256;
- 62/63.

Within the complete lifetime, failure F is a candidate for outcome O exactly when:

1. F is kind 60, stage 2, hook 1 or 2.
2. `F.ts=O.ts` and `F.seq<O.seq`.
3. O in {20,53,62} requires hook 1.
4. O in {22,54,63} requires hook 2.
5. O=66 accepts either hook, except flag 4 requires hook 2.

A match exists only when O has exactly one candidate F and F has exactly one candidate outcome. No nearest-time or nearest-sequence fallback exists.

For an exceptional reconstructed call:

- A match supplies family `epoll` for hook 1 or `file` for hook 2 and syscall `(F.slp0>>8)&4095`. Add only that matched failure sequence to `CP`.
- No candidate adds `missing_entry_failure`.
- At least one candidate without a unique match adds `ambiguous_entry_failure`. Add none of the ambiguous candidate sequences to `CP`.

Without a match, and for all non-exceptional calls, family/syscall are determined as follows:

- Kind 20/53: `epoll`, 232.
- Kind 22/54: `file`, null.
- Kind 66 with flag 4: `file`, null.
- Known-word kind 66 without 4 whose word's high byte is not 10: `epoll`, 232.
- Every remaining kind 66: `unknown`, null.

Thus a missing failure does not erase the epoll identity proved by kind 20/53. A class-10 word without flag 4 cannot distinguish epoll from file for kind 66.

Opcodes mean 17 pread64, 18 pwrite64, 232 epoll_wait, 295 preadv, 296 pwritev and 426 io_uring_enter.

### R08 — Decision D and exit reads

Flag 128 means “word read at exit.” It does not erase the entry failure or repair unknown ownership. Flag 256 is an unknown word, not known zero.

Kinds 62/63 create no wait observation, but participate in R07 matching and R19/R20 call-support checks. Their exit word is an exact memory read at `end`: kind 62 supplies known zero; kind 63 supplies its known non-I/O word. R15 may use that read as first-store evidence without turning the call into a wait.

Failed exit retries emit no second kind 60. Do not invent one.

### R09 — Decision E: bounded calls

Kind 66 uses column B. Flag 1024 adds `terminated` to `CN`.

The recorded bound is not an observed return. The possible duration lies between zero and `end-ts`, but `duration_ns` remains null. Neither accounting snapshots nor later records tighten or replace this bound.

The bound's provenance is the kind-66 record itself. Do not add a later kind-50 sequence merely because it has the same timestamp.

### R10 — Open calls

Kinds 53/54 use column O. A known word has `word_status=entry`; a flag-256 word has `word_status=unknown`.

Their raw `end` is coverage stop, not return and not an upper bound on actual return. A sole first-flagged 53/54 remains a call with observed start, without a fabricated process exit.

## 5. Episodes and latch markers

### R11 — Episode identity

An episode groups observations only through R12 or R14. Its identifier is the first member observation's `id`. Other observations initially have `episode=id`.

Equal words, nearby times and touching intervals do not independently join episodes. Store fragments and standalone points each retain their own episode. Episode sharing never merges call endpoints or durations.

A new call that joins an episode does not copy the preceding call or its markers into its own `source_seqs`. Sources are not a transitive episode history.

### R12 — Ordinary epoll state

Scan positive sequences in ascending order. Unsequenced records are transparent. Maintain pending call P, initially absent, and `armed=false`.

- On kind 20: join P's episode only if P exists, armed is true, both words are known and equal, and both ownership values are `kernel`. Otherwise keep the new call's own episode. In either case make the new call pending and set armed false.
- On kind 53: apply the same possible join, then clear pending and armed.
- On kind 30: if P exists, add this sequence and `retry` to P and set armed true. Repeated retries annotate the same P. If P is absent, create nothing.
- On kind 31: if P exists, add this sequence and `timeout_completion` to P. Then clear pending and armed.
- Kinds 60 with hooks 1, 2, 5 or 6 are transparent.
- Kind 32 follows R13.
- Kind 66 follows R14.
- Every other positive-sequence record clears pending and armed.

This clearing rule includes store records, hook-3 and hook-4 failures, loss extents, file outcomes, non-wait outcomes and unmatched exits.

Marker timestamps never alter call endpoints.

### R13 — Decision B and retry-following latch completion

For a kind 32 not consumed by R14, find the nearest preceding positive-sequence record, skipping only kind-60 records with hooks 1, 2, 5 or 6. Let `RP` mean that this predecessor is kind 30.

If RP is true and that particular kind 30 annotated a pending call under R12, attach this kind-32 sequence and `latch_completion` to that call. Create no point. This applies even when either word differs, the latch word is zero, the call word is unknown, or call ownership is unknown. Do not transfer the latch word to the call.

Otherwise, create column P exactly when `val!=0`:

- RP false gives `no_kernel_wait=true`, sources containing the point alone and no notes.
- RP true gives `no_kernel_wait=false`, sources containing that retry and point, and `retry_without_observed_call`.

A zero latch with no attachment creates no observation. Then clear pending and armed in all cases.

Consequently, a latch immediately following retry evidence is never labelled as a wait with no kernel call. A call followed by a latch without a retry does not acquire an attachment merely because its word matches.

### R14 — Narrow bounded continuation

Recognise the exact positive-sequence triple q, q+1, q+2:

- q: kind 66, known word with high byte in {5,6,8,9}, flag 32 present, no flags outside {8,16,32}.
- q+1: kind 30, flags 16, `ts=end=kind66.end`.
- q+2: kind 32, flags 16, same word as kind 66, `ts=end>=kind30.ts`.

At q, clear pending and armed. Add q+1 and q+2 and notes `retry`, `latch_completion` to the kind-66 observation. Consume both markers so they receive no ordinary-scan processing. Leave pending absent and armed false.

The kind-66 observation keeps its own episode and unknown end. Unsequenced diagnostics do not interrupt this triple. No positive-sequence record may be skipped.

An unrecognised kind 66 also clears pending and armed; its following markers then follow R12–R13. In particular, a failed triple may yield a point with `no_kernel_wait=false`.

## 6. Stores, first evidence and loss

### R15 — Store state and observed starts

Kind 1 supplies store evidence. Its `end` is a probe address, never a timestamp. Maintain store state unknown, zero, or an active nonzero fragment; initially unknown.

Use the timestamp ordering and eligibility rules in R18.

- An eligible zero store without an active fragment establishes zero and creates no observation.
- Nonzero after zero starts a fragment at its store stamp.
- A changed nonzero word closes the active fragment and starts another at that stamp.
- Zero closes the active fragment.
- A same-word store appends provenance without restarting the fragment.
- Nonzero from unknown state starts a fragment with unknown start unless the first-store rule below proves a transition.

Only for the lifetime's first kind-1 record, the following earlier memory reads can prove its transition:

- Kind 2 or 32: known `val` read at `ts`.
- Kind 20/22 without 128 or 256: known `val` read at `ts`.
- Kind 20/22 with 128: known `val` read at `end`, not `ts`.
- Kind 53/54/66 without 256: retained known `val` read at `ts`, not at the later boundary.
- Kind 62/63: known `val` read at `end`.
- Kind 1 without 64 reads memory at `ts`, but by definition none precedes the lifetime's first kind 1.
- Kind 1 with 64 obtains its value from the site table, not a memory read; its ordinary store-state effect still applies.

No other kind supplies a word read. In particular, kind 50's `val` is store-state metadata, and kind 60's placeholder/payload is not a successful word read.

For first store S, an earlier read must have read stamp strictly less than `S.ts`; a positive-sequence source must also have `seq<S.seq`. Use the latest such read stamp. All reads at that latest stamp must agree on one known word different from S's nonzero word.

The anchor is disallowed if, from that read stamp through `S.ts` inclusive, any of the following occurs:

- a kind-60 word-read failure, hooks 1–5;
- an unknown-word call observation, flag 256;
- a flag-512 call observation;
- an unmatched exit, kind 67;
- a kind-61/68 loss interval intersecting this closed span, including a zero-length barrier;
- a hook-4 barrier;
- an admission refusal.

For this check, failures and unmatched exits act at `ts`; flagged call observations act at their retained `ts`. A flag-128 outcome establishes an entry-read failure at `ts` even when its kind-60 record is absent. Its known exit read can anchor a later store. A loss extent ending exactly at the anchor stamp still disqualifies that anchor; a strictly later known read may supply a new anchor. Refusals already make the upstream run INVALID.

If these conditions hold, the first nonzero store is an observed transition: `s=S.ts`. Include the positive sequences of all agreeing latest-stamp anchor records in the fragment's source set. A kind-2 anchor has no positive sequence and contributes none; its raw evidence remains in the retained stream object.

This inference uses the same completeness assumption for observed store transitions as ordinary store reconstruction. It does not certify undetectable hook loss. The stricter latest-read condition prevents an old different word from overriding a newer observation of the same word as S.

**Owner-switch sentence:** For a first nonzero store that is the lifetime's first word evidence and has no preceding loss or unknown-word evidence, set `s=null`.

That is the single sentence an owner may replace with: “For a first nonzero store that is the lifetime's first word evidence and has no preceding loss or unknown-word evidence, set `s=S.ts`, with the declared limit that a same-word re-store can make this start late.” All other rules and fields remain unchanged.

Every other unproved nonzero start remains null. Flag 8 establishes neither process birth nor an initial zero word.

Fragment base sources contain its opening store, every eligible redundant same-word store, its closing store when present, and any first-store anchors explicitly selected above. Do not include an earlier zero store merely because it established zero. A changed-word closing store belongs to both adjacent fragments' source sets.

### R16 — Closed fragments

A zero or changed-word closing store produces column S. An observed start and no call conflict gives store ownership and duration `closing.ts-start`.

An unknown start withholds duration even when the end is observed. No remainder splitting or extrapolation occurs.

### R17 — Trailing fragments and decision C

An active fragment at process exit uses column X. Add the kind-50 sequence to its sources. Exit bounds the unknown end; it is not an observed zero store or a completed wait.

Without process exit, an active trailing fragment uses T when terminal stop is at or after its first observation, otherwise Z. Neither case adds a run-record sequence; run records have sequence zero.

A trailing store is not proof of decision C. That decision concerns an announced hot-site wait whose process dies before kernel entry; those sites have no store probe in the frozen route (`H:99–108`, `H:222–224`). Do not fabricate its missing call, wait start, point or count. An orphan entry failure likewise creates no call.

### R18 — Loss barriers and on-store evidence

Barriers are:

- Kind 60, hook 4, at `ts`, labelled `store_coverage_lost`.
- Kind 61 at `ts`, with loss interval `[ts,end)`, labelled `store_coverage_lost`.
- Kind 68 at `ts`, with loss interval `[ts,end)`, labelled `address_coverage_lost`.

Process barriers and stores by timestamp; barriers precede stores at equal stamps. Store ties follow positive sequence. Coalesce barriers at one stamp, retaining all their sequences and labels.

A barrier turns an active fragment into column L, adds all coalesced barrier sequences to its sources, and resets state to unknown. It is neither an observed end nor an end bound. A barrier with no active fragment creates no observation.

Store eligibility:

- Inside any kind-61 interval, a kind-1 record is raw-only.
- Inside a kind-68 interval, a kind-1 record is eligible only with flag 64.
- Outside both, kind 1 is eligible with or without 64.

Intervals include their start and exclude their end. A zero-length extent still creates its barrier.

Flag-64 evidence inside address loss is exact table-supplied word evidence: `B:502–512` performs no memory read. It can establish zero, close/change an active fragment or start a fragment under R15. A nonzero store from unknown state still has unknown start unless R15 proves otherwise. An after-store record inside address loss remains raw-only; the frozen read path cannot emit it there (`B:321–325`, `B:491–498`).

An interval's end does not itself establish a word. New eligible evidence must do so. Sources of a new post-loss fragment do not inherit earlier barriers or pre-loss fragments. For example, when a fragment opens at sequence 5 and closes at 6 after a barrier, its sources are [5,6] unless a separately specified anchor or conflict adds a source.

Loss counters and interval lengths create no missing waits or estimated counts.

## 7. Ownership and recorder conformance

### R19 — Store/call invariant and symmetric conflict

The frozen recorder suppresses call outcomes entered under known store ownership (`B:368–378`, especially `B:369`; `B:406–424`, especially `B:407`). A store probe closes an already retained call through `user_hit` before emitting its store record (`B:225–234`, `B:252–256`, `B:489`, `B:506`). Recorder-conformant call supports and store fragments may touch but do not overlap.

For conflict checks, raw kinds 20,22,53,54,62,63,66 have support `[ts,end)`. For 53/54/66 this is uncertainty support, not completed duration.

A fragment's support runs from its first nonzero store stamp to its closing store, interrupting barrier, exit or stop. A boundary before the first observation gives empty support.

Overlap means exactly:

    max(a.start,b.start) < min(a.end,b.end)

Touching supports and zero-length supports do not overlap.

A store/call overlap is nonconformant producer evidence, although it can pass the upstream grammar. Apply both sides:

- Fragment: add `store_call_overlap` and every overlapping raw call sequence. Ownership becomes unknown; any store duration is null.
- Reconstructed call: add `store_call_overlap`, set ownership unknown, and add the fragment's base sources, including its closing/barrier/exit source when present.

“Base sources” here means the fragment's R15/R17/R18 sources before conflict additions. Do not recursively copy sources introduced by conflicts.

Keep call endpoints and completed-call duration. Kinds 62/63 have no reconstructed call to annotate, but still qualify the fragment. No side wins ownership and no store remainder is allocated.

Scenarios 49/50 are nonconformant-input witnesses, not examples of the direct-zero-write limit.

### R20 — Other call ownership qualifications

Begin with kernel ownership; apply every matching qualification:

- Flag 512: unknown ownership; add `ownership_unknown`.
- Support overlaps kind-61/68 interval: unknown ownership; add that extent's sequence and respective loss label.
- Support overlaps another raw call support from R19: unknown ownership; add `call_overlap` and that other call's sequence.
- Store conflict: R19.

These additions are cumulative and symmetric where both calls have reconstructed observations. A point barrier alone does not overlap a call support.

Flag 256 alone does not change ownership. All qualifications leave completed call endpoints and duration intact.

## 8. Exhaustive kind effects

### R21 — Process records

- 1: store-state construction or raw-only during loss; R15–R19.
- 2: raw-only witness; may additionally supply the first-store read anchor in R15. Never a store transition itself.
- 20: one call, possible episode participation.
- 22: one call, no ordinary epoll retry participation.
- 30: retry annotation or raw-only orphan marker; also R13 predecessor evidence.
- 31: timeout annotation or raw-only orphan marker.
- 32: attachment, standalone nonzero point or raw-only zero; also an R15 word read.
- 40/41/42: raw-only scheduler evidence; no wait endpoint or bound.
- 50: lifetime exit; bounds an active trailing store under R17.
- 53/54: one open call.
- 60: raw-only failure; matching, episode transparency/clearing, first-store disqualification and hook-4 barrier as specified.
- 61: raw-only loss extent; barrier and ownership qualification.
- 62/63: raw-only non-wait outcomes; failure matching, call supports and first-store exit-read evidence.
- 64: raw-only pointer witness; no word or start certificate.
- 66: one bounded call; possible R14 continuation.
- 67: raw-only unmatched exit; no synthetic entry or duration.
- 68: raw-only address-loss extent; barrier and ownership qualification.
- 65 cannot reach VALID reconstruction.

### R22 — Run records

Kinds 70,71,73,77,78,79 remain in the original stream object. Only kind 78 supplies stop for trailing-store support and R17 selection. It never supplies a call return.

Counters, settings and pending-finalization evidence create no waits and alter no call endpoints. Kinds 69/72 cannot reach VALID reconstruction. No other kind is accepted by the upstream grammar.

## 9. Isolation and comparison

### R23 — Lifetime isolation

Use upstream lifetime identities without recomputing them. Failure relations, first-store anchors, store state, episodes, supports and provenance are lifetime-local.

PID reuse starts with unknown store state and no pending call. A delayed predecessor exit does not move successor evidence. Raw-only lifetimes remain present with an empty wait-observation list.

### R24 — Ordering

Use positive sequences for episode scans, timestamp/barrier order for stores, and ascending observation id for answers. Equal timestamps never deduplicate records.

Raw ordering and run-record ordering remain upstream responsibilities; identity pass-through preserves them.

### R25 — Fixture and comparison boundary

Each scenario has `id`, neutral `description`, `inputs` and `records`. Only `inputs` and `records` affect execution. Expand and validate through STREAM-CONTRACT.md before reconstruction.

Compare the entire closed waits answer: exact integers, nulls, booleans, fields and array order. Ignore only object-key order and whitespace.

Separately check stream identity and nonmutation. Do not make authors hand-copy stream data.

## 10. Declared limits

### R26 — Same-number double loss

An undetected lost exit followed by a lost entry of the same syscall number can leave one delivered outcome containing an already combined interval. Preserve that one outcome; do not split it or invent loss evidence.

“Never merge” prohibits combining delivered outcomes. It cannot repair an undetectable association already made by the frozen recorder. Scenarios 02 and 61 have identical execution inputs.

### R27 — Before coverage, threads and direct zero writes

No initial coverage timestamp or complete birth/admission certificate is supplied. Do not invent starts before the first evidence. A first call outcome still contains its recorded call start.

Non-leader kernel calls are excluded. Kind-77 values count rejected hook hits, potentially including foreign tasks, not threads or waits.

The unprobed direct zero write in `pgstat_report_activity` can leave the recorder believing a store-owned wait is still active. The subsequent kernel call is then missing from the stream because known store ownership suppresses it. A later observed closing store can therefore produce an over-long store-timed wait with ownership `store`; this contract cannot detect the missing zero or missing call. If its start or end is otherwise unknown, the ordinary uncertainty rules still apply. An overlapping emitted call is not the expected manifestation of this limit.

Equal start/stop tracing settings cannot prove continuous delivery between them. None of these limits authorises guessed repairs.
