#!/usr/bin/env python3
"""Decide whether a master commit's tree was already proven on its pull request.

Owner decision of 2026-12-26 on #1007: master's push run skips the gate-box
work its pull request run already proved for the same tree, fail-closed.
`.github/workflows/ci.yml` job `proven_tree` runs this; `box-tier-ubuntu`
skips on `tier_proven=true`, each `capture-smoke` cell on `smoke_proven=true`.

Usage:
  scripts/ci-proven-tree.py --repo OWNER/NAME --sha COMMIT --tree TREE
      [--event EVENT --ref REF] [--github-output FILE] [--summary FILE]

Prints one `reason:` line per decision and finally `tier_proven=<bool>` and
`smoke_proven=<bool>`; with --github-output it appends both in ONE write at
the very end. Exit 0 with both false is the normal "not proven" answer. A
crash exits non-zero and writes no output, which the workflow treats as
"run". Reads GitHub only through `gh api` (read-only); stdlib only.

tier_proven holds only if ALL of these were positively read:
  1. exactly one merged pull request has SHA as its merge commit, its base is
     master in this repository and merged_at is set;
  2. among the runs whose head_sha is that pull request's final head.sha,
     exactly one has event pull_request, path .github/workflows/ci.yml and
     head_repository this repository (any conclusion counts); it is attempt
     1; its jobs (per_page=100, total_count not above the page) hold exactly
     one box-tier-ubuntu job, conclusion success, labels exactly
     self-hosted + gate-box, attempt 1;
  3. that job's single-lock step concluded success;
  4. the run's box-tier-ubuntu-<run>-1 artifact (exactly one, not expired)
     holds the run-all log, and that log has exactly one
     `box-check: commit=` line, of the form
     `^box-check: commit=<40 hex> tree-hash=<TREE> built-from=<TREE>$`;
     exactly one `Executed:` line, with `failed 0` and `refused 0` as its only
     failed/refused counts; exactly one `Live UI smoke:` line, and it is
     `Live UI smoke: overall=PASS`. The log's commit= is the merge ref's sha
     and is never compared.
smoke_proven additionally needs capture-smoke (PG 13/16/17/18) each exactly
once in that run, labels self-hosted + gate-box, attempt 1, conclusion
success, single-lock step success, and no other capture-smoke job.
"""
import argparse
import io
import json
import re
import subprocess
import sys
import zipfile

WORKFLOW_PATH = ".github/workflows/ci.yml"
BASE_REF = "master"
TIER_JOB = "box-tier-ubuntu"
TIER_STEP = "Build and run full box tier (single lock hold)"
SMOKE_PGS = (13, 16, 17, 18)
SMOKE_JOB = "capture-smoke (PG {pg})"
SMOKE_STEP = ("Resolve gate-box PostgreSQL port + bpftool, build, and run "
              "capture smoke (single lock hold)")
GATE_LABELS = frozenset({"self-hosted", "gate-box"})
PAGE = 100
CALL_TIMEOUT = 120          # seconds per gh call; the workflow step has its own bound
MAX_LOG_BYTES = 256 << 20   # refuse a log bigger than this rather than read it

