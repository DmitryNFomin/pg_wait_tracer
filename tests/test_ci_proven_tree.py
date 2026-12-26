#!/usr/bin/env python3
"""Offline table test for scripts/ci-proven-tree.py and its wiring guard (#1007).

Fixtures (tests/fixtures/ci_proven_tree/) are trimmed real API responses and a
trimmed real box-tier log for master 5c4526e5 (pull request 1063, run
51941774956, tree 65e12088), recorded 2026-12-26. The log excerpt keeps the
real decoys: pgbench progress lines ending `0 failed`, `N checks, 0 failed`
lines and line 2's `built-from=missing tree-hash=<same tree>`.

Part 1, the table: the proven fixture must print proven; every refusal is ONE
named mutation applied in code to the proven fixture (or a transport failure
injected at the `gh api` boundary) and must print not proven for its own
reason. Part 2, default direction: no fixture, empty responses, truncated
JSON, a failing fetch, a crash (no output written). Part 3, mutants: the
script weakened one must-hold clause at a time must fail the table. Part 4,
the wiring guard passes on ci.yml and refuses each wiring mutant.
No network; stdlib only.
"""
import contextlib
import copy
import importlib.util
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parent.parent
FIX = ROOT / "tests/fixtures/ci_proven_tree"
SCRIPT = ROOT / "scripts/ci-proven-tree.py"
GUARD = ROOT / "scripts/check-ci-proven-tree-wiring.py"
WORKFLOW = ROOT / ".github/workflows/ci.yml"

REPO = "DmitryNFomin/pg_wait_tracer"
SHA = "5c4526e54d18d4b6ed1028ec5f0f0144a39d9f17"
TREE = "65e120880cc66f2ab8cfc1a159da09d0f4c9fced"
HEAD = "c0ce6444d9dbf751f50a5a619607d8a46b91d656"
RUN = 51941774956
ART = 17916515918
OTHER_TREE = "1" * 40


def load_module(name, path, source=None):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    if source is None:
        spec.loader.exec_module(module)
    else:
        exec(compile(source, str(path), "exec"), module.__dict__)
    return module


def read_json(name):
    return json.loads((FIX / name).read_text())


class World:
    """The proven fixture as mutable data; `responses()` renders gh api replies."""

    def __init__(self):
        self.pulls = read_json("pulls.json")
        self.runs = read_json("runs.json")
        self.jobs = read_json("jobs.json")
        self.artifacts = read_json("artifacts.json")
        self.log = (FIX / "run-all.log").read_text()
        self.member = f"_temp/{RUN}-1-box-tier-ubuntu-run-all.log"
        self.overrides = {}   # path -> bytes | ("exit", rc) | "timeout" | "oserror"

    def job(self, name):
        hits = [j for j in self.jobs["jobs"] if j["name"] == name]
        assert len(hits) == 1, name
        return hits[0]

    def step(self, job_name, prefix):
        hits = [s for s in self.job(job_name)["steps"] if s["name"].startswith(prefix)]
        assert len(hits) == 1, (job_name, prefix)
        return hits[0]

    def ci_run(self):
        hits = [r for r in self.runs["workflow_runs"] if r["id"] == RUN]
        assert len(hits) == 1
        return hits[0]

    def zip_bytes(self):
        buffer = io.BytesIO()
        with zipfile.ZipFile(buffer, "w") as archive:
            if self.member:
                archive.writestr(self.member, self.log)
            archive.writestr("pg_wait_tracer/pg_wait_tracer/tests/results/ui_live/summary.json", "{}\n")
        return buffer.getvalue()

    def responses(self):
        r = f"repos/{REPO}"
        out = {
            f"{r}/commits/{SHA}/pulls?per_page=100": json.dumps(self.pulls).encode(),
            f"{r}/actions/runs?head_sha={HEAD}&per_page=100": json.dumps(self.runs).encode(),
            f"{r}/actions/runs/{RUN}/jobs?per_page=100&filter=all": json.dumps(self.jobs).encode(),
            f"{r}/actions/runs/{RUN}/artifacts?per_page=100": json.dumps(self.artifacts).encode(),
            f"{r}/actions/artifacts/{ART}/zip": self.zip_bytes(),
        }
        out.update(self.overrides)
        return out


