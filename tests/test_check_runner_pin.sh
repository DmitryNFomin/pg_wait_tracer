#!/usr/bin/env bash
# test_check_runner_pin.sh — unit + BYPASS suite for scripts/check-runner-pin.sh
# (the runner-image pin and the -Werror=implicit-function-declaration flag,
# 2026-10-22 ubuntu-latest -> 26.04 image roll).
#
# Two halves, and the second is the point:
#   TRUE POSITIVE  — the guard goes red on each shape it exists to catch
#                    (a floating label anywhere, in any file, in any job, in a
#                    ternary fallback, behind a reassuring comment; a CFLAGS
#                    that lost the flag; a recipe that stopped passing CFLAGS).
#   CANNOT-SEE     — every way the guard could be made BLIND must REFUSE, not
#                    approve: no workflow dir, no workflow files, a workflow
#                    with no runs-on at all, a runs-on it cannot resolve (block
#                    form / matrix indirection), no tests/Makefile, ambiguous
#                    CFLAGS, no compile recipes, and a `grep` dependency that
#                    exits 126/127 or is missing from PATH entirely.
#
# The existing guard cases use throwaway trees via its `[repo-dir]` argument.
# Independent root-Makefile checks below also read this repository's real
# Makefile and compile an invented undeclared-function probe with its CFLAGS.
#
# Usage: tests/test_check_runner_pin.sh      (wired into `make check`)
set -uo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
GUARD="$SCRIPT_DIR/../scripts/check-runner-pin.sh"
# Absolute bash: the PATH-stripping cases below must still be able to LAUNCH
# the guard, otherwise they would "pass" on env(1) failing to find bash rather
# than on the guard refusing.
BASH_BIN="$(command -v bash)"

tests_run=0; tests_failed=0
report() {
    local ok="$1" msg="$2"
    tests_run=$((tests_run + 1))
    if [[ "$ok" == "true" ]]; then
        echo "  PASS: $msg"
    else
        tests_failed=$((tests_failed + 1))
        echo "  FAIL: $msg"
    fi
}

tmpdir="$(mktemp -d)"
trap 'rm -rf "$tmpdir"' EXIT

# ── fixtures ────────────────────────────────────────────────────────────────

# write_good <repo> — a minimal tree the guard must APPROVE.
write_good() {
    local repo="$1"
    mkdir -p "$repo/.github/workflows" "$repo/tests"
    cat > "$repo/.github/workflows/ci.yml" <<'YML'
name: CI
jobs:
  one:
    runs-on: ubuntu-24.04
  two:
    runs-on: ${{ github.event_name == 'pull_request' && 'ubuntu-24.04' || fromJSON('["self-hosted","gate-box"]') }}
YML
    write_makefile "$repo" '-g -O2 -Wall -Werror=implicit-function-declaration -I../src'
}

# write_makefile <repo> <cflags-value>
write_makefile() {
    local repo="$1" cflags="$2"
    mkdir -p "$repo/tests"
    {
        printf 'CC       ?= gcc\n'
        printf 'CFLAGS    = %s\n' "$cflags"
        printf 'test_a: test_a.c\n\t$(CC) $(CFLAGS) -o $@ $^\n'
        printf 'test_b: test_b.c\n\t$(CC) $(CFLAGS) -o $@ $^ -lm\n'
    } > "$repo/tests/Makefile"
}

# run_guard <repo> [env-prefix...] — captures combined output + exit code.
out=""; code=0
run_guard() {
    local repo="$1"; shift
    out="$("$@" "$BASH_BIN" "$GUARD" "$repo" 2>&1)"; code=$?
}

expect_fail() {   # <repo> <substring> <what>
    local repo="$1" needle="$2" what="$3"
    run_guard "$repo" env
    if (( code != 0 )) && [[ "$out" == *"$needle"* ]]; then
        report true "$what (exit $code, matched '$needle')"
    else
        report false "$what — expected nonzero exit and '$needle'; got exit $code: $out"
    fi
}

expect_ok() {     # <repo> <what>
    local repo="$1" what="$2"
    run_guard "$repo" env
    if (( code == 0 )); then
        report true "$what (exit 0)"
    else
        report false "$what — expected exit 0; got $code: $out"
    fi
}

echo "== baseline: a correct tree is approved =="
G="$tmpdir/good"; write_good "$G"
expect_ok "$G" "pinned workflows + flag + CFLAGS-passing recipes"

echo
echo "== TRUE POSITIVES: the guard goes red on what it exists to catch =="

# TP1: one floating job alongside a pinned one (must not pass because SOME
# job is pinned).
R="$tmpdir/tp1"; write_good "$R"
cat > "$R/.github/workflows/ci.yml" <<'YML'
jobs:
  pinned:
    runs-on: ubuntu-24.04
  floating:
    runs-on: ubuntu-latest
YML
expect_fail "$R" "FLOATING" "TP1 floating job next to a pinned job"

# TP2: the fork-PR fallback inside a runs-on expression.
R="$tmpdir/tp2"; write_good "$R"
cat > "$R/.github/workflows/ci.yml" <<'YML'
jobs:
  gate:
    runs-on: ${{ github.event_name == 'pull_request' && 'ubuntu-latest' || fromJSON('["self-hosted","gate-box"]') }}
YML
expect_fail "$R" "FLOATING" "TP2 floating label in a ternary fallback"

# TP3: a comment claiming the line is pinned cannot launder a floating value.
R="$tmpdir/tp3"; write_good "$R"
cat > "$R/.github/workflows/ci.yml" <<'YML'
jobs:
  one:
    runs-on: ubuntu-latest   # PINNED, honestly
YML
expect_fail "$R" "FLOATING" "TP3 floating value behind a reassuring comment"

# TP4: a floating label in the SECOND workflow file (the guard must scan all
# files, not stop at the first clean one).
R="$tmpdir/tp4"; write_good "$R"
cat > "$R/.github/workflows/nightly.yml" <<'YML'
jobs:
  matrix:
    runs-on: ubuntu-latest
YML
expect_fail "$R" "nightly.yml" "TP4 floating label in a second workflow file"

