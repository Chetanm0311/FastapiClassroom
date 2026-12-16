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
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

import labs_api

from exercises import GROUPS
from judge import judge_test, run_student_code, runner_step

ROOT = Path(__file__).resolve().parent.parent
STATIC = Path(__file__).resolve().parent / "static"
PORT_RANGE = range(8001, 8021)  # the module being taught runs on the first free port here
MODULE_RE = re.compile(r"^\d{2}_[a-z_]+$")
IMAGE_EXT = {".svg", ".png", ".jpg", ".jpeg", ".gif", ".webp"}
LOG_FILE = Path(tempfile.gettempdir()) / "fastapi_classroom_server.log"

state: dict = {"proc": None, "module": None, "port": None}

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
    if not MODULE_RE.match(mid):
        raise HTTPException(404, "Module nahi mila")
    d = ROOT / mid
    if not d.is_dir():
        raise HTTPException(404, "Module nahi mila")
    return d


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


def list_modules() -> list[Path]:
    return sorted(p for p in ROOT.iterdir() if p.is_dir() and MODULE_RE.match(p.name))


def readme_title(d: Path) -> str:
    readme = d / "README.md"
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


@app.get("/api/modules")
def modules():
    result = []
    for d in list_modules():
        number, _, rest = d.name.partition("_")
        result.append({
            "id": d.name,
            "number": number,
            "short": rest.replace("_", " ").title(),
            "title": readme_title(d),
            "can_run": (d / "main.py").exists(),
            "has_exercise": d.name in GROUPS,
            "presets": PRESETS.get(d.name, []),
        })
    return result


@app.get("/api/modules/{mid}/lesson")
def lesson(mid: str):
    d = module_dir(mid)
    readme = d / "README.md"
    if not readme.exists():
        raise HTTPException(404, "README nahi mila")
    md = markdown.Markdown(extensions=["fenced_code", "tables", "nl2br"])
    body = md.convert(fix_markdown(readme.read_text(encoding="utf-8")))
    body = re.sub(r'src="(?!https?://|/)([^"]+)"', lambda m: f'src="/files/{mid}/{m.group(1)}"', body)
    return {"html": body}


@app.get("/api/modules/{mid}/code")
def code(mid: str):
    d = module_dir(mid)
    return {"files": {p.name: p.read_text(encoding="utf-8") for p in sorted(d.glob("*.py"))}}


@app.get("/files/{mid}/{name}")
def files(mid: str, name: str):
    d = module_dir(mid).resolve()
    p = (d / name).resolve()
    if p.parent != d or p.suffix.lower() not in IMAGE_EXT or not p.is_file():
        raise HTTPException(404, "File nahi mili")
    return FileResponse(p)


@app.get("/api/status")
def status():
    return {"running": is_running(), "module": state["module"], "port": state["port"]}


@app.post("/api/run/{mid}")
def run(mid: str):
    d = module_dir(mid)
    if not (d / "main.py").exists():
        raise HTTPException(400, "Is module mein chalane layak app nahi hai")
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
    raise HTTPException(500, f"Server start nahi hua:\n{tail}")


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
        raise HTTPException(502, "Server chal nahi raha. Pehle '▶ Start server' dabao.")
    headers = {k: v for k, v in req.headers.items() if k.lower() not in {"host", "content-length"}}
    if req.body and not any(k.lower() == "content-type" for k in headers):
        headers["Content-Type"] = "application/json"
    started = time.perf_counter()
    try:
        r = httpx.request(req.method, f"http://127.0.0.1:{state['port']}{req.path}",
                          headers=headers, content=req.body, timeout=10)
    except httpx.HTTPError as exc:
        raise HTTPException(502, f"Server tak pahunch nahi paye: {exc}")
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
    raise HTTPException(404, "Exercise nahi mila")


@app.get("/api/modules/{mid}/exercises")
def exercises(mid: str):
    module_dir(mid)
    group = GROUPS.get(mid)
    if not group:
        raise HTTPException(404, "Is module mein exercise nahi hai")
    items = [{k: ex[k] for k in ("id", "title", "story", "task", "hints", "starter", "try_default")}
             | {"test_count": len(ex["tests"])} for ex in group["exercises"]]
    return {"exercises": items, "data": group.get("data")}


@app.get("/api/modules/{mid}/exercises/{eid}/solution")
def exercise_solution(mid: str, eid: str):
    module_dir(mid)
    return {"code": _find(mid, eid)["solution"]}


@app.post("/api/modules/{mid}/exercises/{eid}/run")
def exercise_run(mid: str, eid: str, body: CodeIn):
    module_dir(mid)
    ex = _find(mid, eid)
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


app.include_router(labs_api.router)


# Must be last: serves the frontend at "/"
app.mount("/", StaticFiles(directory=STATIC, html=True), name="static")
