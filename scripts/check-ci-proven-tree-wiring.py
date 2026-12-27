#!/usr/bin/env python3
"""Static guard for ci.yml's proven-tree wiring (#1007); stdlib only.

The trap: in GitHub Actions a job whose `needs` job failed or was skipped is
itself skipped unless its `if` holds a status function (an `if` without one
carries an implicit success()), and a skipped required job counts as passing
on a pull request. A gate-box job that needs proven_tree without `!cancelled()`
would therefore go green by omission whenever the decision job did not
succeed. This guard refuses unless:
  - both gated job-level `if` strings match exact pins: !cancelled(), a
    negated push-to-master conjunction requiring a successful decision job
    and the correct literal true output, plus changed-files success for smoke;
  - proven_tree itself runs on every event (no job-level if), on hosted
    ubuntu-24.04, has the exact outputs map and decide run block below, no
    continue-on-error or other step referencing GITHUB_OUTPUT, and decide
    has its own timeout-minutes;
  - the step, artifact and log names scripts/ci-proven-tree.py reads still
    exist in the jobs it reads them from;
  - the eleven required check names (branch protection, read 2026-12-26)
    are each produced exactly once.
It scans the workflow's house format (two-space job keys, four-space job
properties) and refuses shapes it cannot read rather than approving them.

Usage: scripts/check-ci-proven-tree-wiring.py [workflow.yml]
"""
import importlib.util
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parent.parent
DECIDER = "proven_tree"
GATED = {"box-tier-ubuntu": "tier_proven", "capture-smoke": "smoke_proven"}
# gh api repos/DmitryNFomin/pg_wait_tracer/branches/master/protection/required_status_checks
# read on 2026-12-26 (strict: true; every check app_id 15368).
REQUIRED = (
    "box-tier-ubuntu", "build-and-unit",
    "capture-smoke (PG 13)", "capture-smoke (PG 16)", "capture-smoke (PG 17)",
    "capture-smoke (PG 18)", "full-check", "protocol-drift",
    "sampled-overhead (PG 17)", "snapshots", "web-ui",
)
EXPECTED_IF = {
    "box-tier-ubuntu": "${{ !cancelled() && !(github.event_name == 'push' && github.ref == 'refs/heads/master' && needs.proven_tree.result == 'success' && needs.proven_tree.outputs.tier_proven == 'true') }}",
    "capture-smoke": "${{ !cancelled() && needs.changed_files.result == 'success' && !(github.event_name == 'push' && github.ref == 'refs/heads/master' && needs.proven_tree.result == 'success' && needs.proven_tree.outputs.smoke_proven == 'true') }}",
}
EXPECTED_OUTPUTS = """    outputs:
      tier_proven: ${{ steps.decide.outputs.tier_proven }}
      smoke_proven: ${{ steps.decide.outputs.smoke_proven }}
"""
EXPECTED_RUN = """        run: |
          set -euo pipefail
          TREE=$(git rev-parse 'HEAD^{tree}')
          python3 scripts/ci-proven-tree.py \\
            --repo "$GITHUB_REPOSITORY" --sha "$GITHUB_SHA" --tree "$TREE" \\
            --event "$GITHUB_EVENT_NAME" --ref "$GITHUB_REF" \\
            --github-output "$GITHUB_OUTPUT" --summary "$GITHUB_STEP_SUMMARY"
"""


class Refusal(ValueError):
    pass


def need(cond, reason):
    if not cond:
        raise Refusal(reason)


def jobs_of(workflow):
    sections = workflow.split("\njobs:\n")
    need(len(sections) == 2, "workflow must have one top-level jobs mapping")
    body = sections[1]
    heads = list(re.finditer(r"(?m)^  ([\w-]+):[ \t]*$", body))
    need(heads, "no jobs found")
    jobs = {}
    for i, head in enumerate(heads):
        end = heads[i + 1].start() if i + 1 < len(heads) else len(body)
        need(head[1] not in jobs, f"job {head[1]} defined twice")
        jobs[head[1]] = body[head.end():end]
    return jobs


def prop(job_text, key, job):
    hits = re.findall(rf"(?m)^    {key}:(.*)$", job_text)
    need(len(hits) <= 1, f"{job}: {key} appears {len(hits)} times")
    if not hits:
        return None
    value = hits[0].split(" #", 1)[0].strip() if not hits[0].strip().startswith("${{") else hits[0].strip()
    need(value, f"{job}: {key} has no inline value (block form is not inspected)")
    return value


def needs_of(job_text, job):
    value = prop(job_text, "needs", job)
    if value is None:
        return []
    if value.startswith("["):
        need(value.endswith("]"), f"{job}: unreadable needs {value!r}")
        return [v.strip() for v in value[1:-1].split(",") if v.strip()]
    need(re.fullmatch(r"[\w-]+", value), f"{job}: unreadable needs {value!r}")
    return [value]


