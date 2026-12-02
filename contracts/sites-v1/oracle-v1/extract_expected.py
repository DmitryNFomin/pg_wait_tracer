#!/usr/bin/env python3
"""Extract agreed r4 JSON objects, or measure the preserved r3 answer history."""

import argparse
import json
from pathlib import Path
import re
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parent


def fail(scenario, evaluation, message):
    raise ValueError(f"{scenario}/{evaluation}: {message}")


def scenario_keys():
    keys = set()
    scenarios = {}
    for path in sorted((ROOT / "scenarios").glob("*.json")):
        graph = json.loads(path.read_text(encoding="utf-8"))
        scenario = graph["id"]
        if scenario in scenarios:
            fail(scenario, "base", "duplicate scenario identity")
        if "variants" in graph:
            names = [variant["name"] for variant in graph["variants"]]
            if not names or "base" in names or len(set(names)) != len(names):
                fail(scenario, "base", "invalid or duplicate variant names")
        else:
            names = ["base"]
        scenarios[scenario] = path
        keys.update(f"{scenario}/{name}" for name in names)
    if not scenarios:
        fail("<scenarios>", "base", "no scenario files")
    return scenarios, keys


def read_answers(path):
    """Recognize headings outside fences and count JSON fences per subsection."""
    answers = {}
    seen_scenarios = set()
    scenario = evaluation = None
    blocks = []
    fence = None
    json_fence = False
    body = []

    def finish():
        if evaluation is None:
            return
        if len(blocks) != 1:
            fail(scenario, evaluation,
                 f"{path.name}: expected exactly one JSON block, found {len(blocks)}")
        key = f"{scenario}/{evaluation}"
        if key in answers:
            fail(scenario, evaluation, f"{path.name}: duplicate evaluation")
        try:
            value = json.loads(blocks[0])
        except ValueError as error:
            fail(scenario, evaluation, f"{path.name}: invalid JSON: {error}")
        if not isinstance(value, dict):
            fail(scenario, evaluation, f"{path.name}: JSON block must be an object")
        answers[key] = value

    for line in path.read_text(encoding="utf-8").splitlines():
        if fence is not None:
            if re.fullmatch(r" {0,3}" + re.escape(fence[0]) +
                            r"{" + str(len(fence)) + r",}\s*", line):
                if json_fence:
                    blocks.append("\n".join(body))
                fence = None
            elif json_fence:
                body.append(line)
            continue
        opening = re.fullmatch(r" {0,3}(`{3,}|~{3,})([^\n]*)", line)
        if opening:
            fence = opening[1]
            json_fence = opening[2].strip().lower() == "json"
            body = []
            if json_fence and evaluation is None:
                fail(scenario or "<unscoped>", "<missing>",
                     f"{path.name}: JSON block outside an evaluation subsection")
            continue
        heading = re.fullmatch(r"##\s+(.+?)\s*", line)
        if heading:
            finish()
            evaluation = None
            blocks = []
            title = heading[1]
            scenario = title if re.fullmatch(r"\d{2}-[a-z0-9-]+", title) else None
            if scenario is not None:
                if scenario in seen_scenarios:
                    fail(scenario, "<missing>", f"{path.name}: duplicate scenario section")
                seen_scenarios.add(scenario)
            continue
        heading = re.fullmatch(r"###\s+(.+?)\s*", line)
        if heading and scenario is not None:
            finish()
            evaluation = heading[1]
            blocks = []
    if fence is not None:
        fail(scenario or "<unscoped>", evaluation or "<missing>",
             f"{path.name}: unterminated code block")
    finish()
    for name in seen_scenarios:
        if not any(key.startswith(name + "/") for key in answers):
            fail(name, "<missing>", f"{path.name}: scenario has no evaluations")
    return answers


def require_keys(objects, required, label):
    actual = set(objects)
    if actual != required:
        key = sorted(actual ^ required)[0]
        scenario, evaluation = key.split("/", 1)
        kind = "missing" if key in required else "extra"
        fail(scenario, evaluation, f"{label}: {kind} evaluation")


def agreed_answers(required):
    sol = read_answers(HERE / "answers-sol.md")
    sonnet = read_answers(HERE / "answers-sonnet.md")
    require_keys(sonnet, set(sol), "r4 answer sets disagree")
    require_keys(sol, required, "r4 answers versus scenarios")
    for key in sorted(required):
        if sol[key] != sonnet[key]:
            fail(*key.split("/", 1), "r4 answer objects differ")
    return sol


def history(scenarios, required):
    old_scenarios = {name for name in scenarios if 1 <= int(name[:2]) <= 36}
    old_keys = {key for key in required if key.split("/", 1)[0] in old_scenarios}
    sol = read_answers(HERE / "history-r3/answers-sol.md")
    sonnet = read_answers(HERE / "history-r3/answers-sonnet.md")
    require_keys(sol, old_keys, "r3 sol versus scenarios 01-36")
    require_keys(sonnet, old_keys, "r3 sonnet versus scenarios 01-36")
    tie = read_answers(HERE / "history-r3/answers-tiebreak-22.md")
    tie_key = "22-shared-and-duplicated/base"
    require_keys(tie, {tie_key}, "r3 tie-break")
    expected = json.loads((ROOT / "expected.json").read_text(encoding="utf-8"))
    require_keys(expected, required, "r4 expected.json versus scenarios")
    same = sum(sol[key] == sonnet[key] for key in old_keys)
    retained = sum(sol[key] == expected[key] for key in old_keys)
    tie_sol = str(tie[tie_key] == sol[tie_key]).lower()
    tie_sonnet = str(tie[tie_key] == sonnet[tie_key]).lower()
    print(f"History: {len(old_scenarios)} scenarios, {len(old_keys)} evaluations; "
          f"r3 sol/sonnet identical {same}/{len(old_keys)}; "
          f"22/base tie-break equals sol={tie_sol}, sonnet={tie_sonnet}; "
          f"r3 sol/r4 expected identical {retained}/{len(old_keys)}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--check", action="store_true", help="compare without writing")
    modes.add_argument("--history", action="store_true", help="report r3 comparisons only")
    args = parser.parse_args()
    try:
        scenarios, required = scenario_keys()
        if args.history:
            history(scenarios, required)
            return 0
        answers = agreed_answers(required)
        path = ROOT / "expected.json"
        if args.check:
            expected = json.loads(path.read_text(encoding="utf-8"))
            require_keys(expected, required, "expected.json versus scenarios")
            for key in sorted(required):
                if expected[key] != answers[key]:
                    fail(*key.split("/", 1), "expected.json differs from r4 answers")
        else:
            path.write_text(json.dumps(answers, indent=2, sort_keys=True) + "\n",
                            encoding="utf-8")
        action = "expected.json matches" if args.check else "expected.json written"
        print(f"R4: {len(scenarios)} scenarios, {len(required)} evaluations; "
              f"{len(answers)}/{len(required)} answer objects agree; {action}")
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
