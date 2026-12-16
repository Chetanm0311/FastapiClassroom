"""Micro-projects (Labs). Each p*.py file defines LAB with marked files; here we derive the
student starter and the full solution from the very same text (see common.py)."""
from . import (p01_likes, p02_todo, p03_reviews, p04_search, p05_cart, p06_auth,
               p07_notes, p08_poll, p09_tracker, p10_checkout, p11_table, p12_dashboard)
from .common import BASE_CSS, solution_of, starter_of

# Order in the sidebar (easy → hard)
_MODULES = [p01_likes, p02_todo, p03_reviews, p04_search, p05_cart, p06_auth,
            p07_notes, p08_poll, p09_tracker, p10_checkout, p11_table, p12_dashboard]

# Where each editable file lives inside a project folder (the student sees the short names).
FILE_PATHS = {"main.py": "main.py", "index.html": "static/index.html", "app.js": "static/app.js"}
FILE_ORDER = list(FILE_PATHS)

LABS: list[dict] = []
for m in _MODULES:
    lab = dict(m.LAB)
    lab["starter"] = {name: starter_of(text) for name, text in lab["files"].items()}
    lab["solution"] = {name: solution_of(text) for name, text in lab["files"].items()}
    del lab["files"]
    LABS.append(lab)

LABS_BY_ID = {lab["id"]: lab for lab in LABS}


def project_files(files: dict[str, str]) -> dict[str, str]:
    """Editable files (short names) → real paths inside a project folder, plus the hidden base.css."""
    out = {FILE_PATHS[name]: text for name, text in files.items() if name in FILE_PATHS}
    out["static/base.css"] = BASE_CSS
    return out
