#!/usr/bin/env python3
"""Extract expected objects only when both independent answer sets agree."""

import argparse
import json
from pathlib import Path
import re
import sys


ROOT = Path(__file__).resolve().parents[1]
PARTS = (("answers-sonnet-a.md", 1, 32),
         ("answers-sonnet-b.md", 33, 64),
         ("answers-sonnet-c.md", 65, 95))


def canonical(value):
    # Keep JSON types distinct, including true versus 1, and reject NaN/Infinity.
    return json.dumps(value, sort_keys=True, allow_nan=False)


def extract(path, scenario_ids):
    """Collect one JSON fence per scenario, ignoring headings inside fences."""
    answers = {}
    scenario_id = None
    blocks = []
    fence = None
    language = None
    content = []

    def finish():
        if scenario_id is None or scenario_id == "Ambiguities":
            return
        if scenario_id not in scenario_ids:
            raise ValueError(f"{scenario_id}: unexpected scenario in {path.name}")
        if scenario_id in answers:
            raise ValueError(f"{scenario_id}: duplicate section in {path.name}")
        if len(blocks) != 1:
            raise ValueError(f"{scenario_id}: expected one JSON block in {path.name}, "
                             f"found {len(blocks)}")
        try:
            answer = json.loads(blocks[0])
            canonical(answer)
        except ValueError as error:
            raise ValueError(f"{scenario_id}: invalid JSON in {path.name}: {error}") from error
        if not isinstance(answer, dict):
            raise ValueError(f"{scenario_id}: result is not an object in {path.name}")
        answers[scenario_id] = answer

    for line in path.read_text(encoding="utf-8").splitlines():
        if fence is not None:
            if re.fullmatch(r" {0,3}" + re.escape(fence[0])
                            + r"{" + str(len(fence)) + r",}\s*", line):
                if language == "json":
                    blocks.append("\n".join(content))
                fence = None
            else:
                content.append(line)
            continue
        opening = re.fullmatch(r" {0,3}(`{3,}|~{3,})([^\n]*)", line)
        if opening:
            fence = opening[1]
            language = opening[2].strip().lower()
            content = []
            continue
        heading = re.fullmatch(r"## ([^\n]+)", line)
        if heading:
            finish()
            scenario_id = heading[1].strip()
            blocks = []
    if fence is not None:
        raise ValueError(f"{scenario_id or path.name}: unterminated code block in {path.name}")
    finish()
    return answers


def require_ids(answers, scenario_ids, label):
    for scenario_id in sorted(answers.keys() ^ scenario_ids):
        detail = "unexpected scenario" if scenario_id in answers else "missing scenario"
        raise ValueError(f"{scenario_id}: {detail} in {label}")


def scenario_ids():
    identifiers = set()
    numbers = set()
    for path in sorted((ROOT / "scenarios").glob("*.json")):
        try:
            identifier = json.loads(path.read_text(encoding="utf-8"))["id"]
            number = int(path.stem.split("-", 1)[0])
        except (ValueError, KeyError, TypeError) as error:
            raise ValueError(f"{path.stem}: invalid scenario identity: {error}") from error
        if identifier != path.stem or identifier in identifiers or number in numbers:
            raise ValueError(f"{path.stem}: inconsistent or duplicate scenario id")
        identifiers.add(identifier)
        numbers.add(number)
    for number in sorted(numbers ^ set(range(1, PARTS[-1][2] + 1))):
        raise ValueError(f"scenario {number}: missing or unexpected input scenario")
    return identifiers


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true",
                        help="compare existing expected.json without writing any file")
    args = parser.parse_args()
    try:
        identifiers = scenario_ids()
        oracle = ROOT / "oracle-v1"
        left = extract(oracle / "answers-sol.md", identifiers)
        require_ids(left, identifiers, "set A")
        right = {}
        for name, first, last in PARTS:
            part = extract(oracle / name, identifiers)
            overlap = right.keys() & part.keys()
            if overlap:
                raise ValueError(f"{sorted(overlap)[0]}: scenario appears in two set-B parts")
            part_ids = {key for key in identifiers
                        if first <= int(key.split("-", 1)[0]) <= last}
            require_ids(part, part_ids, name)
            right.update(part)
        require_ids(right, identifiers, "set B")
        for key in sorted(identifiers):
            if canonical(left[key]) != canonical(right[key]):
                raise ValueError(f"{key}: independent answer sets differ")
        expected = ROOT / "expected.json"
        if args.check:
            existing = json.loads(expected.read_text(encoding="utf-8"))
            if not isinstance(existing, dict):
                raise ValueError("expected.json: expected an object keyed by scenario id")
            require_ids(existing, identifiers, "expected.json")
            for key in sorted(identifiers):
                if canonical(left[key]) != canonical(existing[key]):
                    raise ValueError(f"{key}: result differs from expected.json")
            action = "matches"
        else:
            expected.write_text(json.dumps(left, indent=2, sort_keys=True, allow_nan=False)
                                + "\n", encoding="utf-8")
            action = "written"
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(f"FAIL: {error}", file=sys.stderr)
        return 1
    print(f"PASS: {len(left)}/{len(identifiers)} scenario result objects identical "
          f"between A and B; A {len(left)}, B {len(right)}; "
          f"{len(left)} expected objects; expected.json {action}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
