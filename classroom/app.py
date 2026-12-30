"""Chai Café Classroom: a tiny teaching frontend served by FastAPI.

Run:  cd classroom && uvicorn app:app --port 9000
Open: http://127.0.0.1:9000
"""
import json
import os
import re
import socket
import subprocess
import sys
import tempfile
import time
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any, Literal

import httpx
import markdown
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

import labs_api

from exercises import GROUPS
from judge import judge_func_test, judge_test, run_func_code, run_student_code, runner_step

ROOT = Path(__file__).resolve().parent.parent
STATIC = Path(__file__).resolve().parent / "static"
PORT_RANGE = range(8001, 8021)  # the module being taught runs on the first free port here
# Three tracks. FastAPI modules live at the repo root; RAG and MCP modules in their own folders.
TRACKS = {
    "fastapi": {"title": "FastAPI", "emoji": "⚡", "root": ROOT, "pattern": re.compile(r"^\d{2}_[a-z_]+$")},
    "rag": {"title": "RAG", "emoji": "📚", "root": ROOT / "tracks" / "rag", "pattern": re.compile(r"^rag_\d{2}_[a-z0-9_]+$")},
    "mcp": {"title": "MCP", "emoji": "🔌", "root": ROOT / "tracks" / "mcp", "pattern": re.compile(r"^mcp_\d{2}_[a-z0-9_]+$")},
}
IMAGE_EXT = {".svg", ".png", ".jpg", ".jpeg", ".gif", ".webp"}
LOG_FILE = Path(tempfile.gettempdir()) / "fastapi_classroom_server.log"

state: dict = {"proc": None, "module": None, "port": None}

# Public (read-only) mode for hosting on the internet, e.g. Vercel. Lessons, code and exercises can be READ,
# but nothing that runs code (student code, demo.py, module servers, labs, Ollama) is allowed.
# On by default on Vercel (it sets VERCEL=1); elsewhere set PUBLIC_MODE=1.
PUBLIC_MODE = os.environ.get("PUBLIC_MODE", "").lower() in {"1", "true", "yes"} or bool(os.environ.get("VERCEL"))
REPO_URL = os.environ.get("REPO_URL", "https://github.com/Chetanm0311/FastapiClassroom")
PUBLIC_SAFE_METHODS = {"GET", "HEAD", "OPTIONS"}
PUBLIC_BLOCKED_GET = {"/api/logs", "/api/labs/log"}