def fake_runner(responses, calls):
    def run(cmd, capture_output, timeout):
        assert cmd[:2] == ["gh", "api"] and capture_output and timeout > 0
        path = cmd[-1]
        calls.append(path)
        reply = responses.get(path, ("exit", 1))
        if reply == "timeout":
            raise subprocess.TimeoutExpired(cmd, timeout)
        if reply == "oserror":
            raise FileNotFoundError("gh")
        if isinstance(reply, tuple):
            return subprocess.CompletedProcess(cmd, reply[1], b"", b"gh: HTTP 404: Not Found\n")
        return subprocess.CompletedProcess(cmd, 0, reply, b"")
    return run


def decide(module, world, event="push", ref="refs/heads/master", tree=TREE, sha=SHA, responses=None):
    calls = []
    fetch = module.GhFetch(runner=fake_runner(world.responses() if responses is None else responses, calls))
    tier, smoke, reasons = module.decide(fetch, REPO, sha, tree, event, ref)
    return tier, smoke, reasons, calls


# ── mutations of the proven fixture: (name, mutate(world), expect (tier, smoke), reason fragment) ──

def m(fn):
    return fn


def dup_pr(w):
    w.pulls.append(dict(copy.deepcopy(w.pulls[0]), number=99999))


def dup_run(w, **changes):
    extra = dict(copy.deepcopy(w.ci_run()), id=RUN + 1, **changes)
    w.runs["workflow_runs"].append(extra)
    w.runs["total_count"] += 1


def set_run(w, **changes):
    w.ci_run().update(changes)


def drop_job(w, name):
    w.jobs["jobs"] = [j for j in w.jobs["jobs"] if j["name"] != name]
    w.jobs["total_count"] -= 1


def add_job(w, name, like):
    w.jobs["jobs"].append(dict(copy.deepcopy(w.job(like)), name=name, id=1))
    w.jobs["total_count"] += 1


def log_sub(w, old, new):
    assert w.log.count(old) == 1, old
    w.log = w.log.replace(old, new)


BOX = f"box-check: commit=9e7ed689108f665c940e04386074bd5656476e6c tree-hash={TREE} built-from={TREE}"
EXECUTED = "  Executed: 248 (passed 247, failed 0, refused 0, known-failing 1 (1 xpass)), skipped 5, excluded 3, total 256"
LIVE = "  Live UI smoke: overall=PASS"
TIER_STEP = "Build and run full box tier"
SMOKE_STEP = "Resolve gate-box PostgreSQL port + bpftool, build, and run capture"
R = f"repos/{REPO}"

TT, TF, FF = (True, True), (True, False), (False, False)

