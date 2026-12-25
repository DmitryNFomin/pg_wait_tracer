#!/usr/bin/env bash
# provision-runner.sh — idempotent provisioning for a pg_wait_tracer gate/CI
# box. Runs ON the box, as root.
#
#   tests/provision-runner.sh ubuntu
#   tests/provision-runner.sh el8
#   tests/provision-runner.sh el9
#
#   tests/provision-runner.sh ubuntu --runner-token TOKEN
#     Also installs + registers the persistent GitHub Actions self-hosted
#     runner ("GitHub Actions runner" block near the bottom of this script).
#     TOKEN can also be given via PGWT_RUNNER_TOKEN instead of the flag (mint
#     it right before calling this script — see that block's own comment for
#     the exact command; never echo/log/commit it).
#
#   tests/provision-runner.sh ubuntu --runner-token TOKEN --runner-name pgwt-gate-2
#     --runner-name (default: pgwt-gate) names the registered runner —
#     needed when provisioning a SIBLING gate box (a second persistent
#     machine, same labels, so CI's `[self-hosted, gate-box]` targeting sees
#     it as just another box in the pool): GitHub runner names must be
#     unique per repo, so a second box registering as "pgwt-gate" again
#     would collide with the first. Ubuntu boxes keep the
#     `self-hosted,linux,x64,gate-box` labels. EL8 uses its own
#     `self-hosted,linux,x64,gate-box-el8` pool and defaults to
#     pgwt-gate-el8; the pools must never overlap.
#
# ubuntu/el8/el9 install everything `make box-check` needs for the LIVE tier
# (tests/run_all.sh --require-live): build deps for the daemon + pgwt-server
# (same recipe as .github/workflows/ci.yml / nightly.yml — the known-good
# apt/dnf + bpftool-fallback steps), the PGDG repo, PostgreSQL 13/16/17/18 (one
# cluster each, on ports 5413/5416/5417/5418, pg_stat_statements preloaded,
# compute_query_id on for 14+), Go (to build web/pgwt), and Playwright +
# Chromium + Pillow + numpy for root's python3 (issue #93's live UI smoke,
# tests/ui_live_smoke.sh, is a LIVE-tier test and needs a real browser on
# the box). It deliberately does NOT install node: nothing in the LIVE tier
# needs it (the Node builder-unit tests are Deterministic-tier, Mac-only —
# see CLAUDE.md's test-tier table); tests/run_all.sh's Step 5 (the
# Playwright UI suite against mock_server.py, redundant with `make check`
# and ci.yml's own web-ui job) additionally stays opt-in
# (PGWT_RUN_WEB_UI=1) even though the deps are now present, so a plain
# `make box-check` does not also carry a full Chromium walk on the shared
# box for every run.
#
# Idempotent: every step is guarded so a second run is a fast no-op modulo
# apt/dnf/PGDG metadata refresh. MUST be re-run after any kernel change (a
# reboot onto a new kernel, an apt/unattended upgrade that pulls one in,
# etc.): bpftool's package (and its BTF-dependent vmlinux.h generation
# step) is tied to the exact running `uname -r`, and a stale
# linux-tools-<old-kernel> package makes `make` fail with an opaque
# "bpftool not found for kernel <new>" error -- scripts/box-check.sh's own
# preflight check now catches this and tells you to come back here.
#
# -e: fail loudly. A failed apt-get/pg_createcluster/pg_conftool/CREATE
# EXTENSION/pgbench step must stop the script, not let it print
# "provisioning complete" over a half-provisioned box. Every command below
# that is allowed to fail (an optional/best-effort step, or one whose
# failure this script itself handles) has its own explicit `|| true` or
# `||` fallback guard -- see the Playwright/Chromium/Go and ssh
# self-trust blocks below.
#
# Takes the same lock scripts/box-check.sh uses (see the flock block below):
# every run unconditionally restarts all four clusters, which would otherwise
# race with an in-flight box-check's live tests from another agent's invocation.
#
# Stable exit-status contract (callers branch on these codes):
#   0: provisioning succeeded.
#   1: privilege check or provisioning failed (commands may return other errors).
#   2: invalid arguments / usage, including unknown OS names.
#   3: reserved for a recognised OS without a provisioning recipe.
#  75: EX_TEMPFAIL, contention: a bounded lock wait genuinely timed out.
# Hand invocation defaults to 600s; box-check passes --lock-wait unbounded.
# Both 3 and 75 are reserved: only a deliberate unsupported-OS refusal or
# bounded lock timeout may emit them. Any child's 3 or 75 is normalised to 1.
set -euo pipefail
PROVISION_DELIBERATE_EXIT=0

provision_exit() {
    local rc=$?
    if [[ $PROVISION_DELIBERATE_EXIT -eq 0 && ( $rc -eq 3 || $rc -eq 75 ) ]]; then
        echo "provision-runner: a child command exited $rc; normalised to 1 (3 and 75 are reserved for deliberate exits)" >&2
        exit 1
    fi
}
trap provision_exit EXIT
PROVISION_START=$SECONDS

OS="${1:-}"
shift || true

# --runner-token / PGWT_RUNNER_TOKEN: optional, only consumed by the "GitHub
# Actions runner" block near the bottom of this script (OS=ubuntu or el8).
RUNNER_TOKEN="${PGWT_RUNNER_TOKEN:-}"
# --runner-name / PGWT_RUNNER_NAME: optional, defaults to "pgwt-gate" for
# Ubuntu or "pgwt-gate-el8" for EL8 — see the "GitHub Actions runner" block.
RUNNER_NAME="${PGWT_RUNNER_NAME:-}"
LOCK_WAIT=600
while [[ $# -gt 0 ]]; do
    case "$1" in
        --runner-token)
            RUNNER_TOKEN="${2:-}"
            shift 2
            ;;
        --runner-token=*)
            RUNNER_TOKEN="${1#*=}"
            shift
            ;;
        --runner-name)
            RUNNER_NAME="${2:-}"
            shift 2
            ;;
        --runner-name=*)
            RUNNER_NAME="${1#*=}"
            shift
            ;;
        --lock-wait)
            if [[ $# -lt 2 ]]; then
                echo "--lock-wait requires a positive integer or unbounded" >&2
                exit 2
            fi
            LOCK_WAIT="$2"
            shift 2
            ;;
        --lock-wait=*)
            LOCK_WAIT="${1#*=}"
            shift
            ;;
        *)
            echo "Unknown argument: $1" >&2
            exit 2
            ;;
    esac
