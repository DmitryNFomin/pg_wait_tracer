#!/usr/bin/env python3
"""Compare every accounting reference evaluation with independent expected JSON."""

import json
from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[1]
# Isolated Python omits the script directory; expose only the adjacent shims.
BOOTSTRAP = ("import runpy, sys; from pathlib import Path; "
             "script = sys.argv.pop(1); "
             "sys.path.insert(0, str(Path(script).parent)); "
             "runpy.run_path(script, run_name='__main__')")


def canonical(value):
    return json.dumps(value, sort_keys=True, allow_nan=False)


def main():
    try:
        expected = json.loads((ROOT / "expected.json").read_text(encoding="utf-8"))
        if not isinstance(expected, dict):
            raise ValueError("expected.json must be an object keyed by scenario/window")
        scenarios = sorted((ROOT / "scenarios").glob("*.json"),
                           key=lambda path: (int(path.stem.split("-", 1)[0]), path.name))
        if not scenarios:
            raise ValueError("no input scenarios found")
    except (OSError, ValueError) as error:
        print(f"FAIL: {error}", file=sys.stderr)
        return 1

    passed = evaluations = total = 0
    seen = set()
    for path in scenarios:
        scenario_id = path.stem
        try:
            fixture = json.loads(path.read_text(encoding="utf-8"))
            windows = fixture["windows"]
            if not isinstance(windows, list) or not windows:
                raise ValueError("invalid windows list")
            indices = {str(index) for index in range(len(windows))}
            keys = {f"{scenario_id}/{index}" for index in indices}
            seen.update(keys)
            total += len(indices)
            result = subprocess.run(
                [sys.executable, "-I", "-B", "-c", BOOTSTRAP,
                 str(ROOT / "reference/accounting.py"), "--scenario", str(path)],
                capture_output=True, text=True, check=True)
            actual = json.loads(result.stdout)
            if not isinstance(actual, dict):
                raise ValueError("evaluator result is not an object keyed by window index")
            for index in sorted(actual.keys() ^ indices):
                detail = "extra" if index in actual else "missing"
                raise ValueError(f"{scenario_id}/{index}: {detail} evaluator evaluation")
            for index in sorted(indices, key=int):
                key = f"{scenario_id}/{index}"
                if key not in expected:
                    raise ValueError(f"{key}: missing from expected.json")
                if canonical(actual[index]) != canonical(expected[key]):
                    raise ValueError(f"{key}: result differs from expected.json")
        except subprocess.CalledProcessError as error:
            print(f"{scenario_id}: FAIL (evaluator exit {error.returncode}: "
                  f"{error.stdout.strip()} {error.stderr.strip()})")
        except (OSError, ValueError, KeyError, TypeError) as error:
            print(f"{scenario_id}: FAIL ({error})")
        else:
            passed += 1
            evaluations += len(indices)
            print(f"{scenario_id}: PASS ({len(indices)} evaluations)")

    extras = expected.keys() - seen
    for key in sorted(extras):
        print(f"{key}: FAIL (expected evaluation has no scenario/window)")
    print(f"{passed}/{len(scenarios)} scenarios; {evaluations}/{total} evaluation result objects "
          "equal expected.json")
    return 0 if passed == len(scenarios) and not extras else 1


if __name__ == "__main__":
    sys.exit(main())