# One-click requests for the Playground tab.
STAFF = {"x-staff-key": "chai123"}
PRESETS: dict[str, list[dict]] = {
    "01_hello_fastapi": [
        {"label": "GET /", "method": "GET", "path": "/"},
        {"label": "GET /about", "method": "GET", "path": "/about"},
        {"label": "GET /nahi-hai (404)", "method": "GET", "path": "/nahi-hai"},
    ],
    "02_get_requests": [
        {"label": "Poora menu", "method": "GET", "path": "/drinks"},
        {"label": "Sirf cold", "method": "GET", "path": "/drinks?cold=true"},
        {"label": "Cold + max ₹50", "method": "GET", "path": "/drinks?cold=true&max_price=50"},
        {"label": "Drink #1 (path)", "method": "GET", "path": "/drinks/1"},
        {"label": "Drink #99 (404)", "method": "GET", "path": "/drinks/99"},
        {"label": "Drink 'banana' (422)", "method": "GET", "path": "/drinks/banana"},
    ],
    "03_post_put_delete": [
        {"label": "POST naya order", "method": "POST", "path": "/orders", "body": {"item": "Masala Chai", "qty": 2}},
        {"label": "POST galat qty (422)", "method": "POST", "path": "/orders", "body": {"item": "Chai", "qty": "lots"}},
        {"label": "GET saare orders", "method": "GET", "path": "/orders"},
        {"label": "GET order #1", "method": "GET", "path": "/orders/1"},
        {"label": "PUT order #1 (poora)", "method": "PUT", "path": "/orders/1", "body": {"item": "Cold Coffee", "qty": 1}},
        {"label": "PATCH order #1 (qty)", "method": "PATCH", "path": "/orders/1", "body": {"qty": 5}},
        {"label": "DELETE order #1", "method": "DELETE", "path": "/orders/1"},
    ],
    "04_pydantic": [
        {"label": "POST drink (sahi)", "method": "POST", "path": "/drinks", "body": {"name": "masala chai", "price": 20, "size": "M"}},
        {"label": "POST price -5 (422)", "method": "POST", "path": "/drinks", "body": {"name": "Chai", "price": -5}},
        {"label": "POST name 'water' (422)", "method": "POST", "path": "/drinks", "body": {"name": "water", "price": 10}},
        {"label": "POST customer (password chhupa)", "method": "POST", "path": "/customers",
         "body": {"name": "Ravi", "email": "ravi@example.com", "password": "secret123"}},
        {"label": "POST big order (nested)", "method": "POST", "path": "/big-orders",
         "body": {"customer": "Ravi", "address": {"street": "MG Road", "city": "Pune"},
                  "items": [{"drink": "Chai", "qty": 2}, {"drink": "Coffee", "qty": 1}]}},
    ],
    "05_database": [
        {"label": "POST Masala Chai", "method": "POST", "path": "/drinks", "body": {"name": "Masala Chai", "price": 20}},
        {"label": "POST dobara (409)", "method": "POST", "path": "/drinks", "body": {"name": "Masala Chai", "price": 20}},
        {"label": "GET saari drinks", "method": "GET", "path": "/drinks"},
        {"label": "GET drink #1", "method": "GET", "path": "/drinks/1"},
        {"label": "PUT drink #1", "method": "PUT", "path": "/drinks/1", "body": {"name": "Elaichi Chai", "price": 25}},
        {"label": "DELETE drink #1", "method": "DELETE", "path": "/drinks/1"},
    ],
    "06_dependencies_errors": [
        {"label": "GET page 2 (skip=2&limit=2)", "method": "GET", "path": "/drinks?skip=2&limit=2"},
        {"label": "limit=500 (422)", "method": "GET", "path": "/drinks?limit=500"},
        {"label": "DELETE bina key (401)", "method": "DELETE", "path": "/drinks/1"},
        {"label": "DELETE sahi key (204)", "method": "DELETE", "path": "/drinks/1", "headers": STAFF},
        {"label": "GET burnt-toast (418)", "method": "GET", "path": "/drinks/burnt-toast"},
    ],
    "07_mini_project": [
        {"label": "1. POST Cold Coffee", "method": "POST", "path": "/drinks", "body": {"name": "Cold Coffee", "price": 60}},
        {"label": "2. POST order ×3", "method": "POST", "path": "/orders", "body": {"drink_id": 1, "qty": 3}},
        {"label": "POST drink #99 (404)", "method": "POST", "path": "/orders", "body": {"drink_id": 99, "qty": 1}},
        {"label": "POST qty 50 (422)", "method": "POST", "path": "/orders", "body": {"drink_id": 1, "qty": 50}},
        {"label": "GET saare orders", "method": "GET", "path": "/orders"},
    ],
}


# ---------------------------------------------------------------- helpers
def stop_proc() -> None:
    proc = state["proc"]
    if proc and proc.poll() is None:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proc.kill()
    state["proc"] = None
    state["module"] = None
    state["port"] = None


def is_running() -> bool:
    proc = state["proc"]
    if proc and proc.poll() is None:
        return True
    state["proc"] = None
    state["module"] = None
    state["port"] = None
    return False


def module_dir(mid: str) -> Path:
    for track in TRACKS.values():
        if track["pattern"].match(mid) and (track["root"] / mid).is_dir():
            return track["root"] / mid
    raise HTTPException(404, "Module not found")


def port_in_use(port: int) -> bool:
    with socket.socket() as s:
        s.settimeout(0.3)
        return s.connect_ex(("127.0.0.1", port)) == 0


LIST_RE = re.compile(r"^\s*([-*+]|\d+\.)\s")


def fix_markdown(text: str) -> str:
    """Python-Markdown wants a blank line before lists and tables; our READMEs
    (written for GitHub/VS Code) don't always have one. Add them outside code fences."""
    out: list[str] = []
    in_fence = False
    for line in text.splitlines():
        if line.lstrip().startswith("```"):
            in_fence = not in_fence
            out.append(line)
            continue
        if not in_fence and out:
            prev = out[-1]
            starts_list = bool(LIST_RE.match(line)) and not line.startswith("    ")
            starts_table = line.startswith("|") and not prev.startswith("|")
            prev_blank = not prev.strip()
            prev_is_list = bool(LIST_RE.match(prev)) or prev.startswith("  ")
            if not prev_blank and ((starts_list and not prev_is_list) or starts_table):
                out.append("")
        out.append(line)
    return "\n".join(out)


def list_modules() -> list[tuple[str, Path]]:
    found = []
    for name, track in TRACKS.items():
        if track["root"].is_dir():
            found += [(name, p) for p in sorted(track["root"].iterdir()) if p.is_dir() and track["pattern"].match(p.name)]
    return found