done
if [[ "$OS" == el8 ]]; then
    RUNNER_NAME="${RUNNER_NAME:-pgwt-gate-el8}"
else
    RUNNER_NAME="${RUNNER_NAME:-pgwt-gate}"
fi
if [[ "$LOCK_WAIT" != unbounded && ! "$LOCK_WAIT" =~ ^0*[1-9][0-9]*$ ]]; then
    echo "Invalid --lock-wait: $LOCK_WAIT (expected a positive integer or unbounded)" >&2
    exit 2
fi

if [[ -z "$OS" ]]; then
    echo "Usage: $0 <ubuntu|el8|el9> [--runner-token TOKEN] [--runner-name NAME] [--lock-wait <SECONDS|unbounded>]" >&2
    exit 2
fi

case "$OS" in
    ubuntu) ;;
    el8|el9) EL_MAJOR="${OS#el}" ;;
    *)
        echo "Unknown OS: $OS (expected ubuntu|el8|el9)" >&2
        exit 2
        ;;
esac

if [[ $(id -u) -ne 0 ]]; then
    echo "provision-runner.sh must run as root" >&2
    exit 1
fi

log() {
    local line
    while IFS= read -r line; do
        printf '[provision-runner] %s %s\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ)" "$line"
    done <<< "$*"
}

export DEBIAN_FRONTEND=noninteractive
# Source-built bpftool and EL8's python3.11 shim must win over distro
# dispatchers/defaults, even on an image whose root PATH omits /usr/local/bin.
export PATH="/usr/local/bin:$PATH"

# The lock file must be writable by the gate-box GitHub Actions runner's
# unprivileged 'runner' user too (ci.yml's gate-box jobs each wrap their own
# build/test steps in this same flock; the runner is registered by section 7
# below) -- create it 0666
# up front so a non-root `flock 9` doesn't fail with "Permission denied"
# against a file this script (or scripts/box-check.sh) previously created
# 0644 as root. Real bug found running ci.yml against this box for the
# first time: `exec 9>/tmp/pgwt-box-check.lock` as the unprivileged runner
# user failed outright on the root-owned, 0644 file.
# Test seam only: box-check never sets PROVISION_LOCK_FILE.
LOCK_FILE="${PROVISION_LOCK_FILE:-/tmp/pgwt-box-check.lock}"
touch "$LOCK_FILE"
chmod 0666 "$LOCK_FILE"

# Same lock make box-check (scripts/box-check.sh) uses: the cluster restarts
# below must not race with an in-flight box-check's live tests. Hand calls
# default to a bounded wait; box-check queues unbounded, like its build phase.
LOCK_WAIT_START=$SECONDS
exec 9>"$LOCK_FILE"
rc=0
if [[ "$LOCK_WAIT" == unbounded ]]; then
    log "waiting for $LOCK_FILE (unbounded)"
    flock 9 || rc=$?
else
    log "waiting for $LOCK_FILE (up to ${LOCK_WAIT}s)"
    flock -w "$LOCK_WAIT" -E 75 9 || rc=$?
    if [[ $rc -eq 75 ]]; then
        echo "FATAL: could not acquire $LOCK_FILE within ${LOCK_WAIT}s -- lock contention: another box-check or provisioning run holds it" >&2
        PROVISION_DELIBERATE_EXIT=1
        exit 75
    fi
fi
if [[ $rc -ne 0 ]]; then
    echo "FATAL: flock on $LOCK_FILE failed (rc=$rc); this is not lock contention" >&2
    exit 1
fi
LOCK_WAIT_SECONDS=$((SECONDS - LOCK_WAIT_START))
log "lock acquired"

# ---------------------------------------------------------------------------
# 0. Disable unattended OS upgrades. A CI gate box must NEVER change kernel
#    or libc -- or bounce a running service -- out from under a live test:
#    Ubuntu's unattended-upgrades fired mid `make box-check` run, installed
#    a new kernel, and needrestart auto-restarted all four PostgreSQL
#    clusters, producing empty captures (2026-09-17). Runs FIRST, before any
#    apt-get call, so a freshly rebooted box has the smallest possible
#    window where the stock timers could fire again. Idempotent: `disable`/
#    `mask` are no-ops on an already-masked unit; the needrestart conf.d
#    snippet is (re)written every run, not appended. `|| true` on both: under
#    `set -e`, a second run (units already masked) or an image that never
#    shipped unattended-upgrades.service at all makes systemctl exit
#    non-zero, which would otherwise abort provisioning at step one --
#    exactly the idempotence this comment promises.
# ---------------------------------------------------------------------------
log "disabling + masking unattended-upgrade timers/service"
systemctl disable --now apt-daily.timer apt-daily-upgrade.timer unattended-upgrades.service || true
systemctl mask apt-daily.timer apt-daily-upgrade.timer unattended-upgrades.service || true

# Same rule on EL8: dnf-automatic/PackageKit must never bump the kernel
# mid-test. Missing units on either OS are harmless, just like the apt ones.
log "disabling automatic dnf/PackageKit upgrades"
systemctl disable --now dnf-automatic.timer dnf-automatic-install.timer packagekit.service || true

log "setting needrestart to list-only mode (never auto-restart services)"
mkdir -p /etc/needrestart/conf.d
cat > /etc/needrestart/conf.d/99-pgwt-gate-box.conf <<'EOF'
# pg_wait_tracer gate box: list-only, never auto-restart services.
# needrestart auto-restarting PostgreSQL mid-capture (after an
# unattended-upgrades kernel bump) produced empty test traces (2026-09-17).
$nrconf{restart} = 'l';
EOF

