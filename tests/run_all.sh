#!/bin/bash
# run_all.sh — Master test runner for pg_wait_tracer
# Usage: sudo tests/run_all.sh [--pid POSTMASTER_PID] [--pg-version N] [--require-live]
#
# --require-live: any skip in the root+PG live section is a FAILURE. This is
# the gate for capture-behavior phases (Trust Milestone standing rule): an
# all-skip run used to exit 0 (TST-4), which is how "green" runs happened on
# boxes where nothing live actually executed. Use it on the real test box.
#
# PGPORT: derived automatically from the resolved postmaster's own
# postmaster.pid (falling back to the multi-PG gate box's port convention,
# cluster N -> port PGWT_PG_PORT_BASE+N, only if that can't be read). This
# makes the run self-sufficient — it no longer depends on the caller's/box's
# ambient PGPORT, which used to be left over from whichever cluster a
# previous run last targeted. Set PGWT_PGPORT to override explicitly.
set -uo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"
source "$SCRIPT_DIR/testutil.sh"
# issue #528: required-tier accounting (skip_required_tier / tier_size_check
# / tier_list_count / tier_report / tier_ok). A tier that was supposed to run
# and did not must FAIL this run, not be absorbed into the skip count.
source "$SCRIPT_DIR/run_all_tiers.sh"

# issue #93: this run's marker (its own start timestamp), exported so
# tests/ui_live_smoke.py can stamp tests/results/ui_live/run.id with it.
# tests/results is excluded from box-check.sh's up-rsync, so the box keeps
# the LAST run's ui_live/ between invocations -- without this, a smoke that
# died before ever reaching the walk would have this script re-emit the
# previous (unrelated) run's PASS/FAIL verdict as if it were this run's.
export PGWT_RUN_MARKER="$(date +%s)"

PM_PID=""
PG_VERSION=""
PG_VERSION_EXPLICIT=0
REQUIRE_LIVE=0
while [[ $# -gt 0 ]]; do
    case "$1" in
        --pid) PM_PID="$2"; shift 2 ;;
        --pg-version) PG_VERSION="$2"; PG_VERSION_EXPLICIT=1; shift 2 ;;
        --require-live) REQUIRE_LIVE=1; shift ;;
        *) echo "Usage: $0 [--pid POSTMASTER_PID] [--pg-version N] [--require-live]"; exit 1 ;;
    esac
done

# Auto-detect postmaster PID if not provided
if [[ -z "$PM_PID" ]] && pgrep -x postgres > /dev/null 2>&1; then
    if [[ -n "$PG_VERSION" ]]; then
        PM_PID=$(find_postmaster --pg-version "$PG_VERSION")
    else
        PM_PID=$(find_postmaster)
    fi
    if [[ -n "$PM_PID" ]]; then
        local_ver=$(postmaster_version "$PM_PID" || true)
        echo "Auto-detected postmaster PID $PM_PID (PostgreSQL ${local_ver:-unknown})"
    fi
fi

# A caller-requested --pg-version that matched no running postmaster must
# refuse loudly, not silently fall through with PID_ARG empty (that used to
# make every live test skip instead of failing the run the caller actually
# asked for).
if [[ "$PG_VERSION_EXPLICIT" -eq 1 && -z "$PM_PID" ]]; then
    echo "ERROR: --pg-version $PG_VERSION requested but no running PostgreSQL $PG_VERSION postmaster was found" >&2
    exit 1
fi

PID_ARG=""
if [[ -n "$PM_PID" ]]; then
    PID_ARG="--pid $PM_PID"
fi

# PG_VERSION drives LIVE_TESTS' per-test minimum-version gating (Step 4)
# below. --pg-version already sets it; an explicit --pid or a bare
# auto-detect (no --pg-version) both leave it unset, so derive it from the
# resolved postmaster's binary path via the same testutil.sh helper
# find_postmaster uses (handles non-Debian layouts too, e.g. RPM's
# /usr/pgsql-<N>/bin/postgres, via its `postgres --version` fallback).
if [[ -z "$PG_VERSION" && -n "$PM_PID" ]]; then
    PG_VERSION=$(postmaster_version "$PM_PID" || true)
fi

# PGPORT: --pid/find_postmaster above only pick which postmaster gets
# *traced*. The workload side (pgbench/psql invoked with no explicit -p by
# the tests below) instead routes through Debian's pg_wrapper via this env
# var alone, so a stale PGPORT left over from a previous run silently
# traces one cluster while the load runs against another — found on the
# gate box: a PG13 run traced PG13 correctly but every capture came back
# CPU*-only/empty because the workload was hitting whatever cluster
# PGPORT happened to point at (see docs/DEV_LOOP_PLAN.md step 1). Read the
# port directly from the resolved postmaster's own postmaster.pid (line 4)
# via its /proc/$PM_PID/cwd (postmaster's CWD is its data directory) — this
# is authoritative and works for any layout, including a stock
# single-cluster host on 5432, not just this box's 54<major> convention.
# Fall back to that convention only if postmaster.pid can't be read.
# PGWT_PGPORT lets a caller override either explicitly.
PID_PORT=""
if [[ -n "$PM_PID" ]]; then
    PM_CWD=$(readlink "/proc/$PM_PID/cwd" 2>/dev/null || true)
    if [[ -n "$PM_CWD" && -f "$PM_CWD/postmaster.pid" ]]; then
        PID_PORT=$(sed -n '4p' "$PM_CWD/postmaster.pid" 2>/dev/null || true)
        [[ "$PID_PORT" =~ ^[0-9]+$ ]] || PID_PORT=""
    fi
fi

PG_PORT_BASE="${PGWT_PG_PORT_BASE:-5400}"
if [[ -n "${PGWT_PGPORT:-}" ]]; then
    export PGPORT="$PGWT_PGPORT"
    echo "PGPORT=$PGPORT (caller override via PGWT_PGPORT)"
elif [[ -n "$PID_PORT" ]]; then
    export PGPORT="$PID_PORT"
    echo "PGPORT=$PGPORT (read from postmaster.pid for PID $PM_PID)"
elif [[ -n "$PG_VERSION" ]]; then
    export PGPORT=$((PG_PORT_BASE + PG_VERSION))
    echo "PGPORT=$PGPORT (derived: PGWT_PG_PORT_BASE=$PG_PORT_BASE + PG$PG_VERSION, postmaster.pid unreadable)"
fi

passed=0
refused=0
phase_expectation=""
# Must stay equal to PHASE_REFUSED_MARKER in tests/testutil.py.
PHASE_REFUSED_MARKER="PHASE-CONTRACT-REFUSED"
failed=0
skipped=0
excluded=0
known_failing=0
xpass=0
known_failing_results=()
failed_results=()

