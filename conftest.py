"""Pytest path setup: both the repo root and src/ are importable so that
`python src/<module>.py` and `pytest` work against the same code paths."""
import os
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(ROOT, "src")
for p in (ROOT, SRC):
    if p not in sys.path:
        sys.path.insert(0, p)