# TP5: a non-ubuntu floating image.
R="$tmpdir/tp5"; write_good "$R"
cat > "$R/.github/workflows/ci.yml" <<'YML'
jobs:
  one:
    runs-on: macos-latest
YML
expect_fail "$R" "FLOATING" "TP5 macos-latest is floating too"

# TP6: CFLAGS lost the implicit-declaration flag (the tests/gen_test_traces.c
# regression shape).
R="$tmpdir/tp6"; write_good "$R"
write_makefile "$R" '-g -O2 -Wall -I../src'
expect_fail "$R" "missing -Werror=implicit-function-declaration" \
    "TP6 CFLAGS without the implicit-declaration flag"

# TP7: the flag is still in CFLAGS, but one recipe no longer passes $(CFLAGS)
# — the flag is present and does nothing for that TU.
R="$tmpdir/tp7"; write_good "$R"
printf 'test_c: test_c.c\n\t$(CC) -o $@ $^\n' >> "$R/tests/Makefile"
expect_fail "$R" "do not pass" "TP7 a recipe that bypasses \$(CFLAGS)"

echo
echo "== CANNOT-SEE: every blind spot must REFUSE, never approve =="

# R1: no workflow directory at all.
R="$tmpdir/r1"; write_good "$R"; rm -rf "$R/.github"
expect_fail "$R" "REFUSE" "R1 no .github/workflows directory"

