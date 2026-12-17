"""Checks that every micro-project is consistent: the SOLUTION passes every check, the STARTER does not.

Run from the repo root:   python classroom/tests/verify_labs.py
(needs the project's venv: fastapi, mcp, sqlalchemy; `node` is optional and only used for a JS syntax check)
"""
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from fastapi.testclient import TestClient  # noqa: E402

from app import app  # noqa: E402
from lab_data import LABS  # noqa: E402

problems: list = []
started = time.time()
tmp = tempfile.mkdtemp()
has_node = shutil.which("node") is not None

print(f"{len(LABS)} labs: " + ", ".join(f"{l['track']}/{l['id']}" for l in LABS))
for lab in LABS:
    for kind in ("starter", "solution"):
        files = lab[kind]
        for name, text in files.items():
            if "<<TODO" in text or "--stub" in text:
                problems.append((lab["id"], kind, name, "marker leaked"))
            if name.endswith(".py"):
                try:
                    compile(text, f"{lab['id']}/{kind}/{name}", "exec")
                except SyntaxError as exc:
                    problems.append((lab["id"], kind, name, f"python syntax: {exc}"))
            if name.endswith(".js") and has_node:
                path = os.path.join(tmp, f"{lab['id']}_{kind}.js")
                Path(path).write_text(text, encoding="utf-8")
                r = subprocess.run(["node", "--check", path], capture_output=True, text=True)
                if r.returncode:
                    problems.append((lab["id"], kind, name, f"js syntax: {r.stderr[-200:]}"))

with TestClient(app) as client:
    for lab in LABS:
        base = f"/api/labs/{lab['id']}"
        meta = client.get(base).json()
        solution = client.get(base + "/solution").json()["files"]
        r_sol = client.post(base + "/check", json={"files": solution}).json()
        r_start = client.post(base + "/check", json={"files": meta["starter"]}).json()
        sol_ok = r_sol["all_passed"] and not r_sol["error"]
        halves = {}
        for kind in {r["kind"] for r in r_start["results"]}:
            rows = [r for r in r_start["results"] if r["kind"] == kind]
            halves[kind] = f"{sum(r['ok'] for r in rows)}/{len(rows)}"
        start_ok = not r_start["all_passed"] and all(not all(r["ok"] for r in r_start["results"] if r["kind"] == k) for k in halves)
        print(f"{'OK ' if sol_ok and start_ok else 'BAD'} {lab['track']:<7}{lab['id']:<16} solution {r_sol['passed']}/{r_sol['total']} | starter {halves or 'crashed (error shown to student)'}")
        if not sol_ok:
            problems.append((lab["id"], "solution does not pass"))
            if r_sol["error"]:
                print("   ERROR:", r_sol["error"][-500:])
            for r in r_sol["results"]:
                if not r["ok"]:
                    print("   ✗", r["kind"], r["label"], "|", r["detail"][:300])
        if not start_ok and not r_start["error"]:
            problems.append((lab["id"], "starter has a half with nothing left to do", halves))
        if lab["type"] == "mcp":
            started_info = client.post(base + "/mcp/start", json={"files": solution})
            if started_info.status_code != 200:
                problems.append((lab["id"], "inspector cannot start the solution", started_info.text[:200]))
            client.post("/api/labs/mcp/stop")

print(f"elapsed {time.time() - started:.0f}s; problems: {problems or 'none'}")
sys.exit(1 if problems else 0)
