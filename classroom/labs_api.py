"""API for the micro-projects (Labs): metadata, checks (auto tests), a live preview server (web labs)
and an Inspector session (MCP labs).

Student code runs on THIS machine (a throwaway subprocess). Keep the Classroom on 127.0.0.1 only.
"""
import os
import re
import shutil
import socket
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Any, Literal

import httpx
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from judge import judge_test, run_student_code, runner_step
from lab_data import LABS, LABS_BY_ID, project_files
from mcp_checks import Inspector, McpError, run_mcp_checks
from mcp_host import run_agent
from minirag import OllamaUnavailable

router = APIRouter(prefix="/api/labs")

LAB_ROOT = Path(tempfile.gettempdir()) / "fastapi_classroom_labs"
LAB_PORTS = range(8101, 8131)
LOG_FILE = LAB_ROOT / "server.log"
MAX_FILE = 60_000
MCP_METHODS = Literal["tools/list", "tools/call", "resources/list", "resources/templates/list", "resources/read",
                      "prompts/list", "prompts/get", "ping"]

state: dict = {"proc": None, "lab": None, "port": None}
inspector = Inspector()


class FilesIn(BaseModel):
    files: dict[str, str]


class AgentIn(BaseModel):
    question: str = Field(min_length=2, max_length=300)


class McpRequestIn(BaseModel):
    method: MCP_METHODS
    params: dict[str, Any] = {}


def _lab(lab_id: str) -> dict:
    lab = LABS_BY_ID.get(lab_id)
    if lab is None:
        raise HTTPException(404, "Project nahi mila")
    return lab


def _clean(files: dict[str, str], lab: dict) -> dict[str, str]:
    """Only the lab's own editable files, with a size limit; missing ones are not allowed."""
    if set(files) != set(lab["file_order"]):
        raise HTTPException(400, f"Ye files chahiye: {', '.join(lab['file_order'])}")
    if any(len(v) > MAX_FILE for v in files.values()):
        raise HTTPException(413, "File bahut badi hai")
    return files


def stop_lab() -> None:
    proc = state["proc"]
    if proc and proc.poll() is None:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proc.kill()
    state.update(proc=None, lab=None, port=None)
    inspector.stop()


def _running() -> bool:
    proc = state["proc"]
    if proc and proc.poll() is None:
        return True
    state.update(proc=None, lab=None, port=None)
    return False


def _port_in_use(port: int) -> bool:
    with socket.socket() as s:
        s.settimeout(0.3)
        return s.connect_ex(("127.0.0.1", port)) == 0


def _strip_comments(file: str, text: str) -> str:
    """Remove whole-line comments so a TODO hint never satisfies a check."""
    if file.endswith(".html"):
        return re.sub(r"<!--.*?-->", "", text, flags=re.S)
    if file.endswith(".js"):
        text = re.sub(r"/\*.*?\*/", "", text, flags=re.S)
        return re.sub(r"(?m)^\s*//.*$", "", text)
    return re.sub(r"(?m)^\s*#.*$", "", text)


def run_checks(lab: dict, files: dict[str, str]) -> dict:
    """Backend tests (TestClient) + static frontend checks of a WEB lab. Same result shape as the exercises."""
    tests = lab["backend_tests"]
    extra = {path: text for path, text in project_files(files, lab).items() if path != "main.py"}
    ran = run_student_code(files["main.py"], [[runner_step(s) for s in t["steps"]] for t in tests], None, extra)

    results, server_error = [], ""
    if ran["error"]:
        error = ran["error"]
    else:
        error = ""
        for test, step_results in zip(tests, ran["tests"]):
            detail, err = judge_test(test, step_results)
            server_error = server_error or err
            results.append({"kind": "backend", "label": test["label"], "ok": not detail, "detail": detail,
                            "summary": "  →  ".join(f"{s['method']} {s['path']}" for s in test["steps"])})
    for chk in lab["frontend_checks"]:
        text = _strip_comments(chk["file"], files[chk["file"]])
        ok = re.search(chk["pattern"], text, flags=re.S) is not None
        results.append({"kind": "frontend", "label": chk["label"], "ok": ok, "summary": chk["file"],
                        "detail": "" if ok else f"{chk['file']} mein ye abhi nahi mila"})
    passed = sum(r["ok"] for r in results)
    return {"error": error, "results": results, "passed": passed, "total": len(results),
            "all_passed": not error and passed == len(results), "server_error": server_error}