# KNOWN_FAILING: name|issue|os[@kernel-major.minor]|exit=NN (or |@kernel alone).
# Both supplied predicates must match; scoped entries MUST specify an exit.
# Legacy name|issue applies everywhere and accepts any nonzero exit except
# 126/127. No production entry uses that legacy form (pinned by the self-test).
# ONLY for a test that
# reproduces a real, filed product bug (e.g. #97, #98) — never for timing or
# runner noise; a noisy test gets moved to a different tier or investigated,
# it is never silenced here (see also CLAUDE.md's Rules).
#
# A listed test still runs in full, every time. Only its expected exit (or
# an unexpected pass) is classified; any other failure fails the gate.
# An expected failure is printed loudly as "KNOWN-FAILING
# (issue #N)"; an unexpected pass — the bug can be intermittent (it may fail
# under one PG version's test sequence and pass under another) or already
# fixed — is printed as "UNEXPECTED PASS (issue #N) — intermittent or fixed;
# check the issue". Both are counted in the known_failing bucket; passes are
# additionally counted as `xpass` so the summary line (e.g.
# "known-failing 2 (1 xpass)") tells a reviewer to go re-check the issue
# rather than assume the list is stale from the exit code alone. A listed
# test that could not even run (exit 126/127: not executable, or the file
# is missing) is a broken test, not the tracked bug — that always counts as
# a real failure regardless of KNOWN_FAILING membership.
# Empty = nothing is expected to fail. test_partition|99 was removed with the
# #202 fix: #99 was "conservation miss of 0.11% (CPU+Waits vs DB Time)", the
# under-attribution half of the same identity, and the residual is now
# STRUCTURALLY zero rather than merely small — with cpu_accounting off both
# live paths charge the gap and there is no Off-CPU* term at all, with it on
# both charge measured and the remainder has its own row, so the legacy/PG13
# tier is exact too. Leaving the entry in would have disarmed the only
# live-PG test that can catch a regression of that contract.
# test_io_worker_parity|376 was removed by the summary-v6 writer fix (#315,
# #376), in the same branch that added the entry: io_worker records are now
# excluded at the writer, both paths are invariant to them, and the test is
# green on the real PG18 io_method=worker capture (Idle had been +23.36% on
# the full span and +50.11% on a 900 s window ending at the capture end).
# The entry had to go WITH the fix: a listed test fails the gate under
# neither outcome, so keeping it would have disarmed the very gate the fix
# exists to satisfy — and CI's build-and-unit job (make -C tests check)
# ignores this table entirely, so it was never the thing keeping CI green.
KNOWN_FAILING=(
    # EL8 / 4.18: sampled-versus-exact shares differ by 9.8–12.4 pp against
    # ±8.8 pp. #675 tracks the sampled CPU under-read signature; causation is
    # not settled. It stays an OPEN tag-blocker: this entry does not close
    # or excuse the product defect, and grants no release exclusion.
    # Exit 79 requires valid captures, tolerance-only under-reads <=15.0 pp;
    # see the measured provenance and regression-tripwire comment in the test.
    'test_cross_validate_tiered|675|el8@4.18|exit=79'
    # Ubuntu / 6.8: accepts only diagnosed #959 K1/K2/K3 in either recovery arm,
    # including non-cohort children, within a shared cap of 2 PIDs (exit 93),
    # after all cohort checks and the skipped-store control pass.
    # Any other exit stays red.
    # Owner decision: #933 comment 6984201938; remove in the PR that fixes #959.
    'test_init_hint_recovery|959|ubuntu@6.8|exit=93'
    # EL8 / 4.18: same accepted signatures as Ubuntu plus the K3
    # (exiting, resolve_errno=5) pair on kernel 4.18 only, within the shared
    # cap of 2 (exit 93).
    # Any other exit stays red.
    # Owner decision: #959 comment 7377007745; remove in the PR that fixes #959.
    'test_init_hint_recovery|959|el8@4.18|exit=93'
    # EL8 / 4.18, issues 871 and 998: only Mode B's row count fails, exactly
    # one of three rows is missing, every row has positive waits, and that
    # tracer's metrics reports ringbuf_wait_transition_drops_total >= 1 (81).
    # The drop counter is corroborating evidence from the same tracer process,
    # not proof that the dropped record is the absent row (issue 998 diagnosis).
    # Evidence: two EL8 runs on 2026-12-02 (PG17, two rows/pass) and 9 of 50
    # repetitions alone on an idle box (PG17/18), also kept in the lead's results directory.
    # PG scope: every major because CI's EL8 cell runs PostgreSQL 18 and the
    # owner requires all CI cells green; test_query_event.py has no PG pin.
    # Owner decision: #871 comment 7356433900.
    # Owner, 2026-12-02: "Use scoped known-failing entries on EL8 4.18 + PG 17
    # pinned to the exact test, platform/PG version, and issue number [...]
    # matched to the known failure symptom where practical so unrelated
    # regressions still fail red."
    # this entry does not close or excuse the defect and grants no release exclusion
    # Remove this entry and status 81 with the legacy ring-drop fix (871/998).
    'test_query_event|871|el8@4.18|exit=81'
    # EL8 / 4.18, issue 1033: only Client AAS fails, LOW (< 4 * 0.8), with
    # exactly four client backends; DB Time, System AAS, partition and Timeout
    # pass, both tracers exit cleanly, and the session_event tracer's own
    # map reports ringbuf_wait_transition_drops_total >= 1 (84).
    # The same-process counter corroborates loss; it does not identify which
    # wait-end record was dropped (871/998's diagnosed long PgSleep tail).
    # PG scope: every major, as for exit 81; CI's EL8 cell runs PG 18,
    # box-check runs PG 17, and test_aas_accuracy.py has no PG pin.
    # Owner decision: #1033 comment 7818744605:
    # "add the scoped EL8 4.18 known-failing entry for test_aas_accuracy
    # (exact diagnosed symptom + drop counter moved)"
    # this entry does not close or excuse the defect and grants no release exclusion
    # Remove this entry and status 84 with the legacy ring-drop fix (871/998).
    'test_aas_accuracy|1033|el8@4.18|exit=84'
    # EL8 / 4.18, issue 1014: the startup and skip-wait-seed trace readers both
    # exit status 2 with no reader message in either arm; red controls A/C/D
    # must all run and pass, with no other failures (test exit 82).
    # Evidence: 2026-12-02 runs, both gate boxes, PostgreSQL 17, final tree.
    # PG pin: 17, enforced by test_preseed_startup_live.py's main version
    # guard and failure_exit; other arms, errors and reader statuses stay red.
    # Owner decision: #1014 comment 7356429557.
    # Owner, 2026-12-02: "Use scoped known-failing entries on EL8 4.18 + PG 17
    # pinned to the exact test, platform/PG version, and issue number [...]
    # matched to the known failure symptom where practical so unrelated
    # regressions still fail red."
    # this entry does not close or excuse the defect and grants no release exclusion
    # Remove this entry and status 82 with the issue-1014 startup trace fix.
    'test_preseed_startup_live|1014|el8@4.18|exit=82'
    # Ubuntu / 6.8, issue 1014: the startup and skip-wait-seed trace readers both
    # exit status 2 with no reader message in either arm; red controls A/C/D
    # must all run and pass, with no other failures (test exit 82).
    # Evidence: 2026-12-02 runs, both gate boxes, PostgreSQL 17, final tree.
    # PG pin: 17, enforced by test_preseed_startup_live.py's main version
    # guard and failure_exit; other arms, errors and reader statuses stay red.
    # Owner decision: #1014 comment 7357526011, 2026-12-02:
    # "Approved: add the #1014 known-failing entry for Ubuntu 6.8 + PG 17
    # as well (same test, same narrow symptom/exit status, pinned to PG 17)."
    # this entry does not close or excuse the defect and grants no release exclusion
    # Remove this entry and status 82 with the issue-1014 startup trace fix.
    'test_preseed_startup_live|1014|ubuntu@6.8|exit=82'
    # EL8 / 4.18, issue 1015: only catalog-name checks fail, all for the one
    # event IPC:BufferIO on PostgreSQL 17 (test exit 83).
    # Evidence: two EL8 runs on 2026-12-02 (PG17, missing IPC:BufferIO/pass),
    # also kept in the lead's results directory.
    # PG pin: 17, enforced by test_cross_validate.py's failure_exit using
    # SHOW server_version_num from the same server as its catalog query.
    # Owner decision: #1015 comment 7356433069.
    # Owner, 2026-12-02: "Use scoped known-failing entries on EL8 4.18 + PG 17
    # pinned to the exact test, platform/PG version, and issue number [...]
    # matched to the known failure symptom where practical so unrelated
    # regressions still fail red."
    # this entry does not close or excuse the defect and grants no release exclusion
    # Remove this entry and status 83 with the issue-1015 event-name fix.
    'test_cross_validate|1015|el8@4.18|exit=83'
)