CASES = [
    ("proven (A1c: PR 1063, run 51941774956)", lambda w: None, TT, "smoke proven"),
    # condition 1: the pull request
    ("direct push: no pull request", lambda w: w.pulls.clear(), FF, "no pull request has"),
    ("two pull requests with this merge commit", dup_pr, FF, "2 pull requests have"),
    ("merged_at null", lambda w: w.pulls[0].update(merged_at=None), FF, "merged_at is not set"),
    ("base is not master", lambda w: w.pulls[0]["base"].update(ref="release"), FF, "not master"),
    ("base repository is another", lambda w: w.pulls[0]["base"]["repo"].update(full_name="x/y"), FF,
     "base repository is not"),
    ("commit pulls is a full page", lambda w: w.pulls.extend(copy.deepcopy(w.pulls[0]) for _ in range(99)), FF,
     "a full page"),
    ("pulls reply is an object, not a list", lambda w: w.overrides.update(
        {f"{R}/commits/{SHA}/pulls?per_page=100": b"{}"}), FF, "commit pulls is not a list"),
    # condition 2: the run
    ("second pull_request run on the head (cancelled)", lambda w: dup_run(w, conclusion="cancelled"), FF,
     "2 pull_request runs"),
    ("run event workflow_dispatch on the same head", lambda w: set_run(w, event="workflow_dispatch"), FF,
     "0 pull_request runs"),
    ("run from a fork head repository", lambda w: set_run(w, head_repository={"full_name": "fork/pg_wait_tracer"}),
     FF, "0 pull_request runs"),
    ("run of another workflow file", lambda w: set_run(w, path=".github/workflows/nightly.yml"), FF,
     "0 pull_request runs"),
    ("run re-run: attempt 2", lambda w: set_run(w, run_attempt=2), FF, "attempt 2, not 1"),
    ("run not completed", lambda w: set_run(w, status="in_progress"), FF, "is not completed"),
    ("runs total_count above the page", lambda w: w.runs.update(total_count=101), FF, "exceeds"),
    ("jobs total_count above the page", lambda w: w.jobs.update(total_count=w.jobs["total_count"] + 1), FF,
     "jobs: total_count"),
    ("box-tier-ubuntu on a hosted runner", lambda w: w.job("box-tier-ubuntu").update(labels=["ubuntu-24.04"]),
     FF, "not the gate box"),
    ("box-tier-ubuntu failed", lambda w: w.job("box-tier-ubuntu").update(conclusion="failure"), FF,
     "concluded 'failure'"),
    ("box-tier-ubuntu cancelled", lambda w: w.job("box-tier-ubuntu").update(conclusion="cancelled"), FF,
     "concluded 'cancelled'"),
    ("box-tier-ubuntu missing", lambda w: drop_job(w, "box-tier-ubuntu"), FF, "appears 0 times"),
    ("box-tier-ubuntu twice", lambda w: add_job(w, "box-tier-ubuntu", "box-tier-ubuntu"), FF, "appears 2 times"),
    ("box-tier-ubuntu job attempt 2", lambda w: w.job("box-tier-ubuntu").update(run_attempt=2), FF,
     "attempt 2, not 1"),
    # condition 3: the step, not the job
    ("tier job success but single-lock step skipped",
     lambda w: w.step("box-tier-ubuntu", TIER_STEP).update(conclusion="skipped"), FF, "concluded 'skipped'"),
    # condition 4: the artifact and its log
    ("artifact missing", lambda w: w.artifacts.update(artifacts=[a for a in w.artifacts["artifacts"]
                                                                 if not a["name"].startswith("box-tier-ubuntu")],
                                                      total_count=w.artifacts["total_count"] - 1),
     FF, "0 artifacts named"),
    ("artifact expired", lambda w: [a.update(expired=True) for a in w.artifacts["artifacts"]], FF, "is expired"),
    ("log member missing from the zip", lambda w: setattr(w, "member", None), FF, "0 members named"),
    ("log tree-hash differs", lambda w: log_sub(w, BOX, BOX.replace(f"tree-hash={TREE}", f"tree-hash={OTHER_TREE}")),
     FF, "tested tree-hash="),
    ("log built-from=missing on the box-check line",
     lambda w: log_sub(w, BOX, BOX.replace(f"built-from={TREE}", "built-from=missing")), FF, "malformed box-check"),
    ("log box-check line absent (only the built-from=missing decoy left)", lambda w: log_sub(w, BOX + "\n", ""), FF,
     "0 'box-check: commit=' lines"),
    ("log box-check line twice", lambda w: log_sub(w, BOX, BOX + "\n" + BOX), FF, "2 'box-check: commit=' lines"),
    ("given tree differs from the log", lambda w: None, FF, "tested tree-hash="),  # run with tree=OTHER_TREE
    ("Executed: failed 1 (pgbench '0 failed' lines remain)",
     lambda w: log_sub(w, EXECUTED, EXECUTED.replace("failed 0", "failed 1")), FF, "not 'failed 0'"),
    ("Executed: refused 1", lambda w: log_sub(w, EXECUTED, EXECUTED.replace("refused 0", "refused 1")), FF,
     "not 'failed 0'"),
    ("Executed: line absent", lambda w: log_sub(w, EXECUTED + "\n", ""), FF, "0 'Executed:' lines"),
    ("Executed: line twice", lambda w: log_sub(w, EXECUTED, EXECUTED + "\n" + EXECUTED), FF, "2 'Executed:' lines"),
    ("Live UI smoke line absent", lambda w: log_sub(w, LIVE + "\n", ""), FF, "0 'Live UI smoke:' lines"),
    ("Live UI smoke overall=FAIL", lambda w: log_sub(w, LIVE, LIVE.replace("PASS", "FAIL")), FF, "overall=FAIL"),
    ("Live UI smoke line twice", lambda w: log_sub(w, LIVE, LIVE + "\n" + LIVE), FF, "2 'Live UI smoke:' lines"),
    # smoke_proven
    ("smoke cell PG 16 missing", lambda w: drop_job(w, "capture-smoke (PG 16)"), TF, "appears 0 times"),
    ("smoke cell PG 13 twice", lambda w: add_job(w, "capture-smoke (PG 13)", "capture-smoke (PG 13)"), TF,
     "appears 2 times"),
    ("extra smoke cell PG 19", lambda w: add_job(w, "capture-smoke (PG 19)", "capture-smoke (PG 18)"), TF,
     "unexpected capture-smoke jobs"),
    ("smoke PG 13 job success, single-lock step skipped (narrowed)",
     lambda w: w.step("capture-smoke (PG 13)", SMOKE_STEP).update(conclusion="skipped"), TF, "concluded 'skipped'"),
    ("smoke PG 17 on a hosted runner", lambda w: w.job("capture-smoke (PG 17)").update(labels=["ubuntu-24.04"]),
     TF, "not the gate box"),
    ("smoke PG 18 failed", lambda w: w.job("capture-smoke (PG 18)").update(conclusion="failure"), TF,
     "concluded 'failure'"),
    # transport, injected at the gh api boundary
    ("API error on pulls", lambda w: w.overrides.update({f"{R}/commits/{SHA}/pulls?per_page=100": ("exit", 1)}),
     FF, "API error: gh exited 1"),
    ("timeout on runs", lambda w: w.overrides.update({f"{R}/actions/runs?head_sha={HEAD}&per_page=100": "timeout"}),
     FF, "API timeout"),
    ("gh missing", lambda w: w.overrides.update({f"{R}/commits/{SHA}/pulls?per_page=100": "oserror"}), FF,
     "cannot run gh"),
    ("malformed JSON on jobs", lambda w: w.overrides.update(
        {f"{R}/actions/runs/{RUN}/jobs?per_page=100&filter=all": json.dumps(w.jobs).encode()[:-40]}),
     FF, "malformed JSON"),
    ("artifact download fails (expired upstream)", lambda w: w.overrides.update(
        {f"{R}/actions/artifacts/{ART}/zip": ("exit", 1)}), FF, "API error"),
    ("artifact download is not a zip", lambda w: w.overrides.update(
        {f"{R}/actions/artifacts/{ART}/zip": b"<html>expired</html>"}), FF, "not a zip archive"),
    # off-push events: no API call at all
    ("event pull_request", lambda w: None, FF, "event is pull_request"),
    ("ref not master", lambda w: None, FF, "ref is refs/heads/other"),
]
SPECIAL = {
    "given tree differs from the log": {"tree": OTHER_TREE},
    "event pull_request": {"event": "pull_request", "ref": "refs/pull/1/merge"},
    "ref not master": {"ref": "refs/heads/other"},
}