# R2: workflow directory present but empty (empty input).
R="$tmpdir/r2"; write_good "$R"; rm -f "$R"/.github/workflows/*
expect_fail "$R" "no workflow files" "R2 workflow directory with no workflow files"

# R3: a workflow file that declares no runs-on at all (the thing being checked
# is ABSENT rather than wrong).
R="$tmpdir/r3"; write_good "$R"
printf 'name: X\non: push\njobs: {}\n' > "$R/.github/workflows/ci.yml"
expect_fail "$R" "declares no 'runs-on:'" "R3 workflow with no runs-on"

# R4: block/list form — no inline value to resolve.
R="$tmpdir/r4"; write_good "$R"
cat > "$R/.github/workflows/ci.yml" <<'YML'
jobs:
  one:
    runs-on:
      - self-hosted
      - gate-box
YML
expect_fail "$R" "block/list form" "R4 runs-on in block form is unresolvable"

# R5: indirected through matrix (unparseable field / unresolvable base).
R="$tmpdir/r5"; write_good "$R"
cat > "$R/.github/workflows/ci.yml" <<'YML'
jobs:
  one:
    runs-on: ${{ matrix.os }}
YML
expect_fail "$R" "unresolvable context" "R5 runs-on indirected through matrix"

# R6: no tests/Makefile — the flag half cannot be checked.
R="$tmpdir/r6"; write_good "$R"; rm -f "$R/tests/Makefile"
expect_fail "$R" "REFUSE" "R6 missing tests/Makefile"

# R7: two CFLAGS definitions — which one is in force is unknowable.
R="$tmpdir/r7"; write_good "$R"
printf 'CFLAGS    = -O0\n' >> "$R/tests/Makefile"
expect_fail "$R" "expected exactly 1" "R7 ambiguous CFLAGS definition"

# R8: a Makefile with the flag but no compile recipes — nothing for it to
# apply to, so "the flag is present" proves nothing.
R="$tmpdir/r8"; write_good "$R"
printf 'CFLAGS    = -Wall -Werror=implicit-function-declaration\nall:\n\t@true\n' \
    > "$R/tests/Makefile"
expect_fail "$R" "no \$(CC) compile recipes" "R8 Makefile with no compile recipes"

# R9/R10: the grep dependency exits 127 / 126. A guard whose only instrument
# is broken must refuse, not report "no floating labels found".
for rc_stub in 127 126; do
    R="$tmpdir/r_grep_$rc_stub"; write_good "$R"
    stub="$tmpdir/stub_$rc_stub"; mkdir -p "$stub"
    printf '#!/bin/sh\nexit %s\n' "$rc_stub" > "$stub/grep"
    chmod +x "$stub/grep"
    run_guard "$R" env "PATH=$stub:$PATH"
    if (( code != 0 )) && [[ "$out" == *"grep exited"* ]]; then
        report true "R grep dependency exiting $rc_stub refuses (exit $code)"
    else
        report false "R grep dependency exiting $rc_stub — expected a refusal; got exit $code: $out"
    fi
done

# R11: grep missing from PATH entirely.
R="$tmpdir/r11"; write_good "$R"
empty="$tmpdir/emptypath"; mkdir -p "$empty"
run_guard "$R" env "PATH=$empty"
if (( code != 0 )) && [[ "$out" == *"not found in PATH"* ]]; then
    report true "R11 grep absent from PATH refuses (exit $code)"
else
    report false "R11 grep absent from PATH — expected a refusal; got exit $code: $out"
fi

echo
echo "== NOT a false positive: a comment may mention the floating label =="
R="$tmpdir/fp1"; write_good "$R"
cat > "$R/.github/workflows/ci.yml" <<'YML'
jobs:
  one:
    runs-on: ubuntu-24.04   # PINNED, not ubuntu-latest - see the pin header
YML
expect_ok "$R" "FP1 pinned value whose comment names ubuntu-latest"

# check_makefile_cflags <makefile> <flags-variable>
# Independent of GUARD, which only checks tests/Makefile. CANNOT-SEE inputs
# refuse: missing files, ambiguous/absent definitions, or no $(CC) recipes.
# Join continuations before inspecting definitions and recipes; comments and
# BPF_CFLAGS must not satisfy either the flag or the $(CFLAGS) requirement.
# Compiler forwarding is not compilation. Sub-make CFLAGS overrides must
# preserve the flags too: command-line assignments replace the child defaults.
# Compiler aliases and built-in COMPILE/LINK variables refuse: their expansion
# can hide flags or another command, which this static gate cannot verify.
check_makefile_cflags() {
    local mk="$1" flags_var="$2"
    if [[ ! -f "$mk" || ! -r "$mk" ]]; then
        echo "REFUSE: cannot read Makefile $mk" >&2
        return 1
    fi
    if [[ ! "$flags_var" =~ ^[A-Za-z_][A-Za-z0-9_]*$ ]]; then
        echo "REFUSE: invalid CFLAGS variable name: $flags_var" >&2
        return 1
    fi
    if ! command -v awk >/dev/null 2>&1; then
        echo "REFUSE: awk not found — cannot inspect $mk" >&2
        return 1
    fi
    awk -v flags_var="$flags_var" -v flag='-Werror=implicit-function-declaration' '
        function reject(message) {
            print message > "/dev/stderr"
            failed = 1
        }
        function has_compile_command(command, rest, before) {
            rest = command
            while (match(rest, /[$][(]CC[)]/)) {
                before = substr(rest, 1, RSTART - 1)
                # Exclude only CC assignment values (bare or quoted).
                # Keep scanning: the same fragment may also compile.
                if (before !~ /(^|[[:space:]])CC="?$/ &&
                    before !~ ("(^|[[:space:]])CC=" sprintf("%c", 39) "$"))
                    return 1
                rest = substr(rest, RSTART + RLENGTH)
            }
            return 0
        }
        function compiler_reference(value, include_cc, name) {
            while (match(value, /[$][({][A-Za-z_][A-Za-z0-9_.]*[)}]/)) {
                name = substr(value, RSTART + 2, RLENGTH - 3)
                value = substr(value, RSTART + RLENGTH)
                if ((include_cc || name != "CC") &&
                    (compiler_variables[name] || name ~ /^(COMPILE|LINK)[.]/))
                    return name
            }
            return ""
        }
        function inspect(line, value, name) {
            # Comments are not executable evidence. Decide explicitly whether
            # a full-line comment hides a compiler recipe after aliases are
            # known; inline comments cannot supply flags to an active recipe.
            if (line ~ /^[[:space:]]*#/) {
                comment_lines[++comments] = line
                comment_numbers[comments] = first_line
                return
            }
            sub(/[[:space:]]*#.*/, "", line)
            if (line !~ /^\t/ && line ~ /^[ ]*[A-Za-z_][A-Za-z0-9_.]*[[:space:]]*[:?+!]*=/) {
                name = line
                sub(/[[:space:]]*[:?+!]*=.*/, "", name)
                sub(/^[ ]*/, "", name)
                value = line
                sub(/^[^=]*=/, "", value)
                # Retain every definition conservatively. Conditional or
                # overridden aliases must not hide a compiler reference.
                alias_values[name] = alias_values[name] " " value
            }
            if (line !~ /^\t/ && line ~ assignment) {
                definitions++
                value = line
                sub(assignment, "", value)
                if (value ~ "(^|[[:space:]])" flag "([[:space:]]|$)")
                    has_flag = 1
            }
            if (line ~ /^\t/) {
                # Defer until all aliases are known, including definitions
                # below their use. Store the already joined logical recipe.
                recipe_lines[++logical_recipes] = line
                recipe_numbers[logical_recipes] = first_line
            }
        }
        function inspect_comment(line, first_line) {
            sub(/^[[:space:]]*#[[:space:]@+-]*/, "", line)
            # Prose may mention a compiler; a commented-out command is a
            # blind recipe and refuses, rather than passing by non-match.
            if (match(line, /^[$][({][A-Za-z_][A-Za-z0-9_.]*[)}]/) &&
                compiler_reference(substr(line, 1, RLENGTH), 1) != "")
                reject("REFUSE: " FILENAME ":" first_line \
                       " commented-out compiler recipe cannot be verified: " line)
        }
        function inspect_recipe(line, first_line, value, commands, n, i, command, quote, end_quote, indirect) {
            # Scan anywhere, including shell keywords and pipelines.
            # CC="$(CC)" on a sub-make is merely a forwarded value.
            sub(/^\t[[:space:]@+-]*/, "", line)
            n = split(line, commands, /&&|;/)
            for (i = 1; i <= n; i++) {
                command = commands[i]
                sub(/^[[:space:]]*/, "", command)
                indirect = compiler_reference(command, 0)
                if (indirect != "")
                    reject("REFUSE: " FILENAME ":" first_line \
                           " recipe compiles through an indirection the gate cannot resolve (" \
                           indirect "): " line)
                if (has_compile_command(command)) {
                    recipes++
                    if (!index(command, "$(" flags_var ")"))
                        reject("FAIL: " FILENAME ":" first_line \
                               " $(CC) recipe does not pass $(" flags_var "): " line)
                }
                if (command ~ /^[$][(]MAKE[)]([[:space:]]|$)/ &&
                    command ~ "[[:space:]]" flags_var "=") {
                    overrides++
                    value = command
                    sub("^.*[[:space:]]" flags_var "=", "", value)
                    # Inspect the assigned value, not unrelated arguments
                    # that might also happen to mention $(CFLAGS).
                    quote = substr(value, 1, 1)
                    if (quote == "\"" || quote == sprintf("%c", 39)) {
                        value = substr(value, 2)
                        end_quote = index(value, quote)
                        if (!end_quote) value = ""
                        else value = substr(value, 1, end_quote - 1)
                    } else {
                        sub(/[[:space:]].*/, "", value)
                    }
                    if (!index(value, "$(" flags_var ")"))
                        reject("FAIL: " FILENAME ":" first_line \
                               " $(MAKE) override does not preserve $(" flags_var "): " line)
                }
            }
        }
        BEGIN {
            assignment = "^[ ]*" flags_var "[[:space:]]*[:?+!]*="
            compiler_variables["CC"] = 1
        }
        {
            if (pending == "") first_line = NR
            # Join physical lines BEFORE definitions, comments or command
            # predicates are inspected; keep the first physical line number.
            if (sub(/\\$/, "")) {
                pending = pending $0 " "
            } else {
                inspect(pending $0)
                pending = ""
            }
        }
        END {
            if (pending != "")
                reject("REFUSE: " FILENAME " has an unfinished continuation")
            # Propagate compiler dependencies without expanding or executing
            # make variables. A finite fixed point also handles alias chains
            # and cycles without recursion or dependence on definition order.
            do {
                changed = 0
                for (name in alias_values)
                    if (!compiler_variables[name] && compiler_reference(alias_values[name], 1) != "") {
                        compiler_variables[name] = 1
                        changed = 1
                    }
            } while (changed)
            for (j = 1; j <= comments; j++)
                inspect_comment(comment_lines[j], comment_numbers[j])
            for (j = 1; j <= logical_recipes; j++)
                inspect_recipe(recipe_lines[j], recipe_numbers[j])
            if (definitions != 1)
                reject("REFUSE: " FILENAME " expected exactly 1 " flags_var \
                       " definition; found " (definitions + 0))
            else if (!has_flag)
                reject("FAIL: " FILENAME " " flags_var " is missing " flag)
            if (!recipes)
                reject("REFUSE: " FILENAME " has no $(CC) compile recipes")
            if (failed) exit 1
            print "implicit-decl flag: " recipes " $(CC) recipe(s) checked, all pass $(" flags_var ")"
            print "implicit-decl flag: " (overrides + 0) " sub-make override(s) checked"
        }
    ' "$mk"
}

