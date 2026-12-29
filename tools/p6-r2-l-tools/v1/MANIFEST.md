# Slice L lead tools: manifest (version 2, after REVIEW-P6-r2-L-tools.md)

Written 2026-12-28 for `DESIGN-P6-r2-L-r2-astra.md` section C (and records of B, D, G, H, K). Python 3.11, standard library only. Reviewed: `../REVIEW-P6-r2-L-tools.md` (first review and the re-check of version 2, both READY-with-nits; the one remaining should-fix of the re-check is the version 3 change to strip.py at the end of this file). The hashes in the table below are the ones to pin.

## Files

| File | sha256 | Purpose |
|---|---|---|
| strip.py | 41a85bbbc373cd98591548568c3d322d5bfe94cc0587666dd53aee1f538934b9 | L_TEXT_IDENTITY: byte-level proof that candidate minus guarded macro-1 branches minus the seven pins equals S |
| anchors.py | 777f00dd648f004a08ae383c071dd1b9752b857d5c7d31dd9a50607abff7dc46 | L_ANCHORS: the frozen lifetime anchors each occur exactly once in the candidate |
| preflight.py | e86d287d6b9a4d6dbd9eb6472083afe5f84dc23942b0b7fb01fcda39f2f4d4b7 | L_BIND, L_PREPROCESS, L_PREFLIGHT, L_ISOLATED, L_RETAINED, L_RUN, plus `controls` |

Test inputs (scratch, outside the deliverable): oracle S `<lead scratchpad>/Ltools/S.c` sha256 `1efccb59a422f190a35aac8a982b13b707309adbec9af7863290fbb1e7030d3a` (`git show ecdcb154...:src/core/pure_life.c`); scratch candidate `<lead scratchpad>/Ltools/cand.c` sha256 `3378f8a6344b95a2d0bab612e7de997803eeb881f0ae8a78f800e6b69babf55f` built by an unmodified copy of `L-scratch-fable/mk.py` (macro-1 bodies are stubs; `#else` arms are S bytes); "tree" `<lead scratchpad>/Ltools/tree` = `git archive c69838b8` of `src/core`, `tests/test_pipeline_p3.py`, `tests/pipeline_modes.py`, `tests/pipeline_p6/{contract_mutants.py,boundary_translations.json}`, `tests/pure_stream`, `tests/pipeline_p2`, `tests/pipeline_p3`, `contracts` (master M standing in for the qualified A4b tree); frozen bundle `~/pgwt-cache/p6-r2-g1b-root` (read only; no __pycache__ created in it).

## Invocations (PY=~/.pyenv/versions/3.11.7/bin/python3, run under `Q` as in section G/K)

