#!/usr/bin/env python3
"""Extract agreed scenario objects from the two independent answer sets."""

import argparse
import json
from pathlib import Path
import re
import sys


ROOT = Path(__file__).resolve().parents[1]


def extract(path, scenario_ids):
    text = path.read_text(encoding="utf-8")
    headings = list(re.finditer(r"^## ([^\n]+)\s*$", text, re.MULTILINE))
    answers = {}
    for index, heading in enumerate(headings):
        scenario_id = heading[1].strip()
        if scenario_id == "Ambiguities":
            continue
        if scenario_id not in scenario_ids:
            raise ValueError(f"{scenario_id}: unexpected scenario in {path.name}")
        if scenario_id in answers:
            raise ValueError(f"{scenario_id}: duplicate section in {path.name}")
        end = headings[index + 1].start() if index + 1 < len(headings) else len(text)
        blocks = re.findall(r"^```json\s*\n(.*?)^```\s*$",
                            text[heading.end():end], re.MULTILINE | re.DOTALL)
        if len(blocks) != 1:
            raise ValueError(f"{scenario_id}: expected one JSON block in {path.name}")
        try:
            answer = json.loads(blocks[0])
        except ValueError as error:
            raise ValueError(f"{scenario_id}: invalid JSON in {path.name}: {error}") from error
        if not isinstance(answer, dict):
            raise ValueError(f"{scenario_id}: result is not an object in {path.name}")
        answers[scenario_id] = answer
    missing = scenario_ids - answers.keys()
    if missing:
        raise ValueError(f"{', '.join(sorted(missing))}: missing from {path.name}")
    return answers


def compare(left, right, label):
    if not isinstance(right, dict):
        raise ValueError(f"{label}: expected an object keyed by scenario id")
    for scenario_id in sorted(left.keys() | right.keys()):
        if scenario_id not in left or scenario_id not in right:
            raise ValueError(f"{scenario_id}: absent from one set ({label})")
        if (json.dumps(left[scenario_id], sort_keys=True)
                != json.dumps(right[scenario_id], sort_keys=True)):
            raise ValueError(f"{scenario_id}: result objects differ ({label})")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true",
                        help="compare existing expected.json without writing it")
    args = parser.parse_args()
    try:
        scenario_ids = set()
        for path in sorted((ROOT / "scenarios").glob("*.json")):
            scenario_id = json.loads(path.read_text(encoding="utf-8"))["id"]
            if scenario_id != path.stem or scenario_id in scenario_ids:
                raise ValueError(f"{path.stem}: inconsistent or duplicate scenario id")
            scenario_ids.add(scenario_id)
        if not scenario_ids:
            raise ValueError("scenarios: no input scenarios found")
        left = extract(ROOT / "oracle-v1/answers-sol.md", scenario_ids)
        right = extract(ROOT / "oracle-v1/answers-sonnet.md", scenario_ids)
        compare(left, right, "independent answers")
        expected = ROOT / "expected.json"
        if args.check:
            compare(left, json.loads(expected.read_text(encoding="utf-8")), "expected.json")
            action = "matches"
        else:
            expected.write_text(json.dumps(left, indent=2, sort_keys=True) + "\n",
                                encoding="utf-8")
            action = "written"
    except (OSError, ValueError, KeyError) as error:
        print(f"FAIL: {error}", file=sys.stderr)
        return 1
    print(f"PASS: {len(left)}/{len(scenario_ids)} scenario result objects identical; "
          f"expected.json {action}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