expect_root_fail() {  # <makefile> <substring> <what>
    local mk="$1" needle="$2" what="$3" result status
    result="$(check_makefile_cflags "$mk" CFLAGS 2>&1)"; status=$?
    if (( status != 0 )) && [[ "$result" == *"$needle"* ]]; then
        report true "$what (exit $status, matched '$needle')"
    else
        report false "$what — expected nonzero exit and '$needle'; got exit $status: $result"
    fi
}

expect_root_ok() {  # <makefile> <what>
    local mk="$1" what="$2" result status
    result="$(check_makefile_cflags "$mk" CFLAGS 2>&1)"; status=$?
    if (( status == 0 )); then
        report true "$what (exit 0)"
    else
        report false "$what — expected exit 0; got exit $status: $result"
    fi
}

expect_root_blind_fail() {  # <makefile> <substring> <what>
    local mk="$1" needle="$2" what="$3" result status
    result="$(check_makefile_cflags "$mk" CFLAGS 2>&1)"; status=$?
    if (( status != 0 )) && [[ "$result" == *"$needle"* &&
                              "$result" != *'no $(CC) compile recipes'* ]]; then
        report true "$what (exit $status, matched '$needle', no fallback)"
    else
        report false "$what — expected '$needle' without the no-recipes fallback; got exit $status: $result"
    fi
}

echo
echo "== root Makefile: live CFLAGS gate (unconditional) =="
ROOT_MK="$SCRIPT_DIR/../Makefile"
out="$(check_makefile_cflags "$ROOT_MK" CFLAGS 2>&1)"; code=$?
if (( code == 0 )); then
    report true "live root Makefile: $out"
else
    report false "live root Makefile (exit $code): $out"
fi

echo
echo "== root Makefile: broken or absent awk must REFUSE =="
for rc_stub in 127 126; do
    stub="$tmpdir/stub_awk_$rc_stub"; mkdir -p "$stub"
    printf '#!/bin/sh\nexit %s\n' "$rc_stub" > "$stub/awk"
    chmod +x "$stub/awk"
    out="$(PATH="$stub:$PATH" check_makefile_cflags "$ROOT_MK" CFLAGS 2>&1)"; code=$?
    if (( code != 0 )); then
        report true "live root Makefile: awk dependency exiting $rc_stub refuses (exit $code)"
    else
        report false "live root Makefile: awk dependency exiting $rc_stub — expected a refusal; got exit $code: $out"
    fi
done

empty="$tmpdir/empty_awk_path"; mkdir -p "$empty"
out="$(PATH="$empty" check_makefile_cflags "$ROOT_MK" CFLAGS 2>&1)"; code=$?
if (( code != 0 )) && [[ "$out" == *"REFUSE: awk not found"* ]]; then
    report true "live root Makefile: awk absent from PATH refuses (exit $code)"
else
    report false "live root Makefile: awk absent from PATH — expected a refusal; got exit $code: $out"
fi

echo
echo "== root Makefile: compiler RED halves with the actual CFLAGS =="
cat > "$tmpdir/implicit-probe.c" <<'C'
int main(void) { return pgwt_test_undeclared_probe_512(); }
C
# Let make extract/expand CC and CFLAGS from the real Makefile, preserving
# continuations, variable references and shell quoting (no eval or hardcoded
# replacement CFLAGS). Only these phony targets run; src/ is not built here.
# Modern clang/GCC already error by default. Start BOTH runs in warning mode
# to model older GCC: the shipped CFLAGS must override that mode in run 1,
# while removing exactly the required token must leave run 2 non-fatal.
cat > "$tmpdir/implicit-probe.mk" <<'MK'
.PHONY: pgwt-probe-strict-512 pgwt-probe-warning-512
pgwt-probe-strict-512:
	$(CC) -Wno-error=implicit-function-declaration $(CFLAGS) -c "$(PGWT_PROBE_SRC)" -o /dev/null
pgwt-probe-warning-512:
	$(CC) -Wno-error=implicit-function-declaration $(filter-out -Werror=implicit-function-declaration,$(CFLAGS)) -c "$(PGWT_PROBE_SRC)" -o /dev/null
MK
for mode in strict warning; do
    out="$(make --no-print-directory -s -C "$SCRIPT_DIR/.." \
        -f "$ROOT_MK" -f "$tmpdir/implicit-probe.mk" \
        "PGWT_PROBE_SRC=$tmpdir/implicit-probe.c" "pgwt-probe-$mode-512" 2>&1)"; code=$?
    diagnostic=false
    if [[ "$out" == *pgwt_test_undeclared_probe_512* ||
          "$out" == *"implicit declaration"* || "$out" == *"implicitly declared"* ]]; then
        diagnostic=true
    fi
    if [[ "$mode" == strict ]] && (( code != 0 )) && [[ "$diagnostic" == true ]]; then
        report true "root CFLAGS reject the undeclared probe (exit $code, diagnostic matched)"
    elif [[ "$mode" == warning ]] && (( code == 0 )) && [[ "$diagnostic" == true ]]; then
        report true "same probe without the CFLAGS flag is only a warning (exit 0, diagnostic matched)"
    else
        report false "root CFLAGS probe ($mode) — unexpected exit $code or diagnostic: $out"
    fi
