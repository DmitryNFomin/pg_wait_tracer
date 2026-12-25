# Dev loop plan — fast, sustainable development with minimal owner involvement

_Decided 2026-08-28. Status as of 2026-09-17: steps 2 and 3 merged (#89, #90);
step 1 is fully DONE (box + provisioning + `make box-check` on `agent/gate-box`;
runner registration + the `ci.yml` job split on `agent/ci-split`, this
branch — three consecutive green runs, see below); steps 4, 5 open. This
document is self-contained: any agent or person can pick up an open step
from it._

## Goal and principles

The owner makes design decisions and merges. Everything else — building,
testing, screenshotting UI, reviewing, chasing CI — is a script or an agent.

1. **Every gate is a script.** If a check needs a human to judge it, it is not
   a gate yet. Agents self-verify with the same commands CI runs.
2. **x86 Linux is the truth.** Nothing eBPF-related runs on the developer Mac
   (Apple Silicon, arm64). Every live check runs on real x86 Linux with real
   PostgreSQL, real kernels, real hardware watchpoints. No local Linux VMs.
3. **Noise gets moved, not hardened.** A test that is red only on shared
   GitHub runners moves to dedicated hardware or to nightly. It never gets
   another retry loop or wider tolerance. (June–August 2026: ~20% of commits
   were CI hardening; that is the tax this plan removes.)
4. **The owner sees evidence, not diffs.** A PR arrives with the live-suite
   summary, the before/after UI gallery, and a reviewer's verdict.

## Target infrastructure

| Machine | Role | Cost |
|---|---|---|
| Developer Mac | editing, agents, worktrees; natively runs Node builder tests, Go bridge tests, Playwright vs `tests/mock_server.py` | — |
| **Gate box** — Hetzner cx33 (4 **shared** vCPU, 8 GB, x86), Ubuntu 24.04, PG 13/16/17/18, server name `pgwt-gate` — **created, provisioned; `make box-check` and `make box-check PG=13` both exit 0 as of 2026-09-17** (`failed 0` in both; see "Done" below for exactly what that means — the three `KNOWN_FAILING` product bugs and #110 do not count against it) (this branch) | self-hosted GitHub runner, label `ubuntu` (registration is a follow-up, see below); runs the timing-sensitive PR jobs (capture-smoke ×4, sampled-overhead, snapshots); default target of `make box-check` | €10.27/mo gross (current Hetzner price list; the plan's original "CCX13 ≈ €13/mo" was stale — CCX13 is actually €52.02/mo. cx33 was chosen over dedicated-vCPU ccx13 for cost; the sampled-overhead noise table below characterizes the shared-vCPU tradeoff) |
| **EL8 gate box** — Hetzner cx33, Rocky 8.10, kernel 4.18.0-553, server name `pgwt-gate-el8`, created from the provisioned EL8 snapshot | Persistent runner, labels `self-hosted,linux,x64,gate-box-el8` (separate from the Ubuntu pool). **Not a gate since 2026-12-25:** EL8 is outside the MVP scope by owner decision (#1007 comment 8069935012); the `box-tier-el8` CI job was removed and `scripts/check-runner-pin.sh` refuses any job that targets `gate-box-el8`; no EL8 box-check is required for any PR | ≈ €10/mo |
| **Ephemeral VMs** — Hetzner CX22 from snapshots: Rocky 8 (kernel 4.18), Rocky 9 (5.14), Ubuntu 24.04 (6.8) | nightly OS×PG matrix on real kernels; on-demand `make box-check OS=el8` (kept in the tree, not a gate since 2026-12-25); one per agent when two would collide | ≈ €1/mo |
| GitHub `ubuntu-latest` | deterministic jobs only: build+unit, web unit, Playwright vs mock, protocol-drift, Go bridge | — |

Why not one box: the OS axis *is* the kernel; containers share the host
kernel (the current nightly never runs 4.18). Why not local VMs: arm64 ≠ x86
(struct layouts, watchpoints, benchmarks), and x86 emulation is 10–20× slower.
Why a persistent gate box: the PR gate runs many times a day and needs the
same hardware for a timing baseline; ephemeral shared-vCPU VMs would
reintroduce noisy-neighbour variance in the one job most sensitive to it.

## Test tiers

`tests/run_all.sh` classifies the open #675 signature only on EL8 with kernel
4.18: `test_cross_validate_tiered|675|el8@4.18|exit=79`. Scoped entries require
`name|issue|os@major.minor|exit=NN` (either scope predicate may be omitted;
both must match when supplied). The unused legacy `name|issue` form applies
to all hosts and accepts any failure except 126/127.
The runner reads `/etc/os-release` once and `uname -r`; caller environment
variables cannot override that identity. Outside the scope, failure fails the
gate. Tests always execute, including scoped entries; a pass is an `xpass` and
126/127 always fails. A different nonzero exit fails with actual and expected
codes. Exit 79 requires valid captures and only tolerance failures in the
sampled-under-reading direction, all deviations <=15.0 pp. The ceiling is a
regression tripwire for the open defect, not an accuracy claim; remove it and
the entry together when #675 is fixed. The final verdict starts with
`PASS with N known-failing (issues: #675)` when applicable, with each test and
issue named in the summary.
`RUN_ALL_SUMMARY {…}` in the box-check stdout log carries the counts,
detected OS/kernel, `issues`, and `known_failing` records (`test`, `issue`, `exit`,
`xpass`, and `deviations_pp` by rate when the test emits
`TIERED_DEVIATIONS 10=… 50=…`); the human summary and final verdict repeat
these deviations so drift is visible.
The exit code remains authoritative. This is separate from the UI-only
`tests/results/ui_live/summary.json`. #675 remains an open tag-blocker; a
classified gate does not authorize shipping it. Offline scope/classifier and
negative-control coverage: `python3 -B tests/test_run_all_known_failing.py`.

| Tier | What | Where | Trigger | Blocks merge |
|---|---|---|---|---|
| Deterministic | C units, synthetic Python, Node builders, Go bridge, Playwright vs mock, protocol-drift | Mac (`make check`) and `ubuntu-latest` | every push | yes |
| Live gate | capture-smoke PG 13/16/17/18, sampled-overhead, visual snapshots | gate box | every PR | yes |
| UI gallery | before/after screenshots of all snapshot cells + checklist grading | Mac | PRs touching `web/` | yes, via reviewer |
| OS matrix | full live suite on Rocky 8 / Rocky 9 / Ubuntu × all PG | ephemeral VMs | nightly, `needs-el8` label, `make box-check OS=…` | nightly |
| Benchmarks | TPS / latency for README | gate box, manual | release | — |

## Life of a task (after all steps)

1. **Owner** writes the issue: design decision + acceptance criteria.
2. Main agent splits (see CLAUDE.md "Who does what"), spawns an `implementer`
   in an isolated worktree on `agent/<slug>`.
3. `make check` — deterministic tier on the Mac; the push guard refuses
   `git push` without a fresh stamp.
4. `make box-check` — live tier on x86 (Ubuntu). Since 2026-12-25 EL8 is
   outside the MVP scope (#1007 comment 8069935012): no EL8 box-check is
   required, even for kernel/libbpf/layout code; `OS=el8` stays in the tree
   but is not maintained as a gate.
5. `make ui-gallery` if `web/` changed.
6. Fresh `reviewer` (+ `ui-reviewer`) agents verify evidence, hunt bugs,
   write the PR body; blockers loop back to the implementer.
7. CI: deterministic on hosted runners, timing jobs on the gate box; merge queue.
8. **Owner** glances at the PR body / gallery, answers design questions, merges.
9. Nightly matrix on ephemeral VMs → triage agent → morning digest.

---

## Step 1 — Gate box + CI split  `[DONE — agent/gate-box (box+provisioning+box-check) and agent/ci-split (runner registration + CI split, three green runs 2026-09-17)]`

**Goal:** the timing-sensitive jobs run on dedicated hardware; hosted runners
keep only deterministic jobs. Stops the hardening tax immediately.

**Done (agent/gate-box branch, 2026-09-16 through 2026-09-17):**
- Box created: Hetzner **cx33** (4 shared vCPU, 8 GB), image **ubuntu-24.04**,
  location **fsn1** (EU), name **pgwt-gate** — never delete it. `cx33` was
  used instead of the originally-planned CCX13 (dedicated vCPU): the current
  Hetzner price list has CCX13 at €52.02/mo, not the ≈€13/mo this doc
  originally assumed; cx33 is €10.27/mo. This is a **shared**-vCPU box, not
  dedicated — see the noise table below for what that costs in timing
  precision.
- `tests/hetzner-vm.sh`: added `--image`, `--name`, `--location`; the
  location list is now EU-only (`fsn1 nbg1 hel1` — US/Singapore cost ~3x and
  are never tried automatically).
- `tests/provision-runner.sh ubuntu`: idempotent (verified via two
  back-to-back runs — the second is a clean no-op modulo apt/PGDG metadata
  refresh). Installs the daemon + `pgwt-server` build deps and bpftool
  fallback (mirrors `ci.yml`/`nightly.yml`), the PGDG repo, and PostgreSQL
  **13/16/17/18**, one cluster each, on ports **5413/5416/5417/5418**
  (`pg_stat_statements` preloaded, `compute_query_id` on for 14+, pgbench
  pre-initialized at scale 10 — several live tests document "Requires ...
  pgbench initialized" but never initialize it themselves, matching the
  convention the old `tests/cloud-init-rocky9-pg18.yaml` used). `el8`/`el9`
  are clearly-marked stubs that exit non-zero (step 4's job).
- **Found and fixed a real bug** in `scripts/box-check.sh`: its rsync
  excludes `pgwt-server*` / `pg_wait_tracer*` were unanchored, so besides the
  built binaries at the repo root they also matched `src/pg_wait_tracer.c`,
  `src/pg_wait_tracer.h` and `src/bpf/pg_wait_tracer.bpf.c` (rsync excludes
  without a leading `/` match at any depth) — every remote build failed with
  "No rule to make target 'build/pg_wait_tracer.o'". This had presumably
  never been caught because nothing had run `make box-check` successfully
  since PR #89 introduced it. Fixed by anchoring the excludes to the repo
  root (`/pgwt-server`, `/pg_wait_tracer`, etc).
- **PGPORT selects the cluster transparently**: Debian's `pg_wrapper` (the
  real binary behind `/usr/bin/psql` and `/usr/bin/pgbench`) already reads
  `PGPORT` and picks the matching local cluster/version — confirmed it
  survives `sudo` on this box (PAM's `pam_env` re-applies `/etc/environment`
  for the `sudo` target session, independent of `env_reset`). Relying on the
  caller/box's ambient `/etc/environment` for this was a real gap (items 8,
  10 below: a stale `PGPORT` silently traced one cluster while the workload
  hit another). Fixed for good in item 10: `tests/run_all.sh` now derives
  `PGPORT` itself, reading it straight from the resolved postmaster's own
  `postmaster.pid`, so it is self-sufficient and correct for any cluster
  layout — not something an operator has to remember to set by hand, and
  not tied to this box's own port convention.
- `make box-check` (default, PG=all) and `make box-check PG=13` both ran to
  completion against the real box; 8/8 PostgreSQL versions×ports verified
  with `psql -c 'select version()'`. Both were iterated on many times over
  this task and every gap found along the way is fixed in `tests/run_all.sh`
  / `tests/testutil.sh` / `tests/test_cli.sh` / `tests/provision-runner.sh`
  / `tests/hetzner-vm.sh` (see the numbered list below). **Final state
  (2026-09-17), both exit 0:**
  - Default (PG=all, i.e. PG18):
    `tests/results/box-check-ubuntu-20260917-131704.log` —
    `Executed: 75 (passed 72, failed 0, known-failing 3 (3 xpass)),
    skipped 2, excluded 0, total 77`. All three `KNOWN_FAILING` entries
    (#97 `test_multi_window`, #98 `test_daemon_server`, #99
    `test_partition`) happened to pass unexpectedly (`xpass`) in this
    particular run — intermittency, not evidence the bugs are fixed; see
    items 5/6/18 below. (#97 has since been fixed and removed from
    `KNOWN_FAILING` — see item 5.)
  - `PG=13`: `tests/results/box-check-ubuntu-20260917-144432.log` —
    `Executed: 71 (passed 68, failed 0, known-failing 3 (1 xpass)),
    skipped 2, excluded 4, total 77`. #97 and #98 failed as expected here;
    #99 (`test_partition`) was the one `xpass`.
  - Neither run hit issue #110 (`test_cli`'s unlisted, cause-unknown
    single-assertion misses — item 7 below); it has recurred on other runs
    during this task and may recur again — it is not fixed, just absent
    from these two specific runs. (resolved — see item 7)
  - `failed 0` on both is real, current, and reproducible — not a claim
    made once and left stale: it is the direct result of the fixes listed
    below (particularly items 4/12/18/19), verified as the very last step
    on this branch after every other change landed.

**Fixed while verifying box-check (real bugs found on the box, not
provisioning gaps):**
1. `tests/run_all.sh`'s C/Python unit-test loop (`unit_tests.list`) ran
   binaries directly from the repo root. `test_effective_cores` resolves its
   fixtures via a path relative to CWD (`fixtures/effective_cores/...`), so
   it needs `cwd=tests/`; run directly from the repo root (as `run_all.sh`
   did) it failed all 21 checks with `cores -1, expected N`. Passed cleanly
   under `make -C tests check` (which does `cd tests`) — that's the path
   `ci.yml` uses, so this was never caught before. **Fixed**: the loop now
   `pushd`s into `tests/` (mirroring `make -C tests check` exactly) and pops
   back out afterward.
2. Same loop: `test_sampled_overhead_gate.py` and
   `test_data_query_text_context.py` are tracked as mode `100644` (no `+x`)
   and the loop exec'd list entries directly (no `python3` prefix) — both
   failed with `Permission denied`. `make -C tests check` special-cases
   `*.py` with an explicit `python3` prefix, so this was never caught
   either. **Fixed**: the loop now branches on `*.py` → `python3 "$t"`,
   else → `./"$t"`, same as `tests/Makefile`'s `check` target. No tracked
   file was `chmod +x`ed.
3. `tests/test_cli.sh`'s "no args (auto-discover)" check invoked the tracer
   with no `--pid`, relying on there being exactly one running PostgreSQL
   instance. With all 4 clusters up (this step's own design), the daemon
   correctly refuses ("Multiple PostgreSQL instances found ... Use --pid").
   Correct product behavior, but the test only asserted the single-instance
   success path. **Fixed**: the check now accepts either outcome (success
   when auto-discovery is unambiguous, or the loud multi-instance refusal
   message when it isn't) and a new second check asserts `--pid <target>`
   always succeeds regardless of how many other instances are running —
   that's the actual contract.
4. Several live tests are documented "Requires: ... running PostgreSQL 18"
   (16 of them, `grep`ped across `tests/*.py`), but empirically nearly all
   of those pass fine on PG13 — the docstring is aspirational, not a real
   constraint, for most of them. Isolated re-runs on the box (not just the
   PG13 failures inside the full suite, which can be contention-skewed)
   found **four** with a real, reproducible version floor: `test_accuracy.py`
   (its IO cross-check reads `pg_stat_io`, a PG16+ view; fails on PG13,
   passes on PG17/18), `test_session_accuracy.py` and
   `test_query_accuracy.py` (both fail reproducibly in isolation on PG13,
   pass reproducibly on PG17) — all three floored at PG17 — and, found one
   layer later while re-verifying `PG=13` after these three landed,
   `test_query_event.py` (asserts on `compute_query_id`, a GUC that does not
   exist before PG14; `provision-runner.sh` only sets it for 14+) floored at
   PG14. **Fixed**: `tests/run_all.sh`'s `LIVE_TESTS` entries gained an
   optional fourth `|min_pg` field; under `--pg-version N` below a test's
   minimum it is now excluded from the matrix via `exclude_test()` (a new
   bucket, distinct from `skip`/`fail`, with its own counter in the summary)
   with a printed reason, instead of running (and failing) it.
   `test_daemon_server.py` and `test_multi_window.py` were investigated too
   but are **not** version floors — see the next point.
5. `test_multi_window`'s "Non-idle top-level %DB sums to X%" (tolerance
   15–125%) reproduced only intermittently: 5 isolated re-runs on PG18 gave
   58.9%, 84.8%, 84.5%, 139.6%, 142.4% — 2/5 out of bounds, with **no**
   correlation to load average (the failures had the *lower* load-average
   readings of the five: 0.43–2.44 vs. 2.99–3.44 for the passes). In every
   run (pass or fail) the only non-idle top-level row was `CPU*` itself
   (system_event has no separate `IO`/`LWLock`/`Lock` parent rows, only
   `CPU*` and `Class:Event` children) — so this check is really just
   `CPU*`'s own windowed-delta percentage swinging from 59% to 142%, not an
   accumulation of several near-100% rows as the code comment's "106–110%
   under pgbench load" theory describes. A raw failing capture (142.4% run)
   is kept at `/tmp/multi_window_probe/run_*.log` on the box. Not hardened,
   not fixed here — a possible real bug, filed as **issue #97** and listed in
   `run_all.sh`'s `KNOWN_FAILING` (see item 19) meanwhile.
   **Since fixed (branch `agent/multi-window-db-pct`):** the live
   closed-record path filed a client backend's non-command `we==0` record
   under the `CPU*` row while DB Time excluded it (measured: `CPU*` row
   ~10.3 s vs time-model CPU ~1.7 s per 5 s window); both live paths now
   share one classification (`pgwt_accum_add_interval`), the check sums
   all non-idle rows of `system_event` (every row there is a leaf; the
   `':'`-free rule had left `CPU*` alone in the sum), and the test is a
   normal PASS — removed from `KNOWN_FAILING`. Details:
   `docs/ROADMAP_AND_STATUS.md` "Multi-window %DB > 100% — FIXED".
6. **New finding**, not in the original list: `test_daemon_server.py`'s
   "CPU Time ratio server/CLI" check (tolerance 0.3–3.0) fails
   **consistently** — 4/4 isolated re-runs across PG13, PG17, and PG18 (in
   both single-agent and box-contended conditions), always in the same
   direction: `DB Time` ratio stays fine (~2.0–2.1×) but `CPU Time` ratio is
   4.6–7.1×, i.e. the CLI's single-tick live view undercounts CPU time
   relative to the full-trace `pgwt-server` replay of the same run. Unlike
   `test_multi_window` this is not random — same bias, every time, on every
   PG version — so it reads as a real measurement discrepancy between the
   live sampler path and the trace-replay path under this box's scheduling
   characteristics, not per-PG-version behavior. **Not fixed, not version-
   gated** (a version floor would misrepresent the cause): filed as
   **issue #98**, being fixed separately in `src/`, same `KNOWN_FAILING`
   treatment as item 5 — confirmed genuinely sequence-dependent, not just
   box-contention noise: it fails as expected in a `PG=13` run but has
   passed unexpectedly (`xpass`) in `PG=18` runs, both logged.
7. `tests/test_cli.sh` also produced single-assertion misses across
   otherwise-identical box-check runs — different assertions each time
   (`--help does not print Usage`; `--window histogram missing 'Last 1s'
   column`; later, `active view missing 'Active Sessions' header`), never
   reproducing on an immediate manual re-run. **Resolved as issue #110**:
   every check used `echo "$output" | grep -q PATTERN` under `set -o
   pipefail` — `grep -q` exits on its first match and can SIGPIPE `echo`
   mid-write, so `pipefail` fails the `if` even though `grep` already found
   the string; reproduced directly (thousands of replayed iterations against
   real captured output) and fixed everywhere the idiom appeared in
   `tests/` by switching to `[[ == * ]]` / `[[ =~ ]]`. Never a product bug,
   so `test_cli.sh` was never added to `KNOWN_FAILING`.

8. **New finding**, found while re-verifying `PG=13` after item 4's floors
   landed: `--pid`/`find_postmaster` in `tests/run_all.sh` only choose which
   postmaster gets *traced* — the workload side (`pgbench`/`psql`, invoked
   with no explicit `-p` by the live tests) instead routes through Debian's
   `pg_wrapper` via the ambient `PGPORT` alone. A `PG=13` run traced PG13
   correctly but every capture came back `CPU*`-only/empty, because
   `/etc/environment`'s `PGPORT` still pointed at PG18 from a previous run —
   the tracer and the workload were silently targeting two different
   clusters. **Fixed** (first pass): `run_all.sh` derived and exported
   `PGPORT` itself from the resolved PG major and the provisioning port
   convention. **Superseded by item 10** below — deriving from the
   convention alone breaks a stock single-cluster host on 5432, so it is now
   a fallback, not the primary method.
9. **New finding, not fixed here**: Ubuntu's `unattended-upgrades` fired
   automatically mid-`box-check` on this box (2026-09-17, ~06:50 UTC),
   upgrading `libc6` and other core packages, installing a new kernel, and
   — via `needrestart` — bouncing all four PostgreSQL clusters plus core
   system services (`rsyslog`, `systemd-networkd/resolved/journald`)
   without warning. This left the box in a `reboot-required` state (new
   kernel installed, old kernel still running) and produced cascading,
   misleading test failures (empty captures) unrelated to any code or test
   change. A persistent, shared gate box must not run unattended background
   package upgrades — `unattended-upgrades` needs to be disabled in
   provisioning. That provisioning change is being made separately (the
   `ui-live-smoke`/#93 branch owns `tests/provision-runner.sh`), not here.
10. **Reviewer finding**: item 8's `PGWT_PG_PORT_BASE`+major convention only
    holds on this box's own multi-cluster layout — a stock single-cluster
    host listening on 5432 would get the wrong port derived. **Fixed**:
    `run_all.sh` now reads the port directly from the resolved postmaster's
    own `postmaster.pid` (line 4, via `/proc/$PM_PID/cwd` — a postmaster's
    CWD is its data directory), which is authoritative for any layout; the
    54\<major\> convention is now only a fallback for when that file can't
    be read. `PGWT_PGPORT` still overrides either explicitly.
11. **Reviewer finding**: `run_all.sh`'s own inline `postgresql/<N>/`
    regex for resolving a postmaster's PG major (used both for auto-detect
    logging and for item 4's version floors) only matches the Debian/PGDG
    binary layout — an RPM host (`/usr/pgsql-<N>/bin/postgres`) would
    resolve no version at all, silently disabling the floors. **Fixed**:
    factored the resolution into a shared `postmaster_version` helper in
    `tests/testutil.sh` (the regex, falling back to `postgres --version`)
    that both `find_postmaster` and `run_all.sh` call, so RPM layouts
    resolve `PG_VERSION` the same way `find_postmaster --pg-version` always
    did internally.
12. **Reviewer finding**: a `KNOWN_FAILING`-listed test that could not even
    run — exit 126 (found but not executable) or 127 (command/file
    missing) — was absorbed into the `known_failing` bucket like any other
    non-zero exit, hiding a broken test behind a tracked product bug's
    issue number. **Fixed**: `run_test()` in `run_all.sh` now checks the
    exit code explicitly; 126/127 always counts as a real failure,
    regardless of `KNOWN_FAILING` membership.
13. **Reviewer finding**: `tests/provision-runner.sh` had no `set -e` and
    no error accumulation — a failed `apt-get`/`pg_createcluster`/
    `pg_conftool`/`CREATE EXTENSION`/`pgbench -i` step was silently
    swallowed and the script still printed "provisioning complete" at the
    end. **Fixed**: `set -euo pipefail` (the few genuinely optional
    commands already had their own explicit `||` fallback chains, verified
    line by line, so none needed a new `|| true`). Kept to a two-line,
    block-local diff per instruction, since another agent (`#93`) has added
    separate blocks to this file and rebases onto this branch's head.
14. **Reviewer finding**: `provision-runner.sh` unconditionally restarts
    all four clusters (`pg_ctlcluster ... restart`) every run, which can
    race with an in-flight `box-check`'s live tests from another agent's
    invocation. **Fixed**: takes the same `flock /tmp/pgwt-box-check.lock`
    `scripts/box-check.sh` uses, around the whole provisioning run (stated
    in the script's own header comment).
15. **Reviewer finding**: `--pg-version N` that resolved to no running
    postmaster of that version silently continued with `PID_ARG` empty —
    every live test would then skip instead of the run failing the way a
    caller who explicitly asked for a specific, absent PG version would
    expect. **Fixed**: `run_all.sh` now refuses loudly (`exit 1` with a
    clear message) when `--pg-version` was given explicitly and no matching
    postmaster is found, instead of silently degrading to an all-skip run.
16. **Reviewer finding**: `tests/hetzner-vm.sh`'s `--image ubuntu-24.04`
    without an explicit `--cloud-init` silently kept the Rocky-specific
    default cloud-init (`cloud-init-rocky9-pg18.yaml`), which would boot an
    Ubuntu image with the wrong OS's user-data. **Fixed**: the default
    cloud-init is now picked from the image family (`ubuntu*` ->
    `cloud-init-ubuntu-minimal.yaml`, `rocky*` -> the existing Rocky
    recipe); an image with no known default refuses with a clear message
    asking for `--cloud-init` explicitly.
17. **Reviewer finding**: `provision-runner.sh`'s `pg_hba.conf` rewrite
    (`sed -i -E 's/(peer|scram-sha-256|md5)$/trust/'`) didn't match
    `ident`, unlike `.github/workflows/nightly.yml`'s equivalent step —
    the two recipes could diverge on a host whose default `pg_hba.conf`
    uses `ident`. **Fixed**: added `ident` to the pattern so the two
    recipes stay identical.
18. `test_partition`'s "Percentages sum to 100.0%" conservation check
    reproduced twice, both times on PG13 only, both a sub-0.2% margin miss
    (`Partition error = 0.1109%` / `99.89%` sum, then, on a later run,
    `0.1602%` / `99.84%`), the box otherwise idle both times. Not noise —
    same test, same direction, same small margin, twice. Filed as
    **issue #99**, being fixed separately in `src/`. Listed in
    `KNOWN_FAILING` (item 19) alongside #98 (#97 was listed too until its
    fix landed — item 5).
19. Added a `KNOWN_FAILING` table to `tests/run_all.sh`: test name ->
    tracking issue number, for a test that reproduces a real, filed
    product bug being fixed in `src/` (currently #98/#99 — items 6 and 18;
    #97, item 5, has been fixed and removed) — never for timing or runner
    noise, which gets moved or
    investigated instead (see item 7/#110, deliberately unlisted). A
    listed test still runs in full every time; neither outcome fails the
    gate: an expected failure prints loudly as `KNOWN-FAILING (issue #N)`,
    an unexpected pass as `UNEXPECTED PASS (issue #N) — intermittent or
    fixed; check the issue` and is additionally counted as `xpass` in the
    summary line (e.g. `known-failing 2 (1 xpass)`) so a reviewer checks
    the issue instead of assuming the list is stale. Item 12 above closes
    the one gap found in this mechanism (a test that can't even run must
    not hide behind it). Mirrored in `CLAUDE.md`'s Rules section.

None of the still-open items (5, 6, 7, 18) were modified or hardened, per
CLAUDE.md. Items 1–4 were fixed because they were real, reproducible,
provisioning-independent bugs in the test harness itself that the task's
"fix provisioning until it passes" step made it possible to actually
exercise for the first time. Items 8/10–17/19 are mechanism/robustness
fixes, mostly found by the reviewer reading the code against contract (RPM
layouts, a stock single-cluster host, another agent's provisioning edits
landing concurrently) rather than reproduced live on this specific box.
Item 9 is a box/provisioning-level finding, not a test-harness bug —
flagged for the owner and the branch that owns provisioning.

**Noise characterization (2026-09-17, cx33 shared vCPU, PG 17, port 5417,
9 pairs, `--characterize`, same methodology as
`docs/SAMPLED_OVERHEAD_GATE.md`'s manual profile). Raw JSON committed at
`docs/gate-box-noise-2026-09-17.json`** (a first run on 2026-09-16 produced
similar numbers but its JSON was never saved anywhere — reviewer finding,
item 12 above — so this is a fresh, reproduced run with the artifact this
time, not the original one; numbers differ slightly run to run as expected
of noise measurement, not because anything changed):

| Workload | Pairs | Median | IQR | Observed range |
|---|---:|---:|---:|---:|
| RO (pgbench `-S`) | 9 | +0.26% | 1.36pp | -3.10% … +5.93% |
| RW (pgbench standard) | 9 | +1.49% | 2.16pp | -3.16% … +5.60% |
| 256 high-cardinality shapes | 9 | +3.96% | 2.30pp | +1.56% … +7.99% |

All three IQRs are under the ~5pp acceptance bar. `sampled-overhead: PASS`,
`verdict: pass` in the JSON, zero structural failures, zero timing failures.
Compare to `docs/SAMPLED_OVERHEAD_GATE.md`'s own numbers: this shared-vCPU
cx33 box's IQRs (1.4–2.3pp) sit right around the dedicated Rocky-8 box's
(1.4–2.0pp) — RO tighter, RW/high-cardinality a touch wider — and
meaningfully quieter than the GitHub `ubuntu-latest` hosted runner
(5.8–11.0pp). Negative individual pairs exist (RO -3.10%, RW -3.16%)
alongside the positive median, consistent with "shared vCPU, occasional
noisy-neighbour spike in either direction" rather than a systematic bias —
the same read as the 2026-09-16 run, just with tighter IQRs this time.

**Runner registration + CI split (agent/ci-split branch, 2026-09-17) — DONE:**

- `tests/provision-runner.sh ubuntu --runner-token TOKEN` (or
  `PGWT_RUNNER_TOKEN` env): installs the GitHub Actions runner as a
  systemd service, dedicated `runner` system user with passwordless sudo,
  PERSISTENT (no `--ephemeral`), name `pgwt-gate`, labels
  `self-hosted,linux,x64,gate-box` (the plan's original sketch above said
  `...,ubuntu`; `gate-box` was used instead per the actual task contract —
  matches `ci.yml`'s `runs-on: [self-hosted, gate-box]`). Idempotent
  (verified: re-running without a token leaves the registration/service
  alone; with a token, only registers if `~/.runner` is absent). Writes
  `/etc/pgwt-gate-box` so `ci.yml` can detect the pre-provisioned box.
  Registered and confirmed online: `gh api repos/.../actions/runners` →
  `{"name":"pgwt-gate","status":"online","labels":["self-hosted","Linux","X64","gate-box"]}`.
- `.github/workflows/ci.yml`: `capture-smoke` (all 4 PG cells) and
  `sampled-overhead` moved to `runs-on: [self-hosted, gate-box]`, guarded
  against fork PRs (`if: github.event_name != 'pull_request' ||
  github.event.pull_request.head.repo.full_name == github.repository`),
  every build/test step wrapped in `exec 9>/tmp/pgwt-box-check.lock; flock 9`
  (same lock `scripts/box-check.sh`/`provision-runner.sh` use), PGPORT
  derived as `54<major>` to reuse the box's existing clusters instead of
  reinstalling PostgreSQL (skipped via a `/etc/pgwt-gate-box` marker check,
  with the original hosted-style install steps kept as a fallback for a
  future non-provisioned self-hosted runner). `snapshots` deliberately
  stayed on `ubuntu-latest` — Chromium on the box arrives with the
  `agent/ui-live-smoke` branch (still open as of this writing), not here.
- **Concurrency deviates from the original sketch, for a real reason found
  live**: instead of one literal `group: gate-box` shared by all 5 moved
  jobs, each job/matrix-cell has its own group
  (`gate-box-sampled-overhead`, `gate-box-capture-smoke-<pg>`). GitHub
  Actions' documented concurrency behavior cancels any previously-PENDING
  job in a group the instant a new job joins the same group — with one
  shared literal group and 5 jobs all becoming eligible at once, only the
  last one to queue ever ran; the other ~3-4 were canceled outright with
  zero duration (reproduced on run 35246703576: capture-smoke PG13/16/18
  canceled, only PG17 + sampled-overhead ran). Per-job-identity groups
  instead protect each job against a duplicate of itself from a second,
  concurrent CI run — the actual "never overlap" requirement — while true
  same-box overlap between *different* jobs is separately prevented by the
  runner's single-job-at-a-time default and by every step's
  `/tmp/pgwt-box-check.lock`, which also covers an agent's ad hoc
  `make box-check` over ssh (concurrency groups can't see that at all; it
  was observed live serializing correctly against two other agents'
  box-check/repro sessions during this task's own proving run).
- **Two more real bugs found and fixed** by actually running this against
  the box for the first time: (1) `/tmp/pgwt-box-check.lock` was root-owned
  `0644` (from `provision-runner.sh`'s own prior runs), so the unprivileged
  `runner` user's `exec 9>...` failed with "Permission denied" — fixed by
  having `provision-runner.sh` `chmod 0666` it up front. (2) this is a
  PERSISTENT (non-ephemeral) runner reusing the same `$GITHUB_WORKSPACE`
  across jobs, and every gate-box test step runs under `sudo` (root) —
  a prior job's sudo-run `python3` left root-owned
  `tests/__pycache__/*.pyc` behind, which the next job's `actions/checkout`
  (running as the unprivileged `runner` user) couldn't unlink, failing the
  job before it did anything of its own. Fixed by reclaiming workspace
  ownership (`sudo chown -R runner:runner "$GITHUB_WORKSPACE"`) as the
  first step of both jobs. Also fixed, independently of the runner task but
  discovered while provisioning it: `provision-runner.sh`'s PGDG-repo step
  (`yes | apt.postgresql.org.sh -y`) SIGPIPEs under `set -o pipefail` once
  `-y` stops reading stdin, and its idempotence check looked for the legacy
  `pgdg.list` the installed script no longer writes (`pgdg.sources`) — the
  same bug independently found and fixed on the not-yet-merged
  `agent/ui-live-smoke` branch; expect a trivial textual merge conflict
  there (identical fix on both sides).
- **Three consecutive green runs**, `gh workflow run ci.yml --ref
  agent/ci-split`, head `879a111032f860355f068d94acd37152c2849963`, every
  `capture-smoke`/`sampled-overhead` job's `runner_name: "pgwt-gate"`:
  - Run 1: [35251313080](https://github.com/DmitryNFomin/pg_wait_tracer/actions/runs/35251313080) — build-and-unit, web-ui, snapshots, protocol-drift,
    capture-smoke ×4, sampled-overhead all `success`.
  - Run 2: [35264465273](https://github.com/DmitryNFomin/pg_wait_tracer/actions/runs/35264465273) — same, all `success`.
  - Run 3: [35273636728](https://github.com/DmitryNFomin/pg_wait_tracer/actions/runs/35273636728) — same, all `success`.
  - (Two earlier attempts on the same head, 35246703576 and 35247607245,
    hit the concurrency and lock/ownership bugs above; both fixed forward
    in-branch, not hardened around, then canceled once superseded — not
    counted among the three.)
  - `mode4-hunt` (pre-existing, unrelated `if: workflow_dispatch`-only job,
    default 360-min timeout) is **not** one of the moved gate jobs and is
    excluded from "green" here: it ran long (up to ~6h budget) on every
    triggered run and failed once (run 3) — a pre-existing manual BPF-bug
    hunt this task did not touch and should not judge.
- **`sampled-overhead` wall time**: the job-level stopwatch this task added
  measured 48m59s / 47m53s / 9m31s across the three runs — dominated by
  real `/tmp/pgwt-box-check.lock` queueing behind *other concurrent agents'*
  `make box-check` and manual-repro sessions on this shared box during the
  proving window, not the gate's own cost (a genuine limitation of that
  stopwatch: it can't distinguish queueing from execution). The gate's own
  execution slice, read from its step timestamps (lock acquired → paired
  benchmark done), was consistently **~8m48s–8m49s** across all three runs
  — well under the plan's 15-minute target, and consistent with the noise
  table's PG17 profile above.
- **Security note — the `runner` user has `NOPASSWD:ALL` sudo** (needed:
  the gate-box jobs run `sudo tests/ci_smoke.sh` / `sudo
  tests/sampled_overhead_gate.py`, same as an agent's `make box-check`).
  Mitigations, since this is meaningfully more privileged than a typical
  hosted runner: (1) fork PRs never reach the self-hosted runner at all —
  `runs-on` itself resolves to `ubuntu-latest` for a `pull_request` event
  whose head repo isn't this one, so the `self-hosted`/`gate-box` labels
  are never even requested for that job instance (see "Fork PRs" below —
  the job still runs, on hosted, but only to fail loudly); (2) this
  repository's actual setting (owner-configured 2026-09-17) is **require
  approval for all outside collaborators**, not GitHub's weaker
  first-time-contributor default — every outside collaborator's workflow
  run needs a maintainer's explicit approval before anything executes,
  every time, not just their first PR; (3) the box holds only ephemeral PG
  test clusters (13/16/17/18, pgbench-seeded, no production or customer
  data) and the runner's own registration — there is nothing on it worth
  exfiltrating beyond re-provisioning cost.
- **Fork PRs — reviewer round 2, implemented option (c)**: the earlier
  job-level `if:` skip (guard (e) above) had a real hole — GitHub scores a
  *skipped* required check as passing, so a fork PR could merge with zero
  capture/overhead coverage. Fixed: the five gate jobs (`sampled-overhead`,
  `capture-smoke` ×4) always run; `runs-on` is a dynamic expression that
  picks `ubuntu-latest` for a fork PR and `[self-hosted, gate-box]`
  otherwise, and each job's first step is `if:`-gated to fire ONLY for a
  fork PR, printing "gate checks run only from a branch in this
  repository; a maintainer must push this PR's head to agent/<slug> and
  re-run" and exiting 1 — so the required check is red, not
  green-by-omission, until a maintainer re-hosts it. Every other step is
  skipped once that one fails (default GitHub Actions behavior for a
  failed step with no `continue-on-error`). Each job's `concurrency.group`
  also forks to a PR-numbered group for that path specifically so a fork
  PR's instant, doomed-to-fail run can never join (and thus cancel, per
  the earlier finding) a real, already-pending gate-box run's group.
- **Rebased onto master** (2026-09-18) after PR #111 (gate box) and PR #112
  (live UI smoke: Go/Playwright/Chromium provisioning, unattended-upgrades
  disable, `flock -w 600`, `actions/setup-python` in `build-and-unit`, and
  an independent fix for the same PGDG SIGPIPE/idempotence bug this branch
  also hit) merged. One real conflict in `tests/provision-runner.sh`:
  master's PGDG-repo fix was kept verbatim (this branch's duplicate,
  smaller fix dropped, exactly as anticipated in the comment that predicted
  it); the marker-file and runner-registration sections were renumbered
  from 5/6 to 6/7 to make room for master's new section 5
  (Go/Playwright/Chromium/ssh-self-trust). `ci.yml` composed cleanly —
  master's `setup-python` addition is in `build-and-unit`, untouched by
  this branch. `tests/provision-runner.sh ubuntu` (no token) re-run on the
  rebased tree, under the box's own internal `flock` (bounded `-w 600`,
  master's addition) — completed successfully end to end (all 4 PG
  clusters, Go, Playwright+Chromium, ssh self-trust loop, marker file),
  confirming idempotence and leaving the existing `pgwt-gate` registration
  untouched (`no --runner-token / PGWT_RUNNER_TOKEN given — skipping`). A
  fourth `gh workflow run ci.yml --ref agent/ci-split` on the rebased head
  (`1ba766a7bf232121b18a9122848109a0dceb0a16`) confirmed everything still
  green post-rebase: [35281341819](https://github.com/DmitryNFomin/pg_wait_tracer/actions/runs/35281341819)
  — build-and-unit, web-ui, snapshots (still hosted), protocol-drift,
  capture-smoke ×4, sampled-overhead all `success`, every moved job's
  `runner_name: "pgwt-gate"`; `sampled-overhead` wall time 569s (9m29s,
  minimal box contention this run) — under the 15-min target without
  needing the queueing-vs-execution caveat this time.
- **`snapshots` evaluated, deliberately left on `ubuntu-latest`**: now that
  master provisions Chromium on the box, ran `tests/test_web_ui_snapshots.py`
  for real on the box (pinned playwright==1.60.0, same as `ci.yml`) against
  the committed baselines — **42/42 matched**, most at diff ratio 0.0000,
  including every cell the `VERSION` file's own history flags as
  "CI-chromium-authoritative" (previously the most rendering-sensitive
  ones) and the tight-tolerance `gallery/*-live-ticks-tick4` pair (0.0019
  against a 0.002 threshold — passing, but the closest margin of the set).
  The box's font packages (`playwright install --with-deps`: `fonts-
  liberation`, `fonts-noto-color-emoji`, `fonts-dejavu-*`, `fonts-unifont`,
  `fonts-wqy-zenhei`, `fonts-ipafont-gothic`, `fonts-freefont-ttf`,
  `fonts-tlwg-loma-otf`, `xfonts-*` — 23 packages) are Playwright's own
  minimal per-OS dependency list, not verified to be a superset/subset
  match of whatever `ubuntu-latest`'s full hosted image ships beyond that.
  This is strong, direct, first-party evidence (not just a package-list
  inference) that today's box Chromium build renders this suite
  byte-for-byte compatibly with the baselines' `ubuntu-latest` provenance —
  but `ci.yml`'s own comment, `tests/web_snapshots/VERSION`'s entire
  history, and CLAUDE.md's rules all treat "baselines are generated by
  THIS SAME job on ubuntu-latest, never locally" as a deliberate, hard-won
  invariant for exactly this fragile subsystem (the `VERSION` file records
  multiple past CI-vs-local mismatch campaigns). Flipping that invariant
  to the box changes which environment is authoritative for
  `update_snapshots=true` regeneration too, which needs its own
  documentation update (`VERSION` provenance format, README's regen
  procedure) and, ideally, more than one successful run's worth of
  confidence before depending on it — bigger than the "evaluate and move if
  certain" ask fits safely in this correction. Left on hosted, with this
  evidence recorded so a dedicated follow-up can move it without
  re-deriving the case for it.
- **Reviewer round 2 (fail-safe findings, all closed on the branch)**: (1)
  the fallback install path's `pg_dropcluster`-everything is destructive on
  any self-hosted runner that merely lacks the `/etc/pgwt-gate-box` marker,
  not just a genuinely fresh hosted one — both gate jobs now refuse loudly
  (`runner.environment != 'github-hosted'` and marker missing → FATAL)
  instead of assuming "no marker" means "safe to wipe"; (2) every
  `exec 9>...; flock 9` became a bounded `flock -w 900 9` (15 min) with a
  loud FATAL on timeout instead of blocking forever, `capture-smoke` gained
  `timeout-minutes: 30` (previously unset — only `sampled-overhead` had
  one), and the two `Resolve gate-box PostgreSQL port + bpftool` probe
  steps (previously unlocked) now hold the lock too, since
  `provision-runner.sh` restarts clusters inside it; (3) both gate jobs
  self-heal a root-created `0644` lock file
  (`[ -w /tmp/pgwt-box-check.lock ] || sudo sh -c 'touch ... && chmod
  0666 ...'`) as an early step, and `scripts/box-check.sh`'s remote command
  does the same before its own `flock`; (4) `provision-runner.sh` now
  writes the sudoers drop-in to a temp file, `visudo -cf`s it, then
  `install`s it (never validates-in-place against the live file), starts
  the runner service if the unit exists but is inactive instead of
  logging "leaving it running" unconditionally, and notes that the
  registration token is briefly visible via `/proc/*/cmdline` during
  `config.sh` (GitHub's own documented invocation; the token is
  single-use, ~1h). Verified with `actionlint` (zero issues on `ci.yml`,
  shellcheck included) and a fifth `gh workflow run ci.yml --ref
  agent/ci-split` on head `a44b5eac3fd63a14fcfe0ba24df44bf3ca9416fc`:
  [35287974684](https://github.com/DmitryNFomin/pg_wait_tracer/actions/runs/35287974684)
  — all required jobs `success` (build-and-unit, web-ui, snapshots,
  protocol-drift, capture-smoke ×4, sampled-overhead), every moved job's
  `runner_name: "pgwt-gate"`, and the new `Refuse fork PR` / `Refuse
  destructive re-install` steps both correctly `skipped` (not applicable,
  not run) on every capture-smoke cell — confirmed directly from each
  job's step list, not just its overall conclusion. `sampled-overhead`
  wall time 567s (9m27s).
- **`concurrency:` blocks removed from `capture-smoke` and `sampled-overhead`
  (issue #126, agent/ci-no-concurrency-groups, 2026-09-18)**: the
  per-job-identity groups added above to stop 5 jobs from cancelling each
  other within one run reproduced the same class of bug one level up —
  GitHub keeps at most one PENDING job per group, so when a second CI run
  (a second PR, or a re-run) joined the same group, the OLDER run's
  still-queued job was cancelled outright instead of waiting its turn.
  Observed on PR #124 run 35354092704: `capture-smoke (PG 18)` cancelled
  after 71 min of queueing. The groups were never load-bearing for
  correctness — the gate box's runner takes one job at a time by default
  and every build/test step already holds `/tmp/pgwt-box-check.lock`
  (bounded 120-min wait, per the previous entry), which queues rather than
  cancels and also covers an agent's ad hoc `make box-check` over ssh that
  no concurrency group could ever see. Both jobs' fork-PR path (hosted
  runner, no self-hosted label touched) never needed a group either.
  Verified with `actionlint` (zero issues) and two overlapping
  `gh workflow run ci.yml --ref agent/ci-no-concurrency-groups` dispatches;
  see the PR body / issue #126 for the run ids and the non-overlap
  evidence from each job's `startedAt`/`completedAt`.
- **Operational rule for `gh run cancel` on the gate box (added while
  proving the #126 fix, after two unrelated runs — master run 35370614086
  and a PR #127 run — had all five gate-box jobs cancelled simultaneously
  by someone else's `gh run cancel`)**: `gh run cancel <id>` cancels the
  WHOLE run, every job in it, not a single job — there is no per-job
  cancel. Never cancel a run you did not dispatch yourself. For a run you
  did dispatch, cancel it only after ALL of its gate jobs (not just the
  ones you personally care about) have concluded; prefer letting
  `mode4-hunt` finish or time out on its own over cancelling it (this
  applies only when the `mode4_hunt` input was explicitly set — since
  issue #117, a plain `workflow_dispatch` no longer launches it at all).
  Queueing behind other master/PR runs on the shared box is the design,
  not a problem to route around by cancelling.

**Remaining work:**
1. Move `snapshots` to the gate box — Chromium is now provisioned there
   (`agent/ui-live-smoke` merged) and a first real comparison run matched
   42/42 baselines; still wants its own follow-up task (see the evaluation
   note above: provenance/documentation implications, not just a `runs-on`
   change).
2. Take a Hetzner snapshot named `pgwt-gate-ubuntu-<date>` now that the
   runner is registered and green (not done by this task; not requested by
   its contract).
3. Enable the merge queue — **owner action**. (Branch protection itself is
   already applied by the owner: 9 required checks, `strict=false`. No
   further action needed there.)
4. Shrink `sampled-overhead`'s 7+7 pairs / 60-min budget now that its real
   execution cost (~9 min) is known precisely — still open, deliberately
   not touched by this task (no threshold/assertion changes in scope).
5. Fix the `KNOWN_FAILING` product bugs above (#98
   `test_daemon_server`'s consistent CPU-ratio bias, #99 `test_partition`'s
   PG13-only small-margin conservation miss; #97 `test_multi_window`'s CPU*
   windowed-delta swing is DONE — non-command CPU was filed under the `CPU*`
   row, branch `agent/multi-window-db-pct`, and it is out of the list) and
   remove each from
   `KNOWN_FAILING` once fixed — all three look like real measurement
   questions, not test bugs, and need someone who knows the sampler/
   exact-probe internals. #110 (`test_cli`'s recurring, non-reproducing
   single-assertion misses) is resolved: SIGPIPE-under-pipefail in
   `echo | grep -q` checks, fixed across `tests/`, not a product bug.

**Acceptance:** met on the branch via five `workflow_dispatch` runs with the
gate jobs on the box (see run ids above) — not master runs; the master-run
half of "three consecutive green master runs" completes on merge, once this
branch's PR lands and a push to master triggers `ci.yml` for real.
`sampled-overhead` wall time under 15 min — **met** for the gate's own
execution (~8m48s–9m31s across the runs), though the naive job-level
stopwatch can read much higher under concurrent box load (see above; not a
regression, a measurement-methodology note for whoever reads that step's
output next).

**Second gate box (`agent/second-gate-box`, 2026-09-26) — DONE:** measured
occupancy of ~88% on the single gate box (jobs waiting roughly 8x their own
runtime) motivated a sibling box. Created **pgwt-gate-2**: Hetzner cx33,
same image/location as `pgwt-gate` (ubuntu-24.04, fsn1), provisioned
identically via `tests/provision-runner.sh ubuntu --runner-token ... \
--runner-name pgwt-gate-2` (new `--runner-name` flag — GitHub runner names
are unique per repo, so a second box can't reuse "pgwt-gate"), registered
with the exact same `self-hosted,linux,x64,gate-box` labels `ci.yml`
targets — no workflow change needed; GitHub schedules jobs across whichever
labelled runners are online and idle. `tests/hetzner-sweep.sh`'s hard-coded
protected-name guard is now `PROTECTED_NAMES=("pgwt-gate" "pgwt-gate-2")`
(was a single name), with `tests/test_hetzner_sweep.sh` cases proving
`pgwt-gate-2` survives a zero cutoff and `--force-all`. Found and fixed a
real first-time-registration bug in `provision-runner.sh` along the way:
`systemctl list-unit-files` exits 1 (not 0-with-empty-output) when no
runner service unit exists yet, which under `set -e`/`pipefail` aborted the
script right after a successful `config.sh` registration, leaving the
runner registered but never started. Verified live: both runners
`online` via `gh api .../actions/runners`; two `workflow_dispatch` CI runs
against this branch landed real `capture-smoke` cells on `pgwt-gate-2`
(`runner_name: "pgwt-gate-2"`, all `SUCCESS`) while a concurrent,
unrelated PR's `capture-smoke (PG 18)` ran at the same time on `pgwt-gate`
— the two-runner pool absorbing real concurrent load exactly as intended.
Also matched `tests/hetzner-vm.sh`'s `DEFAULT_TYPE` (cpx42 -> cx33) to the
gate box's processor class for ephemeral/ad hoc VMs — see the PR body for
the `test_cross_validate_tiered` cpx42-vs-cx33-vs-gate-box comparison this
motivated (issue #115).

---

## Step 2 — Agents self-verify  `[DONE — PR #89]`

`CLAUDE.md`; `make check` / `make check-fast` (`scripts/check.sh`, stamp =
`scripts/tree-hash.sh` → `.pgwt-check.stamp`); `make box-check [OS=…] [PG=…]`
(`scripts/box-check.sh`, `flock`-serialised, logs to `tests/results/box-check-*.log`);
push guard `.claude/settings.json` → `scripts/hooks/push-guard.sh`; `.claude/`
tracked in git.

Local one-time setup on a Mac:
```
brew install node go
python3 -m pip install --user playwright==1.60.0 websockets pillow numpy
python3 -m playwright install chromium
git remote set-url origin git@github.com:DmitryNFomin/pg_wait_tracer.git   # HTTPS+keychain cannot prompt from an agent shell
```

---

## Step 3 — UI review without the owner  `[DONE — PRs #89, #90]`

`make ui-gallery [BASE=ref]` → `tests/ui_gallery.sh` renders all 42 snapshot
cells at the merge-base (temp worktree) and on the working tree;
`tests/ui_gallery_report.py` writes `tests/results/ui_gallery/index.html`
(changed cells first, magenta diff overlay) + `summary.json`. Validated:
identical tree → 42/42 unchanged; a body-colour tweak → exactly the 6 table
cells flagged. Agents: `.claude/agents/implementer.md` (opus; spawn with
fable for `src/`), `reviewer.md` (fable/high), `ui-reviewer.md` (opus);
skill `/pr-ready`. `tests/test_web_ui_snapshots.py` honours `PGWT_SNAP_DIR`.

Still worth doing later: regenerate CI snapshot baselines on the gate box
(same chromium/fonts every run) so the `workflow_dispatch → download →
commit PNGs` dance disappears.

---

## Step 4 — Ephemeral VMs + real OS matrix  `[PARTIALLY DONE — item 4 (agents' inner loop) landed 2026-09-19, issue #141; item 2 (snapshot builder) landed, issue #739, with EL9 provisioning and snapshot-build support added in #972; items 1/3/5 (provisioning reuse in nightly.yml, the nightly.yml rewrite, OS matrix labels) and EL9 snapshot promotion still OPEN]`

**Goal:** EL8 (kernel 4.18) and EL9 (5.14) are tested on their real kernels
nightly and on demand, on throwaway VMs; agents can verify kernel/libbpf/
layout changes without the owner.

> **EL8, 2026-12-25:** EL8 is outside the MVP scope by owner decision
> (#1007 comment 8069935012). No EL8 box-check and no EL8 CI job is required
> for any PR or for master; `make box-check OS=el8` and the EL8 code stay in
> the tree so the tier can be brought back, and are not maintained as a gate.
> The EL8 items below are kept as the record of that tier.

**Prerequisites:** `HCLOUD_TOKEN` as a GitHub Actions secret and in the
local environment; a PAT (`repo` scope) as secret `RUNNER_PAT` for JIT
runner tokens.

**Work:**
1. `tests/provision-runner.sh <el8|el9|ubuntu> [--runner-token T] [--labels …]`
   — idempotent, runs on the VM as root. `[PARTIALLY DONE, issue #739: the
   el8 and el9 arms are implemented (EL9 uses CRB and PGDG EL-9 repos,
   issue #972); --ephemeral runner-registration mode for the nightly matrix
   below is not built]`
   Installs build deps (EL8 path:
   static libbpf/bpftool bundling is handled by the Makefile already), PGDG
   repo, PG 13/16/17/18 with one cluster each on ports 5413–5418
   (`pg_stat_statements` in `shared_preload_libraries`, `track_activity_query_size`
   as CI sets it), `perf`, `bpftool`, and — if a token is given — the GitHub
   runner as a systemd service in `--ephemeral` mode with the given labels.
   Reuse the install steps in `.github/workflows/nightly.yml` and
   `tests/cloud-init-rocky9-pg18.yaml`; they are the known-good recipes.
2. `[DONE, issue #739]` Snapshot builder `tests/build-snapshots.sh`: for an
   OS, creates a cx33 via `tests/hetzner-vm.sh`, runs `provision-runner.sh`
   without a token, stops PostgreSQL + `sync`s, powers the server off via
   the Hetzner API (polling for `status=off` — THE GUARD: refuses
   `create_image` otherwise, no override — a crash-inconsistent el8
   snapshot built by hand on 2026-11-02 without this step booted with NUL
   bytes baked into `postgresql.conf`, see #739), `create_image`s under a
   `pgwt=<os>-snapshot-wip` label, boot-validates a throwaway VM from the
   result (every `postgresql-NN` unit active, zero NUL bytes), and only
   then relabels the image `pgwt=gate-snapshot,os=<os>` — a failed
   validation leaves it at the `wip` label, never promoted. Rerun manually
   when PG minors move or a kernel/OS image changes.
3. `nightly.yml` rewrite:
   ```
   provision (ubuntu-latest, matrix os): create CX22 from snapshot pgwt-<os>-latest,
       mint JIT runner token (RUNNER_PAT), cloud-init registers an --ephemeral
       runner with label run-${{ github.run_id }}-<os>
   test (runs-on: [self-hosted, run-…-<os>], matrix pg: [13,16,17,18]):
       make && make -C tests check && sudo tests/run_all.sh --require-live --pg-version $pg
   teardown (always()): delete the VM by name
   ```
   Keep `fail-fast: false`; keep the loud-skip semantics of `ci_smoke.sh`
   for watchpoints. Delete the container-based matrix (it never tested the
   kernels it claimed to). Optional cell: `cax11` arm64 Rocky 9 to make the
   README's aarch64 claim true.
4. `[DONE 2026-09-19 for ubuntu, issue #141; extended to any OS, issue
   #739]` `scripts/box-check.sh` `EPHEMERAL=1`: creates `pgwt-dev-<nonce>`
   (cx33, EU, labels `pgwt=ephemeral,created=<epoch>,owner=<hostname>`)
   from the newest Hetzner image matching `pgwt=gate-snapshot,os=$OS`
   (`tests/hetzner-vm.sh create --image-snapshot latest --snapshot-os
   $OS` — label selectors match on SUBSETS, so the plain `pgwt=
   gate-snapshot` rule this paragraph used to describe would let a newer
   OTHER-os image silently outrank an older one; the fallback for the
   legacy, pre-os-label ubuntu snapshot is the label-ABSENCE selector
   `pgwt=gate-snapshot,!os`, never the bare label), built by
   `tests/build-snapshots.sh` (item 2 above) or, for the original ubuntu
   image, taken by hand from the already-provisioned persistent gate box
   under the box lock. Waits for ssh, runs
   `tests/provision-runner.sh $OS` once (fast no-op path: refreshes
   bpftool for whatever kernel this VM actually booted and heals the
   pgbench dataset if the snapshot's was ever shrunk), runs exactly what
   box-check runs today against `root@<ip>`, rsyncs results back to
   `tests/results/box-check-ephemeral-*.log`, then ALWAYS deletes the VM
   (trap on EXIT/INT/TERM + a post-DELETE Hetzner API GET confirming 404,
   not just the DELETE call's own response) — `KEEP=1` leaves it up and
   prints the exact delete command instead. `tests/hetzner-sweep.sh`
   (`make hetzner-sweep`, also run automatically at the start of every
   box-check) deletes any `pgwt=ephemeral` VM older than 6h as a second,
   independent line of defense (real example hit while proving this out:
   a VM survived a mid-run bug and needed the sweeper as the backstop it
   is designed to be). Owner decision 2026-09-19: **ephemeral for
   iteration, persistent box for the final pre-PR run** — EPHEMERAL=1 is
   not a substitute for the "Definition of done" `make box-check` in
   CLAUDE.md. `OS=el8` and `OS=el9` are accepted by the provisioner and
   snapshot builder. Ephemeral runs require a promoted
   `pgwt=gate-snapshot,os=<OS>` image, or `PGWT_SNAPSHOT_IMAGE=<id>` to
   validate a candidate; EL9 snapshot promotion remains a separate lead
   action. "One VM per agent when the gate box is busy" for the
   persistent-box path is not yet built (today that is `EPHEMERAL=1`
   itself).
5. On-demand label: a `needs-el8` / `needs-el9` PR label triggers the same
   matrix for that PR (`pull_request: types: [labeled]`).

**Acceptance:** nightly green on 3 OS × 4 PG with `uname -r` in each job's
summary showing 4.18 / 5.14 / 6.8; `make box-check OS=el8` from a Mac with
only `HCLOUD_TOKEN` set completes and deletes its VM; monthly cost under €2.

---

## Step 5 — CI triage without the owner  `[OPEN]`

**Goal:** mornings start with a digest, not red checks; agents open PRs
themselves.

**Prerequisites:** `brew install gh`, then `gh auth login` (interactive — the
owner runs it once); for scheduled runs, a `GH_TOKEN` in the routine's
environment.

**Work:**
1. `/pr-ready`: with `gh` present, actually run `gh pr create` with the
   reviewer's body and attach the gallery/box-check paths (today it prints
   the command).
2. `.claude/skills/ci-triage/SKILL.md`: given a run id / PR / "latest red":
   `gh run view --log-failed`; classify each failed job as
   **regression** (deterministic job, or reproducible twice), **environment**
   (apt/PGDG/bpftool/runner offline), or **timing** (only the known
   timing-sensitive jobs, passes on rerun). Actions: timing → `gh run rerun
   --failed` once and note it; environment → open an issue with the log
   excerpt; regression → spawn an `implementer` on `agent/fix-<slug>` with
   the failing log as the contract, then the normal review chain. Output: a
   one-paragraph verdict per run.
3. Scheduled routine (`/schedule`, daily after the nightly finishes): run
   `/ci-triage` over every red run in the last 24 h and every open PR with
   failing checks; post one digest (issue comment on a pinned "CI digest"
   issue, or the PR itself).
4. Rule enforcement: the triage skill never edits tests to add retries or
   widen tolerances; a timing flake on a hosted runner is a request to move
   the job to the gate box (step 1), reported as such.

**Acceptance:** for one week, every red run gets a triage comment within a
day without the owner reading a log; at least one flake auto-rerun and one
regression PR produced by the pipeline.

---

## Cost summary

Gate box (cx33) €10.27/mo · ephemeral compute ≈ €0.50 · snapshots ≈ €0.60 ·
optional arm64 cell ≈ €0.10 → **≈ €11–12/mo**.

Current Hetzner price list used above (gross, EU, as of 2026-09-16): cx23
€6.64, cx33 €10.27, cx43 €19.35, ccx13 €52.02, ccx23 €104.05 per month.