def run_table(module, verbose, wrong_verdicts=None):
    """Return failure lines; with `wrong_verdicts`, also collect the names of
    cases whose (tier, smoke) verdict itself is wrong (what kills a mutant)."""
    failures = []
    for name, mutate, expect, fragment in CASES:
        world = World()
        mutate(world)
        try:
            tier, smoke, reasons, calls = decide(module, world, **SPECIAL.get(name, {}))
        except Exception as exc:   # a crash is a table failure, never a pass
            failures.append(f"{name}: crashed {type(exc).__name__}: {exc}")
            continue
        text = " | ".join(reasons)
        if (tier, smoke) != expect and wrong_verdicts is not None:
            wrong_verdicts.append(name)
        ok = (tier, smoke) == expect and fragment in text
        if name.startswith("event ") or name.startswith("ref "):
            ok = ok and calls == []
        if not ok:
            failures.append(f"{name}: got tier={tier} smoke={smoke} ({text}); want {expect} with {fragment!r}")
        elif verbose:
            verdict = "PROVEN" if expect == TT else ("RED smoke only" if expect == TF else "RED")
            print(f"  ok  {verdict:15} {name}: {reasons[-1] if expect == TF else reasons[0]}")
    return failures


def default_direction(module):
    """No fixture, empty replies, truncated JSON, failing fetch: never proven."""
    failures = []
    paths = list(World().responses())
    variants = {
        "no fixture at all": {},
        "every reply empty": {p: b"" for p in paths},
        "every reply truncated JSON": {p: b'{"total_count": 1, "jo' for p in paths},
        "every fetch fails": {p: ("exit", 2) for p in paths},
        "every fetch times out": {p: "timeout" for p in paths},
    }
    for name, responses in variants.items():
        tier, smoke, reasons, _ = decide(module, World(), responses=responses)
        if tier or smoke:
            failures.append(f"default direction {name}: proven ({reasons})")
        else:
            print(f"  ok  RED             default direction, {name}: {reasons[0]}")
    # main(): one final write of both outputs; a crash writes nothing.
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp) / "out"
        world = World()
        fetch = module.GhFetch(runner=fake_runner(world.responses(), []))
        with contextlib.redirect_stdout(io.StringIO()):
            rc = module.main(["--repo", REPO, "--sha", SHA, "--tree", TREE, "--event", "push",
                              "--ref", "refs/heads/master", "--github-output", str(out)], fetch=fetch)
        if rc != 0 or out.read_text() != "tier_proven=true\nsmoke_proven=true\n":
            failures.append(f"main proven output wrong: rc={rc} {out.read_text()!r}")

        def boom(*_a, **_k):
            raise RuntimeError("injected crash")
        crash = Path(tmp) / "crash"
        try:
            module.main(["--repo", REPO, "--sha", SHA, "--tree", TREE, "--github-output", str(crash)],
                        fetch=module.GhFetch(runner=boom))
            failures.append("crash: main returned instead of raising")
        except RuntimeError:
            pass
        if crash.exists():
            failures.append("crash: outputs were written")
        else:
            print("  ok  RED             default direction, crash: non-zero exit, no output written")
    return failures