done

echo
echo "== root Makefile: static RED and CANNOT-SEE fixtures =="
# RED independent of any compiler: mutate only the real CFLAGS definition.
sed '/^CFLAGS[[:space:]]*=/s/-Werror=implicit-function-declaration//g' \
    "$ROOT_MK" > "$tmpdir/root-no-flag.mk"
expect_root_fail "$tmpdir/root-no-flag.mk" 'missing -Werror=implicit-function-declaration' \
    "root gate rejects a dropped flag without invoking a compiler (el8 case)"

printf 'CFLAGS = -Werror=implicit-function-declaration\nall:\n\t@true\n' \
    > "$tmpdir/root-no-recipes.mk"
expect_root_fail "$tmpdir/root-no-recipes.mk" 'no $(CC) compile recipes' \
    'root gate refuses a Makefile with no $(CC) recipes'
expect_root_fail "$tmpdir/root-absent.mk" 'REFUSE' 'root gate refuses a missing Makefile'

cp "$ROOT_MK" "$tmpdir/root-ambiguous.mk"
printf '\nCFLAGS = -O0\n' >> "$tmpdir/root-ambiguous.mk"
expect_root_fail "$tmpdir/root-ambiguous.mk" 'expected exactly 1' \
    'root gate refuses ambiguous CFLAGS definitions'
printf 'all:\n\t$(CC) $(CFLAGS) -c probe.c\n' > "$tmpdir/root-no-definition.mk"
expect_root_fail "$tmpdir/root-no-definition.mk" 'expected exactly 1' \
    'root gate refuses an absent CFLAGS definition'

cp "$ROOT_MK" "$tmpdir/root-bypass.mk"
printf '\nbypass:\n\t$(CC) $(BPF_CFLAGS) -c probe.c\n' >> "$tmpdir/root-bypass.mk"
expect_root_fail "$tmpdir/root-bypass.mk" 'does not pass $(CFLAGS)' \
    'root gate rejects a recipe passing only BPF_CFLAGS'

echo
echo "== root Makefile: command tokens and sub-make overrides =="
cat > "$tmpdir/root-forward.mk" <<'MK'
CFLAGS = -Wall -Werror=implicit-function-declaration
all:
	$(CC) $(CFLAGS) -c probe.c
	$(MAKE) -C tests CC="$(CC)" LIBBPF_LIB="../build/libbpf.a -lelf -lz"
MK
expect_root_ok "$tmpdir/root-forward.mk" \
    'root gate approves compiler forwarding without a CFLAGS override'

for recipe in 'cd x && $(CC) -o a a.c' '@-+$(CC) -o a a.c' 'cd x; $(CC) -o a a.c'; do
    cp "$tmpdir/root-forward.mk" "$tmpdir/root-command-bypass.mk"
    printf '\t%s\n' "$recipe" >> "$tmpdir/root-command-bypass.mk"
    expect_root_fail "$tmpdir/root-command-bypass.mk" 'does not pass $(CFLAGS)' \
        "root gate rejects compiler command without flags: $recipe"
done

# Each wrapped compile has a compliant sibling: missing it must fail for
# missing CFLAGS, never merely because the gate saw no compile recipes.
for recipe in 'for f in extra/*.c; do $(CC) -c $$f; done' \
              '@if true; then $(CC) -c probe.c; fi' \
              'echo probe.c | xargs $(CC) -c' \
              'false || $(CC) -c probe.c' \
              '($(CC) -c probe.c)' \
              'if false; then true; else $(CC) -c probe.c; fi' \
              'env CC="$(CC)" $(CC) -c probe.c' \
              '$(MAKE) -C tests CC="$(CC)" && $(CC) -c probe.c'; do
    cat > "$tmpdir/root-wrapped-bypass.mk" <<'MK'
CFLAGS = -Wall -Werror=implicit-function-declaration
good:
	$(CC) $(CFLAGS) -c main.c
bad:
MK
    printf '\t%s\n' "$recipe" >> "$tmpdir/root-wrapped-bypass.mk"
    expect_root_fail "$tmpdir/root-wrapped-bypass.mk" 'does not pass $(CFLAGS)' \
        "root gate rejects wrapped compile with compliant sibling: $recipe"
done

echo
echo "== root Makefile: blind spots with compliant siblings (#621) =="
# Every negative fixture starts with a real compliant compile. A refusal
# because there were no compile recipes would mask the blind spot under test.
cat > "$tmpdir/root-continued-bypass.mk" <<'MK'
CFLAGS = -Wall -Werror=implicit-function-declaration
good:
	$(CC) $(CFLAGS) -c main.c
bad:
	@echo compiling; \
	    $(CC) \
	    -c probe.c
MK
expect_root_blind_fail "$tmpdir/root-continued-bypass.mk" 'does not pass $(CFLAGS)' \
    '621 continued compiler command with compliant sibling'

# Flags after two continued lines belong to the same compiler command.
cat > "$tmpdir/root-continued-good.mk" <<'MK'
CFLAGS = -Wall -Werror=implicit-function-declaration
all:
	@echo compiling; \
	    $(CC) \
	    $(CFLAGS) -c probe.c
MK
expect_root_ok "$tmpdir/root-continued-good.mk" \
    '621 flags on a later continuation reach the compiler'

cp "$tmpdir/root-continued-bypass.mk" "$tmpdir/root-unfinished.mk"
printf '\t$(CC) \\' >> "$tmpdir/root-unfinished.mk"
expect_root_blind_fail "$tmpdir/root-unfinished.mk" 'unfinished continuation' \
    '621 unfinished continuation with compliant sibling refuses'

for compiler in '$(COMPILE.c)' '$(HOSTCC)' '${HOSTCC}' '$(OUTERCC)'; do
    cat > "$tmpdir/root-indirect-bypass.mk" <<'MK'
CFLAGS = -Wall -Werror=implicit-function-declaration
good:
	$(CC) $(CFLAGS) -c main.c