# Read the runner's host, never a caller's OS/identity environment variables.
# Optional arguments are for the extracted-function self-test only; the runner
# always calls this with no arguments.
# Locals also prevent ambient ID / VERSION_ID / ID_LIKE from filling gaps in
# os-release. Unknown identity matches no OS-scoped entry.
known_failing_detect_platform() {
    KNOWN_FAILING_OS=unknown
    KNOWN_FAILING_KERNEL=unknown
    local ID="" ID_LIKE="" VERSION_ID="" release os_release="${1:-/etc/os-release}"
    if [[ -r "$os_release" ]]; then
        # shellcheck disable=SC1090 # Fixed production path; fixture argument in self-test.
        source "$os_release"
        KNOWN_FAILING_OS="${ID:-unknown}"
        case " $ID $ID_LIKE " in
            *' rhel '*|*' centos '*|*' rocky '*|*' almalinux '*|*' ol '*)
                if [[ "$VERSION_ID" =~ ^[0-9]+([.][0-9]+)*$ ]]; then
                    KNOWN_FAILING_OS="el${VERSION_ID%%.*}"
                fi ;;
        esac
    fi
    release="${2:-$(uname -r)}"
    if [[ "$release" =~ ^([0-9]+[.][0-9]+)([.-]|$) ]]; then
        KNOWN_FAILING_KERNEL="${BASH_REMATCH[1]}"
    fi
}