# One weakening per must-hold clause: (name, [(old, new), ...]). Each old text
# must occur exactly once in the script, so a mutant cannot go stale silently.
SMOKE_CALL = "one_gate_job(jobs, SMOKE_JOB.format(pg=pg), SMOKE_STEP, run_id)"
STEP_OK = 'need(steps[0].get("conclusion") == "success"'
MUTANTS = [
    ("accept attempt 2", [('need(run.get("run_attempt") == 1,', 'need(run.get("run_attempt") in (1, 2),')]),
    ("accept a hosted runner", [("need(frozenset(labels) == GATE_LABELS and len(labels) == len(GATE_LABELS),",
                                 "need(True,")]),
    ("ignore a tree mismatch", [("need(m.group(1) == tree and m.group(2) == tree,", "need(True,")]),
    ("accept a skipped smoke step", [(STEP_OK, STEP_OK + " or step_name == SMOKE_STEP")]),
    ("accept tier job success with its step not success", [(STEP_OK, STEP_OK + " or step_name == TIER_STEP")]),
    ("accept a run count of 2", [("need(len(ours) == 1,", "need(len(ours) >= 1,")]),
    ("accept event workflow_dispatch on the same head",
     [('run.get("event") == "pull_request"', 'run.get("event") in ("pull_request", "workflow_dispatch")')]),
    ("accept Executed failed 1 while pgbench '0 failed' lines remain",
     [('need(failed == ["0"] and refused == ["0"],', 'need("0 failed" in log,')]),
    ("accept built-from=missing", [(r'r"built-from=([0-9a-f]{40})"', r'r"built-from=([0-9a-f]{40}|missing)"'),
                                   ("m.group(2) == tree,", 'm.group(2) in (tree, "missing"),')]),
    ("accept an absent Live UI smoke line",
     [("need(len(live) == 1, f\"run {run_id} log: {len(live)} 'Live UI smoke:' lines\")",
       'need(len(live) <= 1, "x")'),
      # The message is replaced too: an eager live[0] in it would raise and
      # hide the weakening behind an "unexpected shape" refusal.
      ('need(re.fullmatch(r"\\s*Live UI smoke: overall=PASS\\s*", live[0]),\n'
       '         f"run {run_id} log: {live[0].strip()!r}")',
       'need(not live or re.fullmatch(r"\\s*Live UI smoke: overall=PASS\\s*", live[0]), "x")')]),
    ("accept merged_at null", [('need(pr.get("merged_at"),', "need(True,")]),
    ("accept a missing smoke cell", [(SMOKE_CALL, "if any(j.get('name') == SMOKE_JOB.format(pg=pg) for j in jobs): "
                                                  + SMOKE_CALL)]),
    ("accept total_count above the page", [("need(total <= len(items),", "need(True,")]),
    ("accept two pull requests", [('need(len(hits) == 1, f"{len(hits)} pull requests', 'need(len(hits) >= 1, f"{len(hits)} pull requests')]),
    ("accept a base other than master", [("need(base.get(\"ref\") == BASE_REF,", "need(True,")]),
    ("accept another base repository", [('need(as_dict(base.get("repo"), "base repo").get("full_name") == repo,',
                                         "need(True,")]),
    ("accept a fork head repository", [('head_repo.get("full_name") == repo', "True")]),
    ("accept another workflow file", [("run.get(\"path\") == WORKFLOW_PATH", "True")]),
    ("accept a run not completed", [('need(run.get("status") == "completed",', "need(True,")]),
    ("accept a failed or cancelled job", [('need(job.get("conclusion") == "success",', "need(True,")]),
    ("accept a duplicated job", [('need(len(hits) == 1, f"run {run_id}: job', 'need(len(hits) >= 1, f"run {run_id}: job')]),
    ("accept a job attempt 2", [('need(job.get("run_attempt") == 1,', "need(True,")]),
    ("accept an expired artifact", [('need(art.get("expired") is False,', "need(True,")]),
    ("accept several box-check lines", [("need(len(marks) == 1,", "need(len(marks) >= 1,")]),
    ("accept several Executed lines", [("need(len(executed) == 1,", "need(len(executed) >= 1,")]),
    ("accept refused nonzero", [('failed == ["0"] and refused == ["0"]', 'failed == ["0"]')]),
    ("accept Live UI smoke FAIL", [('overall=PASS\\s*", live[0]', 'overall=\\w+\\s*", live[0]')]),
    ("accept an extra smoke cell", [("need(not extra,", "need(True,")]),
    ("decide off-push events too", [('need(event in (None, "push"),', "need(True,"),
                                    ('need(ref in (None, f"refs/heads/{BASE_REF}"),', "need(True,")]),
]


