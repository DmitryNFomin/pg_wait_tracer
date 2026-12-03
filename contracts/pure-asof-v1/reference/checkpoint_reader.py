from pathlib import Path
import runpy
globals().update(runpy.run_path(str(Path(__file__).resolve().parents[2] / 'pure-checkpoint-v1/reference/reader.py'), run_name=__name__))