LANGS = {"en": "English", "hi": "हिन्दी", "mr": "मराठी"}


def readme_path(d: Path, lang: str = "en") -> Path:
    """README.md is English. README.hi.md / README.mr.md are translations; fall back to English."""
    if lang in LANGS and lang != "en":
        p = d / f"README.{lang}.md"
        if p.exists():
            return p
    return d / "README.md"


def readme_title(d: Path, lang: str = "en") -> str:
    readme = readme_path(d, lang)
    if readme.exists():
        for line in readme.read_text(encoding="utf-8").splitlines():
            if line.startswith("# "):
                return line[2:].strip()
    return d.name


# ---------------------------------------------------------------- app
@asynccontextmanager
async def lifespan(_: FastAPI):
    yield
    stop_proc()
    labs_api.stop_lab()


app = FastAPI(title="Chai Café Classroom", lifespan=lifespan)


@app.middleware("http")
async def public_mode_guard(request: Request, call_next):
    """In public mode every endpoint that runs code is a POST, so allow only read requests."""
    if PUBLIC_MODE and (request.method not in PUBLIC_SAFE_METHODS or request.url.path in PUBLIC_BLOCKED_GET):
        return JSONResponse(
            {"detail": f"Code cannot be run in the online version. Run Classroom on your own laptop: {REPO_URL}"},
            status_code=403,
        )
    return await call_next(request)


@app.get("/api/config")
def config():
    return {"public_mode": PUBLIC_MODE, "repo_url": REPO_URL}


sys.path.insert(0, str(ROOT / "tracks" / "rag"))
import minirag  # noqa: E402  (Ollama helpers live in the RAG toolkit)


@app.get("/api/ollama")
def ollama_info():
    """Is the local Ollama ready? The header pill and the Inspector's 'ask the model' box use this."""
    if PUBLIC_MODE:
        return {"running": False, "chat_model": None, "embed_model": None, "models": [], "ready": False, "can_chat": False}
    status = minirag.ollama_status()
    return {**status, "ready": bool(status["chat_model"] and status["embed_model"]), "can_chat": bool(status["chat_model"])}


@app.get("/api/tracks")
def tracks():
    return [{"id": k, "title": t["title"], "emoji": t["emoji"]} for k, t in TRACKS.items()]


@app.get("/api/languages")
def languages():
    return [{"id": k, "title": v} for k, v in LANGS.items()]


@app.get("/api/modules")
def modules():
    result = []
    for track, d in list_modules():
        parts = d.name.split("_")
        skip = 1 if track == "fastapi" else 2     # rag_01_chunking -> number "01", short "Chunking"
        result.append({
            "id": d.name,
            "track": track,
            "number": parts[skip - 1],
            "short": " ".join(parts[skip:]).title(),
            "title": readme_title(d),
            "titles": {k: readme_title(d, k) for k in LANGS},
            "langs": [k for k in LANGS if k == "en" or (d / f"README.{k}.md").exists()],
            "can_run": track == "fastapi" and (d / "main.py").exists(),
            "has_demo": (d / "demo.py").exists(),
            "has_exercise": d.name in GROUPS,
            "presets": PRESETS.get(d.name, []),
        })
    return result


@app.get("/api/modules/{mid}/lesson")
def lesson(mid: str, lang: str = "en"):
    d = module_dir(mid)
    readme = readme_path(d, lang)
    if not readme.exists():
        raise HTTPException(404, "README not found")
    md = markdown.Markdown(extensions=["fenced_code", "tables", "nl2br"])
    body = md.convert(fix_markdown(readme.read_text(encoding="utf-8")))
    suffix = f"?lang={lang}" if lang in LANGS else ""
    body = re.sub(r'src="(?!https?://|/)([^"]+)"', lambda m: f'src="/files/{mid}/{m.group(1)}{suffix}"', body)
    return {"html": body}


@app.get("/api/modules/{mid}/code")
def code(mid: str):
    d = module_dir(mid)
    return {"files": {p.name: p.read_text(encoding="utf-8") for p in sorted(d.glob("*.py"))}}