# ---------------------------------------------------------------------------
# 1. Build dependencies for the daemon + pgwt-server (ci.yml "Install build
#    dependencies"), plus rsync/git/python3/procps for box-check + run_all.sh.
# ---------------------------------------------------------------------------
case "$OS" in
    ubuntu)
        log "apt-get update"
        apt-get update -qq

        log "installing build + runtime dependencies"
        apt-get install -y -qq \
            clang llvm libbpf-dev libelf-dev zlib1g-dev liblz4-dev \
            linux-tools-common gcc make git \
            rsync python3 procps findutils diffutils util-linux jq \
            sudo curl gnupg lsb-release ca-certificates \
            postgresql-common >/dev/null

        # perf: try the exact-kernel package first (perf's ABI is kernel-version
        # pinned), fall back to -generic. Neither failing is fatal — capture-smoke's
        # hardware-watchpoint probe degrades loudly without perf; the gate box is
        # expected to have it, so a missing perf is reported, not silently ignored.
        log "installing perf (linux-tools for $(uname -r))"
        apt-get install -y -qq "linux-tools-$(uname -r)" 2>/dev/null \
            || apt-get install -y -qq linux-tools-generic 2>/dev/null \
            || log "WARNING: no linux-tools package matched — perf may be unavailable"
        ;;
    el8|el9)
        if [[ "$OS" == el8 ]]; then
            log "enabling PowerTools for EL8 build dependencies"
            dnf install -y dnf-plugins-core
            dnf config-manager --set-enabled powertools
        else
            log "enabling CRB for EL9 build dependencies"
            dnf install -y dnf-plugins-core
            dnf config-manager --set-enabled crb
        fi

        log "installing build + runtime dependencies"
        dnf install -y gcc clang llvm make tar git rsync python3 procps-ng \
            findutils diffutils util-linux jq sudo curl which \
            elfutils-libelf-devel zlib-devel lz4-devel bpftool libbpf-devel

        # EL's perf package is not kernel-exact like Ubuntu's linux-tools.
        # Keep it best-effort, but report missing watchpoint tooling loudly.
        log "installing perf"
        dnf install -y perf \
            || log "WARNING: no perf package available — perf may be unavailable"
        ;;
esac

# ---------------------------------------------------------------------------
# 2. bpftool: use it if a working one is already on PATH (same probe ci.yml
#    uses); otherwise build the pinned version from source and install it to
#    /usr/local/bin so bare `bpftool` (box-check.sh does not set $BPFTOOL)
#    resolves to a working binary.
# ---------------------------------------------------------------------------
BPFTOOL_VERSION="v7.5.0"
if bpftool version >/dev/null 2>&1; then
    log "system bpftool OK ($(command -v bpftool))"
elif [[ -x /usr/local/bin/bpftool ]] && /usr/local/bin/bpftool version >/dev/null 2>&1; then
    log "previously built bpftool OK (/usr/local/bin/bpftool)"
else
    log "building bpftool $BPFTOOL_VERSION from source"
    rm -rf /tmp/bpftool
    git clone --depth 1 --branch "$BPFTOOL_VERSION" --recurse-submodules \
        https://github.com/libbpf/bpftool.git /tmp/bpftool
    make -C /tmp/bpftool/src -j"$(nproc)"
    install -m 0755 /tmp/bpftool/src/bpftool /usr/local/bin/bpftool
    rm -rf /tmp/bpftool
fi
bpftool version >/dev/null || { echo "bpftool still not working" >&2; exit 1; }
test -r /sys/kernel/btf/vmlinux || {
    echo "FATAL: /sys/kernel/btf/vmlinux not readable — BPF build needs BTF" >&2
    exit 1
}

# ---------------------------------------------------------------------------
# 3. PGDG repo.
# ---------------------------------------------------------------------------
case "$OS" in
    ubuntu)
        # The installed apt.postgresql.org.sh (Ubuntu 24.04 / Debian's postgresql-
        # common) writes the deb822-format /etc/apt/sources.list.d/pgdg.sources, not
        # the legacy pgdg.list it actively deletes -- checking for pgdg.list here
        # (found while proving idempotence this round) always missed, so this
        # "idempotent" step actually re-ran the script's apt-get update + repo
        # rewrite on EVERY provisioning run rather than skipping when already done.
        # Harmless in effect, but not what the comment/idempotence design claimed.
        if [[ ! -f /etc/apt/sources.list.d/pgdg.sources ]]; then
            log "adding PGDG apt repo"
            apt-get install -y -qq postgresql-common >/dev/null
            # `-y` already makes the upstream script non-interactive; `yes` feeding
            # its stdin is belt-and-suspenders, but under pipefail (added this
            # round) that pipe's `yes` side gets a real SIGPIPE (rc 141) the moment
            # the script stops reading stdin, which made pipefail fail this whole
            # line even though the script itself succeeded. `|| true` swallows
            # that, then the actual result is checked explicitly below, same
            # idempotent-verification style as every other step in this script --
            # a genuine failure (repo file never appears) is still caught, loudly.
            yes | /usr/share/postgresql-common/pgdg/apt.postgresql.org.sh -y >/dev/null || true
            [[ -f /etc/apt/sources.list.d/pgdg.sources ]] || {
                echo "FATAL: PGDG apt repo setup did not produce /etc/apt/sources.list.d/pgdg.sources" >&2
                exit 1
            }
        else
            log "PGDG apt repo already present"
        fi
        apt-get update -qq
        ;;
    el8|el9)
        # The RPM is our marker: do not reinstall the repo on every run.
        if ! rpm -q pgdg-redhat-repo >/dev/null 2>&1; then
            log "adding PGDG EL${EL_MAJOR} repo"
            dnf install -y https://download.postgresql.org/pub/repos/yum/reporpms/EL-${EL_MAJOR}-x86_64/pgdg-redhat-repo-latest.noarch.rpm
        else
            log "PGDG EL${EL_MAJOR} repo already present"
        fi
        # AppStream's postgresql module masks PGDG's postgresqlNN packages.
        dnf -qy module disable postgresql || true
        ;;
esac

