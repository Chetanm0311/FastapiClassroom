"""Shared engine for exercises and micro-projects: run student code safely and judge the answers."""
import json
import math
import os
import subprocess
import sys
import tempfile
from pathlib import Path

from fastapi import HTTPException

RUNNER = Path(__file__).resolve().parent / "exercise_runner.py"
FUNC_RUNNER = Path(__file__).resolve().parent / "func_runner.py"
MAX_CODE = 60_000
RUN_TIMEOUT = 40
# Graders never use a local AI, so a check gives the same answer on every machine.
GRADER_ENV = {**os.environ, "MINIRAG_OFFLINE": "1"}


def run_student_code(code: str, tests: list[list[dict]], inject: dict | None = None, files: dict | None = None) -> dict:
    """Run every test (a list of request steps) against a fresh copy of the student's app.

    `files` are extra files (relative path -> text) written into each fresh working directory,
    for example the frontend in static/.
    """
    if len(code) > MAX_CODE or sum(len(v) for v in (files or {}).values()) > MAX_CODE * 3:
        raise HTTPException(413, "Code bahut bada hai")
    payload = json.dumps({"code": code, "tests": tests, "inject": inject or {}, "files": files or {}})
    with tempfile.TemporaryDirectory() as tmp:
        try:
            proc = subprocess.run([sys.executable, str(RUNNER)], input=payload, cwd=tmp, env=GRADER_ENV,
                                  capture_output=True, text=True, timeout=RUN_TIMEOUT)
        except subprocess.TimeoutExpired:
            return {"error": f"⏱️ Code {RUN_TIMEOUT} second mein khatam nahi hua. Kahin infinite loop to nahi hai?", "tests": []}
    line = next((ln for ln in reversed(proc.stdout.splitlines()) if ln.startswith("@@RESULT@@")), None)
    if line is None:
        return {"error": (proc.stderr or proc.stdout)[-1500:] or "Kuch gadbad hui", "tests": []}
    return json.loads(line[len("@@RESULT@@"):])


def _eq(a, b) -> bool:
    if isinstance(a, bool) or isinstance(b, bool):
        return a is b
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return math.isclose(a, b, rel_tol=1e-9, abs_tol=1e-6)
    if isinstance(a, dict) and isinstance(b, dict):
        return a.keys() == b.keys() and all(_eq(a[k], b[k]) for k in a)
    if isinstance(a, list) and isinstance(b, list):
        return len(a) == len(b) and all(_eq(x, y) for x, y in zip(a, b))
    return a == b


def _subset(want, got) -> bool:
    if isinstance(want, dict):
        return isinstance(got, dict) and all(k in got and _subset(v, got[k]) for k, v in want.items())
    return _eq(want, got)


def _short(value, n: int = 260) -> str:
    text = json.dumps(value, ensure_ascii=False)
    return text if len(text) <= n else text[:n] + "…"


def _dig(data, path: str):
    """'sources.0.id' -> data['sources'][0]['id']"""
    cur = data
    for part in path.split("."):
        cur = cur[int(part)] if isinstance(cur, list) else cur[part]
    return cur


JSON_KEYS = ("json_equals", "json_subset", "json_paths", "absent_keys", "has_keys", "ids", "ids_ordered", "json_len", "list_min_len", "item_keys")