HEX40 = re.compile(r"[0-9a-f]{40}")
REPO_RE = re.compile(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+")


class NotProven(Exception):
    """A condition was not positively read; the reason is the message."""


class GhFetch:
    """The only network boundary: `gh api` with a per-call timeout.

    `runner` stands in for subprocess.run; the offline table test
    (tests/test_ci_proven_tree.py) injects recorded responses and transport
    failures there, so every parse below runs on the real code path.
    """

    def __init__(self, runner=subprocess.run):
        self.runner = runner

    def _call(self, path):
        cmd = ["gh", "api", "-H", "Accept: application/vnd.github+json", path]
        try:
            done = self.runner(cmd, capture_output=True, timeout=CALL_TIMEOUT)
        except subprocess.TimeoutExpired:
            raise NotProven(f"API timeout after {CALL_TIMEOUT}s: {path}")
        except OSError as exc:
            raise NotProven(f"API error: cannot run gh: {exc}")
        if done.returncode != 0:
            err = done.stderr.decode("utf-8", "replace").strip().splitlines()
            raise NotProven(f"API error: gh exited {done.returncode} for {path}: "
                            f"{err[-1] if err else ''}")
        return done.stdout

    def json(self, path):
        raw = self._call(path)
        try:
            return json.loads(raw)
        except ValueError as exc:
            raise NotProven(f"malformed JSON from {path}: {exc}")

    def bytes(self, path):
        return self._call(path)


def need(cond, reason):
    if not cond:
        raise NotProven(reason)


def as_dict(value, what):
    need(isinstance(value, dict), f"unexpected shape: {what} is not an object")
    return value


def as_list(value, what):
    need(isinstance(value, list), f"unexpected shape: {what} is not a list")
    return value


def full_page(payload, key, what):
    """A listing must be complete: total_count present and not above the page."""
    payload = as_dict(payload, what)
    items = as_list(payload.get(key), f"{what}.{key}")
    total = payload.get("total_count")
    need(isinstance(total, int) and not isinstance(total, bool),
         f"unexpected shape: {what}.total_count missing")
    need(total <= len(items), f"{what}: total_count {total} exceeds the {len(items)} read")
    return items


def find_pull_request(fetch, repo, sha):
    pulls = as_list(fetch.json(f"repos/{repo}/commits/{sha}/pulls?per_page={PAGE}"),
                    "commit pulls")
    need(len(pulls) < PAGE, "commit pulls: a full page; cannot see every candidate")
    hits = [as_dict(p, "pull request") for p in pulls
            if isinstance(p, dict) and p.get("merge_commit_sha") == sha]
    need(hits, f"no pull request has {sha} as its merge commit (direct push?)")
    need(len(hits) == 1, f"{len(hits)} pull requests have {sha} as their merge commit")
    pr = hits[0]
    need(pr.get("merged_at"), f"pull request #{pr.get('number')}: merged_at is not set")
    base = as_dict(pr.get("base"), "pull request base")
    need(base.get("ref") == BASE_REF,
         f"pull request #{pr.get('number')}: base is {base.get('ref')!r}, not {BASE_REF}")
    need(as_dict(base.get("repo"), "base repo").get("full_name") == repo,
         f"pull request #{pr.get('number')}: base repository is not {repo}")
    head_sha = as_dict(pr.get("head"), "pull request head").get("sha")
    need(isinstance(head_sha, str) and HEX40.fullmatch(head_sha),
         f"pull request #{pr.get('number')}: no head sha")
    return pr.get("number"), head_sha


def find_run(fetch, repo, head_sha):
    runs = full_page(fetch.json(f"repos/{repo}/actions/runs?head_sha={head_sha}&per_page={PAGE}"),
                     "workflow_runs", "runs")
    ours = []
    for run in runs:
        run = as_dict(run, "run")
        head_repo = run.get("head_repository") or {}
        if (run.get("head_sha") == head_sha and run.get("event") == "pull_request"
                and run.get("path") == WORKFLOW_PATH
                and isinstance(head_repo, dict) and head_repo.get("full_name") == repo):
            ours.append(run)
    need(len(ours) == 1, f"{len(ours)} pull_request runs of {WORKFLOW_PATH} on head "
                         f"{head_sha} (need exactly 1)")
    run = ours[0]
    run_id = run.get("id")
    need(isinstance(run_id, int) and not isinstance(run_id, bool),
         "unexpected shape: run id")
    need(run.get("run_attempt") == 1,
         f"run {run_id} is attempt {run.get('run_attempt')!r}, not 1 (re-run)")
    need(run.get("status") == "completed", f"run {run_id} is not completed")
    return run_id


def one_gate_job(jobs, name, step_name, run_id):
    hits = [j for j in jobs if j.get("name") == name]
    need(len(hits) == 1, f"run {run_id}: job {name!r} appears {len(hits)} times")
    job = hits[0]
    need(job.get("run_attempt") == 1, f"run {run_id}: {name} is attempt "
                                      f"{job.get('run_attempt')!r}, not 1")
    need(job.get("conclusion") == "success",
         f"run {run_id}: {name} concluded {job.get('conclusion')!r}")
    labels = as_list(job.get("labels"), f"{name} labels")
    need(frozenset(labels) == GATE_LABELS and len(labels) == len(GATE_LABELS),
         f"run {run_id}: {name} ran on labels {labels} (not the gate box)")
    steps = [s for s in as_list(job.get("steps"), f"{name} steps")
             if isinstance(s, dict) and s.get("name") == step_name]
    need(len(steps) == 1, f"run {run_id}: {name} has {len(steps)} steps named {step_name!r}")
    need(steps[0].get("conclusion") == "success",
         f"run {run_id}: {name} step {step_name!r} concluded {steps[0].get('conclusion')!r}")


def read_log(fetch, repo, run_id):
    name = f"{TIER_JOB}-{run_id}-1"
    arts = full_page(fetch.json(f"repos/{repo}/actions/runs/{run_id}/artifacts?per_page={PAGE}"),
                     "artifacts", "artifacts")
    hits = [as_dict(a, "artifact") for a in arts if isinstance(a, dict) and a.get("name") == name]
    need(len(hits) == 1, f"run {run_id}: {len(hits)} artifacts named {name}")
    art = hits[0]
    need(art.get("expired") is False, f"artifact {name} is expired")
    art_id = art.get("id")
    need(isinstance(art_id, int) and not isinstance(art_id, bool), "unexpected shape: artifact id")
    blob = fetch.bytes(f"repos/{repo}/actions/artifacts/{art_id}/zip")
    member = f"{run_id}-1-{TIER_JOB}-run-all.log"
    try:
        with zipfile.ZipFile(io.BytesIO(blob)) as archive:
            infos = [i for i in archive.infolist() if i.filename.rsplit("/", 1)[-1] == member]
            need(len(infos) == 1, f"artifact {name}: {len(infos)} members named {member}")
            need(infos[0].file_size <= MAX_LOG_BYTES, f"artifact {name}: log too large")
            data = archive.read(infos[0])
    except zipfile.BadZipFile as exc:
        raise NotProven(f"artifact {name}: not a zip archive: {exc}")
    return data.decode("utf-8", "replace")


def check_log(log, tree, run_id):
    lines = log.splitlines()
    marks = [ln for ln in lines if "box-check: commit=" in ln]
    need(len(marks) == 1, f"run {run_id} log: {len(marks)} 'box-check: commit=' lines")
    m = re.fullmatch(r"box-check: commit=[0-9a-f]{40} tree-hash=([0-9a-f]{40}) "
                     r"built-from=([0-9a-f]{40})", marks[0])
    need(m, f"run {run_id} log: malformed box-check line: {marks[0][:160]!r}")
    need(m.group(1) == tree and m.group(2) == tree,
         f"run {run_id} log: tested tree-hash={m.group(1)} built-from={m.group(2)}, not {tree}")
    executed = [ln for ln in lines if re.match(r"\s*Executed:", ln)]
    need(len(executed) == 1, f"run {run_id} log: {len(executed)} 'Executed:' lines")
    failed = re.findall(r"\bfailed (\d+)", executed[0])
    refused = re.findall(r"\brefused (\d+)", executed[0])
    need(failed == ["0"] and refused == ["0"],
         f"run {run_id} log: summary is not 'failed 0' and 'refused 0': {executed[0].strip()!r}")
    live = [ln for ln in lines if "Live UI smoke:" in ln]
    need(len(live) == 1, f"run {run_id} log: {len(live)} 'Live UI smoke:' lines")
    need(re.fullmatch(r"\s*Live UI smoke: overall=PASS\s*", live[0]),
         f"run {run_id} log: {live[0].strip()!r}")


def decide(fetch, repo, sha, tree, event=None, ref=None):
    """Return (tier_proven, smoke_proven, reasons). Never raises NotProven."""
    reasons = []
    try:
        need(event in (None, "push"), f"event is {event}, not push: nothing to skip")
        need(ref in (None, f"refs/heads/{BASE_REF}"), f"ref is {ref}, not refs/heads/{BASE_REF}")
        need(isinstance(repo, str) and REPO_RE.fullmatch(repo), f"bad repository {repo!r}")
        need(isinstance(sha, str) and HEX40.fullmatch(sha), f"bad commit sha {sha!r}")
        need(isinstance(tree, str) and HEX40.fullmatch(tree), f"bad tree hash {tree!r}")
        number, head_sha = find_pull_request(fetch, repo, sha)
        run_id = find_run(fetch, repo, head_sha)
        jobs = [as_dict(j, "job") for j in full_page(
            fetch.json(f"repos/{repo}/actions/runs/{run_id}/jobs?per_page={PAGE}&filter=all"),
            "jobs", "jobs")]
        one_gate_job(jobs, TIER_JOB, TIER_STEP, run_id)
        check_log(read_log(fetch, repo, run_id), tree, run_id)
    except NotProven as exc:
        return False, False, [f"tier not proven: {exc}", "smoke not proven: tier not proven"]
    except (KeyError, TypeError, AttributeError, IndexError, ValueError) as exc:
        return False, False, [f"tier not proven: unexpected shape: {type(exc).__name__}: {exc}",
                              "smoke not proven: tier not proven"]
    proof = f"pull request #{number}, run {run_id} (attempt 1), tree {tree}"
    reasons.append(f"tier proven: {proof}")
    try:
        names = {SMOKE_JOB.format(pg=pg) for pg in SMOKE_PGS}
        extra = [j.get("name") for j in jobs if str(j.get("name", "")).startswith("capture-smoke")
                 and j.get("name") not in names]
        need(not extra, f"run {run_id}: unexpected capture-smoke jobs {extra}")
        for pg in SMOKE_PGS:
            one_gate_job(jobs, SMOKE_JOB.format(pg=pg), SMOKE_STEP, run_id)
    except NotProven as exc:
        reasons.append(f"smoke not proven: {exc}")
        return True, False, reasons
    except (KeyError, TypeError, AttributeError, IndexError, ValueError) as exc:
        reasons.append(f"smoke not proven: unexpected shape: {type(exc).__name__}: {exc}")
        return True, False, reasons
    reasons.append(f"smoke proven: {proof}")
    return True, True, reasons


def main(argv=None, fetch=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    ap.add_argument("--repo", required=True)
    ap.add_argument("--sha", required=True)
    ap.add_argument("--tree", required=True)
    ap.add_argument("--event")
    ap.add_argument("--ref")
    ap.add_argument("--github-output")
    ap.add_argument("--summary")
    args = ap.parse_args(argv)
    tier, smoke, reasons = decide(fetch or GhFetch(), args.repo, args.sha, args.tree,
                                  args.event, args.ref)
    result = f"tier_proven={'true' if tier else 'false'}\nsmoke_proven={'true' if smoke else 'false'}\n"
    for reason in reasons:
        print(f"reason: {reason}")
    print(result, end="")
    if args.summary:
        skipped = [n for n, ok in ((TIER_JOB, tier), ("capture-smoke (all four cells)", smoke)) if ok]
        text = ["### proven-tree", "", f"commit `{args.sha}`, tree `{args.tree}`", ""]
        text += [f"- {r}" for r in reasons]
        text += ["", "Skipped on this push as proven: " + (", ".join(skipped) if skipped else "nothing")]
        with open(args.summary, "a", encoding="utf-8") as handle:
            handle.write("\n".join(text) + "\n")
    if args.github_output:
        with open(args.github_output, "a", encoding="utf-8") as handle:
            handle.write(result)
    return 0


if __name__ == "__main__":
    sys.exit(main())