# ---------------------------------------------------------------------------
# 4. PostgreSQL 13/16/17/18, one cluster each, on port 54<major>.
#    pg_stat_statements preloaded everywhere (PG13 query attribution has no
#    in-core query_id; PG14+ also gets compute_query_id=on for st_query_id).
#    PG13 is EOL and may have left the live PGDG repo — same archive
#    fallback ci.yml/nightly.yml use.
# ---------------------------------------------------------------------------
for V in 13 16 17 18; do
    PORT=$((5400 + V))
    log "=== PostgreSQL $V (port $PORT) ==="

    case "$OS" in
        ubuntu)
            PSQL=psql
            PGBENCH=pgbench
            PG_ISREADY=pg_isready
            if ! dpkg -s "postgresql-$V" >/dev/null 2>&1; then
                if ! apt-cache show "postgresql-$V" >/dev/null 2>&1; then
                    log "postgresql-$V not in the live PGDG repo — adding apt-archive"
                    echo "deb https://apt-archive.postgresql.org/pub/repos/apt $(lsb_release -cs)-pgdg main" \
                        > /etc/apt/sources.list.d/pgdg-archive.list
                    apt-get update -qq
                fi
                log "installing postgresql-$V postgresql-contrib-$V"
                apt-get install -y -qq "postgresql-$V" "postgresql-contrib-$V" >/dev/null
            else
                log "postgresql-$V already installed"
            fi

            CLUSTER_LINE=$(pg_lsclusters -h | awk -v v="$V" '$1 == v && $2 == "main"' || true)
            if [[ -z "$CLUSTER_LINE" ]]; then
                log "creating cluster $V/main"
                pg_createcluster "$V" main
            fi

            pg_conftool "$V" main set port "$PORT"
            pg_conftool "$V" main set shared_preload_libraries pg_stat_statements
            if [[ "$V" -ge 14 ]]; then
                pg_conftool "$V" main set compute_query_id on
            fi
            # Trust local auth: tests connect as "psql -U postgres" from root.
            sed -i -E 's/(ident|peer|scram-sha-256|md5)$/trust/' \
                "/etc/postgresql/$V/main/pg_hba.conf"

            # (Re)start so port/preload/hba changes take effect. pg_ctlcluster start
            # on an already-running cluster is a no-op with the OLD config, so
            # restart unconditionally — cheap, and this script is not on any hot
            # path.
            CLUSTER_ONLINE=$(pg_lsclusters -h | awk -v v="$V" '$1 == v && $2 == "main" && $4 == "online"' || true)
            if [[ -n "$CLUSTER_ONLINE" ]]; then
                pg_ctlcluster "$V" main restart
            else
                pg_ctlcluster "$V" main start
            fi
            ;;
        el8|el9)
            # PGDG puts each major's clients outside PATH; Debian's
            # pg_wrapper is absent, so use that major's binaries explicitly.
            PSQL="/usr/pgsql-$V/bin/psql"
            PGBENCH="/usr/pgsql-$V/bin/pgbench"
            PG_ISREADY="/usr/pgsql-$V/bin/pg_isready"
            if ! rpm -q "postgresql$V-server" >/dev/null 2>&1; then
                if ! dnf list "postgresql$V-server" >/dev/null 2>&1; then
                    log "postgresql$V-server not in the live PGDG repo — adding PGDG archive"
                    cat > "/etc/yum.repos.d/pgdg$V-archive.repo" <<EOF