bad:
MK
    printf '\t%s -c probe.c\n' "$compiler" >> "$tmpdir/root-indirect-bypass.mk"
    # Definitions after use must be seen too; expanding make is not safe.
    cat >> "$tmpdir/root-indirect-bypass.mk" <<'MK'
OUTERCC = $(HOSTCC)
HOSTCC = $(CC)
MK
    expect_root_blind_fail "$tmpdir/root-indirect-bypass.mk" \
        'recipe compiles through an indirection the gate cannot resolve' \
        "621 indirect compiler with compliant sibling: $compiler"
done

for comment in '# $(CC) -c disabled.c' \
               $'\t# $(CC) -c disabled.c' \
               '# $(COMPILE.c) -c disabled.c' \
               '# $(HOSTCC) -c disabled.c'; do
    cp "$tmpdir/root-forward.mk" "$tmpdir/root-commented-recipe.mk"
    printf '%s\nHOSTCC = $(CC)\n' "$comment" >> "$tmpdir/root-commented-recipe.mk"
    expect_root_blind_fail "$tmpdir/root-commented-recipe.mk" \
        'commented-out compiler recipe cannot be verified' \
        "621 commented-out recipe with compliant sibling: $comment"
done

cp "$tmpdir/root-forward.mk" "$tmpdir/root-comment-flags.mk"
printf 'bad:\n\t$(CC) -c probe.c # $(CC) $(CFLAGS) -c disabled.c\n' \
    >> "$tmpdir/root-comment-flags.mk"
expect_root_blind_fail "$tmpdir/root-comment-flags.mk" 'does not pass $(CFLAGS)' \
    '621 active compiler cannot borrow flags from a commented-out recipe'

cp "$tmpdir/root-forward.mk" "$tmpdir/root-prose-comment.mk"
cat >> "$tmpdir/root-prose-comment.mk" <<'MK'
# Use $(CC) for compilation; this is documentation, not a disabled command.
documentation:
	# Explain $(CC) and $(COMPILE.c) without compiling anything.
MK
expect_root_ok "$tmpdir/root-prose-comment.mk" \
    '621 prose comments may mention compiler references'

cp "$tmpdir/root-forward.mk" "$tmpdir/root-override.mk"
printf '\t$(MAKE) -C tests CFLAGS="-O2"\n' >> "$tmpdir/root-override.mk"
expect_root_fail "$tmpdir/root-override.mk" 'override does not preserve $(CFLAGS)' \
    'root gate rejects a sub-make CFLAGS override with no compiler token'

cp "$tmpdir/root-forward.mk" "$tmpdir/root-override-unrelated.mk"
printf '\tcd x && $(MAKE) -C tests CFLAGS=-O2 OTHER="$(CFLAGS)"\n' \
    >> "$tmpdir/root-override-unrelated.mk"
expect_root_fail "$tmpdir/root-override-unrelated.mk" 'override does not preserve $(CFLAGS)' \
    'root gate rejects an override despite CFLAGS in an unrelated argument'

cp "$tmpdir/root-forward.mk" "$tmpdir/root-override-preserved.mk"
printf '\t@+$(MAKE) pgwt-server CFLAGS="$(CFLAGS) -fsanitize=address"\n' \
    >> "$tmpdir/root-override-preserved.mk"
expect_root_ok "$tmpdir/root-override-preserved.mk" \
    'root gate approves a sub-make override preserving CFLAGS (test-asan shape)'

printf 'CFLAGS = -Werror=implicit-function-declaration\nall:\n\t$(MAKE) -C tests CC="$(CC)"\n' \
    > "$tmpdir/root-forward-only.mk"
expect_root_fail "$tmpdir/root-forward-only.mk" 'no $(CC) compile recipes' \
    'root gate refuses forwarding alone as evidence of compilation'

# Exercise both arguments and continuation handling on a positive fixture.
printf 'USER_CFLAGS = -Wall \\\n -Werror=implicit-function-declaration\nall:\n\t$(CC) \\\n $(USER_CFLAGS) -c probe.c\n' \
    > "$tmpdir/root-custom.mk"
out="$(check_makefile_cflags "$tmpdir/root-custom.mk" USER_CFLAGS 2>&1)"; code=$?
if (( code == 0 )); then
    report true 'root gate supports another CFLAGS variable and continued recipes'
else
    report false "root gate with USER_CFLAGS and continuations (exit $code): $out"
fi

echo
echo "== full box tier workflow wiring =="
if python3 -B - "$SCRIPT_DIR/.." <<'PY'
from pathlib import Path
import re
import subprocess
import sys
import tempfile

root = Path(sys.argv[1]).resolve()
workflow = (root / '.github/workflows/ci.yml').read_text()
launcher = (root / 'scripts/box-check.sh').read_text()
shared = (root / 'scripts/box-tier.sh').read_text()
PROVEN_IF = ("${{ !cancelled() && !(github.event_name == 'push' && github.ref == 'refs/heads/master' && "
             "needs.proven_tree.result == 'success' && needs.proven_tree.outputs.tier_proven == 'true') }}")


