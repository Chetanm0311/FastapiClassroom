"""Checks every module exercise: the SOLUTION passes all tests, the STARTER does not (HTTP and function kinds).

Run from the repo root:   python classroom/tests/verify_exercises.py
"""
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from fastapi.testclient import TestClient  # noqa: E402

from app import app  # noqa: E402
from exercises import GROUPS  # noqa: E402

problems: list = []
started = time.time()
with TestClient(app) as client:
    modules = {m["id"]: m for m in client.get("/api/modules").json()}
    for mid, group in GROUPS.items():
        if mid not in modules or not modules[mid]["has_exercise"]:
            problems.append((mid, "module folder not found or not flagged has_exercise"))
            continue
        info = client.get(f"/api/modules/{mid}/exercises").json()
        for ex in group["exercises"]:
            base = f"/api/modules/{mid}/exercises/{ex['id']}"
            solution = client.get(base + "/solution").json()["code"]
            r_sol = client.post(base + "/run", json={"code": solution}).json()
            r_start = client.post(base + "/run", json={"code": ex["starter"]}).json()
            sol_ok = not r_sol["error"] and r_sol["passed"] == r_sol["total"] and r_sol["all_passed"]
            start_fails = not r_start["all_passed"]
            print(f"{'OK ' if sol_ok and start_fails else 'BAD'} {info['kind']:<5}{mid[:22]:<23}{ex['id']:<14} solution {r_sol['passed']}/{r_sol['total']} | starter {r_start['passed']}/{r_start['total']}")
            if not sol_ok:
                problems.append((mid, ex["id"], "solution"))
                if r_sol["error"]:
                    print("   ERROR:", r_sol["error"][-400:])
                for r in r_sol["results"]:
                    if not r["ok"]:
                        print("   ✗", r["label"], "|", r["detail"][:260])
            if not start_fails:
                problems.append((mid, ex["id"], "starter already passes everything"))
print(f"elapsed {time.time() - started:.0f}s; problems: {problems or 'none'}")
sys.exit(1 if problems else 0)
