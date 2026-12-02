#!/usr/bin/env python3
"""Compare every reference-reader result and require all byte properties to pass."""

import json
from pathlib import Path
import re
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[1]
READER = Path(__file__).resolve().with_name("reader.py")


def reject_constant(value):
    raise ValueError(f"not a JSON value: {value}")


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate object key: {key}")
        result[key] = value
    return result


def parse_json(text):
    return json.loads(text, parse_constant=reject_constant,
                      object_pairs_hook=unique_object)


def canonical(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=True, allow_nan=False)


def run_reader(*arguments):
    # -E ignores Python environment overrides; -B also covers imported libraries.
    result = subprocess.run([sys.executable, "-E", "-B", str(READER), *arguments],
                            cwd=ROOT, capture_output=True, text=True, encoding="utf-8")
    if result.returncode:
        raise ValueError(f"{' '.join(arguments)}: evaluator exit {result.returncode}: "
                         f"{result.stdout.strip()} {result.stderr.strip()}")
    return result.stdout


def main():
    copied_validator = READER.with_name("stream_validate.py")
    upstream_validator = ROOT.parent / "pure-stream-v1" / "reference" / "validate.py"
    try:
        identical = copied_validator.read_bytes() == upstream_validator.read_bytes()
    except OSError as error:
        raise ValueError(f"cannot compare {copied_validator} and {upstream_validator}: "
                         f"{error}") from error
    if not identical:
        raise ValueError(f"validator copy differs: {copied_validator} and "
                         f"{upstream_validator}")
    expected = parse_json((ROOT / "expected.json").read_text(encoding="utf-8"))
    if not isinstance(expected, dict):
        raise ValueError("expected.json: expected one object keyed by scenario")
    paths = sorted((ROOT / "scenarios").glob("*.json"))
    if not paths:
        raise ValueError("scenarios/: no scenario JSON files")
    actual = {path.stem for path in paths}
    missing, extra = set(expected) - actual, actual - set(expected)
    if missing or extra:
        raise ValueError(f"missing scenarios {sorted(missing)}; extra scenarios {sorted(extra)}")
    for path in paths:
        try:
            answer = parse_json(run_reader("--scenario", str(path)))
        except ValueError as error:
            raise ValueError(f"{path.name}: {error}") from error
        if canonical(answer) != canonical(expected[path.stem]):
            raise ValueError(f"{path.name}: reference result differs from expected.json")
        print(f"PASS {path.name}", flush=True)
    lines = run_reader("--properties", "scenarios").splitlines()
    seen = set()
    for line in lines:
        print(line, flush=True)
        match = re.fullmatch(r"(P[0-9]+) containers=[0-9]+ prefixes=[0-9]+ violations=0", line)
        if not match or match[1] in seen:
            raise ValueError(f"property violation, duplicate or invalid line: {line!r}")
        seen.add(match[1])
    if len(seen) < 20:
        raise ValueError(f"properties: expected at least 20 lines, got {len(seen)}")
    print(f"PASS: scenarios={len(paths)} matched={len(paths)} "
          f"properties={len(seen)} violations=0")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError) as error:
        print(f"FAIL: {error}", file=sys.stderr)
        sys.exit(1)
