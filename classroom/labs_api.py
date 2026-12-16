"""API for the micro-projects (Labs): metadata, check (auto tests), and a live preview server.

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

import httpx
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from judge import judge_test, run_student_code, runner_step
from lab_data import FILE_ORDER, LABS, LABS_BY_ID, project_files

router = APIRouter(prefix="/api/labs")

LAB_ROOT = Path(tempfile.gettempdir()) / "fastapi_classroom_labs"
LAB_PORTS = range(8101, 8131)
LOG_FILE = LAB_ROOT / "server.log"
MAX_FILE = 60_000

state: dict = {"proc": None, "lab": None, "port": None}


class FilesIn(BaseModel):
    files: dict[str, str]


def _lab(lab_id: str) -> dict:
    lab = LABS_BY_ID.get(lab_id)
    if lab is None:
        raise HTTPException(404, "Project nahi mila")
    return lab


def _clean(files: dict[str, str]) -> dict[str, str]:
    """Only the three known files, with a size limit; missing ones are not allowed."""
    if set(files) != set(FILE_ORDER):
        raise HTTPException(400, f"Teeno files chahiye: {', '.join(FILE_ORDER)}")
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
    """Backend tests (TestClient) + static frontend checks. Returns the same shape as exercises."""
    tests = lab["backend_tests"]
    extra = {path: text for path, text in project_files(files).items() if path != "main.py"}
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
    return [{"id": l["id"], "number": l["number"], "emoji": l["emoji"], "short": l["short"], "title": l["title"],
             "level": l["level"]} for l in LABS]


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


@router.get("/{lab_id}")
def get_lab(lab_id: str):
    lab = _lab(lab_id)
    keys = ("id", "number", "emoji", "short", "title", "level", "story", "tasks", "manual", "hints", "starter")
    return {k: lab[k] for k in keys} | {"file_order": FILE_ORDER,
                                          "check_count": len(lab["backend_tests"]) + len(lab["frontend_checks"])}


@router.get("/{lab_id}/solution")
def solution(lab_id: str):
    return {"files": _lab(lab_id)["solution"]}


@router.post("/{lab_id}/check")
def check(lab_id: str, body: FilesIn):
    return run_checks(_lab(lab_id), _clean(body.files))


@router.post("/{lab_id}/run")
def run(lab_id: str, body: FilesIn):
    """Write the project to a folder and start it as a real server for the preview iframe."""
    _lab(lab_id)
    files = _clean(body.files)
    stop_lab()
    port = next((p for p in LAB_PORTS if not _port_in_use(p)), None)
    if port is None:
        raise HTTPException(409, "Preview ke liye koi khaali port nahi mila")
    project = LAB_ROOT / lab_id
    shutil.rmtree(project, ignore_errors=True)
    for rel, text in project_files(files).items():
        path = project / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    LAB_ROOT.mkdir(parents=True, exist_ok=True)
    log = open(LOG_FILE, "w")
    proc = subprocess.Popen([sys.executable, "-m", "uvicorn", "main:app", "--port", str(port)], cwd=project,
                            stdout=log, stderr=subprocess.STDOUT, env={**os.environ, "PYTHONUNBUFFERED": "1"})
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
