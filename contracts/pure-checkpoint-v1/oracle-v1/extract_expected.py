#!/usr/bin/env python3
"""Compare independent JSON answers and extract their agreed result objects."""

import argparse
import json
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[1]


def reject_constant(value):
    raise ValueError(f"not a JSON value: {value}")


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate object key: {key}")
        result[key] = value
    return result


def read_json(path):
    try:
        return json.loads(path.read_text(encoding="utf-8"),
                          parse_constant=reject_constant,
                          object_pairs_hook=unique_object)
    except (OSError, ValueError) as error:
        raise ValueError(f"{path.name}: {error}") from error


def canonical(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=True, allow_nan=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    names = {path.name for path in (ROOT / "scenarios").glob("*.json")}
    if not names:
        raise ValueError("scenarios/: no scenario JSON files")
    directories = [Path(__file__).resolve().parent / name
                   for name in ("answers-sol", "answers-sonnet")]
    counts = []
    for directory in directories:
        actual = {path.name for path in directory.iterdir()
                  if path.name not in {"METHOD.md", "AMBIGUITIES.md"}}
        missing, extra = names - actual, actual - names
        if missing or extra:
            raise ValueError(f"{directory.name}: missing scenarios {sorted(missing)}; "
                             f"extra answer files {sorted(extra)}")
        counts.append(len(actual))
    expected = {}
    for name in sorted(names):
        a, b = [read_json(directory / name) for directory in directories]
        if canonical(a) != canonical(b):
            raise ValueError(f"{name}: answer sets A and B differ")
        expected[Path(name).stem] = a
    destination = ROOT / "expected.json"
    if args.check:
        existing = read_json(destination)
        if not isinstance(existing, dict):
            raise ValueError("expected.json: expected one object keyed by scenario")
        missing, extra = set(expected) - set(existing), set(existing) - set(expected)
        if missing or extra:
            raise ValueError(f"expected.json: missing scenarios {sorted(missing)}; "
                             f"extra scenarios {sorted(extra)}")
        for name, answer in expected.items():
            if canonical(existing[name]) != canonical(answer):
                raise ValueError(f"{name}.json: expected.json differs from agreed answers")
    else:
        destination.write_text(json.dumps(expected, indent=2, sort_keys=True,
                                          ensure_ascii=True, allow_nan=False) + "\n",
                               encoding="utf-8")
    print(f"PASS: scenarios={len(names)} answers_A={counts[0]} answers_B={counts[1]} "
          f"agreed={len(expected)} expected={'checked' if args.check else 'written'}")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError) as error:
        print(f"FAIL: {error}", file=sys.stderr)
        sys.exit(1)