# Validate the entire table before any build/test, including inactive scopes.
# Keep unused legacy name|issue compatibility; scoped entries require exit=NN.
known_failing_validate() {
    local entry code
    local pattern='^[a-zA-Z0-9_]+[|][1-9][0-9]*([|]([a-z][a-z0-9_-]*(@[0-9]+[.][0-9]+)?|@[0-9]+[.][0-9]+)[|]exit=[1-9][0-9]*)?$'
    for entry in ${KNOWN_FAILING[@]+"${KNOWN_FAILING[@]}"}; do
        code="${entry##*exit=}"
        if [[ ! "$entry" =~ $pattern ]] ||
            { [[ "$entry" == *'|exit='* ]] && { [[ ${#code} -gt 3 ]] || ((code > 125 || code == 78)); }; }; then
            echo "ERROR: malformed KNOWN_FAILING entry: $entry" >&2
            return 1
        fi
    done
}

# Explicit arguments let the offline harness exercise host identities without
# adding any production environment override.
known_failing_scope_matches() {
    local scope="$1" os="$2" kernel="$3"
    [[ -z "$scope" ]] && return 0
    local want_os="${scope%%@*}" want_kernel=""
    [[ "$scope" != *@* ]] || want_kernel="${scope#*@}"
    [[ -z "$want_os" || "$want_os" == "$os" ]] &&
        [[ -z "$want_kernel" || "$want_kernel" == "$kernel" ]]
}

known_failing_validate || exit 2
known_failing_detect_platform

# known_failing_issue NAME — prints issue|expected-exit and returns 0
# if NAME is listed and in scope, else returns 1 with no output.
known_failing_issue() {
    local target="$1"
    local entry name issue scope expected
    # The ${a[@]+...} form, not a bare "${a[@]}": under `set -u` an EMPTY
    # array expands to an unbound variable on bash < 4.4 (EL8's /bin/bash is
    # 4.4, but the gate must not depend on that), which would abort run_all
    # the first time any test finished with an empty table.
    for entry in ${KNOWN_FAILING[@]+"${KNOWN_FAILING[@]}"}; do
        IFS='|' read -r name issue scope expected <<< "$entry"
        if [[ "$name" == "$target" ]] && known_failing_scope_matches "$scope" \
            "${KNOWN_FAILING_OS:-unknown}" "${KNOWN_FAILING_KERNEL:-unknown}"; then
            echo "$issue|${expected#exit=}"
            return 0
        fi
    done
    return 1
}

# Record failures in execution order. Preflight failures which never launch a
# test use exit 1 and retain the reason; command failures keep the actual exit.
record_failure() {
    failed=$((failed + 1))
    failed_results+=("$1" "$2" "${3:-}")
}

run_test() {
    local name="$1"
    shift
    echo ""
    echo "════════════════════════════════════════"
    echo "  $name"
    echo "════════════════════════════════════════"
    local rc=0
    local capture; capture=$(mktemp "${TMPDIR:-/tmp}/pgwt_run_test_XXXXXX") || {
        rc=$?
        echo "  FAILED (exit $rc; cannot capture test output)"
        record_failure "$name" "$rc" "cannot capture test output"
        return
    }
    "$@" 2>&1 | tee "$capture"
    rc=${PIPESTATUS[0]}
    local match issue expected
    if match=$(known_failing_issue "$name"); then
        IFS='|' read -r issue expected <<< "$match"
        local classified=0
        # A listed test that could not even run (126: found but not
        # executable, 127: command/file not found) is not the known product
        # bug being tracked — it's a broken test, and must fail the gate
        # like any other test, not disappear into known_failing.
        if [[ "$rc" -eq 126 || "$rc" -eq 127 ]]; then
            echo "  FAILED TO RUN (exit $rc) — expected exit ${expected:-nonzero except 126/127} for issue #$issue; counts as a real failure"
            record_failure "$name" "$rc"
        elif [[ "$rc" -eq 0 ]]; then
            echo "  UNEXPECTED PASS (issue #$issue) — intermittent or fixed; check the issue"
            known_failing=$((known_failing + 1))
            xpass=$((xpass + 1))
            classified=1
        elif [[ -z "$expected" || "$rc" -eq "$expected" ]]; then
            echo "  KNOWN-FAILING (issue #$issue)"
            known_failing=$((known_failing + 1))
            classified=1
        else
            echo "  FAILED (exit $rc, expected exit $expected for issue #$issue) — different failure; counts as a real failure"
            record_failure "$name" "$rc"
        fi
        if [[ "$classified" -eq 1 ]]; then
            local deviations
            deviations=$(sed -n 's/^TIERED_DEVIATIONS //p' "$capture" | tail -1)
            known_failing_results+=("$name|$issue|$rc|$deviations")
        fi
    elif [[ "$rc" -eq 78 ]]; then
        local missing=""
        [[ "$phase_expectation" == "0" ]] || missing+=" declaration not \"0\";"
        phase_dependent_test "$name" || missing+=" test is not phase-dependent;"
        grep -Fq "$PHASE_REFUSED_MARKER" "$capture" || missing+=" refusal marker absent;"
        if [[ -z "$missing" ]]; then
            echo "  REFUSED (phase markers not expected on this tier: PGWT_EXPECT_PHASE_PROBES=0, negative contract checked)"
            refused=$((refused + 1))
        else
            echo "  FAILED (exit 78:$missing)"
            record_failure "$name" "$rc"
        fi
    elif [[ "$rc" -eq 0 ]]; then
        passed=$((passed + 1))
    else
        echo "  FAILED (exit $rc)"
        record_failure "$name" "$rc"
    fi
    rm -f "$capture"
}

skip_test() {
    local name="$1"
    local reason="$2"
    echo ""
    echo "════════════════════════════════════════"
    echo "  $name — SKIPPED ($reason)"
    echo "════════════════════════════════════════"
    skipped=$((skipped + 1))
}

# Skip in the root+PG LIVE section. Under --require-live a live skip is a
# FAILURE, not a skip — the live suite silently not running is exactly how
# all four field escapes (#8/#24/#30/#31) shipped (TST-4).
skip_live_test() {
    local name="$1"
    local reason="$2"
    if [[ $REQUIRE_LIVE -eq 1 ]]; then
        echo ""
        echo "════════════════════════════════════════"
        echo "  $name — FAILED (--require-live set, but: $reason)"
        echo "════════════════════════════════════════"
        record_failure "$name" 1 "--require-live set, but: $reason"
    else
        skip_test "$name" "$reason"
    fi
}

# Only these phase-dependent tests may report an executed refusal (78).
phase_dependent_test() {
    case "$1" in
        test_execution_cardinality|test_execution_span_live|test_escalation|test_ui_live_smoke|test_counter_vector_phase_live) return 0 ;;
        *) return 1 ;;
    esac
}

undeclared_phase_test() {
    local name="$1" reason="$2"
    echo ""
    echo "════════════════════════════════════════"
    echo "  $name — FAILED (undeclared phase-marker expectation: $reason)"
    echo "════════════════════════════════════════"
    record_failure "$name" 1 "undeclared phase-marker expectation: $reason"
}

# A test whose documented/known minimum PostgreSQL major is above the one
# actually running is EXCLUDED from the matrix, not skipped: it never had a
# chance to run on this target, so it is not the kind of "did the live suite
# even execute" gap --require-live guards against (skip_live_test), and it
# is not a deterministic-tier absence either (skip_test). Printed loudly so
# a shrinking matrix is visible, never silent.
exclude_test() {
    local name="$1"
    local reason="$2"
    echo ""
    echo "════════════════════════════════════════"
    echo "  $name — EXCLUDED ($reason)"
    echo "════════════════════════════════════════"
    excluded=$((excluded + 1))
}

# Step 0: Build main project if needed
echo "Building main project..."
make -C "$PROJECT_DIR" -q 2>/dev/null || make -C "$PROJECT_DIR"

# Step 1: Build C unit tests
echo "Building C unit tests..."
make -C "$SCRIPT_DIR"

# Step 2: C unit tests (no root needed).
# The list lives in unit_tests.list — the SINGLE source of truth shared with
# CI (`make -C tests check`). Never add unit tests here directly (TST-3).
# Run from tests/ (cd, then restore CWD) exactly like `make -C tests check`
# does: some binaries (e.g. test_effective_cores) resolve fixtures via a path
# relative to CWD, and the two *.py entries are tracked without the +x bit,
# so they need an explicit `python3` prefix rather than direct exec — same
# two rules tests/Makefile's `check` target already applies.
# (read via fd 3 so the tests' stdin stays the terminal, not the list file)
#
# issue #528: the `3< "unit_tests.list"` redirect used to be the whole
# precondition. A missing or unreadable list makes bash print one line to
# stderr and run the loop body zero times -- the entire C tier gone, `failed`
# still 0, exit 0. tier_list_count() refuses rather than returning 0 for an
# absent file (0 expected == 0 ran is how that would have approved itself),
# and tier_size_check() below pins the loop's output against the list's own
# entry count, so a truncated read fails too.
unit_list="$SCRIPT_DIR/unit_tests.list"
unit_declared=$(tier_list_count "$unit_list") || unit_declared=""
if [[ -z "$unit_declared" ]]; then
    skip_required_tier "C unit tier (tests/unit_tests.list)" "unknown" \
        "unit_tests.list is missing, unreadable, or contains no entries"
else
    unit_before=$((passed + failed + known_failing))
    pushd "$SCRIPT_DIR" >/dev/null
    while read -r t <&3; do
        case "$t" in ''|\#*) continue ;; esac
        case "$t" in
            *.py) run_test "$t" python3 "$t" ;;
            *)    run_test "$t" ./"$t" ;;
        esac
    done 3< "unit_tests.list"
    popd >/dev/null
    tier_size_check "C unit tier (tests/unit_tests.list)" "$unit_declared" \
        "$unit_before" "$((passed + failed + known_failing))"
fi

# Step 2.4: the runner's own guard against a silently absent tier (issue
# #528). Deterministic, needs neither root nor PG; it builds throwaway
# run_all.sh fixtures under mktemp and asserts that an unmet tier
# precondition fails the run, including a mutant with the pre-#528 wrapping
# restored to prove the refusal is what makes the difference.

# Step 2.5: Synthetic data correctness tests (no root needed, needs pgwt-server)
#
# issue #528: how many tests this tier contains. A literal on purpose -- the
# membership below is 27 separate `run_test ... python3 "$SCRIPT_DIR/x.py"`
# lines because scripts/check-runner-registration.py's orphan scan reads
# exactly that form to decide a test file has a runner; collapsing them into a
# loop over an array would make all 26 look like tests nobody runs. The
# literal is pinned against what actually ran by the tier_size_check() in the
# `fi` branch, so it cannot drift below the real membership and quietly shrink
# the number a skip reports.
SYNTHETIC_TIER_SIZE=28
if [[ -x "$PROJECT_DIR/pgwt-server" ]] && [[ -x "$SCRIPT_DIR/gen_test_traces" ]]; then
    synthetic_before=$((passed + failed + known_failing))
    run_test "test_data_time_model" python3 "$SCRIPT_DIR/test_data_time_model.py"
    run_test "test_data_offcpu_identity" python3 "$SCRIPT_DIR/test_data_offcpu_identity.py"
    run_test "test_data_aas" python3 "$SCRIPT_DIR/test_data_aas.py"
    run_test "test_data_events" python3 "$SCRIPT_DIR/test_data_events.py"
    run_test "test_data_sessions" python3 "$SCRIPT_DIR/test_data_sessions.py"
    run_test "test_data_queries" python3 "$SCRIPT_DIR/test_data_queries.py"
    run_test "test_data_filters" python3 "$SCRIPT_DIR/test_data_filters.py"
    run_test "test_data_timeline" python3 "$SCRIPT_DIR/test_data_timeline.py"
    run_test "test_data_idle" python3 "$SCRIPT_DIR/test_data_idle.py"
    run_test "test_data_edge" python3 "$SCRIPT_DIR/test_data_edge.py"
    run_test "test_data_transitions" python3 "$SCRIPT_DIR/test_data_transitions.py"
    run_test "test_data_lock_chains" python3 "$SCRIPT_DIR/test_data_lock_chains.py"
    run_test "test_data_fidelity" python3 "$SCRIPT_DIR/test_data_fidelity.py"
    run_test "test_data_esc_coverage" python3 "$SCRIPT_DIR/test_data_esc_coverage.py"
    # #947 U1: the server answers a v6 trace identically with and without its
    # COVERAGE blocks (16 commands x 5 windows, archive + current.trace).
    run_test "test_data_coverage_skip" python3 "$SCRIPT_DIR/test_data_coverage_skip.py"
    run_test "test_data_summary_honesty" python3 "$SCRIPT_DIR/test_data_summary_honesty.py"
    # THE SUMMARY-vs-RAW PARITY GATE. Nothing had ever compared the two
    # answers pgwt-server gives for the SAME window (raw events below 120 s,
    # per-second summaries above it) -- which is why #402, #403, #408, #379
    # and #319 all survived three clean rehearsals: the rehearsal's
    # conservation checks use a 60 s window and therefore only ever exercise
    # the raw path. Belongs in THIS tier (not unit_tests.list) because it
    # needs the real pgwt-server binary answering a generated capture twice,
    # once per route; its pure comparison core is gated separately in
    # `make check` and below as test_summary_raw_parity_lib.py.
    run_test "test_summary_raw_parity" python3 "$SCRIPT_DIR/test_summary_raw_parity.py"
    # #424: the raw loader admits a non-sample record only when its CLOSE
    # falls in [from, to]; the correct rule is overlap (close >= from AND
    # start <= to). The parity gate above cannot see it -- its generator
    # closes every interval at the shutdown flush and its QUIET tuple puts
    # every window edge in a data hole. This one asserts CONSERVATION, which
    # needs no reference path at all: cutting a window into adjacent parts
    # must preserve total time per class and per event, because clipping is
    # additive. Counts are asserted additive in the same probe -- that is the
    # guard against a half fix that widens admission without making
    # occurrences select on the record's own close timestamp.
    run_test "test_window_additivity" python3 "$SCRIPT_DIR/test_window_additivity.py"
    # #684: one window must have ONE accounting basis under a QUERY FILTER.
    # Time Model and AAS read the per-query summary table, which carries a
    # record's full duration at the second it closes in, while Events and
    # Queries read raw events clipped to [from, to) -- so a query drill over
    # a >= 120 s window showed two totals of one quantity. The parity gate
    # above cannot see it: it compares UNFILTERED windows. This one pins the
    # four tabs' agreement and MEASURES the route, so the guard that produces
    # the agreement cannot silently come undone.
    run_test "test_data_query_window_agreement" \
        python3 "$SCRIPT_DIR/test_data_query_window_agreement.py"
    run_test "test_data_markers" python3 "$SCRIPT_DIR/test_data_markers.py"
    # #274: executions/exec_scatter read the pre-window marker prefix from
    # the retained index; this is the differential proving it is the SAME
    # answer the full pre-window decode gives, plus the refusal paths.
    run_test "test_data_exec_prefix" python3 "$SCRIPT_DIR/test_data_exec_prefix.py"
    run_test "test_data_executions" python3 "$SCRIPT_DIR/test_data_executions.py"
    run_test "test_data_categories" python3 "$SCRIPT_DIR/test_data_categories.py"
    run_test "test_data_window_bound" python3 "$SCRIPT_DIR/test_data_window_bound.py"
    # #363: a refused tagging pass must reach BOTH loader consumers --
    # reject_overload and dump_summary, which reads allocation_failed itself.
    run_test "test_data_tag_refusal" python3 "$SCRIPT_DIR/test_data_tag_refusal.py"
    run_test "test_current_trace" python3 "$SCRIPT_DIR/test_current_trace.py"
    # #283: current.trace's committed blocks are cached between requests. The
    # differential (cache on vs PGWT_CURRENT_TRACE_CACHE=0) is the gate — a
    # stale entry would serve events from a previous capture — plus the
    # growth, restart and bypass sections.
    # Named test_data_* on purpose: .github/workflows/ci.yml globs
    # tests/test_data_*.py, so a new synthetic-data test is picked up there
    # without a second hand-maintained list (TST-3).
    run_test "test_data_current_trace_cache" \
        python3 "$SCRIPT_DIR/test_data_current_trace_cache.py"
    run_test "test_protocol_drift" python3 "$SCRIPT_DIR/test_protocol_drift.py"
    tier_size_check "test_data_* (synthetic-data tier)" "$SYNTHETIC_TIER_SIZE" \
        "$synthetic_before" "$((passed + failed + known_failing))"
else
    # NOT skip_test: this is the issue #528 case. pgwt-server or
    # gen_test_traces absent means the build broke in a way that REMOVED 27
    # tests, which is precisely when a green verdict is worth least.
    skip_required_tier "test_data_* (synthetic-data tier)" "$SYNTHETIC_TIER_SIZE" \
        "pgwt-server or tests/gen_test_traces missing or not executable — the build did not produce them (make && make -C tests)"
fi

# Step 2.6 (#1007 P8): compile and link the checkpoint loader against this
# box's own system libbpf with build.sh's exact command (one shared source),
# and resolve every dynamic symbol. No kernel pin, no PostgreSQL dependency
# and no exclusion: the live P8 test below runs only on qualified kernel
# builds, so this is what every box checks of the loader. Needs no root.
run_test "test_pipeline_p8_loader_build" bash "$SCRIPT_DIR/pipeline_p8/loader_build.sh"

# Live test inventory (root + running PG). One list, used both to run and to
# report skips — keep names and runners in sync here only.
# test_overhead runs in --quick mode (~10 min instead of ~70) and appends a
# CSV trend row set to tests/results/overhead_trend.csv; a full sweep is
# still available via `sudo tests/test_overhead.sh` directly.
run_overhead_quick() {
    local results_dir="$SCRIPT_DIR/results"
    local trend="$results_dir/overhead_trend.csv"
    local tmp_csv
    tmp_csv=$(mktemp /tmp/pgwt_overhead_XXXXXX.csv)
    mkdir -p "$results_dir"
    if bash "$SCRIPT_DIR/test_overhead.sh" --quick --output "$tmp_csv" $PID_ARG; then
        local status=0
    else
        local status=1
    fi
    # Append per-run rows to the tracked trend file (date + commit prefixed)
    if [[ -s "$tmp_csv" ]]; then
        if [[ ! -f "$trend" ]]; then
            echo "date,commit,clients,mode,run,tps" > "$trend"
        fi
        local when commit
        when=$(date -u +%Y-%m-%dT%H:%M:%SZ)
        commit=$(git -C "$PROJECT_DIR" rev-parse --short HEAD 2>/dev/null || echo unknown)
        tail -n +2 "$tmp_csv" | sed "s|^|$when,$commit,|" >> "$trend"
        echo "Overhead trend appended to $trend"
    fi
    rm -f "$tmp_csv"
    return $status
}

# Step 3: CLI tests (needs root; PG optional for the arg-validation checks)
if [[ $(id -u) -eq 0 ]]; then
    run_test "test_cli" bash "$SCRIPT_DIR/test_cli.sh" $PID_ARG
else
    skip_live_test "test_cli" "requires root"
fi

# Same perf_event_open probe as ci_smoke.sh: full capture needs hardware
# watchpoints. Exclude that mode when support cannot be confirmed, while
# tiered capture remains required. No probe runs outside the live tier.
probe_watchpoints() {
    local src bin
    src=$(mktemp /tmp/pgwt_wp_probe_XXXXXX.c)
    bin="${src%.c}"
    cat > "$src" <<'EOF'
#include <linux/perf_event.h>
#include <linux/hw_breakpoint.h>
#include <sys/syscall.h>
#include <string.h>
#include <unistd.h>
#include <stdio.h>
#include <errno.h>
static volatile int target;
int main(void) {
    struct perf_event_attr attr;
    memset(&attr, 0, sizeof(attr));
    attr.type = PERF_TYPE_BREAKPOINT;
    attr.size = sizeof(attr);
    attr.bp_type = HW_BREAKPOINT_W;
    attr.bp_addr = (unsigned long)&target;
    attr.bp_len = HW_BREAKPOINT_LEN_4;
    attr.sample_period = 1;
    attr.wakeup_events = 1;
    int fd = syscall(SYS_perf_event_open, &attr, 0, -1, -1, 0);
    if (fd < 0) { fprintf(stderr, "perf_event_open: %s\n", strerror(errno)); return 1; }
    close(fd);
    return 0;
}
EOF
    if ! cc -o "$bin" "$src" 2>/dev/null; then
        rm -f "$src" "$bin"
        echo "unknown"; return
    fi
    if "$bin"; then
        echo "yes"
    else
        echo "no"
    fi
    rm -f "$src" "$bin"
}

# Fourth field (optional): minimum PostgreSQL major this test is known to
# need. Determined empirically on the gate box (isolated re-runs against
# each provisioned major, not just the documented "Requires: PG18"
# docstrings, most of which turned out to be aspirational rather than a
# real constraint — see docs/DEV_LOOP_PLAN.md step 1). Under --pg-version N
# below a test's minimum, exclude_test() takes it out of the matrix instead
# of running (and failing) it.
# Fifth field (optional): whitespace-separated extra arguments, split into
# a bash array without eval; shell quoting/expansion inside it is unsupported.
LIVE_TESTS=(
    "test_pure_recorder_live|python3|test_pure_recorder_live.py|17"
    # #1007 P8 checkpoint writer, live: PG17 only, and only on the exact
    # kernel builds listed in tests/pipeline_p8/qualified_builds.json (an
    # unlisted release is EXCLUDED by name; a listed release with a missing
    # or different staged config FAILS). Matrix-qualified on three exact
    # kernel builds on throwaway 8-vCPU VMs; the lead runs it on those builds;
    # the gate boxes print EXCLUDED. It proves box-check's machine lock itself
    # (sudo closes fd 9), see qualify.py machine_lock_holder().
    "test_pipeline_p8_live|python3|pipeline_p8/qualify.py|17|--box-live --machine-config /srv/p8/machine.json"
    "test_evidence_capture_live|python3|test_evidence_capture_live.py"
    # #947 U1: trace v6 COVERAGE records from a real daemon -- SIGKILL leaves
    # an unsealed boot with its last W <= 2 s before the kill, a restart opens
    # with BOOT, SIGTERM writes SEAL; prints floor lag and cost for the lead.
    "test_coverage_live|python3|test_coverage_live.py"
    "test_lifecycle|bash|test_lifecycle.sh"
    "test_sampler_batch_live|python3|test_sampler_batch_live.py"
    "test_init_hint_recovery|python3|test_init_hint_recovery.py"
    "test_counter_vector_live|python3|test_counter_vector_live.py"
    "test_counter_vector_phase_live|python3|test_counter_vector_phase_live.py"
    "test_capture_smoke_tiered|python3|test_capture_smoke.py||--mode tiered"
    "test_capture_smoke_full|python3|test_capture_smoke.py||--mode full"
    "test_uprobe_fired|python3|test_uprobe_fired.py"
    "test_cross_validate|python3|test_cross_validate.py"
    # pg_stat_io (Test 3's IO cross-check) is a PG16+ view; empirically
    # fails on PG13, passes on PG17/18.
    "test_accuracy|python3|test_accuracy.py|17"
    "test_deterministic|python3|test_deterministic.py"
    "test_overhead|overhead_quick|"
    "test_client_wait|python3|test_client_wait.py"
    "test_cpu_time|python3|test_cpu_time.py"
    "test_lwlock|python3|test_lwlock.py"
    # compute_query_id is a PG14+ GUC (tests/provision-runner.sh only sets it
    # for 14+); test_query_event asserts on it directly and errors out on
    # PG13 (empirically reproducible). PG13 query attribution itself stays
    # covered separately by test_capture_smoke's PG13 branch (synthetic
    # grouping keys, no compute_query_id dependency).
    "test_query_event|python3|test_query_event.py|14"
    # #464: execution CARDINALITY against an independently counted cohort.
    # PostgreSQL emits query__execute__start/done from two sites for
    # plannable non-SELECT work and the daemon attached by probe name, so
    # every DML statement was counted twice (Execs 368 / Plans 184 in the
    # archived rehearsal; 91/91 for the SELECT that never reaches the
    # second site) -- and BOTH counted rehearsals passed, because nothing
    # checked counts. Needs compute_query_id (PG14+): the cohorts are
    # matched by normalised statement text. Captures twice, the second time
    # with PGWT_TEST_EXEC_SITE_ADMIT_ALL=1, so every run also proves the
    # gate still sees the defect.
    "test_execution_cardinality|python3|test_execution_cardinality.py|14"
    # #479: check-runner-registration.py requires every ci_smoke test here too.
    # make box-check runs run_all.sh, NOT ci_smoke.sh: a ci_smoke-only gate
    # never runs in an agent's pre-PR check (#433, three times over).
    "test_execution_span_live|python3|test_execution_span_live.py"
    # #622: owns its forced/control declarations; refusal is an assertion,
    # never exit 78, so this stays outside phase_dependent_test().
    "test_phase_absent|python3|test_phase_absent_live.py"
    "test_cross_pg_wait_sampling|python3|test_cross_pg_wait_sampling.py"
    "test_event_classes|python3|test_event_classes.py"
    "test_multi_window|python3|test_multi_window.py"
    "test_active|python3|test_active.py"
    # Live data correctness tests (Sprint 4)
    "test_percentage|python3|test_percentage.py"
    "test_aas_accuracy|python3|test_aas_accuracy.py"
    # Empirically fails on PG13 (isolated re-run, reproducible), passes on
    # PG17/18.
    "test_session_accuracy|python3|test_session_accuracy.py|17"
    "test_query_accuracy|python3|test_query_accuracy.py|17"
    "test_partition|python3|test_partition.py"
    "test_idle_exclusion|python3|test_idle_exclusion.py"
    "test_daemon_server|python3|test_daemon_server.py"
    "test_control|bash|test_control.sh"
    # #499 + #500: after a traced run against a trace dir that did NOT exist
    # yet, the wait_event_names.json sidecar must be there, and a non-root
    # account in the resolved trace group must be able to open the trace. Both
    # halves need the real binary: #499 is a startup-order defect (discovery
    # writes the sidecar before the writer's mkdir ran) that no unit test can
    # see, and every other live test hides it by passing a `mktemp -d`
    # directory to -T. Carries its own negative control (a root:root 0640 file
    # in the same directory the same reader must still be refused).
    "test_trace_sidecar_perms|bash|test_trace_sidecar_perms.sh"
    # Summaries stay off until the core rebuild (rework plan section 5).
    # Keep the former v9 producer-wiring test registered: it now asserts
    # idle writer counters and no summary files across a proven CPU stimulus.
    # Missing watchpoints, metrics, keys or stimulus still REFUSE (exit 2),
    # which makes the gate red just like a product failure (exit 1).
    "test_v9_open_cpu_wired|bash|test_v9_open_cpu_wired.sh"
    "test_escalation|bash|test_escalation.sh"
    "test_preseed_startup_live|python3|test_preseed_startup_live.py"
    # Tiered-capture live tests (were built for A4/A5 but wired into
    # nothing — TST-7). test_cross_validate_tiered is the test that
    # justified tiered as the default mode.
    "test_cross_validate_tiered|bash|test_cross_validate_tiered.sh"
    "test_anomaly_live|bash|test_anomaly_live.sh"
    # T4/CAP-1: a full BPF state_map must be loud (metrics + ERROR log)
    "test_state_map_loud|python3|test_state_map_loud.py"
    # issue #93: live UI smoke — walks all 11 tabs against a REAL daemon +
    # Go bridge (not mock_server.py). Needs Playwright + Chromium on the box
    # (tests/provision-runner.sh); prints its own PASS/FAIL summary line and
    # writes tests/results/ui_live/summary.json (phase 2: scripts/box-check.sh
    # rsyncs that directory back to the Mac).
    "test_ui_live_smoke|bash|ui_live_smoke.sh"
)

# Step 4: integration + live-correctness tests (root + running PG)
if [[ $(id -u) -eq 0 ]] && pgrep -x postgres > /dev/null 2>&1; then
    # #622: the provisioner declares the tier. Never infer it from the kernel
    # or the mask, and never block unrelated live tests on a bad declaration.
    phase_error_file=$(mktemp /tmp/pgwt_phase_expectation_XXXXXX)
    phase_rc=0
    phase_expectation=$(python3 "$SCRIPT_DIR/testutil.py" phase-expectation 2>"$phase_error_file") || phase_rc=$?
    phase_error=$(cat "$phase_error_file")
    rm -f "$phase_error_file"
    export PGWT_EXPECT_PHASE_PROBES
    for entry in "${LIVE_TESTS[@]}"; do
        IFS='|' read -r name runner file min_pg extra <<< "$entry"
        extra_args=()
        IFS=$' \t\n' read -r -a extra_args <<< "$extra"
        if [[ "$phase_rc" -ne 0 ]] && phase_dependent_test "$name"; then
            undeclared_phase_test "$name" "$phase_error"
            continue
        fi
        if [[ -n "$min_pg" && -n "$PG_VERSION" && "$PG_VERSION" -lt "$min_pg" ]]; then
            exclude_test "$name" "needs PostgreSQL >= $min_pg, running PG$PG_VERSION"
            continue
        fi
        if [[ "$name" == "test_pure_recorder_live" ]]; then
            support_rc=0
            support=$(python3 "$SCRIPT_DIR/$file" --check-supported $PID_ARG 2>&1) || support_rc=$?
            if [[ "$support_rc" -eq 77 ]]; then
                exclude_test "$name" "$support"
                continue
            elif [[ "$support_rc" -ne 0 ]]; then
                echo "$support"
                record_failure "$name" "$support_rc" "pure recorder preflight failed"
                continue
            fi
        fi
        # Status batching is qualified on PG13/17/18. Keep the unsupported
        # PG14-16 cells outside this test's matrix, like the minimum-version
        # exclusions above; they are not missing required-live coverage.
        if [[ "$name" == "test_sampler_batch_live" && "$PG_VERSION" =~ ^(14|15|16)$ ]]; then
            exclude_test "$name" "status batch needs PostgreSQL 13, 17 or 18; running PG$PG_VERSION"
            continue
        fi
        if [[ "$name" == "test_pipeline_p8_live" ]]; then
            if [[ "$PG_VERSION" != "17" ]]; then
                exclude_test "$name" "P8 live capture is qualified on PostgreSQL 17 only; running PG$PG_VERSION"
                continue
            fi
            qualified_rc=0
            qualified=$(python3 "$SCRIPT_DIR/$file" --box-live-preflight 2>&1) || qualified_rc=$?
            if [[ "$qualified_rc" -eq 77 ]]; then
                exclude_test "$name" "$qualified"
                continue
            elif [[ "$qualified_rc" -ne 0 ]]; then
                echo "$qualified"
                record_failure "$name" "$qualified_rc" "P8 qualified-build preflight failed"
                continue
            fi
            echo "$qualified"
        fi
        if [[ "$name" == "test_preseed_startup_live" && "$PG_VERSION" != "17" ]]; then
            exclude_test "$name" "deterministic unpublished startup hold requires PostgreSQL 17; running PG$PG_VERSION"
            continue
        fi
        if [[ "$name" == "test_capture_smoke_full" ]]; then
            watchpoints=$(probe_watchpoints)
            echo "Watchpoint probe: $watchpoints"
            if [[ "$watchpoints" != "yes" ]]; then
                exclude_test "$name" "requires hardware watchpoints (probe: $watchpoints), as in ci_smoke.sh"
                continue
            fi
        fi
        if [[ "$name" == "test_uprobe_fired" ]]; then
            if [[ -z "$PG_VERSION" ]]; then
                run_test "$name" bash -c \
                    'echo "ERROR: test_uprobe_fired requires a detected PG_VERSION; default 0 selects the wrong expectation" >&2; exit 1'
                continue
            fi
            extra_args+=(--pg-version "$PG_VERSION")
        fi
        case "$runner" in
            bash)           run_test "$name" bash "$SCRIPT_DIR/$file" $PID_ARG ${extra_args[@]+"${extra_args[@]}"} ;;
            python3)        run_test "$name" python3 "$SCRIPT_DIR/$file" $PID_ARG ${extra_args[@]+"${extra_args[@]}"} ;;
            overhead_quick) run_test "$name (--quick)" run_overhead_quick ;;
        esac
    done