def run_mutants():
    source = SCRIPT.read_text()
    failures = []
    for name, edits in MUTANTS:
        mutated = source
        for old, new in edits:
            if mutated.count(old) != 1:
                failures.append(f"mutant {name!r}: anchor occurs {mutated.count(old)} times: {old!r}")
                break
            mutated = mutated.replace(old, new)
        else:
            module = load_module(f"mutant_{len(failures)}", SCRIPT, mutated)
            wrong = []
            run_table(module, verbose=False, wrong_verdicts=wrong)
            if wrong:   # killed only by a wrong verdict, never by a reworded reason
                print(f"  ok  KILLED          mutant {name}: wrong verdict on {'; '.join(wrong[:2])}")
            else:
                failures.append(f"mutant {name!r} SURVIVED the table (no verdict changed)")
    return failures


GUARD_MUTANTS = [
    ("box-tier-ubuntu loses !cancelled()", "    if: ${{ !cancelled() && !(github.event_name == 'push' && github.ref == 'refs/heads/master' && needs.proven_tree.outputs.tier_proven",
     "    if: ${{ !(github.event_name == 'push' && github.ref == 'refs/heads/master' && needs.proven_tree.outputs.tier_proven"),
    ("capture-smoke uses always()", "    if: ${{ !cancelled() && needs.changed_files.result", "    if: ${{ always() && !cancelled() && needs.changed_files.result"),
    ("box-tier-ubuntu skip loses the push-to-master conjunction", "!(github.event_name == 'push' && github.ref == 'refs/heads/master' && needs.proven_tree.outputs.tier_proven == 'true')",
     "!(needs.proven_tree.outputs.tier_proven == 'true')"),
    ("capture-smoke skips on != 'false'", "needs.proven_tree.outputs.smoke_proven == 'true'", "needs.proven_tree.outputs.smoke_proven != 'false'"),
    ("capture-smoke conjunction not negated", "&& !(github.event_name == 'push' && github.ref == 'refs/heads/master' && needs.proven_tree.outputs.smoke_proven == 'true')",
     "&& (github.event_name == 'push' && github.ref == 'refs/heads/master' && needs.proven_tree.outputs.smoke_proven == 'true')"),
    ("capture-smoke drops the changed-files requirement", "needs.changed_files.result == 'success' && ", ""),
    ("box-tier-ubuntu has no job-level if", "    if: ${{ !cancelled() && !(github.event_name == 'push' && github.ref == 'refs/heads/master' && needs.proven_tree.outputs.tier_proven == 'true') }}\n", ""),
    ("proven_tree runs on push only", "    name: proven-tree\n", "    name: proven-tree\n    if: ${{ github.event_name == 'push' }}\n"),
    ("decide step has no timeout", "        timeout-minutes: 15\n        env:\n          GH_TOKEN", "        env:\n          GH_TOKEN"),
    ("sampled-overhead needs proven_tree", "    name: sampled-overhead (PG 17)\n    needs: changed_files\n",
     "    name: sampled-overhead (PG 17)\n    needs: [changed_files, proven_tree]\n"),
    ("a required check renamed", "    name: snapshots\n", "    name: snapshots-v2\n"),
    ("smoke step renamed", "      - name: Resolve gate-box PostgreSQL port + bpftool, build, and run capture smoke (single lock hold)\n",
     "      - name: Build and run capture smoke (single lock hold)\n"),
]


