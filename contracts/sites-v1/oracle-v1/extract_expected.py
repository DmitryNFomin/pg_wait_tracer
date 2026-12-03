#!/usr/bin/env python3
"""Extract r4 answers, compose the r5 overlay, or measure r3 answer history."""

import argparse
import csv
import hashlib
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

    def unique_fields(pairs):
        value = {}
        for key, item in pairs:
            if key in value:
                raise ValueError(f"duplicate JSON key {key}")
            value[key] = item
        return value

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
            value = json.loads(blocks[0], object_pairs_hook=unique_fields)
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


def history(scenarios, required, expected_keys):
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
    require_expected_keys(expected, required, expected_keys)
    same = sum(sol[key] == sonnet[key] for key in old_keys)
    retained = sum(sol[key] == expected[key] for key in old_keys)
    tie_sol = str(tie[tie_key] == sol[tie_key]).lower()
    tie_sonnet = str(tie[tie_key] == sonnet[tie_key]).lower()
    print(f"History: {len(old_scenarios)} scenarios, {len(old_keys)} evaluations; "
          f"r3 sol/sonnet identical {same}/{len(old_keys)}; "
          f"22/base tie-break equals sol={tie_sol}, sonnet={tie_sonnet}; "
          f"r3 sol/r4 expected identical {retained}/{len(old_keys)}")


def require_expected_keys(expected, base_keys, all_keys):
    """Base modes accept either the complete base or complete composed layer."""
    if set(expected) != base_keys:
        require_keys(expected, all_keys, "expected.json versus scenarios")


def read_tsv(path, fields):
    with path.open(encoding="utf-8", newline="") as stream:
        reader = csv.DictReader(stream, delimiter="\t", strict=True)
        if reader.fieldnames != fields:
            raise ValueError(f"{path.name}: invalid header")
        rows = list(reader)
    if not rows or any(set(row) != set(fields) or
                       any(not isinstance(value, str) or not value.strip()
                           for value in row.values()) for row in rows):
        raise ValueError(f"{path.name}: empty or malformed rows")
    return rows


def verify_manifest(overlay):
    manifest = overlay / "INPUT-MANIFEST.sha256"
    seen = set()
    lines = manifest.read_text(encoding="utf-8").splitlines()
    if not lines:
        raise ValueError("INPUT-MANIFEST.sha256: empty manifest")
    for line in lines:
        match = re.fullmatch(r"([0-9a-f]{64})  (\S+)", line)
        if not match:
            raise ValueError("INPUT-MANIFEST.sha256: malformed line")
        digest, name = match.groups()
        if name.startswith("/") or any(part in ("", ".", "..")
                                       for part in name.split("/")):
            raise ValueError(f"INPUT-MANIFEST.sha256: invalid path {name}")
        path = (ROOT / name).resolve()
        if not path.is_relative_to(ROOT.resolve()) or path == manifest.resolve():
            raise ValueError(f"INPUT-MANIFEST.sha256: outside-root or self entry {name}")
        if name in seen:
            raise ValueError(f"INPUT-MANIFEST.sha256: duplicate entry {name}")
        seen.add(name)
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f"INPUT-MANIFEST.sha256: hash mismatch {name}")


def same_object(left, right):
    # Python equality alone treats false as 0 and true as 1.
    return (json.dumps(left, sort_keys=True, allow_nan=False) ==
            json.dumps(right, sort_keys=True, allow_nan=False))