[pgdg$V-archive]
name=PostgreSQL $V (PGDG archive)
baseurl=https://yum-archive.postgresql.org/$V/redhat/rhel-${EL_MAJOR}-x86_64/
enabled=1
gpgcheck=0
EOF
                fi
                log "installing postgresql$V-server postgresql$V-contrib"
                dnf install -y "postgresql$V-server" "postgresql$V-contrib"
            else
                log "postgresql$V-server already installed"
            fi

            DATA="/var/lib/pgsql/$V/data"
            # EL8 has one fixed data directory per major. PG_VERSION is
            # initdb's marker; never initialize over an existing cluster.
            if [[ ! -f "$DATA/PG_VERSION" ]]; then
                log "creating PostgreSQL $V cluster"
                PGSETUP_INITDB_OPTIONS='' /usr/pgsql-"$V"/bin/postgresql-"$V"-setup initdb
            fi

            # Replace all previous active values with one canonical block.
            # Removing them first also repairs duplicates; a second run
            # leaves exactly one port/preload/query-id line, not another copy.
            sed -i -E '/^[[:space:]]*(port|shared_preload_libraries|compute_query_id)[[:space:]]*=/d' \
                "$DATA/postgresql.conf"
            echo "port = $PORT" >> "$DATA/postgresql.conf"
            echo "shared_preload_libraries = 'pg_stat_statements'" >> "$DATA/postgresql.conf"
            if [[ "$V" -ge 14 ]]; then
                echo "compute_query_id = on" >> "$DATA/postgresql.conf"
            fi
            # Trust local auth: tests connect as "psql -U postgres" from root.
            sed -i -E 's/(ident|peer|scram-sha-256|md5)$/trust/' "$DATA/pg_hba.conf"

            # Real corruption found running this live (not a shell-scripting
            # bug: $DATA/$PORT above are always set from the fixed `for V in
            # 13 16 17 18` loop, never empty) -- a Hetzner snapshot taken of
            # this box WITHOUT first `sync`ing the disk captured NUL bytes
            # (0x00) in place of the just-appended config lines on a fresh
            # boot from that image, so postgres refused to start with
            # "syntax error ... near token """ pointing at the NUL run.
            # `postgresql.conf -> restart` on a snapshot-sourced box must
            # fail loudly and name the file, not hand systemd a corrupt
            # config and let it report an opaque "control process exited".
            if LC_ALL=C grep -qP '\x00' "$DATA/postgresql.conf"; then
                echo "FATAL: $DATA/postgresql.conf contains NUL bytes -- this gate-snapshot image was taken without syncing the disk first (PGDATA writes were still dirty in the page cache). Rebuild the snapshot: stop postgresql-$V, run 'sync; sleep 2; sync' on the box, THEN take the Hetzner snapshot." >&2
                exit 1
            fi

            # Restart even on a re-run so port/preload/hba changes take
            # effect. Like pg_ctlcluster above, this is cheap and not on
            # a hot path; a new/inactive service must also be boot-enabled.
            if systemctl is-active --quiet "postgresql-$V"; then
                systemctl restart "postgresql-$V"
            else
                systemctl enable --now "postgresql-$V"
            fi
            ;;
    esac

    for _ in $(seq 1 30); do
        "$PG_ISREADY" -p "$PORT" -h /var/run/postgresql >/dev/null 2>&1 && break
        sleep 1
    done

    sudo -u postgres "$PSQL" -p "$PORT" -d postgres -c \
        "CREATE EXTENSION IF NOT EXISTS pg_stat_statements" >/dev/null

    # Several live tests (test_accuracy.py, test_query_event.py,
    # test_cross_validate.py) document "Requires: ... pgbench initialized"
    # but do not initialize it themselves — the same convention the old
    # tests/cloud-init-rocky9-pg18.yaml used (`pgbench -i -s 10 postgres`).
    # Idempotent: only (re)initializes when pgbench_accounts is missing,
    # empty, or below scale-10's 1,000,000-row expectation. Issue #129: a
    # test that ran `pgbench -i -s 1` directly against this box's "postgres"
    # database silently shrank the dataset to scale 1 on every CI run,
    # breaking test_query_event.py Test 2's large-table (138 MB) scan
    # assumption; that hazard is now fixed at its source (the test uses its
    # own scratch database), but this check also repairs an already-shrunk
    # box on the next provisioning run instead of requiring a manual fix.
    SCALE=10
    EXPECTED_ROWS=$((SCALE * 100000))
    ROWS=$(sudo -u postgres "$PSQL" -p "$PORT" -tAc \
        "SELECT count(*) FROM pgbench_accounts" 2>/dev/null || echo 0)
    if [[ "${ROWS:-0}" -lt "$EXPECTED_ROWS" ]]; then
        log "pgbench tables missing/at a smaller scale on port $PORT" \
            "(found ${ROWS:-0} rows, want $EXPECTED_ROWS) --" \
            "(re)initializing at scale $SCALE"
        sudo -u postgres "$PGBENCH" -p "$PORT" -i -s "$SCALE" -q postgres >/dev/null
    else
        log "pgbench tables already present on port $PORT ($ROWS rows)"
    fi

    # tests/live_loop_workload.py's IO_LOAD_TABLE (2026-10-07 owner scope
    # addition: "add more load"; IO:DataFileRead/Write explicitly asked for
    # weeks ago, still ~0.1%). Sized comfortably above this cluster's
    # shared_buffers (128MB on the gate box) so random single-row reads by
    # primary key keep missing the buffer cache and scattered UPDATEs keep
    # dirtying pages for eviction -- a one-time, idempotent build here
    # (like pgbench -i above), NOT created inline by the demo loop on every
    # run: a 3,000,000-row table with a 200-byte filler is too expensive to
    # populate every test invocation. Idempotent the same way as the
    # pgbench check above: only (re)builds when missing or short.
    IO_LOAD_TABLE="_smoke_io_load"
    IO_LOAD_ROWS=3000000
    IO_LOAD_FOUND=$(sudo -u postgres "$PSQL" -p "$PORT" -tAc \
        "SELECT count(*) FROM $IO_LOAD_TABLE" 2>/dev/null || echo 0)
    if [[ "${IO_LOAD_FOUND:-0}" -lt "$IO_LOAD_ROWS" ]]; then
        log "$IO_LOAD_TABLE missing/short on port $PORT" \
            "(found ${IO_LOAD_FOUND:-0} rows, want $IO_LOAD_ROWS) --" \
            "building (measured on a gate-box cx33 and reported in the" \
            "owning branch's PR body: build time + pg_total_relation_size)"
        IO_LOAD_START=$(date +%s)
        sudo -u postgres "$PSQL" -p "$PORT" -d postgres -v ON_ERROR_STOP=1 -c "
            DROP TABLE IF EXISTS $IO_LOAD_TABLE;
            CREATE TABLE $IO_LOAD_TABLE (
                id bigint PRIMARY KEY, filler text, ctr int NOT NULL DEFAULT 0);
            INSERT INTO $IO_LOAD_TABLE (id, filler, ctr)
                SELECT g, repeat('x', 200), 0
                FROM generate_series(1, $IO_LOAD_ROWS) g;
        " >/dev/null
        IO_LOAD_ELAPSED=$(( $(date +%s) - IO_LOAD_START ))
        IO_LOAD_SIZE=$(sudo -u postgres "$PSQL" -p "$PORT" -tAc \
            "SELECT pg_size_pretty(pg_total_relation_size('$IO_LOAD_TABLE'))")
        log "$IO_LOAD_TABLE built on port $PORT in ${IO_LOAD_ELAPSED}s," \
            "on-disk size $IO_LOAD_SIZE"
    else
        log "$IO_LOAD_TABLE already present on port $PORT (${IO_LOAD_FOUND} rows)"
    fi

    # tests/live_loop_workload.py's LOCKMGR_TABLE (same 2026-10-07 addition;
    # LWLock:LockManager explicitly asked for weeks ago, still ~0.0%).
    # RANGE-partitioned, LOCKMGR_PARTITIONS child partitions, all left
    # EMPTY on purpose -- a lock is taken on every unpruned partition at
    # plan/open time regardless of row count, so this is a pure
    # lock-table-fanout fixture, not a data table. Idempotent: CREATE TABLE
    # IF NOT EXISTS / CREATE ... PARTITION OF IF NOT EXISTS means a
    # re-provision of an already-built box is a cheap no-op.
    LOCKMGR_TABLE="_smoke_lockmgr_fanout"
    LOCKMGR_PARTITIONS=200
    sudo -u postgres "$PSQL" -p "$PORT" -d postgres -v ON_ERROR_STOP=1 -c "
        CREATE TABLE IF NOT EXISTS $LOCKMGR_TABLE (id bigint, val int)
            PARTITION BY RANGE (id);
        DO \$\$
        DECLARE i int;
        BEGIN
            FOR i IN 0..$((LOCKMGR_PARTITIONS - 1)) LOOP
                EXECUTE format(
                    'CREATE TABLE IF NOT EXISTS %I PARTITION OF $LOCKMGR_TABLE '
                    'FOR VALUES FROM (%s) TO (%s)',
                    '${LOCKMGR_TABLE}_p' || i, i * 1000, (i + 1) * 1000);
            END LOOP;
        END \$\$;
    " >/dev/null
    log "$LOCKMGR_TABLE: $LOCKMGR_PARTITIONS partitions present on port $PORT"

    log "PG $V: $(sudo -u postgres "$PSQL" -p "$PORT" -tAc 'SELECT version()')"
done

# Real bug found running the live tier on el8: Debian's postgresql-common
# package provides a version-agnostic `pg_wrapper` so bare `psql`/`pgbench`/
# etc. resolve on PATH and pick the right cluster via -p/PGPORT; PGDG's EL
# RPMs install straight to /usr/pgsql-$V/bin with NOTHING symlinked onto the
# default PATH. Every live test that shells out to a bare `pgbench`/`psql`/
# `pg_isready`/`createdb`/`dropdb` (tests/ui_live_smoke.sh's workload
# generator, and a dozen tests/*.py files) failed with
# FileNotFoundError/"command not found" on el8 — not a test bug, a missing
# provisioning step. Symlink PG18's client binaries (matching the ambient
# PGPORT=5418 default just below) into /usr/local/bin, which this script's
# own `export PATH` and the sudoers secure_path fix above already put first
# on PATH for both interactive and `sudo` sessions. Any supported server
# version works fine against PG18's client binaries for plain querying
# (libpq's wire protocol is compatible across these majors); callers that
# need a SPECIFIC cluster already pass -p/-U explicitly, same as on ubuntu.
if [[ "$OS" == "el8" || "$OS" == "el9" ]]; then
    log "symlinking PG18 client binaries onto PATH ($OS has no pg_wrapper)"
    for bin in psql pgbench pg_isready createdb dropdb; do
        ln -sf "/usr/pgsql-18/bin/$bin" "/usr/local/bin/$bin"
    done
    command -v pgbench >/dev/null || { echo "FATAL: pgbench still not on PATH after symlinking" >&2; exit 1; }
fi

