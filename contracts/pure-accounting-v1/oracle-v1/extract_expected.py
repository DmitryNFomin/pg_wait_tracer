#!/usr/bin/env python3
"""Extract expected evaluations only when both independent answer sets agree."""

import argparse
import json
from pathlib import Path
import re
import sys


ROOT = Path(__file__).resolve().parents[1]
PARTS = (("answers-sonnet-a.md", 1, 30),
         ("answers-sonnet-b.md", 31, 60),
         ("answers-sonnet-c.md", 61, 90))


def canonical(value):
    # Preserve JSON types (including true versus 1) and reject NaN/Infinity.
    return json.dumps(value, sort_keys=True, allow_nan=False)


def required_evaluations():
    """Map numeric answer headings to full filename/window keys."""
    required = {}
    numbers = set()
    for path in sorted((ROOT / "scenarios").glob("*.json")):
        match = re.match(r"([0-9]+)-", path.stem)
        if match is None:
            raise ValueError(f"{path.stem}: missing numeric filename prefix")
        number = int(match[1])
        fixture = json.loads(path.read_text(encoding="utf-8"))
        windows = fixture["windows"]
        if number in numbers or not isinstance(windows, list) or not windows:
            raise ValueError(f"{path.stem}: duplicate scenario number or invalid windows list")
        numbers.add(number)
        for index in range(len(windows)):
            required[(number, index)] = f"{path.stem}/{index}"
    for number in sorted(numbers ^ set(range(1, PARTS[-1][2] + 1))):
        raise ValueError(f"{number}/0: missing or unexpected input scenario")
    return required, len(numbers)


def extract(path, required):
    """Read sections and JSON fences, ignoring headings inside code blocks."""
    answers = {}
    evaluation = None
    blocks = []
    fence = None
    language = None
    content = []

    def finish():
        if evaluation is None:
            return
        label = f"{evaluation[0]:02d}/{evaluation[1]}"
        if evaluation not in required:
            raise ValueError(f"{label}: unexpected evaluation in {path.name}")
        key = required[evaluation]
        if key in answers:
            raise ValueError(f"{key}: duplicate section in {path.name}")
        if len(blocks) != 1:
            raise ValueError(f"{key}: expected one JSON block in {path.name}, found {len(blocks)}")
        try:
            answer = json.loads(blocks[0])
            canonical(answer)
        except ValueError as error:
            raise ValueError(f"{key}: invalid JSON in {path.name}: {error}") from error
        if not isinstance(answer, dict):
            raise ValueError(f"{key}: answer is not an object in {path.name}")
        answers[key] = answer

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
            fence, language = opening[1], opening[2].strip().lower()
            content = []
            continue
        heading = re.fullmatch(r"## (.+)", line)
        if heading:
            finish()
            blocks = []
            section = heading[1].strip()
            match = re.fullmatch(r"([0-9]+)\s*/\s*([0-9]+)", section)
            if match:
                evaluation = (int(match[1]), int(match[2]))
            elif section == "Ambiguities":
                evaluation = None
            else:
                raise ValueError(f"{section}: invalid evaluation heading in {path.name}")
    if fence is not None:
        label = required.get(evaluation, str(evaluation) if evaluation else path.name)
        raise ValueError(f"{label}: unterminated code block in {path.name}")
    finish()
    return answers


def require_keys(answers, required, label):
    for key in sorted(answers.keys() ^ required):
        detail = "extra evaluation" if key in answers else "missing evaluation"
        raise ValueError(f"{key}: {detail} in {label}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true",
                        help="compare existing expected.json without writing any file")
    args = parser.parse_args()
    try:
        required, scenarios = required_evaluations()
        keys = set(required.values())
        oracle = ROOT / "oracle-v1"
        left = extract(oracle / "answers-sol.md", required)
        require_keys(left, keys, "set A")
        right = {}
        for name, first, last in PARTS:
            part = extract(oracle / name, required)
            overlap = right.keys() & part.keys()
            if overlap:
                raise ValueError(f"{sorted(overlap)[0]}: evaluation appears in two set-B parts")
            part_keys = {key for (number, _), key in required.items() if first <= number <= last}
            require_keys(part, part_keys, name)
            right.update(part)
        require_keys(right, keys, "set B")
        for key in sorted(keys):
            if canonical(left[key]) != canonical(right[key]):
                raise ValueError(f"{key}: independent answer sets differ")
        expected = ROOT / "expected.json"
        if args.check:
            existing = json.loads(expected.read_text(encoding="utf-8"))
            if not isinstance(existing, dict):
                raise ValueError("expected.json must be an object keyed by scenario/window")
            require_keys(existing, keys, "expected.json")
            for key in sorted(keys):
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
    print(f"PASS: {scenarios} scenarios; {len(keys)} evaluations identical between A and B; "
          f"A {len(left)}, B {len(right)}; {len(left)} expected objects; expected.json {action}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
