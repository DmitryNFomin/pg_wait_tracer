from pathlib import Path
import runpy
globals().update(runpy.run_path(str(Path(__file__).resolve().parents[2] / 'pure-accounting-v1/reference/accounting.py'), run_name=__name__))