def guard(workflow, launcher, shared):
    jobs = re.findall(r'(?ms)^  box-tier-ubuntu:\n(.*?)(?=^  [\w-]+:|\Z)', workflow)
    assert len(jobs) == 1, 'missing/ambiguous box-tier-ubuntu job'
    job = jobs[0]
    assert re.search(r'^    timeout-minutes: 210$', job, re.M), 'tier timeout'
    assert not re.search(r'^    concurrency:', job, re.M), 'tier must inherit workflow concurrency'
    # The tier always runs, with ONE exception (#1007, owner decision
    # 2026-12-26): a push to master whose tree proven-tree proved on its
    # pull request. That exact condition is the only one permitted; the
    # wiring itself is guarded by scripts/check-ci-proven-tree-wiring.py.
    assert [n.strip() for n in re.findall(r'^    needs:(.*)$', job, re.M)] == ['proven_tree'], 'tier may need only proven_tree'
    assert [c.strip() for c in re.findall(r'^    if:(.*)$', job, re.M)] == [PROVEN_IF], 'tier must always run except the proven-tree skip (#1007)'
    assert "cancel-in-progress: ${{ github.event_name == 'pull_request'" in workflow, 'PR cancellation'
    assert "github.event.pull_request.head.repo.full_name != github.repository) && 'ubuntu-24.04' || fromJSON('[\"self-hosted\",\"gate-box\"]')" in job, 'fork-safe runner selection'
    steps = re.split(r'^      - ', job, flags=re.M)[1:]
    assert steps and 'Refuse fork PR' in steps[0] and 'exit 1' in steps[0], 'fork refusal first'
    assert 'head.repo.full_name != github.repository' in steps[0], 'fork refusal condition'
    locked = [s for s in steps if 'exec 9>/tmp/pgwt-box-check.lock' in s]
    assert len(locked) == 1, 'single lock step'
    tier = locked[0]
    assert tier.index('exec 9>') < tier.index('flock -w 7200 9') < tier.index('bash scripts/box-tier.sh'), 'lock spans shared build/live entry point'
    assert not re.search(r'flock\s+-u|exec\s+9[>&]+-', tier), 'early lock release'
    assert 'set -o pipefail' in tier and 'tee ' in tier and 'continue-on-error' not in job, 'tier failure propagation'
    assert 'PGWT_EXPECT_PHASE_PROBES: "1"' in tier, 'Ubuntu phase expectation'
    assert 'bash scripts/box-tier.sh $tree_hash $commit $pgarg' in launcher, 'box-check shared entry point'
    assert 'bash scripts/box-build.sh "$tree_hash" "$commit"' in shared, 'verified clean build'
    assert shared.index('bash scripts/box-build.sh') < shared.index('tests/run_all.sh --require-live'), 'build before full live tier'
    assert 'sudo env "${test_env[@]}" tests/run_all.sh --require-live "$@"' in shared, 'required live tier and PG arguments'
    for name in ('PGWT_EXPECT_PHASE_PROBES', 'PGWT_TEST_FORCE_NO_PHASE_PROBES', 'PGWT_PGPORT', 'PGWT_PG_PORT_BASE', 'PGWT_CI_CELL'):
        assert name in shared, 'sudo environment forwarding: ' + name
    for evidence in ('Executed:', 'Live UI smoke:', 'KNOWN_FAILING', 'UNEXPECTED PASS', 'tests/results/ui_live/summary.json', 'actions/upload-artifact@v4'):
        assert evidence in job, 'summary/artifact evidence: ' + evidence
    assert 'cleanup_gate_cell.py "$PGWT_CI_CELL"' in job, 'cell-scoped cancellation cleanup'


def guard_no_el8(workflows):
    # The EL8 box tier left CI on 2026-12-25: EL8 is outside the MVP scope by
    # owner decision (#1007 comment 8069935012). No workflow may carry the
    # box-tier-el8 job or select the gate-box-el8 runner pool; the EL8 code
    # and `make box-check OS=el8` stay in the tree, outside the gates.
    assert workflows and 'ci.yml' in workflows, 'no workflow files read'
    for name, text in workflows.items():
        assert not re.search(r'(?m)^  box-tier-el8:', text), name + ': box-tier-el8 job present'
        for line in re.findall(r'(?m)^[ \t]*runs-on:.*$', text):
            assert not re.search(r'(^|[^\w-])gate-box-el8([^\w-]|$)', line), name + ': runs-on targets gate-box-el8: ' + line.strip()


workflows = {p.name: p.read_text() for p in sorted((root / '.github/workflows').glob('*.y*ml'))}
guard_no_el8(workflows)
ubuntu_pool = 'fromJSON(\'["self-hosted","gate-box"]\')'
el8_pool = 'fromJSON(\'["self-hosted","gate-box-el8"]\')'
assert ubuntu_pool in workflow, 'Ubuntu pool expression not found; EL8 controls would be vacuous'
readded = ("  box-tier-el8:\n    name: box-tier-el8\n"
           "    runs-on: ${{ (github.event_name == 'pull_request' && github.event.pull_request.head.repo.full_name != github.repository) && 'ubuntu-24.04' || "
           + el8_pool + " }}\n    steps:\n      - run: true\n")
el8_controls = [
    ('re-added box-tier-el8 job on its own pool', dict(workflows, **{'ci.yml': workflow + '\n' + readded})),
    ('box-tier-el8 job name on the Ubuntu pool', dict(workflows, **{'ci.yml': workflow + '\n' + readded.replace(el8_pool, ubuntu_pool)})),
    ('Ubuntu gate jobs moved to the EL8 pool', dict(workflows, **{'ci.yml': workflow.replace(ubuntu_pool, el8_pool)})),
    ('EL8 pool in another workflow file', dict(workflows, **{'extra.yml': 'jobs:\n  other:\n    runs-on: [self-hosted, gate-box-el8]\n'})),
]
for what, mutant in el8_controls:
    try:
        guard_no_el8(mutant)
    except AssertionError:
        continue
    raise AssertionError('EL8 workflow control survived: ' + what)
print(f'PASS: no workflow has box-tier-el8 or targets gate-box-el8; {len(el8_controls)} EL8 controls red')


guard(workflow, launcher, shared)
print('PASS: full box tier job, fork refusal, single bounded lock, shared entry point, evidence and cancellation')
controls = [
    (workflow.replace('  box-tier-ubuntu:', '  missing-tier:'), launcher, shared),
    (workflow.replace('flock -w 7200 9', 'true'), launcher, shared),
    (workflow.replace('          bash scripts/box-tier.sh', '      - name: unlocked tier\n        run: bash scripts/box-tier.sh'), launcher, shared),
    (workflow.replace('          bash scripts/box-tier.sh', '          flock -u 9\n          bash scripts/box-tier.sh'), launcher, shared),
    (workflow.replace('bash scripts/box-tier.sh', 'bash scripts/box-build.sh'), launcher, shared),
    (workflow, launcher.replace('bash scripts/box-tier.sh', 'bash scripts/box-build.sh'), shared),
    (workflow, launcher, shared.replace('--require-live', '')),
    (workflow.replace('          set -o pipefail', '          set +o pipefail'), launcher, shared),
    (workflow.replace('    if: ' + PROVEN_IF, "    if: ${{ github.event_name != 'push' }}"), launcher, shared),
    (workflow.replace('    if: ' + PROVEN_IF, '    if: ' + PROVEN_IF.replace('!cancelled() && ', '')), launcher, shared),
]
assert workflow.count('    if: ' + PROVEN_IF) == 1, 'proven-tree controls would not apply'
# Explicitly verify pipefail, rather than accepting the word in set +o.
for index, (wf, launch, helper) in enumerate(controls):
    try:
        guard(wf, launch, helper)
    except (AssertionError, ValueError):
        continue
    raise AssertionError(f'broken workflow control {index + 1} survived')
