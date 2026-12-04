# Independent fixed-witness overlay for r4 (Refs #1007)

The 19 inputs and 19 historical audit answers remain byte-identical. Only the
snapshot-wide O.witness_record fields listed in witness-r4.json are overlaid.
All other historical fields are carried, not re-derived. R06 and R11 require
these diagnostics on earlier successful selectors as well as refused selectors.
Q objects have no witness_record field.

The values in this table were derived by hand from the contract and input JSON
records and frozen before the first r4 comparison. No evaluator output supplied
an overlay value. The final R06-only field inventory was narrowed as disclosed
below; none of its values changed after comparison. Its SHA-256 is
a04a15057c2a15684092ecd40c8a39d8770fa8d1401066f40668c9f48a964b14,
14 fields across six inputs. The initial scratch calculation of w7 was
corrected before comparison: equality at h is not itself a direct failure.

| Input | Old h and newly admitted evidence | r4 witness for every O selector |
|---|---|---|
| w1 | h=150; ordinal 3 is kind 61, ts=150, end=300. No A R11 pair; preservation changes the closed store but neither direct test fails. | null, selectors 1–2 |
| w1d | Same as w1, with unrelated new pid 8 at ordinal 3 before kind 61 at ordinal 4. A new lifetime cannot supply a direct failure in the old lifetime. | null, selectors 1–2 |
| w15 | h=100 at cut 1. New store at 140 and call at 240 start above h. The raw first-store anchor changes prior final classification; preservation alone supplies no ordinal. | null, selectors 1–2 |
| w16 | h=100 then 140. New call ordinal 2 starts 240, above both; later store starts 270. The raw anchor changes old final occupation only by preservation. | null, selectors 1–3 |
| w6 | h=260 at cut 2; ordinal 3 starts 220, strictly below h. | 3, selectors 1–3 |
| w7 | h=150. New call ordinal 3 starts exactly 150; its (0,0) start pair already belongs to H from the zero-duration call. The end pair is at 250. No direct ordinal, regardless of preservation. | null, selectors 1–2 |

The other eleven F inputs cannot introduce an r4-changed R06 witness: w1b has a
single cut; w1c starts above h; w2's failure supplies no pair at h and later
stores start above h; w5's new calls start above h and preserve the earlier
call; w14's unknown-start store is not a previously final closed store. w8 has a newly delivered kind-60 point at ts=150 below the prior W=200;
K R08/R12 selects LATE_RECORD before R06 and retains its unchanged witness.
w9–w13
exercise exits/lifetime routing, with K diagnostics taking their unchanged
precedence where applicable. f1/f1c are A-only finished inputs and contain no F
diagnostic. These plus the six table rows account for all 19 inputs.

The overlay includes unchanged direct/nullable controls (w6/w7), so it does
not depend on a candidate's claimed status or on which historical fields change.
Its closed identity set, bytes and all historical answer bytes are pinned in
witness_overlay.py. Complete typed objects are compared after composition;
there are no witness exclusions, status-based masks or ignored fields.

The first comparison rejected an overbroad w8 null overlay (type mismatch only;
the returned ordinal was not inspected). Before further comparison, w8 was
removed using the K contract and raw ts=150 < prior W=200. Its original K
answer is carried unchanged. No returned value supplied an overlay value.
