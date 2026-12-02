#!/usr/bin/env python3
"""Compare each reference evaluation with the independent r4 answer objects."""

import json
from pathlib import Path
import subprocess
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parent


def main():
    try:
        expected = json.loads((ROOT / "expected.json").read_text(encoding="utf-8"))
        if not isinstance(expected, dict):
            raise ValueError("expected.json must be an object")
        paths = sorted((ROOT / "scenarios").glob("*.json"))
        if not paths:
            raise ValueError("no scenario files")
        required = set()
        seen_scenarios = set()
        matched = total = failures = 0
        for path in paths:
            graph = json.loads(path.read_text(encoding="utf-8"))
            scenario = graph["id"]
            if scenario in seen_scenarios:
                raise ValueError(f"{scenario}: duplicate scenario identity")
            seen_scenarios.add(scenario)
            names = ([variant["name"] for variant in graph["variants"]]
                     if "variants" in graph else ["base"])
            if not names or len(names) != len(set(names)):
                raise ValueError(f"{scenario}: empty or duplicate evaluations")
            keys = {f"{scenario}/{name}" for name in names}
            required.update(keys)
            total += len(names)
            problems = []
            result = subprocess.run(
                [sys.executable, "-I", str(HERE / "evaluate.py"), "--scenario", str(path)],
                capture_output=True, text=True, cwd=ROOT)
            actual = None
            if result.returncode:
                problems.append(f"evaluator exit {result.returncode}: {result.stderr.strip()}")
            else:
                try:
                    actual = json.loads(result.stdout)
                    if not isinstance(actual, dict):
                        raise ValueError("output must be an object keyed by evaluation")
                except ValueError as error:
                    problems.append(f"invalid evaluator output: {error}")
            scenario_matches = 0
            if isinstance(actual, dict):
                for name in sorted(set(names) - set(actual)):
                    problems.append(f"{name}: missing evaluation")
                for name in sorted(set(actual) - set(names)):
                    problems.append(f"{name}: extra evaluation")
                for name in names:
                    key = f"{scenario}/{name}"
                    if key not in expected:
                        problems.append(f"{name}: missing expected evaluation")
                    elif name in actual:
                        if actual[name] == expected[key]:
                            scenario_matches += 1
                        else:
                            problems.append(f"{name}: object differs")
            matched += scenario_matches
            if problems:
                failures += 1
                print(f"FAIL {scenario}: " + "; ".join(problems))
            else:
                print(f"PASS {scenario}: {scenario_matches}/{len(names)} evaluations match")
        extras = set(expected) - required
        if extras:
            print("FAIL expected.json: extra evaluations: " + ", ".join(sorted(extras)))
        print(f"Reference: {len(paths)} scenarios, {matched}/{total} evaluations match; "
              f"{failures} scenario failures; {len(extras)} extra expected evaluations")
        return int(bool(failures or extras))
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