def run_guard():
    guard = load_module("ci_proven_tree_wiring", GUARD)
    decider = load_module("ci_proven_tree_for_guard", SCRIPT)
    workflow = WORKFLOW.read_text()
    failures = []
    try:
        guard.validate(workflow, decider)
        print("  ok  PASS            wiring guard on .github/workflows/ci.yml")
    except ValueError as exc:
        failures.append(f"wiring guard refuses the real ci.yml: {exc}")
    for name, old, new in GUARD_MUTANTS:
        if workflow.count(old) != 1:
            failures.append(f"guard mutant {name!r}: anchor occurs {workflow.count(old)} times")
            continue
        try:
            guard.validate(workflow.replace(old, new), decider)
            failures.append(f"guard mutant {name!r} SURVIVED")
        except ValueError as exc:
            print(f"  ok  REFUSED         wiring mutant {name}: {exc}")
    return failures


def main():
    module = load_module("ci_proven_tree", SCRIPT)
    print("table (proven fixture + one named mutation per refusal):")
    failures = run_table(module, verbose=True)
    print("default direction:")
    failures += default_direction(module)
    print("script mutants (each must fail the table):")
    failures += run_mutants()
    print("wiring guard:")
    failures += run_guard()
    for failure in failures:
        print(f"FAIL: {failure}")
    total = len(CASES) + len(MUTANTS) + len(GUARD_MUTANTS) + 1
    print(f"ci-proven-tree: {len(CASES)} table cases, {len(MUTANTS)} script mutants, "
          f"{len(GUARD_MUTANTS)} wiring mutants: {'FAILED' if failures else 'OK'} ({len(failures)} failures)")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
