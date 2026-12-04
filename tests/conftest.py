"""lets `pytest tests -q` run from the repo root without setting PYTHONPATH (modules live in src/ and scripts/)"""
import sys, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
for d in ("src", "scripts"):
    if str(ROOT / d) not in sys.path: sys.path.insert(0, str(ROOT / d))
