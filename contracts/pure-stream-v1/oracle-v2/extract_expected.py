#!/usr/bin/env python3
"""Extract the independent r3 answers, requiring the isolated scenario-28 tie-break."""

import argparse
import json
from pathlib import Path
import re
import sys


ROOT = Path(__file__).resolve().parents[1]
TIEBREAK = "28-reordered-within-lifetime"
PARTS = (("answers-sonnet-a.md", 1, 65),
         ("answers-sonnet-b.md", 66, 121),
         ("answers-sonnet-c.md", 122, 178))


def canonical(value):
    # Preserve JSON type distinctions (in particular, true versus 1).
    return json.dumps(value, sort_keys=True, allow_nan=False)


def extract(path, scenario_ids):
    """Read scenario sections and JSON fences without treating fenced text as headings."""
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
        oracle = ROOT / "oracle-v2"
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
        differences = {key for key in identifiers
                       if canonical(left[key]) != canonical(right[key])}
        for key in sorted(differences - {TIEBREAK}):
            raise ValueError(f"{key}: independent answer sets differ")
        if TIEBREAK not in differences:
            raise ValueError(f"{TIEBREAK}: expected the sole independent-answer difference")
        tiebreak = extract(oracle / "answers-tiebreak-28.md", identifiers)
        require_ids(tiebreak, {TIEBREAK}, "isolated tie-break")
        if canonical(tiebreak[TIEBREAK]) != canonical(left[TIEBREAK]):
            raise ValueError(f"{TIEBREAK}: tie-break does not equal set A")
        if canonical(tiebreak[TIEBREAK]) == canonical(right[TIEBREAK]):
            raise ValueError(f"{TIEBREAK}: tie-break must differ from set B")
        agreed = dict(left)
        agreed[TIEBREAK] = tiebreak[TIEBREAK]
        expected = ROOT / "expected.json"
        if args.check:
            existing = json.loads(expected.read_text(encoding="utf-8"))
            if not isinstance(existing, dict):
                raise ValueError("expected.json: expected an object keyed by scenario id")
            require_ids(existing, identifiers, "expected.json")
            for key in sorted(identifiers):
                if canonical(agreed[key]) != canonical(existing[key]):
                    raise ValueError(f"{key}: result differs from expected.json")
            action = "matches"
        else:
            expected.write_text(json.dumps(agreed, indent=2, sort_keys=True) + "\n",
                                encoding="utf-8")
            action = "written"
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(f"FAIL: {error}", file=sys.stderr)
        return 1
    print(f"PASS: {len(identifiers) - len(differences)}/{len(identifiers)} scenario "
          f"result objects identical between A and B; {len(tiebreak)} settled by "
          f"tie-break; {len(agreed)} expected objects; expected.json {action}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