@app.post("/api/modules/{mid}/demo")
def run_demo(mid: str):
    """Run the module's own demo.py (our code, not student code) and return what it prints."""
    d = module_dir(mid)
    if not (d / "demo.py").exists():
        raise HTTPException(400, "This module has no demo")
    started = time.time()
    try:
        r = subprocess.run([sys.executable, "demo.py"], cwd=d, capture_output=True, text=True, timeout=40,
                           env={**os.environ, "PYTHONUNBUFFERED": "1", "PYTHONIOENCODING": "utf-8"})
    except subprocess.TimeoutExpired:
        return {"output": "⏱️ Demo did not finish within 40 seconds.", "exit_code": -1, "seconds": 40}
    output = r.stdout
    if r.returncode != 0 and r.stderr.strip():
        output += "\n--- error ---\n" + r.stderr[-1500:]
    return {"output": output[-20000:], "exit_code": r.returncode, "seconds": round(time.time() - started, 1)}


@app.get("/files/{mid}/{name}")
def files(mid: str, name: str, lang: str = "en"):
    d = module_dir(mid).resolve()
    p = (d / name).resolve()
    if lang in LANGS and lang != "en":
        localized = (d / f"{p.stem}.{lang}{p.suffix}").resolve()   # e.g. animation.hi.svg
        if localized.parent == d and localized.is_file():
            p = localized
    if p.parent != d or p.suffix.lower() not in IMAGE_EXT or not p.is_file():
        raise HTTPException(404, "File not found")
    return FileResponse(p)


@app.get("/api/status")
def status():
    return {"running": is_running(), "module": state["module"], "port": state["port"]}


@app.post("/api/run/{mid}")
def run(mid: str):
    d = module_dir(mid)
    if not (d / "main.py").exists():
        raise HTTPException(400, "This module has no runnable app")
    stop_proc()
    port = next((p for p in PORT_RANGE if not port_in_use(p)), None)
    if port is None:
        raise HTTPException(409, f"Port {PORT_RANGE.start} se {PORT_RANGE.stop - 1} tak sab busy hain.")
    log = open(LOG_FILE, "w")
    proc = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "main:app", "--port", str(port)],
        cwd=d, stdout=log, stderr=subprocess.STDOUT, env={**os.environ, "PYTHONUNBUFFERED": "1"},
    )
    state["proc"], state["module"], state["port"] = proc, mid, port
    deadline = time.time() + 10
    while time.time() < deadline:
        time.sleep(0.4)
        if proc.poll() is not None:
            break
        try:
            if httpx.get(f"http://127.0.0.1:{port}/openapi.json", timeout=1).status_code == 200:
                return {"running": True, "module": mid, "port": port}
        except httpx.HTTPError:
            pass
    tail = LOG_FILE.read_text(errors="replace")[-1500:]
    stop_proc()
    raise HTTPException(500, f"Server failed to start:\n{tail}")


@app.post("/api/stop")
def stop():
    stop_proc()
    return {"running": False}


@app.get("/api/logs")
def logs():
    return {"log": LOG_FILE.read_text(errors="replace")[-4000:] if LOG_FILE.exists() else ""}


class ProxyIn(BaseModel):
    method: Literal["GET", "POST", "PUT", "PATCH", "DELETE"]
    path: str
    headers: dict[str, str] = {}
    body: str | None = None


@app.post("/api/proxy")
def proxy(req: ProxyIn):
    """Forward a request to the module server on localhost only (host is fixed, so no SSRF)."""
    if not req.path.startswith("/") or req.path.startswith("//"):
        raise HTTPException(400, "Path '/' se shuru hona chahiye")
    if not is_running():
        raise HTTPException(502, "The server is not running. Press '▶ Start server' first.")
    headers = {k: v for k, v in req.headers.items() if k.lower() not in {"host", "content-length"}}
    if req.body and not any(k.lower() == "content-type" for k in headers):
        headers["Content-Type"] = "application/json"
    started = time.perf_counter()
    try:
        r = httpx.request(req.method, f"http://127.0.0.1:{state['port']}{req.path}",
                          headers=headers, content=req.body, timeout=10)
    except httpx.HTTPError as exc:
        raise HTTPException(502, f"Could not reach the server: {exc}")
    return {
        "status": r.status_code,
        "ms": round((time.perf_counter() - started) * 1000),
        "content_type": r.headers.get("content-type", ""),
        "text": r.text,
    }


# ---------------------------------------------------------------- exercises
# NOTE: student code is executed on THIS machine (in a throwaway subprocess with a timeout).
# Fine for a local classroom. Never expose this app to a network: keep the default 127.0.0.1 binding.
METHODS = Literal["GET", "POST", "PUT", "PATCH", "DELETE"]


class CodeIn(BaseModel):
    code: str


class StepIn(BaseModel):
    method: METHODS
    path: str
    body: Any = None
    headers: dict[str, str] = {}


class TryIn(CodeIn):
    steps: list[StepIn] = Field(min_length=1, max_length=12)