else
    if [[ $(id -u) -ne 0 ]]; then
        live_skip_reason="requires root"
    else
        live_skip_reason="PostgreSQL not running"
    fi
    for entry in "${LIVE_TESTS[@]}"; do
        IFS='|' read -r name _ _ _ <<< "$entry"
        skip_live_test "$name" "$live_skip_reason"
    done
fi

# Step 4.5: Web-UI builder unit tests (Node, no browser — Track U U0). The
# same layer CI's build-and-unit job runs: pure builders and the state/
# transport/selection modules fail here in milliseconds, no Playwright needed.
# Locally a missing node is a skip; in CI ($CI set) it is a FAILURE.
#
# issue #528: deliberately NOT promoted to skip_required_tier(). node is not
# installed on the gate boxes by design -- tests/provision-runner.sh says so
# explicitly ("It deliberately does NOT install node: nothing in the LIVE tier
# needs it ... the Node builder-unit tests are Deterministic-tier, Mac-only"),
# and this layer is gated for real by `make check` and ci.yml's
# build-and-unit job. So the skip here is an expected opt-out expressed as a
# capability probe, not an accidental absence. It remains the one tier whose
# skip a box run cannot distinguish from a broken environment; closing that
# needs an explicit opt-out flag set by scripts/box-check.sh and a box run to
# prove it, which is out of scope for #528.
if command -v node >/dev/null 2>&1; then
    run_test "web_unit (node --test)" node --test "$SCRIPT_DIR"/web_unit/*.test.mjs
elif [[ -n "${CI:-}" ]]; then
    run_test "web_unit (node --test)" bash -c \
        'echo "ERROR: node not installed — required in CI"; exit 1'
else
    skip_test "web_unit (node --test)" "node not installed"
fi

# Step 5: Web UI tests (needs playwright + websockets, no root needed).
# OFF by default (PGWT_RUN_WEB_UI=1 opts in): this duplicates `make check`'s
# own Playwright suite (the Mac) and ci.yml's dedicated web-ui job, and since
# the gate box now has Playwright+Chromium (tests/provision-runner.sh, issue
# #93), leaving it on by default promoted this into every `make box-check`
# run — a real Chromium walk the shared box does not need to also carry.
# No separate "$CI" hard-fail branch here (unlike Steps elsewhere in this
# file): run_all.sh is a box-check/manual-box script, never invoked by any
# GitHub Actions workflow directly (ci.yml's web-ui job runs test_web_ui.py
# itself), so $CI is never actually set for this script -- that branch was
# unreachable dead code. test_web_ui_chaos runs the same UI against
# mock_server.py in CHAOS mode (latency jitter / out-of-order / late
# responses) — its race-exposing tests are classified gating vs xfail
# internally, so it stays green either way once opted in.
if [[ "${PGWT_RUN_WEB_UI:-}" != "1" ]]; then
    skip_test "test_web_ui" "opt-in: set PGWT_RUN_WEB_UI=1 (make check + ci.yml's web-ui job already cover this)"
    skip_test "test_web_ui_chaos" "opt-in: set PGWT_RUN_WEB_UI=1 (make check + ci.yml's web-ui job already cover this)"
    skip_test "verify_waterfall_fold" "opt-in: set PGWT_RUN_WEB_UI=1 (make check + ci.yml's web-ui job already cover this)"
elif python3 -c "import playwright, websockets" 2>/dev/null; then
    run_test "test_web_ui" python3 "$SCRIPT_DIR/test_web_ui.py"
    run_test "test_web_ui_chaos" python3 "$SCRIPT_DIR/test_web_ui_chaos.py"
    # #415: same tier/precondition as the two siblings above (python3 +
    # playwright + mock_server.py, no PG/root/BPF) -- the drilled Waterfall
    # readout stays above the fold in the FULL app shell, not just the
    # isolated fixture gallery that missed it originally.
    run_test "verify_waterfall_fold" python3 "$SCRIPT_DIR/verify_waterfall_fold.py"
else
    # issue #528: the opt-OUT above is a judgement and stays a skip. THIS is
    # the opposite: the operator asked for the tier (PGWT_RUN_WEB_UI=1) and
    # got nothing -- the same shape as DIAG_DATA=1 being read on the box while
    # the launcher never forwarded it, which cost a 50-minute run that
    # produced no diagnostic data. A requested tier that cannot run fails.
    skip_required_tier "test_web_ui + test_web_ui_chaos + verify_waterfall_fold (Playwright/mock_server tier)" 3 \
        "opted in via PGWT_RUN_WEB_UI=1 but playwright or websockets not installed"
fi

# Visual-regression snapshots (Phase B4). Needs playwright + Pillow + numpy AND
# committed baselines (tests/web_snapshots/*.png). Baselines are environment-
# specific (generated in CI's chromium, see tests/web_snapshots/VERSION), so
# the authoritative gating run is the dedicated CI `snapshots` job — which
# invokes the suite directly, not via this script. On a dev box the compare
# mostly churns font diffs, so it is OPT-IN here via PGWT_RUN_SNAPSHOTS=1
# (Track U U0); without it this is a skip, never a spurious local red.
if [[ "${PGWT_RUN_SNAPSHOTS:-}" != "1" ]]; then
    skip_test "test_web_ui_snapshots" "opt-in: set PGWT_RUN_SNAPSHOTS=1 (CI snapshots job is authoritative)"
elif python3 -c "import playwright, websockets, PIL, numpy" 2>/dev/null \
   && ls "$SCRIPT_DIR"/web_snapshots/*.png >/dev/null 2>&1; then
    run_test "test_web_ui_snapshots" python3 "$SCRIPT_DIR/test_web_ui_snapshots.py"
else
    # issue #528, same rule as the Playwright tier above: PGWT_RUN_SNAPSHOTS=1
    # was set, so this tier was asked for and did not run.
    skip_required_tier "test_web_ui_snapshots" 1 \
        "opted in via PGWT_RUN_SNAPSHOTS=1 but snapshot deps (playwright/websockets/PIL/numpy) or tests/web_snapshots/*.png baselines are not present"
fi

# issue #93: re-emit the live-UI-smoke's own one-line verdict here too, not
# just buried in its own (possibly thousands-of-lines) run_test block above —
# CLAUDE.md's definition of done says `make box-check`'s summary (the last
# ~25 lines an agent pastes into a PR) shows this; without it, a reviewer
# reading only the tail never sees per-tab known-failing/xpass status.
#
# Gated on tests/results/ui_live/run.id == $PGWT_RUN_MARKER: box-check.sh's
# up-rsync excludes tests/results, so the box keeps the LAST run's ui_live/
# between invocations -- without this check, a smoke that died before ever
# reaching the walk (e.g. the daemon/bridge never came up) would silently
# re-emit a PREVIOUS, unrelated run's PASS here, right next to THIS run's
# `failed 1` for the very same test.
ui_live_dir="$SCRIPT_DIR/results/ui_live"
python3 - "$ui_live_dir/summary.json" "$ui_live_dir/run.id" "$PGWT_RUN_MARKER" <<'PYEOF'
import json
import sys

summary_path, run_id_path, expected_marker = sys.argv[1], sys.argv[2], sys.argv[3]

try:
    actual_marker = open(run_id_path).read().strip()
except OSError:
    actual_marker = None

if actual_marker != expected_marker:
    print("  Live UI smoke: NOT RUN in this invocation")
    sys.exit(0)

try:
    s = json.load(open(summary_path))
except Exception as e:
    print(f"  Live UI smoke: could not read summary.json ({e})")
    sys.exit(0)

line = "  Live UI smoke: overall=" + (
    "REFUSED" if s.get("ok") and s.get("refused_tabs") else
    "PASS" if s.get("ok") else "FAIL")
if s.get("refused_tabs"):
    line += " (refused: " + ", ".join(s["refused_tabs"]) + ")"
if s.get("failed_tabs"):
    line += " (failed: " + ", ".join(s["failed_tabs"]) + ")"
if s.get("known_failing_tabs"):
    line += " (known-failing: " + ", ".join(s["known_failing_tabs"]) + ")"
if s.get("xpass_tabs"):
    line += " (xpass: " + ", ".join(s["xpass_tabs"]) + ")"
print(line)
PYEOF

# Summary
echo ""
echo "════════════════════════════════════════"
echo "  SUMMARY"
echo "════════════════════════════════════════"
total=$((passed + failed + refused + skipped + excluded + known_failing))
executed=$((passed + failed + refused + known_failing))
echo "  Executed: $executed (passed $passed, failed $failed, refused $refused, known-failing $known_failing ($xpass xpass)), skipped $skipped, excluded $excluded, total $total"
tier_report
if [[ $REQUIRE_LIVE -eq 1 ]]; then
    echo "  Mode:     --require-live (live-section skips counted as failures)"
fi
echo ""

# An all-skip run must never be green: something is wrong with the
# environment or the runner itself if nothing executed (TST-4).
gate_ok=1
if [[ $executed -eq 0 ]]; then
    echo "ERROR: no test was executed — refusing to report success"
    gate_ok=0
fi

# issue #528: an all-skip run was the only absence this script used to refuse.
# A TIER-sized absence left both the count and the failure total looking
# healthy, so 26 missing synthetic-data tests reported PASS. A required tier
# that did not run (or ran a different number of tests than it declares) is a
# failure in its own right, independent of $failed.
if ! tier_ok; then
    echo "ERROR: $TIER_ERRORS required tier(s) did not run as declared — refusing to report success"
    for tier_line in ${TIER_ERROR_LINES[@]+"${TIER_ERROR_LINES[@]}"}; do
        echo "  - $tier_line"
    done
    gate_ok=0
fi

[[ $failed -eq 0 ]] || gate_ok=0
# box-check preserves stdout + the runner exit code. Emit a JSON line
# in that same log (not ui_live/summary.json, which describes only the UI).
# Report only tests that actually ran in scope, including unexpected passes.
python3 - "$gate_ok" "$KNOWN_FAILING_OS" "$KNOWN_FAILING_KERNEL" \
    "$executed" "$passed" "$failed" "$refused" "$skipped" "$excluded" \
    "$known_failing" "$xpass" "$total" \
    ${known_failing_results[@]+"${known_failing_results[@]}"} \
    ${failed_results[@]+"${failed_results[@]}"} <<'PYEOF'
import json
import re
import sys

ok = sys.argv[1] == "1"
counts = dict(zip(("executed", "passed", "failed", "refused", "skipped",
                   "excluded", "known_failing_count", "xpass", "total"),
                  map(int, sys.argv[4:13])))
results = []
failed_start = 13 + counts["known_failing_count"]
for record in sys.argv[13:failed_start]:
    name, issue, rc, deviations = record.split("|", 3)
    result = dict(test=name, issue=int(issue), exit=int(rc), xpass=rc == "0")
    measured = {}
    if re.fullmatch(r"[0-9]+=[0-9]+(?:\.[0-9]+)?(?: [0-9]+=[0-9]+(?:\.[0-9]+)?)*", deviations):
        measured = {rate: float(delta) for rate, delta in
                    (arm.split("=") for arm in deviations.split())}
        result["deviations_pp"] = measured
    results.append(result)
    print(f"  Known-failing: {name} (issue #{issue}, "
          + ("UNEXPECTED PASS" if rc == "0" else f"exit {rc}") + ")"
          + ("; deviations (pp): " + ", ".join(f"{rate}Hz={delta:.1f}" for rate, delta in measured.items())
             if measured else ""))
failed_tests = []
for offset in range(failed_start, len(sys.argv), 3):
    name, rc, reason = sys.argv[offset:offset + 3]
    result = dict(test=name, exit=int(rc))
    if reason:
        result["reason"] = reason
    failed_tests.append(result)
if failed_tests:
    print("  Failed: " + ", ".join(
        f"{r['test']} (exit {r['exit']})"
        + (f" [{r['reason']}]" if "reason" in r else "")
        for r in failed_tests))
issues = sorted({r["issue"] for r in results})
status = "PASS" if ok else "FAIL"
summary = dict(ok=ok, status=status, os=sys.argv[2], kernel=sys.argv[3],
               known_failing=results, failed_tests=failed_tests, issues=issues, **counts)
print("RUN_ALL_SUMMARY " + json.dumps(summary, sort_keys=True))
if ok and results:
    status += (f" with {counts['known_failing_count']} known-failing (issues: "
               + ", ".join(f"#{issue}" for issue in issues) + ")")
    measured_results = [r for r in results if "deviations_pp" in r]
    if measured_results:
        status += "; deviations (pp): " + "; ".join(
            r["test"] + "[" + ", ".join(f"{rate}Hz={delta:.1f}" for rate, delta in
                                        r["deviations_pp"].items()) + "]"
            for r in measured_results)
print(status)
sys.exit(0 if ok else 1)
PYEOF