def judge_step(step: dict, res: dict) -> str:
    """Return '' when the step passes, otherwise a Hinglish explanation."""
    exp, status, text = step["expect"], res["status"], res["text"]
    want_status = exp.get("status", 200)
    if status != want_status:
        why = f" · Error: {res['exception']}" if res.get("exception") else ""
        return f"Status {want_status} chahiye tha, mila {status}{why}"
    if exp.get("empty_body") and text.strip():
        return f"Body khaali honi chahiye thi, mila: {text[:80]}"
    if not any(k in exp for k in JSON_KEYS):
        return ""
    try:
        data = json.loads(text)
    except ValueError:
        return "Response JSON nahi hai"
    if "json_equals" in exp and not _eq(data, exp["json_equals"]):
        return f"Response ye chahiye tha: {_short(exp['json_equals'])} | mila: {_short(data)}"
    if "json_subset" in exp and not _subset(exp["json_subset"], data):
        return f"Response mein ye hona chahiye: {_short(exp['json_subset'])} | mila: {_short(data)}"
    for path, want in exp.get("json_paths", {}).items():
        try:
            got = _dig(data, path)
        except (KeyError, IndexError, ValueError, TypeError):
            return f"Response mein '{path}' nahi mila | mila: {_short(data)}"
        if not _eq(got, want):
            return f"'{path}' ki value {_short(want)} honi chahiye | mili: {_short(got)}"
    for key in exp.get("absent_keys", []):
        if isinstance(data, dict) and key in data:
            return f"'{key}' response mein NAHI hona chahiye, par aa raha hai"
    for key in exp.get("has_keys", []):
        if not isinstance(data, dict) or key not in data:
            return f"Response mein '{key}' hona chahiye | mila: {_short(data)}"
    if any(k in exp for k in ("ids", "ids_ordered", "json_len", "list_min_len", "item_keys")):
        if not isinstance(data, list):
            return f"List return karni thi, mila: {type(data).__name__}"
        if "json_len" in exp and len(data) != exp["json_len"]:
            return f"{exp['json_len']} items chahiye the, mile {len(data)}"
        if "list_min_len" in exp and len(data) < exp["list_min_len"]:
            return f"Kam se kam {exp['list_min_len']} items chahiye the, mile {len(data)}"
        for key in exp.get("item_keys", []):
            if not all(isinstance(i, dict) and key in i for i in data):
                return f"Har item mein '{key}' hona chahiye"
        if "ids" in exp or "ids_ordered" in exp:
            try:
                got = [item["id"] for item in data]
            except (TypeError, KeyError):
                return "Har item poora dict hona chahiye (`id` ke saath)"
            if "ids_ordered" in exp:
                want = exp["ids_ordered"]
                if got != want:
                    return f"Is order mein ids chahiye: {want} | mile: {got}"
            else:
                want = sorted(exp["ids"])
                if sorted(got) != want:
                    missing = [i for i in want if i not in got]
                    extra = [i for i in got if i not in want]
                    parts = [f"Chahiye ids: {want}", f"Mile ids: {sorted(got)}"]
                    if missing:
                        parts.append(f"Missing: {missing}")
                    if extra:
                        parts.append(f"Extra: {extra}")
                    return " · ".join(parts)
    return ""


def runner_step(step: dict) -> dict:
    return {"method": step["method"], "path": step["path"], "json": step.get("json"),
            "headers": step.get("headers") or {}, "save": step.get("save")}


def judge_test(test: dict, step_results: list[dict]) -> tuple[str, str]:
    """Judge one multi-step test. Returns (detail, server_error); detail == '' means passed."""
    server_error = ""
    for i, (step, res) in enumerate(zip(test["steps"], step_results), start=1):
        if res["status"] == 500 and res.get("exception") and not server_error:
            server_error = res["exception"]
        problem = judge_step(step, res)
        if problem:
            prefix = f"Step {i} ({step['method']} {step['path']}): " if len(test["steps"]) > 1 else ""
            return prefix + problem, server_error
    return "", server_error


# ---------------------------------------------------------------- function exercises (RAG / MCP modules)
def run_func_code(code: str, tests: list[dict] | None = None, files: dict | None = None, lines: list[str] | None = None) -> dict:
    """Run student functions: each test = {"setup", "expr", "ok_expr"}; or `lines` for the Try box (shared namespace)."""
    if len(code) > MAX_CODE:
        raise HTTPException(413, "Code bahut bada hai")
    payload = json.dumps({"code": code, "files": files or {}, "lines": lines or [],
                          "tests": [{"setup": t.get("setup"), "expr": t["expr"], "ok_expr": t.get("ok_expr")} for t in (tests or [])]})
    with tempfile.TemporaryDirectory() as tmp:
        try:
            proc = subprocess.run([sys.executable, str(FUNC_RUNNER)], input=payload, cwd=tmp, env=GRADER_ENV,
                                  capture_output=True, text=True, timeout=RUN_TIMEOUT)
        except subprocess.TimeoutExpired:
            return {"error": f"⏱️ Code {RUN_TIMEOUT} second mein khatam nahi hua. Kahin infinite loop to nahi hai?", "tests": [], "lines": []}
    line = next((ln for ln in reversed(proc.stdout.splitlines()) if ln.startswith("@@RESULT@@")), None)
    if line is None:
        return {"error": (proc.stderr or proc.stdout)[-1500:] or "Kuch gadbad hui", "tests": [], "lines": []}
    return json.loads(line[len("@@RESULT@@"):])


def judge_func_test(test: dict, entry: dict) -> str:
    """'' = pass, else a Hinglish explanation."""
    if entry["exception"]:
        return f"Error aaya: {entry['exception']}"
    if "equals" in test and not _eq(entry["value"], test["equals"]):
        return f"Chahiye: {_short(test['equals'])} | mila: {entry['repr']}"
    if test.get("ok_expr") and not entry["ok_expr"]:
        return f"Ye condition poori nahi hui: {test['ok_expr']} (result = {entry['repr']})"
    return ""