@router.get("")
def list_labs():
    return [{"id": l["id"], "track": l["track"], "type": l["type"], "number": l["number"], "emoji": l["emoji"],
             "short": l["short"], "title": l["title"], "level": l["level"]} for l in LABS]


@router.get("/status")
def status():
    return {"running": _running(), "lab": state["lab"], "port": state["port"]}


@router.post("/stop")
def stop():
    stop_lab()
    return {"running": False}


@router.get("/log")
def log():
    return {"log": LOG_FILE.read_text(errors="replace")[-4000:] if LOG_FILE.exists() else ""}


# ---- MCP Inspector (static paths first so they are never read as a {lab_id})
@router.post("/mcp/request")
def mcp_request(body: McpRequestIn):
    try:
        return inspector.request(body.method, body.params)
    except McpError as exc:
        raise HTTPException(400, str(exc))


@router.post("/mcp/agent")
def mcp_agent(body: AgentIn):
    """Let the LOCAL model (Ollama) answer using the tools of the student's connected MCP server."""
    if not inspector.client:
        raise HTTPException(400, "Pehle 🔌 Connect karo")
    try:
        result = run_agent(body.question, inspector.client, max_steps=5)
    except OllamaUnavailable as exc:
        raise HTTPException(503, str(exc))
    except McpError as exc:
        raise HTTPException(400, str(exc))
    return {**result, "trace": inspector._new_trace()}


@router.post("/mcp/stop")
def mcp_stop():
    inspector.stop()
    return {"connected": False}


@router.get("/{lab_id}")
def get_lab(lab_id: str):
    lab = _lab(lab_id)
    keys = ("id", "track", "type", "number", "emoji", "short", "title", "level", "story", "tasks", "manual", "hints",
            "starter", "file_order")
    return {k: lab[k] for k in keys} | {"check_count": len(lab["backend_tests"]) + len(lab.get("frontend_checks", [])) + len(lab.get("code_checks", []))}


@router.get("/{lab_id}/solution")
def solution(lab_id: str):
    return {"files": _lab(lab_id)["solution"]}


@router.post("/{lab_id}/check")
def check(lab_id: str, body: FilesIn):
    lab = _lab(lab_id)
    files = _clean(body.files, lab)
    if lab["type"] == "mcp":
        return run_mcp_checks(lab, files, lab["hidden_files"])
    return run_checks(lab, files)


@router.post("/{lab_id}/mcp/start")
def mcp_start(lab_id: str, body: FilesIn):
    """Start the student's MCP server, do the handshake and list everything it offers."""
    lab = _lab(lab_id)
    if lab["type"] != "mcp":
        raise HTTPException(400, "Ye MCP project nahi hai")
    files = _clean(body.files, lab)
    try:
        return inspector.start(lab_id, project_files(files, lab))
    except McpError as exc:
        raise HTTPException(500, f"Server start nahi hua:\n{exc}")


@router.post("/{lab_id}/run")
def run(lab_id: str, body: FilesIn):
    """Write the project to a folder and start it as a real server for the preview iframe (web labs)."""
    lab = _lab(lab_id)
    if lab["type"] != "web":
        raise HTTPException(400, "Is project mein preview nahi hai. Inspector se 'Connect' karo")
    files = _clean(body.files, lab)
    stop_lab()
    port = next((p for p in LAB_PORTS if not _port_in_use(p)), None)
    if port is None:
        raise HTTPException(409, "Preview ke liye koi khaali port nahi mila")
    project = LAB_ROOT / lab_id
    shutil.rmtree(project, ignore_errors=True)
    for rel, text in project_files(files, lab).items():
        path = project / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    LAB_ROOT.mkdir(parents=True, exist_ok=True)
    log_handle = open(LOG_FILE, "w")
    proc = subprocess.Popen([sys.executable, "-m", "uvicorn", "main:app", "--port", str(port)], cwd=project,
                            stdout=log_handle, stderr=subprocess.STDOUT, env={**os.environ, "PYTHONUNBUFFERED": "1"})
    state.update(proc=proc, lab=lab_id, port=port)
    deadline = time.time() + 15
    while time.time() < deadline:
        time.sleep(0.3)
        if proc.poll() is not None:
            break
        try:
            if httpx.get(f"http://127.0.0.1:{port}/openapi.json", timeout=1).status_code == 200:
                return {"running": True, "port": port, "url": f"http://127.0.0.1:{port}/"}
        except httpx.HTTPError:
            pass
    tail = LOG_FILE.read_text(errors="replace")[-1800:]
    stop_lab()
    raise HTTPException(500, f"Server start nahi hua:\n{tail}")
