"""Micro-projects (Labs) for all three tracks.

Each file defines LAB with marked files; here we derive the student starter and the full solution from the very
same text (see common.py). Types:
  "web": backend (main.py) + frontend (index.html, app.js) with a live preview  (FastAPI and RAG labs)
  "mcp": one MCP server file (server.py) tested over the real protocol, with an Inspector panel
"""
import importlib

from .common import BASE_CSS, solution_of, starter_of

_NAMES = {
    "fastapi": ["p01_likes", "p02_todo", "p03_reviews", "p04_search", "p05_cart", "p06_auth",
                "p07_notes", "p08_poll", "p09_tracker", "p10_checkout", "p11_table", "p12_dashboard"],
    "rag": ["r01_faq_search", "r02_chunk_explorer", "r03_semantic_search", "r04_rag_chatbot", "r05_upload_ask", "r06_eval_dashboard"],
    "mcp": ["m01_hello_tool", "m02_shop_search", "m03_cart_tools", "m04_resources", "m05_prompts", "m06_notes_server", "m07_capstone"],
}

# Where each editable file of a WEB lab lives inside the project folder (the student sees the short names).
FILE_PATHS = {"main.py": "main.py", "index.html": "static/index.html", "app.js": "static/app.js"}
WEB_FILES = list(FILE_PATHS)

LABS: list[dict] = []
for _track, _names in _NAMES.items():
    for _name in _names:
        try:
            _mod = importlib.import_module(f".{_name}", __package__)
        except ModuleNotFoundError as exc:       # a lab file that is not written yet (during development)
            if exc.name and exc.name.endswith(_name):
                continue
            raise
        lab = dict(_mod.LAB)
        lab.setdefault("track", _track)
        lab.setdefault("type", "web")
        lab.setdefault("hidden_files", {})
        lab.setdefault("file_order", WEB_FILES if lab["type"] == "web" else list(lab["files"]))
        lab["starter"] = {name: starter_of(text) for name, text in lab["files"].items()}
        lab["solution"] = {name: solution_of(text) for name, text in lab["files"].items()}
        del lab["files"]
        LABS.append(lab)

LABS_BY_ID = {lab["id"]: lab for lab in LABS}


def project_files(files: dict[str, str], lab: dict) -> dict[str, str]:
    """Editable files (short names) → real paths inside a project folder, plus hidden helper files."""
    if lab["type"] == "web":
        out = {FILE_PATHS[name]: text for name, text in files.items() if name in FILE_PATHS}
        out["static/base.css"] = BASE_CSS
    else:
        out = dict(files)
    out.update(lab["hidden_files"])
    return out