def block(text, key, indent, where):
    """Read one house-format property through the next sibling property."""
    hits = list(re.finditer(rf"(?m)^{' ' * indent}{re.escape(key)}:[^\n]*\n", text))
    need(len(hits) == 1, f"{where}: expected exactly one {key} property")
    start = hits[0].start()
    end = re.search(rf"(?m)^{' ' * indent}\S", text[hits[0].end():])
    stop = hits[0].end() + end.start() if end else len(text)
    return text[start:stop].rstrip("\n") + "\n"


def produced_names(jobs):
    names = []
    for job, text in jobs.items():
        name = prop(text, "name", job) or job
        if "${{" in name:
            need(name == "capture-smoke (PG ${{ matrix.pg }})", f"{job}: unexpected expression in name {name!r}")
            pgs = re.findall(r"(?m)^        pg: \[([0-9, ]+)\]$", text)
            need(len(pgs) == 1, f"{job}: matrix pg list not found")
            names += [f"capture-smoke (PG {pg.strip()})" for pg in pgs[0].split(",")]
        else:
            names.append(name)
    return names


def load_decider_constants():
    path = ROOT / "scripts/ci-proven-tree.py"
    spec = importlib.util.spec_from_file_location("ci_proven_tree", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def validate(workflow, decider):
    jobs = jobs_of(workflow)
    need(DECIDER in jobs, f"{DECIDER} job missing")

    # The decision job: every event, hosted, bounded step, both outputs.
    dtext = jobs[DECIDER]
    need(prop(dtext, "if", DECIDER) is None, f"{DECIDER} must run on every event (no job-level if)")
    need(prop(dtext, "runs-on", DECIDER) == "ubuntu-24.04", f"{DECIDER} must run on hosted ubuntu-24.04")
    need("continue-on-error" not in dtext, f"{DECIDER} must not use continue-on-error")
    need(block(dtext, "outputs", 4, DECIDER) == EXPECTED_OUTPUTS,
         f"{DECIDER}: outputs map differs from exact pin")
    steps = re.split(r"(?m)^      - ", dtext)[1:]
    deciding = [s for s in steps if re.search(r"(?m)^        id: decide$", s)]
    need(len(deciding) == 1, f"{DECIDER}: expected exactly one step with id decide")
    step = deciding[0]
    need(re.search(r"(?m)^        timeout-minutes: \d+$", step), f"{DECIDER}: step decide has no timeout-minutes")
    need(block(step, "run", 8, f"{DECIDER}: decide") == EXPECTED_RUN,
         f"{DECIDER}: decide run block differs from exact pin")
    need(all("GITHUB_OUTPUT" not in s for s in steps if s is not step),
         f"{DECIDER}: another step references GITHUB_OUTPUT")

    # Every job that needs the decision job, and nothing else, is gated.
    gated = {job for job, text in jobs.items() if DECIDER in needs_of(text, job)}
    need(gated == set(GATED), f"jobs needing {DECIDER} are {sorted(gated)}, expected {sorted(GATED)}")
    for job in GATED:
        cond = prop(jobs[job], "if", job)
        need(cond == EXPECTED_IF[job], f"{job}: job-level if differs from exact pin")
    refs = re.findall(r"needs\.proven_tree\.outputs\.\w+", workflow)
    need(len(refs) == len(GATED),
         f"{len(refs)} references to needs.proven_tree.outputs ({len(GATED)} expected)")

    # What the decision script reads must still exist where it reads it.
    tier = jobs["box-tier-ubuntu"]
    need(f"      - name: {decider.TIER_STEP}\n" in tier, f"box-tier-ubuntu lacks step {decider.TIER_STEP!r}")
    need("name: box-tier-ubuntu-${{ github.run_id }}-${{ github.run_attempt }}\n" in tier,
         "box-tier-ubuntu artifact name changed; scripts/ci-proven-tree.py reads it")
    need("PGWT_CI_CELL: ${{ github.run_id }}-${{ github.run_attempt }}-box-tier-ubuntu\n" in tier
         and "${{ env.PGWT_CI_CELL }}-run-all.log" in tier,
         "box-tier-ubuntu log name changed; scripts/ci-proven-tree.py reads it")
    need(f"      - name: {decider.SMOKE_STEP}\n" in jobs["capture-smoke"],
         f"capture-smoke lacks step {decider.SMOKE_STEP!r}")
    need(decider.WORKFLOW_PATH == ".github/workflows/ci.yml", "decider reads another workflow")

    names = produced_names(jobs)
    for name in REQUIRED:
        need(names.count(name) == 1, f"required check {name!r} produced {names.count(name)} times")
    need(sorted(f"capture-smoke (PG {pg})" for pg in decider.SMOKE_PGS)
         == sorted(n for n in names if n.startswith("capture-smoke")),
         "capture-smoke matrix differs from the cells scripts/ci-proven-tree.py requires")


def main():
    path = Path(sys.argv[1]) if len(sys.argv) == 2 else ROOT / ".github/workflows/ci.yml"
    try:
        validate(path.read_text(), load_decider_constants())
    except (OSError, ValueError) as exc:
        print(f"REFUSE: CI proven-tree wiring: {exc}", file=sys.stderr)
        return 1
    print("CI proven-tree wiring guard: OK (2 gated jobs, !cancelled(), negated push-to-master "
          "conjunctions, 11 required names)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