def compose(base, required, stats):
    overlay = HERE / "overlay-r5"
    verify_manifest(overlay)
    stats["manifest"] = "PASS"
    permitted_rows = read_tsv(HERE / "PERMITTED-r5.tsv", ["scenario", "evaluation"])
    permitted = [f'{row["scenario"]}/{row["evaluation"]}' for row in permitted_rows]
    if len(set(permitted)) != len(permitted):
        raise ValueError("PERMITTED-r5.tsv: duplicate evaluation")
    if not set(permitted) <= required:
        raise ValueError("PERMITTED-r5.tsv: unknown evaluation")
    stats["permitted"] = len(permitted)
    sets = {name: read_answers(overlay / name / "answers.md")
            for name in ("sol", "sonnet")}
    for name, answers in sets.items():
        require_keys(answers, set(permitted), f"r5 {name} versus PERMITTED-r5.tsv")
        if list(answers) != permitted:
            raise ValueError(f"r5 {name}: evaluation order differs from PERMITTED-r5.tsv")
    decisions = {}
    contract = (ROOT / "CONTRACT.md").read_text(encoding="utf-8")
    for row in read_tsv(overlay / "RECONCILIATION.tsv",
                        ["scenario", "evaluation", "chosen", "deciding_text"]):
        key = f'{row["scenario"]}/{row["evaluation"]}'
        if key in decisions or key not in permitted or row["chosen"] not in sets:
            raise ValueError(f"RECONCILIATION.tsv: invalid or duplicate decision {key}")
        if contract.count(row["deciding_text"]) != 1:
            raise ValueError(f"RECONCILIATION.tsv: deciding text must occur exactly once: {key}")
        if same_object(sets["sol"][key], sets["sonnet"][key]):
            raise ValueError(f"RECONCILIATION.tsv: answer objects already agree: {key}")
        decisions[key] = row["chosen"]
    answers = dict(base)
    for key in permitted:
        if key in decisions:
            value = sets[decisions[key]][key]
            stats["reconciled"] += 1
        else:
            if not same_object(sets["sol"][key], sets["sonnet"][key]):
                fail(*key.split("/", 1), "r5 answer objects differ without reconciliation")
            value = sets["sol"][key]
            stats["agreed"] += 1
        if key in base:
            if not same_object(value, base[key]):
                stats["r4_changed"] += 1
                fail(*key.split("/", 1), "r5 overlay changes an r4 answer")
        else:
            answers[key] = value
            stats["new"] += 1
    require_keys(answers, required, "composed answers versus scenarios")
    stats["total"] = len(answers)
    return answers


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--check", action="store_true", help="compare without writing")
    modes.add_argument("--history", action="store_true", help="report r3 comparisons only")
    parser.add_argument("--compose", action="store_true", help="compose r4 plus the limited r5 overlay")
    args = parser.parse_args()
    if args.compose and args.history:
        parser.error("--compose cannot be combined with --history")
    stats = dict(base=0, permitted=0, agreed=0, reconciled=0, new=0,
                 r4_changed=0, total=0, manifest="FAIL")
    try:
        all_scenarios, all_keys = scenario_keys()
        scenarios = {name: path for name, path in all_scenarios.items()
                     if 1 <= int(name[:2]) <= 46}
        required = {key for key in all_keys if key.split("/", 1)[0] in scenarios}
        if args.history:
            history(scenarios, required, all_keys)
            return 0
        answers = agreed_answers(required)
        stats["base"] = len(answers)
        if args.compose:
            answers = compose(answers, all_keys, stats)
        path = ROOT / "expected.json"
        if args.check:
            expected = json.loads(path.read_text(encoding="utf-8"))
            if args.compose:
                require_keys(expected, all_keys, "expected.json versus scenarios")
            else:
                require_expected_keys(expected, required, all_keys)
            for key in sorted(answers):
                equal = (same_object(expected[key], answers[key]) if args.compose
                         else expected[key] == answers[key])
                if not equal:
                    fail(*key.split("/", 1), "expected.json differs from answer objects")
        else:
            path.write_text(json.dumps(answers, indent=2, sort_keys=True) + "\n",
                            encoding="utf-8")
        action = "expected.json matches" if args.check else "expected.json written"
        if not args.compose:
            print(f"R4: {len(scenarios)} scenarios, {len(required)} evaluations; "
                  f"{len(answers)}/{len(required)} answer objects agree; {action}")
    except (OSError, ValueError, KeyError, TypeError, csv.Error) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 1
    finally:
        if args.compose:
            print("COMPOSED " + " ".join(f"{key}={value}" for key, value in stats.items()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
