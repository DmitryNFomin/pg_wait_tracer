#!/usr/bin/env python3
"""Compare the reference evaluator with the independent expected objects."""

import json
from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[1]


def main():
    try:
        expected = json.loads((ROOT / "expected.json").read_text(encoding="utf-8"))
        if not isinstance(expected, dict):
            raise ValueError("expected.json must be an object keyed by scenario id")
        scenarios = sorted((ROOT / "scenarios").glob("*.json"))
        if not scenarios:
            raise ValueError("no input scenarios found")
    except (OSError, ValueError) as error:
        print(f"FAIL: {error}", file=sys.stderr)
        return 1
    passed = 0
    seen = set()
    for path in scenarios:
        scenario_id = path.stem
        try:
            fixture = json.loads(path.read_text(encoding="utf-8"))
            if fixture["id"] != scenario_id or scenario_id in seen:
                raise ValueError("inconsistent or duplicate scenario id")
            seen.add(scenario_id)
            result = subprocess.run(
                [sys.executable, "-I", str(ROOT / "reference/validate.py"),
                 "--scenario", str(path)], capture_output=True, text=True, check=True)
            actual = json.loads(result.stdout)
            if scenario_id not in expected:
                raise ValueError("missing from expected.json")
            if (json.dumps(actual, sort_keys=True)
                    != json.dumps(expected[scenario_id], sort_keys=True)):
                raise ValueError("result differs from expected.json: "
                                 + json.dumps(actual, sort_keys=True))
        except subprocess.CalledProcessError as error:
            print(f"{scenario_id}: FAIL (evaluator exit {error.returncode}: "
                  f"{error.stdout.strip()} {error.stderr.strip()})")
        except (OSError, ValueError, KeyError) as error:
            print(f"{scenario_id}: FAIL ({error})")
        else:
            passed += 1
            print(f"{scenario_id}: PASS")
    extras = expected.keys() - seen
    for scenario_id in sorted(extras):
        print(f"{scenario_id}: FAIL (expected object has no scenario)")
    print(f"{passed}/{len(scenarios)} scenario result objects equal expected.json")
    return 0 if passed == len(scenarios) and not extras else 1


if __name__ == "__main__":
    sys.exit(main())