def _find(mid: str, eid: str) -> dict:
    group = GROUPS.get(mid)
    for ex in (group or {}).get("exercises", []):
        if ex["id"] == eid:
            return ex
    raise HTTPException(404, "Exercise not found")


def run_func_exercise(group: dict, ex: dict, student_code: str) -> dict:
    """Function exercises: call the student's functions and compare with the expected values."""
    ran = run_func_code(student_code, ex["tests"], group.get("files"))
    total = len(ex["tests"])
    if ran["error"]:
        return {"error": ran["error"], "results": [], "passed": 0, "total": total, "all_passed": False, "server_error": ""}
    results, passed, required_ok = [], 0, True
    for test, entry in zip(ex["tests"], ran["tests"]):
        problem = judge_func_test(test, entry)
        passed += not problem
        required_ok = required_ok and (not problem or test["bonus"])
        results.append({"label": test["label"], "summary": test["expr"], "ok": not problem, "bonus": test["bonus"], "detail": problem})
    return {"error": None, "results": results, "passed": passed, "total": total, "all_passed": required_ok, "server_error": ""}


@app.get("/api/modules/{mid}/exercises")
def exercises(mid: str):
    module_dir(mid)
    group = GROUPS.get(mid)
    if not group:
        raise HTTPException(404, "This module has no exercises")
    items = [{k: ex[k] for k in ("id", "title", "story", "task", "hints", "starter", "try_default")}
             | {"test_count": len(ex["tests"])} for ex in group["exercises"]]
    return {"kind": group.get("kind", "http"), "exercises": items, "data": group.get("data")}


@app.get("/api/modules/{mid}/exercises/{eid}/solution")
def exercise_solution(mid: str, eid: str):
    module_dir(mid)
    return {"code": _find(mid, eid)["solution"]}


@app.post("/api/modules/{mid}/exercises/{eid}/run")
def exercise_run(mid: str, eid: str, body: CodeIn):
    module_dir(mid)
    ex = _find(mid, eid)
    if GROUPS[mid].get("kind") == "func":
        return run_func_exercise(GROUPS[mid], ex, body.code)
    tests = ex["tests"]
    ran = run_student_code(body.code, [[runner_step(s) for s in t["steps"]] for t in tests], GROUPS[mid].get("inject"))
    if ran["error"]:
        return {"error": ran["error"], "results": [], "passed": 0, "total": len(tests), "all_passed": False, "server_error": ""}
    results, passed, required_ok, server_error = [], 0, True, ""
    for test, step_results in zip(tests, ran["tests"]):
        detail, err = judge_test(test, step_results)
        server_error = server_error or err
        ok = not detail
        passed += ok
        required_ok = required_ok and (ok or test["bonus"])
        results.append({"label": test["label"], "summary": "  →  ".join(f"{s['method']} {s['path']}" for s in test["steps"]),
                        "ok": ok, "bonus": test["bonus"], "detail": detail})
    return {"error": None, "results": results, "passed": passed, "total": len(results),
            "all_passed": required_ok, "server_error": server_error}


@app.post("/api/exercises/try")
def exercise_try(body: TryIn):
    steps = []
    for s in body.steps:
        if not s.path.startswith("/") or s.path.startswith("//"):
            raise HTTPException(400, "Path '/' se shuru hona chahiye")
        steps.append({"method": s.method, "path": s.path, "json": s.body, "headers": s.headers})
    ran = run_student_code(body.code, [steps], None)
    if ran["error"]:
        return {"error": ran["error"]}
    out = []
    for s, res in zip(steps, ran["tests"][0]):
        out.append({"method": s["method"], "path": s["path"], "status": res["status"], "text": res["text"],
                    "exception": res.get("exception", "")})
    return {"error": None, "responses": out}


class TryFuncIn(CodeIn):
    module: str
    lines: list[str] = Field(min_length=1, max_length=15)


@app.post("/api/exercises/try-func")
def exercise_try_func(body: TryFuncIn):
    """The Try box of function exercises: run Python lines one after another in one namespace."""
    group = GROUPS.get(body.module)
    if not group or group.get("kind") != "func":
        raise HTTPException(404, "This module has no function exercises")
    ran = run_func_code(body.code, None, group.get("files"), body.lines)
    return {"error": ran["error"], "lines": [{"line": ln, **entry} for ln, entry in zip(body.lines, ran["lines"])]}


app.include_router(labs_api.router)


# Must be last: serves the frontend at "/"
app.mount("/", StaticFiles(directory=STATIC, html=True), name="static")