# Ambient PGPORT=5418 (PG18's port) in /etc/environment, inherited by every
# ssh session including non-interactive ones. 2026-10-07: found missing on
# a second gate box (gate-2) while this script's own PG18 cluster worked
# fine -- every bare `psql` call without an explicit -p (test_capture_
# smoke.py's module-level psql(), any ad hoc manual invocation) silently
# tried the PG wrapper's own default (port 5432, no cluster there) and
# failed with a socket-not-found error, not a helpful one. gate-1 already
# has this (set by hand, at some unknown point -- exactly the "box-local
# state that silently vanishes" the owner flagged on 2026-10-02), so this
# puts it in the provisioning script instead so it is never lost again.
# tests/ui_live_smoke.sh's own derive_pgport (issue #157) NEVER trusts this
# ambient value for the live-tier scripts that call it -- this default is
# only a convenience for direct/manual psql and test invocations outside
# that wrapper, the same convenience gate-1 already had.
if ! grep -q '^PGPORT=' /etc/environment 2>/dev/null; then
    echo "PGPORT=5418" >> /etc/environment
    log "set PGPORT=5418 in /etc/environment (was missing)"
else
    log "PGPORT already set in /etc/environment: $(grep '^PGPORT=' /etc/environment)"
fi

log "clusters:"
if [[ "$OS" == "ubuntu" ]]; then
    pg_lsclusters
else
    # pg_lsclusters is Debian-only; systemd owns EL8's fixed-path clusters.
    systemctl --no-pager status postgresql-{13,16,17,18}
fi

# ---------------------------------------------------------------------------
# 5. issue #93 (live UI smoke): Go (to build web/pgwt, the LIVE tier's ONLY
#    consumer of the Go bridge -- the Deterministic tier's `make check` runs
#    web/'s `go vet`/`go test` on the Mac, but nothing on this box needed an
#    actual `web/pgwt` binary until this test), Playwright + Chromium for
#    root's python3, and a self-trust ssh loop so the Go bridge can `ssh
#    root@localhost pgwt-server ...` exactly like a real deployment
#    (web/bridge.go's NewSSHBridge runs ssh with -o BatchMode=yes, which
#    REFUSES rather than prompts on an unknown host key or missing key auth
#    -- both must already be in place before tests/ui_live_smoke.sh runs).
# ---------------------------------------------------------------------------
case "$OS" in
    ubuntu)
        if ! command -v go >/dev/null 2>&1; then
            log "installing Go (golang-go, needs go.mod's 1.21+)"
            apt-get install -y -qq golang-go >/dev/null
        fi
        log "go: $(go version)"

        log "installing python3-pip"
        apt-get install -y -qq python3-pip >/dev/null

        log "installing Playwright + websockets + Pillow + numpy for root's python3"
        # --break-system-packages: Ubuntu 24.04's python3 is PEP-668
        # externally-managed; root installing system-wide for its own test runs
        # (never --user -- LIVE_TESTS run under sudo, i.e. as root) is the
        # equivalent of the Mac setup's `pip install --user` for a single-user box.
        # pillow + numpy: tests/ui_live_smoke_lib.py decodes/diffs the tick
        # screenshots with them (same pair CLAUDE.md's Mac "Local setup" lists).
        python3 -m pip install --break-system-packages -q \
            playwright==1.60.0 websockets pillow numpy

        log "installing Chromium + its OS dependencies"
        # --with-deps: also apt-get installs the shared libraries (fonts, libnss,
        # etc.) headless Chromium needs, which a minimal server image lacks.
        python3 -m playwright install --with-deps chromium >/dev/null
        ;;
    el8|el9)
        if ! command -v go >/dev/null 2>&1; then
            log "installing Go (golang, needs go.mod's 1.21+)"
            dnf install -y golang
        fi
        log "go: $(go version)"

        # EL8's stock python3 is 3.6 (no subprocess capture_output support).
        # Match nightly.yml: install 3.11 and let /usr/local/bin win on PATH.
        log "installing Python 3.11 + pip"
        dnf install -y python3.11 python3.11-pip
        ln -sf "$(command -v python3.11)" /usr/local/bin/python3
        python3 --version

        # Real bug found running this live: RHEL/Rocky's default sudoers
        # `secure_path` is `/sbin:/bin:/usr/sbin:/usr/bin` -- unlike
        # Ubuntu's, it does NOT include /usr/local/bin. scripts/box-check.sh
        # invokes the live tests as `sudo env ... tests/run_all.sh`, so
        # without this, sudo's secure_path silently overrides the symlink
        # above and every test subprocess gets EL8's stock python3.6
        # (TypeError: __init__() got an unexpected keyword argument 'text'
        # / 'capture_output', both 3.7+-only). Same write-validate-install
        # pattern as the runner sudoers entry below: validate a private
        # temp copy before installing it, never edit /etc/sudoers directly.
        log "adding /usr/local/bin to sudo's secure_path (python3.11, bpftool)"
        SECURE_PATH_TMP=$(mktemp)
        cat > "$SECURE_PATH_TMP" <<'EOF'
Defaults secure_path = "/usr/local/sbin:/usr/local/bin:/sbin:/bin:/usr/sbin:/usr/bin"
EOF
        visudo -cf "$SECURE_PATH_TMP"
        install -m 0440 -o root -g root "$SECURE_PATH_TMP" /etc/sudoers.d/91-secure-path
        rm -f "$SECURE_PATH_TMP"

        log "installing Playwright + websockets + Pillow + numpy for root's python3"
        python3.11 -m pip install -q playwright==1.60.0 websockets pillow numpy

        # Playwright's --with-deps distro detection does not reliably cover
        # EL8. Install INSTALL.md's native Chromium libraries ourselves.
        log "installing Chromium + its OS dependencies"
        dnf install -y atk at-spi2-atk cups-libs libXcomposite libXdamage \
            libXrandr libgbm pango alsa-lib nss libxkbcommon
        python3 -m playwright install chromium >/dev/null
        ;;
esac

log "setting up root's localhost ssh self-trust loop"
SSH_KEY="$HOME/.ssh/id_ed25519"
# mkdir BEFORE ssh-keygen: on a freshly rebooted/never-provisioned box
# ~/.ssh does not exist yet, and ssh-keygen -f into a missing parent
# directory fails outright.
mkdir -p "$HOME/.ssh"
chmod 700 "$HOME/.ssh"
if [[ ! -f "$SSH_KEY" ]]; then
    log "generating root's ssh keypair"
    ssh-keygen -t ed25519 -N '' -f "$SSH_KEY" -C "pgwt-gate-box-self" >/dev/null