```
$PY -B $TOOLS/strip.py CANDIDATE S_FILE [--controls]
$PY -B $TOOLS/anchors.py --candidate CANDIDATE --receipts $FROZEN/inventory/patch-receipts.json [--controls] [--expect-lifetime 74 --expect-unique 74]
$PY -B $TOOLS/preflight.py bind --tree AF --oracle S --qualification A4B_RECEIPT --am-baseline AMBASE --translations BT --commit AF [--controls]
$PY -B $TOOLS/preflight.py preprocess --tree AF --candidate PROTO --oracle S --frozen FROZEN --cc /usr/bin/clang --contexts standalone,isolated-AM --formatters frozen,live --out OUT [--controls]
$PY -B $TOOLS/preflight.py syntax --tree AF --candidate PROTO --cc CC [--require-version 13.3.0] --modes unset,0,1 --out OUT [--controls]
$PY -B $TOOLS/preflight.py isolated --tree AF --candidate PROTO --oracle S --frozen FROZEN --cc CC --families WM,AM --formatters raw,frozen,live --out OUT [--controls]
$PY -B $TOOLS/preflight.py retained --log $OUT/am.log --baseline AMBASE [--stale-log OLD_AM_LOG (required with --controls)] [--controls]
$PY -B $TOOLS/preflight.py run --id ID --expect N [--record FILE] -- COMMAND ARG...
$PY -B $TOOLS/preflight.py controls --tree --candidate --oracle --frozen --cc --out --am-baseline --log --stale-log
```
Exit codes: 0 pass; 1 assertion failed; 2 usage or unreadable input. Every failure prints exactly one `<RECORD> FAIL assertion=<NAME> detail=...` line (the tool's last line). Spec calls the retained comparator `preflight.py retained --log ... --baseline ... --controls`; `--permit-line` is an addition.

## Version 2 changes (mapping of each review finding)

| Review finding | Change | Control that now covers it (all RED in the re-run below) |
|---|---|---|
| 1 strip is a line scanner (should-fix) | guard-level `#else`/`#endif` must be byte-exact; a line ending in a backslash before the guard open, `#else` or `#endif` is rejected; `/* */`, string and char literals inside every macro-1 branch must terminate (small lexer) | `BS_BEFORE_ELSE` RED GUARD_CONTINUATION (reviewer's v_bs_before_else); `ENDIF_OPEN_COMMENT` RED GUARD_DIRECTIVE_FORM (v_endif_open_comment); `COMMENT_OPEN_IN_BLOCK` RED GUARD_COMMENT (v_comment_open_in_block); `ELSE_OPEN_COMMENT` RED GUARD_DIRECTIVE_FORM (v_else_open_comment); plus `BS_BEFORE_ENDIF`, `BS_BEFORE_GUARD_OPEN`, `BS_ON_GUARD_LINE`, `ENDIF_JUNK`, `ELSE_TRAILING_SPACE`, `STRING_OPEN_IN_BLOCK`, `CHAR_OPEN_IN_BLOCK`; positive `BENIGN_COMMENT_STRING_IN_BRANCH` GREEN. The reviewer's four real files also fail when run directly (log below). |
| 2 bind does not bind to the tree (should-fix) | new required `--commit` (40 lowercase hex) compared with the receipt's `commit`; dependencies now include `pure_life_build.h`, `pure_sort.h`, `pure_life_build.c`, `pure_sort.c`, `pure_stream.c`, `pure_waits.c`, `pure_accounting.c`, `pure_accounting_external.h`, `pure_waits_external.h` and `pure_life.c` (section D: the wrappers and U include or link these), and the tree's `pure_life.c` must equal S; `L_BIND_DETAIL` prints the receipt sha256 | `COMMIT_ARGUMENT_WRONG`, `COMMIT_ARGUMENT_MALFORMED`, `RECEIPT_COMMIT_ALTERED` RED BIND_COMMIT (the last is the reviewer's "not-a-commit-at-all"); `LIFE_BUILD_H_ALTERED`, `SORT_H_ALTERED`, `LIFE_BUILD_C_ALTERED` RED BIND_DEPENDENCY (altered file in a copied tree); `LIFE_BUILD_H_DEPENDENCY_REMOVED` RED BIND_INCOMPLETE; `TREE_PURE_LIFE_NOT_S` RED BIND_ORACLE |
| 3 retained accepts another commit's log; 170 not enforced; permit-line (should-fix) | requires the exact `AM_RETAINED_CONTROL RED name=port-text-absent ...` line (verified in source: contract_mutants.py line 485 at c69838b8 prints it; the real A1b log has none (grep); no fresh M-era log exists in the evidence, so its presence in a real run is INFERRED from the source); 170 enforced for baseline and log; `--permit-line` deleted; the producing command's exit status is NOT checked (reviewer's optional `--run-record` not implemented) | `STALE_LOG_FROM_OTHER_COMMIT` RED RETAINED_CONTROL (real A1b log with real A4a baseline; also run bare, exit 1, below); `PORT_TEXT_CONTROL_LINE_REMOVED/DUPLICATED/ALTERED` RED RETAINED_CONTROL; `SHORT_BASELINE` RED RETAINED_BASELINE; `VERDICT_LINE_REMOVED_SUMMARY_ADJUSTED` RED RETAINED_COUNT (its reason was RETAINED_DIFFERENCE in v1; the stricter count check now fires first; intended reason updated, still RED) |
| 4 isolated depends on include order (nit) | fixed: a first error naming either `pure_life_build.h` or `pure_sort.h` counts as MISSING_HEADER (reviewer's v_swapinc.c now gives `one=MISSING_HEADER`). Side effect: control `H_INCLUDE_DROPPED` now fails at `core_one` instead of `one`; its intended-reason set gained ISOLATED_CORE_ONE | `H_INCLUDE_DROPPED` RED ISOLATED_CORE_ONE |
| 5 elif not strictest (nit) | fixed: any `#elif*` anywhere is rejected | `ELIF_NESTED_IN_BRANCH`, `ELIF_UNGUARDED` RED ELIF_NESTED |
| 6 verdict lines `^M\d\d\.` (nit) | fixed: `^M`; a stray `MISMATCH...` line fails RETAINED_VERDICT | `STRAY_M_LINE` RED RETAINED_VERDICT |
| 7 stem check also rejects comments/strings in branches (nit) | left on purpose: strict is the safe side and the message names the line; the implementer brief should say never to write the macro name in a comment or string | existing `MACRO_IN_COMMENT_UNGUARDED` |
| 8 run forwards the child's stdout (nit) | left: native output must be forwarded (section H); consumers read only the last line, always the tool's own record | none |
| 9 --out not fresh (nit) | partly fixed: stale `*.record.json` in `--out` are deleted at start; refusing a repository path is not done (the tools cannot know the repository; the `--frozen` refusal stays) | none |

## Receipt schema for `bind` (JSON object; the lead writes it by hand from the A4b qualification record)

| key | type | meaning / check |
|---|---|---|
| `commit` | string, 40 lowercase hex | qualified A4b commit; must equal `--commit` |
| `verdict` | string | exactly `"PASS"` |
| `oracle_sha256` | string, 64 hex | equals the pinned S hash and the hash of `--oracle` |
| `am_baseline_sha256` | string, 64 hex | sha256 of the `--am-baseline` file bytes |
| `am_verdicts` | integer | line count of the baseline (170). The baseline must be sorted bytewise, duplicate-free, each line `M<nn>.<name> KILLED ...` or `M<nn>.<name> NOT_EXPRESSED...` |
| `translations_sha256` | string, 64 hex | sha256 of `--translations`; also of the tree's `tests/pipeline_p6/boundary_translations.json` |
| `dependencies` | object, path to sha256 (64 hex) | paths relative to `--tree`; must contain at least every path of REQUIRED_DEPS in preflight.py (tests/test_pipeline_p3.py, tests/pipeline_p6/contract_mutants.py, tests/pipeline_p6/boundary_translations.json, and under src/core: pure_stream.h, pure_waits.h, pure_accounting.h, pure_accounting_external.h, pure_waits_external.h, pure_life_build.h, pure_sort.h, pure_life_build.c, pure_sort.c, pure_stream.c, pure_waits.c, pure_accounting.c, pure_life.c); every listed file is re-hashed in the tree; extra paths are allowed and checked |

Example (the self-test receipt; its hashes are of the scratch tree):
```
{
 "commit": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
 "verdict": "PASS",
 "oracle_sha256": "1efccb59a422f190a35aac8a982b13b707309adbec9af7863290fbb1e7030d3a",
 "am_baseline_sha256": "6c6609a5766b19a5affba3d29e74967f7c64e1d05b1f90b71b2748d034e9522c",
 "am_verdicts": 170,
 "translations_sha256": "f80e4e47378f465798870d3ee3bbd09c7abaff4799fe0526194ce15502720efa",
 "dependencies": {
  "src/core/pure_accounting_external.h": "2c9a31b90ab54adaec2faf90244d4f0de1816ae3e67aa502bdb964530bddce78",
  "src/core/pure_waits_external.h": "7cf4e3310f81c23dc9e505999266a1387f65d144c61d7e4e47f7e23f187f829d",
  "src/core/pure_life_build.h": "1c749dd6fd9b2a93c4718d2f22a92ff5872fcb718c143a730d4024fef2506fcf",
  "src/core/pure_sort.h": "5efcc41057641c5ba67f143e64fc27d188cf9a54c9d6a36b602c79cc7732308c",
  "src/core/pure_life_build.c": "26e89e367c5bd00a0b60369519c56d2a85933a9b04d9298fc4e8121059fe5283",
  "src/core/pure_sort.c": "36242684cd485ab5524c4e7f60b6ed558f927451c0b0105a892db38590018cbd",
  "src/core/pure_stream.c": "b5fe72090ca8b19c119d0f7dbcdd55f8da1359e5ade08899296a07893d01a1c5",
  "src/core/pure_waits.c": "6852ac51a8762520a647195ed38e98fc2370c2faf282c48f78d1e9675fb9938b",
  "src/core/pure_accounting.c": "7913a7227865de725ad2b3e3b4b66ee0443879986719711eb423d294141a9f31",
  "src/core/pure_life.c": "1efccb59a422f190a35aac8a982b13b707309adbec9af7863290fbb1e7030d3a",
  "tests/test_pipeline_p3.py": "69c05228442669be4c9b14ba047fd1dda7c7dd90a7770960d30bf59dee48a7fb",
  "tests/pipeline_p6/contract_mutants.py": "587036204150d0919f81cc4c28af9b87dece337fbe533e21151ddf6f57d98c47",
  "src/core/pure_stream.h": "aa569aa5ca98b88514faa9f0c0541f1d847dd7e242bbd29a53613f0d5bcdb503",
  "src/core/pure_waits.h": "84a101da094a03ce6674ef910361705e4de49d382aec1f599b6c0e98d8ecb773",
  "src/core/pure_accounting.h": "dab1133f003fd553946fa0b488d4d3c7ebcfd8ec37031ca4ec548a5b4b01a861",
  "tests/pipeline_p6/boundary_translations.json": "f80e4e47378f465798870d3ee3bbd09c7abaff4799fe0526194ce15502720efa"
 }
}
```

## Test runs, version 2 (commands as run; outputs copied from `<lead scratchpad>/Ltools/final2/*.log`)

Same inputs as version 1 (scratch candidate from the unmodified mk.py, M tree), plus the real files `AM-RETAINED-A1b-edf017ac.log` and `AM-RETAINED-BASELINE-A4a.txt` and the reviewer's strip inputs in `scratchpad/Ltools-review/`. The synthetic retained log now carries the `AM_RETAINED_CONTROL` line and no stray `M`-initial noise line; the synthetic receipt has the new dependency list and commit `aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa`.

Note: the pp, syntax, bind, retained and run logs below were produced one edit earlier than the final preflight.py (the only later change adds ISOLATED_CORE_ONE to one isolated control's intended-reason set); the isolated log and the all-groups `controls` log below are from the final file.

### strip.py with controls on the scratch candidate (54 entries: 53 RED, 1 GREEN)
```
L_CONTROL strip ORDINARY_TOKEN_UNGUARDED RED reason=TEXT_DIFFERS
L_CONTROL strip ORDINARY_TOKEN_ELSE_ARM RED reason=TEXT_DIFFERS
L_CONTROL strip UNGUARDED_ADDITION RED reason=TEXT_DIFFERS
L_CONTROL strip ELSE_ARM_LINE_DELETED RED reason=TEXT_DIFFERS
L_CONTROL strip OMIT_PIN[1] RED reason=MISSING_PIN
L_CONTROL strip OMIT_PIN[2] RED reason=MISSING_PIN
L_CONTROL strip OMIT_PIN[3] RED reason=MISSING_PIN
L_CONTROL strip OMIT_PIN[4] RED reason=MISSING_PIN
L_CONTROL strip OMIT_PIN[5] RED reason=MISSING_PIN
L_CONTROL strip OMIT_PIN[6] RED reason=MISSING_PIN
L_CONTROL strip OMIT_PIN[7] RED reason=MISSING_PIN
L_CONTROL strip DUPLICATE_PIN[1] RED reason=DUPLICATE_PIN
L_CONTROL strip DUPLICATE_PIN[2] RED reason=DUPLICATE_PIN
L_CONTROL strip DUPLICATE_PIN[3] RED reason=DUPLICATE_PIN
L_CONTROL strip DUPLICATE_PIN[4] RED reason=DUPLICATE_PIN
L_CONTROL strip DUPLICATE_PIN[5] RED reason=DUPLICATE_PIN
L_CONTROL strip DUPLICATE_PIN[6] RED reason=DUPLICATE_PIN
L_CONTROL strip DUPLICATE_PIN[7] RED reason=DUPLICATE_PIN
L_CONTROL strip PIN_MOVED_TO_END RED reason=PIN_PLACEMENT
L_CONTROL strip PIN_VALUE_ALTERED RED reason=MISSING_PIN
L_CONTROL strip PIN_ONLY_INSIDE_GUARD RED reason=PIN_PLACEMENT
L_CONTROL strip GUARD_ENDIF_DELETED_LAST RED reason=UNBALANCED
L_CONTROL strip GUARD_ENDIF_DELETED_FIRST RED reason=GUARD_NESTED
L_CONTROL strip GUARD_ELSE_DELETED RED reason=TEXT_DIFFERS
L_CONTROL strip GUARD_DOUBLE_ELSE RED reason=DOUBLE_ELSE
L_CONTROL strip GUARD_ELIF_REPLACES_ELSE RED reason=ELIF_IN_GUARD
L_CONTROL strip GUARD_ELIF_INSERTED RED reason=ELIF_IN_GUARD
L_CONTROL strip GUARD_SPELLED_IFDEF RED reason=MACRO_SPELLING
L_CONTROL strip GUARD_SPELLED_DEFINED_ONLY RED reason=MACRO_SPELLING
L_CONTROL strip GUARD_TRAILING_SPACE RED reason=MACRO_SPELLING
L_CONTROL strip GUARD_SPELLED_COMPARE RED reason=MACRO_SPELLING
L_CONTROL strip MACRO_IN_COMMENT_UNGUARDED RED reason=MACRO_SPELLING
L_CONTROL strip MACRO_SPLICED_IN_COMMENT RED reason=MACRO_SPELLING
L_CONTROL strip GUARD_NESTED_IN_GUARD RED reason=GUARD_NESTED
L_CONTROL strip GUARD_INSIDE_OTHER_CONDITIONAL RED reason=GUARD_NESTED
L_CONTROL strip EXTRA_ENDIF RED reason=UNBALANCED
L_CONTROL strip STRAY_ELSE RED reason=UNBALANCED
L_CONTROL strip BS_BEFORE_ELSE RED reason=GUARD_CONTINUATION
L_CONTROL strip BS_BEFORE_ENDIF RED reason=GUARD_CONTINUATION
L_CONTROL strip BS_BEFORE_GUARD_OPEN RED reason=GUARD_CONTINUATION
L_CONTROL strip BS_ON_GUARD_LINE RED reason=MACRO_SPELLING
L_CONTROL strip ENDIF_OPEN_COMMENT RED reason=GUARD_DIRECTIVE_FORM
L_CONTROL strip ELSE_OPEN_COMMENT RED reason=GUARD_DIRECTIVE_FORM
L_CONTROL strip ENDIF_JUNK RED reason=GUARD_DIRECTIVE_FORM
L_CONTROL strip ELSE_TRAILING_SPACE RED reason=GUARD_DIRECTIVE_FORM
L_CONTROL strip COMMENT_OPEN_IN_BLOCK RED reason=GUARD_COMMENT
L_CONTROL strip STRING_OPEN_IN_BLOCK RED reason=GUARD_LITERAL
L_CONTROL strip CHAR_OPEN_IN_BLOCK RED reason=GUARD_LITERAL
L_CONTROL strip ELIF_NESTED_IN_BRANCH RED reason=ELIF_NESTED
L_CONTROL strip ELIF_UNGUARDED RED reason=ELIF_NESTED
L_CONTROL strip CR_BYTE RED reason=BYTE_SANITY
L_CONTROL strip S_FILE_ALTERED RED reason=S_HASH
L_CONTROL strip CANDIDATE_IS_S RED reason=MISSING_PIN
L_CONTROL strip BENIGN_COMMENT_STRING_IN_BRANCH GREEN reason=balanced comments and strings still PASS
L_CONTROLS strip red=54 total=54
L_TEXT_IDENTITY PASS guards=14 pins=7
exit=0
```
### strip.py on the reviewer's four demonstrating inputs and the unmodified candidate
```
v_bs_before_else.c: L_TEXT_IDENTITY FAIL assertion=GUARD_CONTINUATION detail=line 1125: the line before #else ends with a backslash
v_endif_open_comment.c: L_TEXT_IDENTITY FAIL assertion=GUARD_DIRECTIVE_FORM detail=line 1256: guard-level directive must be exactly '#endif', found '#endif /* open'
v_comment_open_in_block.c: L_TEXT_IDENTITY FAIL assertion=GUARD_COMMENT detail=unterminated /* comment inside a macro-1 branch
v_else_open_comment.c: L_TEXT_IDENTITY FAIL assertion=GUARD_DIRECTIVE_FORM detail=line 1126: guard-level directive must be exactly '#else', found '#else /* open'
v_orig.c: L_TEXT_IDENTITY PASS guards=14 pins=7
```
### strip.py on S itself (unchanged behaviour)
```
L_TEXT_IDENTITY FAIL assertion=MISSING_PIN detail=pin 1 (LIFE_TAGS) occurs 0 times
exit=1
```
### anchors.py on S and on the candidate, with controls (unchanged)
```
L_ANCHORS_DETAIL receipts_selected=438 candidate_sha256=1efccb59a422f190a35aac8a982b13b707309adbec9af7863290fbb1e7030d3a receipts_sha256=021083f259debba43d44c7ad1e7e059b7af5d711eae2c9cfbe1c67af1ca4e576
L_CONTROL anchors DELETE_EACH RED reason=ANCHOR_MISSING trials=74
L_CONTROL anchors DUPLICATE_EACH RED reason=ANCHOR_DUPLICATE trials=74
L_CONTROL anchors EMPTY_CANDIDATE RED reason=ANCHOR_MISSING trials=1
L_CONTROL anchors RECEIPT_DROPPED RED reason=COUNT_MISMATCH trials=1
L_CONTROL anchors RECEIPT_OCCURRENCE_CHANGED RED reason=COUNT_MISMATCH trials=1
L_CONTROL anchors RECEIPT_KIND_CHANGED RED reason=COUNT_MISMATCH trials=1
L_CONTROL anchors RECEIPT_TARGET_CHANGED RED reason=COUNT_MISMATCH trials=1
L_CONTROL anchors NO_RECEIPTS RED reason=NO_ANCHORS trials=1
L_CONTROL anchors E2E_DELETE RED reason=ANCHOR_MISSING trials=1
L_CONTROL anchors E2E_DUPLICATE RED reason=ANCHOR_DUPLICATE trials=1
L_CONTROL anchors E2E_ABSENT_CANDIDATE RED reason=INPUT trials=1
L_ANCHORS lifetime=74 unique=74
exit=0
L_ANCHORS_DETAIL receipts_selected=438 candidate_sha256=3378f8a6344b95a2d0bab612e7de997803eeb881f0ae8a78f800e6b69babf55f receipts_sha256=021083f259debba43d44c7ad1e7e059b7af5d711eae2c9cfbe1c67af1ca4e576
L_CONTROL anchors DELETE_EACH RED reason=ANCHOR_MISSING trials=74
L_CONTROL anchors DUPLICATE_EACH RED reason=ANCHOR_DUPLICATE trials=74
L_CONTROL anchors EMPTY_CANDIDATE RED reason=ANCHOR_MISSING trials=1
L_CONTROL anchors RECEIPT_DROPPED RED reason=COUNT_MISMATCH trials=1
L_CONTROL anchors RECEIPT_OCCURRENCE_CHANGED RED reason=COUNT_MISMATCH trials=1
L_CONTROL anchors RECEIPT_KIND_CHANGED RED reason=COUNT_MISMATCH trials=1
L_CONTROL anchors RECEIPT_TARGET_CHANGED RED reason=COUNT_MISMATCH trials=1
L_CONTROL anchors NO_RECEIPTS RED reason=NO_ANCHORS trials=1
L_CONTROL anchors E2E_DELETE RED reason=ANCHOR_MISSING trials=1
L_CONTROL anchors E2E_DUPLICATE RED reason=ANCHOR_DUPLICATE trials=1
L_CONTROL anchors E2E_ABSENT_CANDIDATE RED reason=INPUT trials=1
L_ANCHORS lifetime=74 unique=74
exit=0
```
### preprocess (cell lines elided)
```
L_CONTROL preprocess ORDINARY_TOKEN_UNGUARDED RED reason=PP_DIFFERENCE
L_CONTROL preprocess ORDINARY_TOKEN_ELSE_ARM RED reason=PP_DIFFERENCE
L_CONTROL preprocess UNAPPROVED_STATIC_ASSERT RED reason=PP_DIFFERENCE
L_CONTROL preprocess APPROVED_ASSERTION_REMOVED RED reason=PP_DIFFERENCE
L_PP_FORMATTER_HASHES {"frozen": {"pipeline_p6/contract_mutants.py": "f0a2ab198711107102f2803d0b43c7181ff599309a3271358563ca3bfa9c74b0", "test_pipeline_p3.py": "69c05228442669be4c9b14ba047fd1dda7c7dd90a7770960d30bf59dee48a7fb"}, "live": {"p
L_PP_RECORD sha256=ca9d89c581c2417b1204a3ea178b144390e5f637d57115123551253cfa446b0e
L_PREPROCESS PASS contexts=standalone,isolated-AM formatters=frozen,live modes=unset,0 nonassert_differences=0
exit=0
```
### syntax
```
L_CONTROL syntax STRICT_SYNTAX_ERROR RED reason=COMPILE mode=unset
L_CONTROL syntax WERROR_UNUSED_STATIC RED reason=COMPILE mode=unset
L_CONTROL syntax ERROR_ONLY_AT_MACRO_1 RED reason=COMPILE mode=1
L_PP_RECORD sha256=6aab853babab03844a3ec3ec5b47feed5f31bed8a36e161d5e5e1ce152088050
L_PREFLIGHT compiler=Apple-clang-17.0.0 modes=unset,0,1 diagnostics=0 PASS
exit=0
```
### isolated with controls, then the reviewer's v_swapinc.c (last line)
```
L_CONTROL isolated H_EXPOSED_UNCONDITIONALLY RED reason=ISOLATED_UNSET
L_CONTROL isolated H_INCLUDE_DROPPED RED reason=ISOLATED_CORE_ONE
L_PP_RECORD sha256=d16b01c554a3ffe1a20fea8751de2d1de84ec2a26e64e7de7d94fe10826facf2
L_ISOLATED compiler=Apple-clang-17.0.0 family=WM formatter=raw s_unset=PASS s_zero=PASS s_one=PASS unset=PASS zero=PASS one=MISSING_HEADER core_one=PASS
L_ISOLATED compiler=Apple-clang-17.0.0 family=WM formatter=frozen s_unset=PASS s_zero=PASS s_one=PASS unset=PASS zero=PASS one=MISSING_HEADER core_one=PASS
L_ISOLATED compiler=Apple-clang-17.0.0 family=WM formatter=live s_unset=PASS s_zero=PASS s_one=PASS unset=PASS zero=PASS one=MISSING_HEADER core_one=PASS
L_ISOLATED compiler=Apple-clang-17.0.0 family=AM formatter=raw s_unset=PASS s_zero=PASS s_one=PASS unset=PASS zero=PASS one=MISSING_HEADER core_one=PASS
L_ISOLATED compiler=Apple-clang-17.0.0 family=AM formatter=frozen s_unset=PASS s_zero=PASS s_one=PASS unset=PASS zero=PASS one=MISSING_HEADER core_one=PASS
L_ISOLATED compiler=Apple-clang-17.0.0 family=AM formatter=live s_unset=PASS s_zero=PASS s_one=PASS unset=PASS zero=PASS one=MISSING_HEADER core_one=PASS
exit=0
L_ISOLATED compiler=Apple-clang-17.0.0 family=AM formatter=raw s_unset=PASS s_zero=PASS s_one=PASS unset=PASS zero=PASS one=MISSING_HEADER core_one=PASS
```
### bind with controls, then bind without --commit
```
L_CONTROL bind COMMIT_ARGUMENT_WRONG RED reason=BIND_COMMIT
L_CONTROL bind COMMIT_ARGUMENT_MALFORMED RED reason=BIND_COMMIT
L_CONTROL bind RECEIPT_COMMIT_ALTERED RED reason=BIND_COMMIT
L_CONTROL bind LIFE_BUILD_H_ALTERED RED reason=BIND_DEPENDENCY
L_CONTROL bind SORT_H_ALTERED RED reason=BIND_DEPENDENCY
L_CONTROL bind LIFE_BUILD_C_ALTERED RED reason=BIND_DEPENDENCY
L_CONTROL bind LIFE_BUILD_H_DEPENDENCY_REMOVED RED reason=BIND_INCOMPLETE
L_CONTROL bind TREE_PURE_LIFE_NOT_S RED reason=BIND_ORACLE
L_CONTROL bind VERDICT_NOT_PASS RED reason=BIND_VERDICT
L_CONTROL bind RECEIPT_KEY_REMOVED RED reason=BIND_INCOMPLETE
L_CONTROL bind FORMATTER_DEPENDENCY_REMOVED RED reason=BIND_INCOMPLETE
L_CONTROL bind FORMATTER_HASH_ALTERED RED reason=BIND_DEPENDENCY
L_CONTROL bind ORACLE_HASH_ALTERED RED reason=BIND_ORACLE
L_CONTROL bind BASELINE_HASH_ALTERED RED reason=BIND_BASELINE_HASH
L_CONTROL bind BASELINE_VERDICT_CHANGED RED reason=BIND_BASELINE_HASH
L_CONTROL bind BASELINE_LINE_REMOVED RED reason=BIND_BASELINE_COUNT
L_CONTROL bind TRANSLATIONS_ALTERED RED reason=BIND_TRANSLATIONS
L_CONTROL bind TRANSLATIONS_HASH_IN_RECEIPT_ALTERED RED reason=BIND_TRANSLATIONS
L_BIND_DETAIL commit=aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa receipt_sha256=6794a9d20c26059db49ccf179aa91351343a84caf82811dc8331584c975fc752
L_BIND PASS life=S am_verdicts=170 translations=f80e4e47378f465798870d3ee3bbd09c7abaff4799fe0526194ce15502720efa
exit=0
L_BIND FAIL assertion=USAGE detail=bind needs --commit
exit=2
```
### retained with controls (synthetic log, real stale A1b log), then the real A1b log bare
```
L_CONTROL retained STALE_LOG_FROM_OTHER_COMMIT RED reason=RETAINED_CONTROL
L_CONTROL retained PORT_TEXT_CONTROL_LINE_REMOVED RED reason=RETAINED_CONTROL
L_CONTROL retained PORT_TEXT_CONTROL_LINE_DUPLICATED RED reason=RETAINED_CONTROL
L_CONTROL retained PORT_TEXT_CONTROL_LINE_ALTERED RED reason=RETAINED_CONTROL
L_CONTROL retained STRAY_M_LINE RED reason=RETAINED_VERDICT
L_CONTROL retained SHORT_BASELINE RED reason=RETAINED_BASELINE
L_CONTROL retained VERDICT_TEXT_CHANGED RED reason=RETAINED_DIFFERENCE
L_CONTROL retained VERDICT_LINE_REMOVED RED reason=RETAINED_SUMMARY
L_CONTROL retained VERDICT_LINE_DUPLICATED RED reason=RETAINED_DUPLICATE
L_CONTROL retained VERDICT_KILLED_TO_SURVIVED RED reason=RETAINED_VERDICT
L_CONTROL retained VERDICT_CHANGED_SUMMARY_ADJUSTED RED reason=RETAINED_VERDICT
L_CONTROL retained VERDICT_LINE_REMOVED_SUMMARY_ADJUSTED RED reason=RETAINED_COUNT
L_CONTROL retained SUMMARY_SURVIVED RED reason=RETAINED_SUMMARY
L_CONTROL retained SUMMARY_REMOVED RED reason=RETAINED_SUMMARY
L_CONTROL retained TIMING_REMOVED RED reason=RETAINED_TIMING
L_CONTROL retained INFRASTRUCTURE_LINE RED reason=RETAINED_INFRASTRUCTURE
L_CONTROL retained PARTIAL_RUN_MARKER RED reason=RETAINED_INFRASTRUCTURE
L_CONTROL retained VERDICT_MUTATED_BASELINE_UNCHANGED RED reason=RETAINED_DIFFERENCE
L_RETAINED PASS verdicts=170 differences=0
exit=0
L_RETAINED FAIL assertion=RETAINED_CONTROL detail=log lacks exactly one `AM_RETAINED_CONTROL RED name=port-text-absent mutant=M62.allocate-reuse-gap assertion=PORT_TEXT_MISSING verdict=none` (a log from before the port-text control, i.e. another commit)
exit=1
```
### run
```
L_RUN_DETAIL {"id": "t1", "argv": ["~/.pyenv/versions/3.11.7/bin/python3", "-c", "import sys; sys.exit(7)"], "expect": 7, "exit": 7, "duration_s": 0.009}
L_RUN id=t1 exit=7
exit=0
L_RUN_DETAIL {"id": "t2", "argv": ["~/.pyenv/versions/3.11.7/bin/python3", "-c", "import sys; sys.exit(7)"], "expect": 0, "exit": 7, "duration_s": 0.009}
L_RUN FAIL assertion=EXIT_MISMATCH detail=id=t2 expected exit 0, child exited 7
exit=1
```
### controls (all groups)
```
L_CONTROL bind COMMIT_ARGUMENT_WRONG RED reason=BIND_COMMIT
L_CONTROL bind COMMIT_ARGUMENT_MALFORMED RED reason=BIND_COMMIT
L_CONTROL bind RECEIPT_COMMIT_ALTERED RED reason=BIND_COMMIT
L_CONTROL bind LIFE_BUILD_H_ALTERED RED reason=BIND_DEPENDENCY
L_CONTROL bind SORT_H_ALTERED RED reason=BIND_DEPENDENCY
L_CONTROL bind LIFE_BUILD_C_ALTERED RED reason=BIND_DEPENDENCY
L_CONTROL bind LIFE_BUILD_H_DEPENDENCY_REMOVED RED reason=BIND_INCOMPLETE
L_CONTROL bind TREE_PURE_LIFE_NOT_S RED reason=BIND_ORACLE
L_CONTROL bind VERDICT_NOT_PASS RED reason=BIND_VERDICT
L_CONTROL bind RECEIPT_KEY_REMOVED RED reason=BIND_INCOMPLETE
L_CONTROL bind FORMATTER_DEPENDENCY_REMOVED RED reason=BIND_INCOMPLETE
L_CONTROL bind FORMATTER_HASH_ALTERED RED reason=BIND_DEPENDENCY
L_CONTROL bind ORACLE_HASH_ALTERED RED reason=BIND_ORACLE
L_CONTROL bind BASELINE_HASH_ALTERED RED reason=BIND_BASELINE_HASH
L_CONTROL bind BASELINE_VERDICT_CHANGED RED reason=BIND_BASELINE_HASH
L_CONTROL bind BASELINE_LINE_REMOVED RED reason=BIND_BASELINE_COUNT
L_CONTROL bind TRANSLATIONS_ALTERED RED reason=BIND_TRANSLATIONS
L_CONTROL bind TRANSLATIONS_HASH_IN_RECEIPT_ALTERED RED reason=BIND_TRANSLATIONS
L_CONTROL preprocess ORDINARY_TOKEN_UNGUARDED RED reason=PP_DIFFERENCE
L_CONTROL preprocess ORDINARY_TOKEN_ELSE_ARM RED reason=PP_DIFFERENCE
L_CONTROL preprocess UNAPPROVED_STATIC_ASSERT RED reason=PP_DIFFERENCE
L_CONTROL preprocess APPROVED_ASSERTION_REMOVED RED reason=PP_DIFFERENCE
L_CONTROL syntax STRICT_SYNTAX_ERROR RED reason=COMPILE mode=unset
L_CONTROL syntax WERROR_UNUSED_STATIC RED reason=COMPILE mode=unset
L_CONTROL syntax ERROR_ONLY_AT_MACRO_1 RED reason=COMPILE mode=1
L_CONTROL isolated H_EXPOSED_UNCONDITIONALLY RED reason=ISOLATED_UNSET
L_CONTROL isolated H_INCLUDE_DROPPED RED reason=ISOLATED_CORE_ONE
L_CONTROL retained STALE_LOG_FROM_OTHER_COMMIT RED reason=RETAINED_CONTROL
L_CONTROL retained PORT_TEXT_CONTROL_LINE_REMOVED RED reason=RETAINED_CONTROL
L_CONTROL retained PORT_TEXT_CONTROL_LINE_DUPLICATED RED reason=RETAINED_CONTROL
L_CONTROL retained PORT_TEXT_CONTROL_LINE_ALTERED RED reason=RETAINED_CONTROL
L_CONTROL retained STRAY_M_LINE RED reason=RETAINED_VERDICT
L_CONTROL retained SHORT_BASELINE RED reason=RETAINED_BASELINE
L_CONTROL retained VERDICT_TEXT_CHANGED RED reason=RETAINED_DIFFERENCE
L_CONTROL retained VERDICT_LINE_REMOVED RED reason=RETAINED_SUMMARY
L_CONTROL retained VERDICT_LINE_DUPLICATED RED reason=RETAINED_DUPLICATE
L_CONTROL retained VERDICT_KILLED_TO_SURVIVED RED reason=RETAINED_VERDICT
L_CONTROL retained VERDICT_CHANGED_SUMMARY_ADJUSTED RED reason=RETAINED_VERDICT
L_CONTROL retained VERDICT_LINE_REMOVED_SUMMARY_ADJUSTED RED reason=RETAINED_COUNT
L_CONTROL retained SUMMARY_SURVIVED RED reason=RETAINED_SUMMARY
L_CONTROL retained SUMMARY_REMOVED RED reason=RETAINED_SUMMARY
L_CONTROL retained TIMING_REMOVED RED reason=RETAINED_TIMING
L_CONTROL retained INFRASTRUCTURE_LINE RED reason=RETAINED_INFRASTRUCTURE
L_CONTROL retained PARTIAL_RUN_MARKER RED reason=RETAINED_INFRASTRUCTURE
L_CONTROL retained VERDICT_MUTATED_BASELINE_UNCHANGED RED reason=RETAINED_DIFFERENCE
L_CONTROL run CHILD_EXIT_7_EXPECT_0 RED reason=EXIT_MISMATCH
L_CONTROL run CHILD_EXIT_0_EXPECT_7 RED reason=EXIT_MISMATCH
L_CONTROL run CHILD_KILLED_EXPECT_0 RED reason=EXIT_MISMATCH
L_CONTROL run CHILD_ABSENT RED reason=RUN_LAUNCH
L_CONTROL run CHILD_EXIT_7_EXPECT_7 GREEN reason=matching exit is accepted and printed after the child exit
L_PREFLIGHT_CONTROLS PASS groups=6 red=45
exit=0
```

## Choices the specification left open (strictest reading taken)

strip.py
1. Guard line must match the 61 bytes exactly; any other line (or any line-splice-joined text) containing the case-insensitive stem `p6_external` is rejected (`MACRO_SPELLING`), including in comments, `#else` arms and guarded branches. Guard must open at conditional depth 0 (not inside another `#if`); no nested guard.
2. Any `#elif/#elifdef/#elifndef` anywhere in the candidate is rejected (`ELIF_IN_GUARD` directly inside a guard, `ELIF_NESTED` elsewhere; S has none); other nested conditionals inside a branch are matched by depth and allowed. A second `#else` is rejected. CR and NUL bytes are rejected. Guard-level `#else`/`#endif` lines must be byte-exact; no backslash may end the line before any guard directive; comments, strings and char literals in a macro-1 branch must terminate (version 2).
3. The seven pins are whole-line byte matches; each must occur exactly once in the whole file (guarded or not), outside any guard and any other conditional. Placement is also enforced (strict reading of "after the corresponding defining branch" and "immediately after its retained definition"): pins 1-6 must directly follow (other pins ignored) the `#endif` of a guard whose macro-1 branch `#define`s that pin's name; the raw-key pin must directly follow a `#define COW_RAW_KEY` line. Order among pins is not enforced.
4. S file sha256 is checked against the pinned 1efccb59... before anything else (`S_HASH`). At least one guard is required (`NO_GUARD`). A guard without `#else` is allowed.
5. The tool is a line-oriented directive scanner, not a C lexer.

anchors.py
6. `lifetime` = number of distinct decoded `before` byte strings selected; `unique` = how many of them occur exactly once in the candidate (overlapping matches counted). Tool also fails `COUNT_MISMATCH` if either differs from `--expect-lifetime/--expect-unique` (default 74/74, the spec's numbers; overridable, and never printed from the default). `baseline_occurrences` must be the integer 1 (null excluded). Zero anchors fails.

preflight.py
7. `bind`: the A4b qualification receipt format is not specified; I defined a JSON object with keys commit, verdict (must be PASS), oracle_sha256, am_baseline_sha256, am_verdicts, translations_sha256, dependencies (path under --tree to sha256; must include both formatter modules, the three headers and tests/pipeline_p6/boundary_translations.json; all are re-hashed). Baseline must be LC_ALL=C sorted, duplicate-free, every line `M<nn>.<name> KILLED|NOT_EXPRESSED`, count equal to the receipt. `--translations` must equal the receipt and the tree copy. `life=S` is printed only after the oracle hash equals both the pinned hash and the receipt.
8. `preprocess`: the standalone context is unformatted (raw); the frozen/live formatters apply to the isolated-AM context only; requesting formatters without that context is a usage failure. The "seven exact expanded approved assertions" are measured, not guessed: S with the seven pins inserted at the candidate's pin positions is preprocessed in the same cell and diffed against S (must be exactly seven added lines, none removed); those lines are then required (as a multiset) among the lines the candidate adds; every other difference counts in `nonassert_differences`. Blank lines are dropped first. The candidate must be identical between unset and 0. Precondition: the candidate passes strip.py's identity check.
9. Formatters are the actual `test_pipeline_p3.statement_lines` and `contract_mutants.generated_c`, executed in a child interpreter (frozen = bundle tree, live = --tree). The counter header is extracted from the same tree's `contract_mutants.py` and its sha256 must be a frozen `generated-source life_counter.h` receipt output.
10. `syntax`: flags are `-std=c11 -O2 -g -Wall -Wextra -Werror -pedantic -fsyntax-only -I tree/src/core`; success requires exit 0 AND empty stderr. Compiler token: `Apple-clang-17.0.0`, `clang-X`, or `gcc-X` (X from the version banner; --require-version compares X).
11. `isolated`: AM directories also contain the generated `life_counter.h` (spec K says only the three headers, but AM needs the forced include; see conflicts). One line per family and formatter, with extra columns `s_unset s_zero s_one` (oracle compiled in the same directory) and `core_one` (macro 1 with `-I tree/src/core`, must PASS). `one=MISSING_HEADER` requires the first error to name `pure_life_build.h`.
12. `retained` (version 2): any INFRASTRUCTURE, FAIL or AM_RETAINED_PARTIAL line fails (no escape hatch); exactly one line equal to the `AM_RETAINED_CONTROL RED name=port-text-absent ...` line; exactly 170 verdict lines (lines starting `M`) and a baseline of exactly 170 distinct lines, enforced as constants; exactly one `AM_RETAINED` line whose ids=91, survived=0, invalid=0, query=PASS and counts agree with the verdict lines; last non-empty line starts with `TIMING `; sorted verdict lines equal the baseline.
13. `run`: `L_RUN id=<id> exit=<n>` is printed only when the child's exit equals `--expect` (spec both says it is printed after the real exit and that a mismatch fails); on mismatch only `L_RUN FAIL assertion=EXIT_MISMATCH ...` is printed, so a grep for `^L_RUN id=` can never see a mismatched run. A child killed by a signal has exit -N. A `L_RUN_DETAIL` JSON line (argv, expect, exit, duration) precedes it.
14. Every `syntax/isolated/preprocess` run writes `<name>.record.json` (argv, exit, duration, diagnostic count, stderr hash and text) under --out and prints its sha256 as `L_PP_RECORD`; extra detail lines (`L_PP_CELL`, `L_PP_FORMATTER_HASHES`, `L_ANCHORS_DETAIL`, `L_CONTROLS`) precede the final record.

### Conflicts or tensions in the specification (stricter side implemented)
- K says isolated directories contain "only C plus pure_stream.h, pure_waits.h, pure_accounting.h" while the same sentence and C line 77 need a generated counter header for AM: AM directories hold exactly those four headers plus the C file.
- C line 76 / H line 139 say `L_RUN ... exit=<actual>` is printed after the child's exit, and that `run --expect N` fails on any other exit: resolved as choice 13.
- C line 73 says strip "removes exactly one occurrence of each approved common pin" while B says the pins are "unguarded additions" written "after the corresponding defining branch": strip also enforces that placement (choice 3); a candidate placing a pin elsewhere fails `PIN_PLACEMENT`.
- G's L1 anchors command passes no count, K says `lifetime=74 unique=74`: counts are measured; 74/74 is enforced as an expectation (choice 6).
- K's `preprocess` record lists `formatters=frozen,live` while C line 77 also demands a strict standalone pass (no formatter): standalone is raw.

## Not tested
- gcc of any version (a fake wrapper only exercised the version parsing); gcc diagnostics format for `MISSING_HEADER` / the `diagnostics` count is untested (patterns for both are in the code). No Linux, no Ubuntu, no EL8/EL9.
- The live formatter after slice A4b: "live" here is master M's `test_pipeline_p3.py`/`contract_mutants.py` in a scratch tree; the real qualified-A4b tree was not available.
- `bind` against a real A4b qualification receipt (format invented, choice 7): only a synthetic receipt derived from the scratch tree was used. `retained` against a real `am.log`: only a synthetic log (shuffled baseline lines plus an `AM_RETAINED` line and a `TIMING` line). The real log's format of non-verdict lines is unverified.
- Any candidate other than the `mk.py` scratch one: its macro-1 bodies are stubs, so no real adapter code was preprocessed or compiled; the macro-1 path through `syntax`/`isolated` `core_one` compiled only the stub.
- The `--out`-inside-frozen refusal was exercised only on a scratch directory pair, never against the real bundle (deliberately). `syntax` has no frozen option and does not refuse such an output path.
- `syntax --controls` requires modes to include 1 (the macro-1-only control); with `--modes unset,0` the control would fail rather than skip.
- Directive scanning in strip.py ignores comments/strings/backslash-continued directives. Anchors counts raw bytes, so an anchor inside a macro-1 branch counts.
- No run under `scripts/check-lock.sh` or `Q`, no `check-brief.sh`, no run on any real L1 or L2 candidate, no anything from section K that needs the real A4b commit (`AF`, `A4B_RECEIPT`, `BT`).
- `strip.py`'s own `--controls` and `anchors.py`'s are not run against the unmodified review copies (no reviewer yet); the tools were not mutation-tested beyond the listed controls.

- Version 2 additions not tested: the strip lexer ignores digraphs, trigraphs and splices inside literals; `retained` was never run on a real log from a run that prints the `AM_RETAINED_CONTROL` line (synthetic only); the producing command exit status is not bound.

## Version 3 of strip.py (lead, 2026-12-28): one-line change after the re-check

The re-check of version 2 (`REVIEW-P6-r2-L-tools.md`, section "Re-check of version 2", remaining item 1) showed that a backslash followed by a space or tab before a guard directive still passed, while clang splices that line. The two `endswith(b'\\')` tests on the line before a guard directive now strip trailing space, tab, form feed and vertical tab first (`.rstrip(b' \t\f\v')`). No other change. Version 2 hash was 7460fa9448cc6cf53e5503290182003e8089b0564fecc1d9920e4c5573eeedb8; version 3 is 41a85bbbc373cd98591548568c3d322d5bfe94cc0587666dd53aee1f538934b9. `anchors.py` and `preflight.py` are unchanged from version 2.

Runs on the version 3 bytes (lead, Mac, python 3.11.7), inputs from the reviewer's and the author's scratch directories:

```
strip.py x_bs_space_before_else.c S.c        -> L_TEXT_IDENTITY FAIL assertion=GUARD_CONTINUATION detail=line 1125: the line before #else ends with a backslash (exit 1)
strip.py x_bs_space_before_endif.c S.c       -> L_TEXT_IDENTITY FAIL assertion=GUARD_CONTINUATION detail=line 1255: the line before #endif ends with a backslash (exit 1)
strip.py x_bs_space_before_guard_open.c S.c  -> L_TEXT_IDENTITY FAIL assertion=GUARD_CONTINUATION detail=line 1083: the line before the guard ends with a backslash (exit 1)
strip.py cand.c S.c                          -> L_TEXT_IDENTITY PASS guards=14 pins=7 (exit 0)
strip.py cand.c S.c --controls               -> L_CONTROLS strip red=54 total=54, then L_TEXT_IDENTITY PASS guards=14 pins=7 (exit 0)
```

Left open after the re-check, to be stated in the brief: an apostrophe in directive text inside a macro-1 branch (for example `#error don't`) is rejected; `bind` does not notice a changed tree file the receipt does not list; `retained` cannot tell a log made before the last C edit from one made after it, so the implementer must produce that log after the last edit and report the command's exit; the control line `AM_RETAINED_CONTROL RED name=port-text-absent` was confirmed in the source at c69838b8, not yet in a real log.

## Version 4 (lead, 2026-12-29): `preflight.py` compiles for real instead of `-fsyntax-only`

preflight.py sha256 is now `e86d287d6b9a4d6dbd9eb6472083afe5f84dc23942b0b7fb01fcda39f2f4d4b7` (version 3 was `e3ea50485d608e8638568bc0188052915eaa20a1932dc1fe12fb12777cae3406`). strip.py and anchors.py are unchanged.

Found by the tool's own control on the first gcc run (gate box, gcc 13.3.0, 2026-12-29T03:56Z): `L_CONTROL syntax WERROR_UNUSED_STATIC NOT_RED got=passed`, then `L_PREFLIGHT FAIL assertion=CONTROLS`. gcc gives no unused-static-function diagnostic under `-fsyntax-only`, so the strict check was weaker on gcc than on Apple clang.

Change, by the lead: the three compile calls (`syntax`, and the two of `isolated`) pass `-c -o /dev/null` (`os.devnull`) in place of `-fsyntax-only`, and the header comment says so. Nothing else changed. The tool still never links or executes project C. Choice 10 below ("`syntax`: flags …") now reads with `-c -o /dev/null`.

Runs on the version 4 bytes, on master e7a683c4ecbf09ac520ffd6ce95ef6a78891f26c (tree 7cfc9f902745ae76cf6987061c07604491335e58) with the scratch candidate `cand.c` (sha256 3378f8a6344b95a2d0bab612e7de997803eeb881f0ae8a78f800e6b69babf55f); every command with `--controls`:

```
Mac, Apple clang 17.0.0 (record /private/tmp/pgwt-l1-pre/runs.txt)
L_TEXT_IDENTITY PASS guards=14 pins=7
L_ANCHORS lifetime=74 unique=74
L_PREPROCESS PASS contexts=standalone,isolated-AM formatters=frozen,live modes=unset,0 nonassert_differences=0
L_PREFLIGHT compiler=Apple-clang-17.0.0 modes=unset,0,1 diagnostics=0 PASS
L_ISOLATED compiler=Apple-clang-17.0.0 family={WM,AM} formatter={raw,frozen,live} s_unset=PASS s_zero=PASS s_one=PASS unset=PASS zero=PASS one=MISSING_HEADER core_one=PASS   (six records)
L_RETAINED PASS verdicts=170 differences=0   (on the lead's A4b qualification log)
L_BIND PASS life=S am_verdicts=170 translations=adf06d7a0756ea684bb9903ade842f204a74f40775274629ac9ae67bca1074a5

Gate box, Ubuntu 24.04, gcc 13.3.0, Python 3.12.3 (logs /private/tmp/pgwt-l1-pre/gcc-box/)
L_CONTROL syntax WERROR_UNUSED_STATIC RED reason=COMPILE mode=unset
L_PREFLIGHT compiler=gcc-13.3.0 modes=unset,0,1 diagnostics=0 PASS
L_ISOLATED compiler=gcc-13.3.0 family={WM,AM} formatter={raw,frozen,live} s_unset=PASS s_zero=PASS s_one=PASS unset=PASS zero=PASS one=MISSING_HEADER core_one=PASS   (six records)
```

Not reviewed by a second agent: this three-call substitution. Its evidence is the control that was not RED before and is RED now on gcc, with every other control still RED on both compilers.