print(f'PASS: rejected {len(controls)} missing-tier, unlocked, split-step, divergent-entry and failure-masking controls')

# Exercise the real shared script without running any build, PG or eBPF.
# Mock the capability probe and build/sudo commands through BASH_ENV; all
# outputs live in a disposable directory outside the repository.
with tempfile.TemporaryDirectory(prefix='pgwt-box-tier-host-') as directory:
    env_file = Path(directory) / 'mock-env'
    env_file.write_text('''
bpftool() { return 0; }
[() {
    if [[ "$1 $2 $3" == '! -r /sys/kernel/btf/vmlinux' ]]; then return 1; fi
    builtin [ "$@"
}
bash() {
    [[ "$*" == 'scripts/box-build.sh tree commit' ]] || return 99
    echo BUILD
    return "$BUILD_RC"
}
sudo() { printf 'TEST %s\\n' "$*"; return "$TEST_RC"; }
''')
    for build_rc, test_rc in ((0, 0), (17, 0), (0, 23)):
        env = dict(BASH_ENV=str(env_file), BUILD_RC=str(build_rc), TEST_RC=str(test_rc),
                   PGWT_EXPECT_PHASE_PROBES='1', PGWT_TEST_FORCE_NO_PHASE_PROBES='1',
                   PGWT_PGPORT='55417', PGWT_PG_PORT_BASE='5500', PGWT_CI_CELL='fixture')
        result = subprocess.run(['/bin/bash', str(root / 'scripts/box-tier.sh'), 'tree', 'commit', '--pg-version', '17'],
                                env=env, text=True, capture_output=True, cwd=directory)
        assert result.returncode == (build_rc or test_rc), result
        assert ('TEST ' in result.stdout) == (build_rc == 0), result
        if build_rc == 0:
            for value in ('PGWT_EXPECT_PHASE_PROBES=1', 'PGWT_TEST_FORCE_NO_PHASE_PROBES=1',
                          'PGWT_PGPORT=55417', 'PGWT_PG_PORT_BASE=5500', 'PGWT_CI_CELL=fixture',
                          'tests/run_all.sh --require-live --pg-version 17'):
                assert value in result.stdout, (value, result)
print('PASS: shared script forwards PG/phase/cell environment and preserves build/test failures')
PY
then
    report true 'full box tier workflow and shared entry point'
else
    report false 'full box tier workflow and shared entry point'
fi

# The real pin guard, not a parallel assertion: since 2026-12-25 (#1007
# comment 8069935012, EL8 outside the MVP scope) no job in any workflow may
# target the gate-box-el8 pool, including a re-added box-tier-el8 job.
repo="$tmpdir/pool-el8-readded"
write_good "$repo"
cat >> "$repo/.github/workflows/ci.yml" <<'YML'
  box-tier-el8:
    runs-on: [self-hosted, gate-box-el8]
YML
expect_fail "$repo" "job 'box-tier-el8' must not target gate-box-el8" 'EL1 re-added box-tier-el8 on the EL8 pool is refused'

repo="$tmpdir/pool-ubuntu-to-el8"
write_good "$repo"
cat >> "$repo/.github/workflows/ci.yml" <<'YML'
  box-tier-ubuntu:
    runs-on: [self-hosted, gate-box-el8]
YML
expect_fail "$repo" "job 'box-tier-ubuntu' must not target gate-box-el8" 'EL2 Ubuntu job in EL8 pool mutant'

repo="$tmpdir/pool-el8-ternary"
write_good "$repo"
cat >> "$repo/.github/workflows/ci.yml" <<'YML'
  gate:
    runs-on: ${{ (github.event_name == 'pull_request' && github.event.pull_request.head.repo.full_name != github.repository) && 'ubuntu-24.04' || fromJSON('["self-hosted","gate-box-el8"]') }}
YML
expect_fail "$repo" "job 'gate' must not target gate-box-el8" 'EL3 EL8 pool in the fork-safe ternary (the removed job form)'

repo="$tmpdir/pool-el8-other-file"
write_good "$repo"
cat > "$repo/.github/workflows/nightly.yml" <<'YML'
jobs:
  cell:
    runs-on: [self-hosted, linux, gate-box-el8]
YML
expect_fail "$repo" "nightly.yml:3 job 'cell' must not target gate-box-el8" 'EL4 EL8 pool in a second workflow file'

# Near miss: the Ubuntu pool with a comment naming the EL8 label is not a
# target (the comment is stripped outside an expression), so the rule does
# not fire on prose.
repo="$tmpdir/pool-el8-comment"
write_good "$repo"
cat >> "$repo/.github/workflows/ci.yml" <<'YML'
  ubuntu-gate:
    runs-on: [self-hosted, gate-box]   # was gate-box-el8 before 2026-12-25
YML
run_guard "$repo" env
if [[ "$code" == 0 ]]; then
    report true 'EL5 Ubuntu pool with an EL8 label only in a comment accepted (exit 0)'
else
    report false "EL5 Ubuntu pool with an EL8 label only in a comment: exit $code: $out"
fi

echo "runner-pin guard self-test: $((tests_run - tests_failed))/$tests_run passed"
if (( tests_failed > 0 )); then
    echo "runner-pin guard self-test: FAILED"
    exit 1
fi
echo "runner-pin guard self-test: all tests passed"
exit 0
