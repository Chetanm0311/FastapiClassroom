"""Vercel entrypoint: serves the Classroom (classroom/app.py) in read-only public mode.

Vercel sets VERCEL=1, which switches the Classroom to PUBLIC_MODE (no code is run on the server).
To run the full Classroom on your own laptop use:  cd classroom && uvicorn app:app --port 9000
"""
import sys
from pathlib import Path

# classroom/app.py imports its neighbours (labs_api, judge, ...) as top-level modules.
sys.path.insert(0, str(Path(__file__).resolve().parent / "classroom"))

from app import app  # noqa: E402,F401