fi
touch "$HOME/.ssh/authorized_keys"
if ! grep -qxF "$(cat "${SSH_KEY}.pub")" "$HOME/.ssh/authorized_keys" 2>/dev/null; then
    log "adding root's own pubkey to authorized_keys"
    cat "${SSH_KEY}.pub" >> "$HOME/.ssh/authorized_keys"
fi
chmod 600 "$HOME/.ssh/authorized_keys"
touch "$HOME/.ssh/known_hosts"
# issue #141 (ephemeral VMs from a gate-box snapshot): a real failure found
# running this against a fresh VM booted from the pgwt=gate-snapshot image
# -- the snapshot's disk carries the ORIGINAL gate box's known_hosts entry
# for localhost/127.0.0.1, but cloud-init on the new instance (a different
# Hetzner server id) regenerates sshd's own host keys on first boot
# (ssh_deletekeys, the standard "don't reuse the imaged host's keys"
# behaviour), so that inherited known_hosts entry no longer matches this
# VM's actual, freshly-generated host key. The old "add only if entirely
# missing" check below left that STALE, now-mismatched entry in place, and
# `ssh -o BatchMode=yes` then refuses to connect ("REMOTE HOST
# IDENTIFICATION HAS CHANGED"), failing this whole (otherwise idempotent,
# fast no-op) re-provisioning run. A persistent, never-reimaged box's host
# key never changes, so unconditionally purging + rescanning here is a
# harmless few extra milliseconds there, and the actual fix for a
# snapshot-booted VM.
for h in localhost 127.0.0.1; do
    # Scan into a temp file FIRST and only remove+replace the existing
    # known_hosts entry (via ssh-keygen -R) once the scan actually produced
    # something. Scanning straight into known_hosts after an unconditional
    # -R (the previous version) would, on a hiccup (sshd not answering
    # yet), leave known_hosts with NO entry at all for $h -- strictly worse
    # than the stale-but-present entry it started with. The BatchMode ssh
    # check right below this loop is still the real guard either way.
    tmp_scan=$(mktemp)
    if ssh-keyscan -H "$h" >"$tmp_scan" 2>/dev/null && [[ -s "$tmp_scan" ]]; then
        ssh-keygen -R "$h" -f "$HOME/.ssh/known_hosts" >/dev/null 2>&1 || true
        cat "$tmp_scan" >> "$HOME/.ssh/known_hosts"
        log "(re)scanned $h into known_hosts"
    else
        log "WARNING: ssh-keyscan $h produced nothing -- leaving any existing known_hosts entry for $h untouched"
    fi
    rm -f "$tmp_scan"
done
chmod 600 "$HOME/.ssh/known_hosts"

# Prove the loop actually works now, loudly, rather than have
# tests/ui_live_smoke.sh fail later with an opaque "bridge never answered
# /session".
if ssh -o BatchMode=yes -o ConnectTimeout=5 root@localhost true; then
    log "root@localhost ssh self-trust loop OK"
else
    echo "FATAL: ssh -o BatchMode=yes root@localhost failed after setup" >&2
    exit 1
fi

# ---------------------------------------------------------------------------
# 6. Marker file: /etc/pgwt-gate-box. Presence (not content) tells
#    .github/workflows/ci.yml's gate-box jobs that they are running on this
#    already-provisioned, persistent box (build deps + bpftool + PostgreSQL
#    13/16/17/18 on ports 5413/5416/5417/5418 already present), so they can
#    skip their apt/PGDG/PG-install steps and use the existing cluster
#    directly (PGPORT=54<major>) instead of reinstalling on every run.
#    Written unconditionally at the end of a successful provisioning
#    run, independent of whether this particular invocation also registered
#    a runner (section 7) — a box can be (re)provisioned without touching an
#    already-registered runner.
# ---------------------------------------------------------------------------
log "writing /etc/pgwt-gate-box marker"
cat > /etc/pgwt-gate-box <<EOF
# Written by tests/provision-runner.sh. Marks this host as pg_wait_tracer's
# persistent gate box (docs/DEV_LOOP_PLAN.md step 1): fully provisioned with
# build deps, bpftool, and PostgreSQL 13/16/17/18 on ports
# 5413/5416/5417/5418. .github/workflows/ci.yml checks only for this file's
# presence, not its content.
provisioned_at=$(date -u +%FT%TZ)
os=$OS
EOF

# ---------------------------------------------------------------------------
# 7. GitHub Actions self-hosted runner — only when a registration token was
#    given (--runner-token TOKEN or PGWT_RUNNER_TOKEN). Mint the token
#    immediately before calling this script, and only pass it via this flag
#    or env var — never echo it, never write it to a file in the repo, never
#    put it in a commit:
#      gh api -X POST repos/<owner>/<repo>/actions/runners/registration-token \
#        --jq .token
#    (it expires in ~1 hour).
#
#    - dedicated, unprivileged 'runner' system user with passwordless sudo
#      (the gate-box CI jobs run `sudo tests/ci_smoke.sh` /
#      `sudo tests/run_all.sh`, the same as an agent's `make box-check`).
#    - PERSISTENT: no --ephemeral. This is the one gate box, registered once
#      and reused by every job — not a throwaway VM (that is step 4's
#      ephemeral-VM runner, a separate, --ephemeral registration).
#    - labels self-hosted,linux,x64,gate-box ; name $RUNNER_NAME (default
#      pgwt-gate, override with --runner-name/PGWT_RUNNER_NAME for a
#      sibling box); EL8 uses gate-box-el8 and defaults to pgwt-gate-el8.
#    - one job at a time: config.sh's default (no extra flag needed) — the
#      box is shared with agents running `make box-check`, and every timing
#      test step already serialises on /tmp/pgwt-box-check.lock, but a
#      second concurrent *job* would still contend for the same CPU/PG
#      clusters outside that lock's reach.
#    - idempotent: with no token, this whole block is skipped and an
#      existing install/registration/service is left completely alone; with
#      a token, the binaries are (re)installed if missing, but config.sh
#      (the actual GitHub registration) only runs if this box has never
#      registered before (no .runner file) — re-running config.sh against an
#      already-registered runner fails loudly asking to remove it first, so
#      re-registering is a deliberate, separate step, not something a bare
#      re-run of this script does.
# ---------------------------------------------------------------------------
# EL8 must never enter the Ubuntu gate-box pool. Its separate label has no
# CI consumer since 2026-12-25: the box-tier-el8 job was removed (EL8 is
# outside the MVP scope, #1007 comment 8069935012) and
# scripts/check-runner-pin.sh refuses any job that targets gate-box-el8. The
# EL8 arm stays so the tier can be brought back; EL9 remains unregistered.
if [[ ( "$OS" == "ubuntu" || "$OS" == "el8" ) && -n "$RUNNER_TOKEN" ]]; then
    RUNNER_HOME=/opt/actions-runner
    RUNNER_VERSION=2.337.0
    RUNNER_TARBALL="actions-runner-linux-x64-${RUNNER_VERSION}.tar.gz"
    # Pinned SHA256 of the release asset (from GitHub's release API "digest"
    # field for actions/runner v2.337.0), verified before extraction.
    RUNNER_SHA256="70920811a4f8ad4328818682bca5c6469c1c942fab52448868071d0063816613"
    RUNNER_REPO_URL="https://github.com/DmitryNFomin/pg_wait_tracer"

    log "=== GitHub Actions runner ($RUNNER_NAME) ==="

    if ! id runner >/dev/null 2>&1; then
        log "creating dedicated 'runner' system user"
        useradd --system --create-home --home-dir "$RUNNER_HOME" --shell /bin/bash runner
    fi
    mkdir -p "$RUNNER_HOME"
    chown runner:runner "$RUNNER_HOME"

    # Write-validate-install rather than write-then-validate-in-place: a
    # syntax error must never leave a broken (or half-written, if the
    # script died between `cat` and `visudo -cf`) file live in
    # /etc/sudoers.d -- validate a private temp copy first, only `install`
    # it once visudo has approved it.
    SUDOERS_TMP=$(mktemp)
    cat > "$SUDOERS_TMP" <<'EOF'
runner ALL=(ALL) NOPASSWD:ALL
EOF
    visudo -cf "$SUDOERS_TMP"
    install -m 0440 -o root -g root "$SUDOERS_TMP" /etc/sudoers.d/90-runner
    rm -f "$SUDOERS_TMP"

    if [[ ! -x "$RUNNER_HOME/config.sh" ]]; then
        log "installing actions-runner $RUNNER_VERSION binaries"
        curl -fsSL -o "/tmp/$RUNNER_TARBALL" \
            "https://github.com/actions/runner/releases/download/v${RUNNER_VERSION}/${RUNNER_TARBALL}"
        echo "$RUNNER_SHA256  /tmp/$RUNNER_TARBALL" | sha256sum -c -
        sudo -u runner tar xzf "/tmp/$RUNNER_TARBALL" -C "$RUNNER_HOME"
        rm -f "/tmp/$RUNNER_TARBALL"
        "$RUNNER_HOME/bin/installdependencies.sh"
    else
        log "actions-runner binaries already installed"
    fi

    if [[ -f "$RUNNER_HOME/.runner" ]]; then
        log "runner already registered — leaving registration alone (remove $RUNNER_HOME/.runner and re-run with a fresh token to re-register)"
    else
        if [[ "$OS" == el8 ]]; then
            log "registering runner '$RUNNER_NAME' with GitHub (labels: self-hosted,linux,x64,gate-box-el8)"
        else
            log "registering runner '$RUNNER_NAME' with GitHub (labels: self-hosted,linux,x64,gate-box)"
        fi
        # Note: GitHub's documented config.sh invocation takes --token on
        # the command line, so the registration token is briefly visible to
        # anyone who can read /proc/*/cmdline on this box while config.sh
        # runs (root and the 'runner' user itself, given the NOPASSWD sudo
        # above). This is GitHub's own documented mechanism, not something
        # this script can avoid; the token is single-use and expires in
        # ~1h (minted just before this script is invoked — see the comment
        # at the top of this block).
        if [[ "$OS" == el8 ]]; then
            sudo -u runner "$RUNNER_HOME/config.sh" \
                --unattended \
                --url "$RUNNER_REPO_URL" \
                --token "$RUNNER_TOKEN" \
                --name "$RUNNER_NAME" \
                --labels self-hosted,linux,x64,gate-box-el8 \
                --work _work
        else
            sudo -u runner "$RUNNER_HOME/config.sh" \
                --unattended \
                --url "$RUNNER_REPO_URL" \
                --token "$RUNNER_TOKEN" \
                --name "$RUNNER_NAME" \
                --labels self-hosted,linux,x64,gate-box \
                --work _work
        fi
    fi

    # `|| true`: under set -e/pipefail, `systemctl list-unit-files` exits 1
    # (not 0-with-empty-output) when NOTHING matches the glob -- exactly the
    # first-ever registration on a fresh box, before the service has been
    # installed at all. Without this guard, that exit code propagates
    # through the pipeline (pipefail: the pipeline's status is the last
    # non-zero among all stages, even one that isn't rightmost) into this
    # command substitution and aborts the whole script right after a
    # successful `config.sh` registration -- reproduced provisioning
    # pgwt-gate-2 from scratch: registration succeeded but the script died
    # here, leaving a registered-but-not-running runner (never appears
    # online to GitHub) with no indication beyond a bare "exited with
    # code 1".
    RUNNER_UNIT=$(systemctl list-unit-files 'actions.runner.*.service' --no-legend 2>/dev/null | awk '{print $1}' | head -1) || true
    if [[ -n "$RUNNER_UNIT" ]]; then
        if systemctl is-active --quiet "$RUNNER_UNIT"; then
            log "runner systemd service ($RUNNER_UNIT) already installed and active"
        else
            log "runner systemd service ($RUNNER_UNIT) installed but inactive — starting it"
            systemctl start "$RUNNER_UNIT"
        fi
    else
        log "installing + starting the runner systemd service"
        (cd "$RUNNER_HOME" && ./svc.sh install runner && ./svc.sh start)
    fi
    systemctl --no-pager status 'actions.runner.*.service' 2>/dev/null || true
else
    if [[ -n "$RUNNER_TOKEN" ]]; then
        log "skipping GitHub Actions runner install/registration: OS=$OS, not ubuntu/el8 (see the OS guard above)"
    else
        log "no --runner-token / PGWT_RUNNER_TOKEN given — skipping GitHub Actions runner install/registration"
    fi
fi

# Repeat an unsupported registration request in the final summary so it
# cannot be mistaken for a registered runner (EL9 has no CI runner pool).
runner_summary=""
[[ "$OS" != "ubuntu" && "$OS" != "el8" && -n "$RUNNER_TOKEN" ]] && runner_summary=" (runner registration skipped: OS=$OS, not ubuntu/el8)"
log "provisioning complete ($OS) in $((SECONDS - PROVISION_START))s (lock wait ${LOCK_WAIT_SECONDS}s)$runner_summary"
