"""Runs student code (a FastAPI app) against sequences of requests.

stdin JSON:
  {"code": "<main.py source>",
   "tests": [ [ {"method": "POST", "path": "/x", "json": {...}, "headers": {...}, "save": {"var": "key"}}, ... ], ... ],
   "inject": {"NAME": value},              # optional module globals to reset before each test
   "files": {"static/index.html": "..."}}  # optional extra files written next to main.py

Every test gets a FRESH copy of the student's module (new in-memory state) and a fresh empty
working directory (so SQLite files start empty). Inside a test, a step can `save` a field of its JSON
response into a variable, and later steps can use it as {{var}} in path / json / headers.

stdout line:
  @@RESULT@@{"error": null|str, "tests": [[{"status": int, "text": str, "exception": str?}, ...], ...]}
Started by classroom/judge.py in a throwaway directory with a timeout.
"""
import contextlib
import copy
import io
import json
import linecache
import os
import sys
import tempfile
import traceback
import types

payload = json.load(sys.stdin)
code = payload["code"]
out = {"error": None, "tests": []}
base = tempfile.mkdtemp()


def load_module():
    """Execute the student's code in a brand-new module inside a fresh empty directory."""
    workdir = tempfile.mkdtemp(dir=base)
    os.chdir(workdir)
    if workdir not in sys.path:
        sys.path.insert(0, workdir)   # so hidden helper files (e.g. minirag.py) can be imported
    for rel, content in (payload.get("files") or {}).items():
        path = os.path.join(workdir, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(content)
    mod = types.ModuleType("main")
    mod.__file__ = "main.py"
    sys.modules["main"] = mod
    linecache.cache["main.py"] = (len(code), None, code.splitlines(True), "main.py")
    with contextlib.redirect_stdout(io.StringIO()):
        exec(compile(code, "main.py", "exec"), mod.__dict__)
    if not hasattr(mod, "app"):
        raise RuntimeError("main.py mein `app = FastAPI()` nahi mila.")
    for name, value in (payload.get("inject") or {}).items():
        if hasattr(mod, name):
            setattr(mod, name, copy.deepcopy(value))
    return mod


def tidy(tb: str) -> str:
    """Hide the runner's own frames; show only the student's code."""
    i = tb.find('  File "main.py"')
    tb = ("Traceback (most recent call last):\n" + tb[i:]) if i != -1 else tb
    return tb[-1500:]


def subst(value, variables):
    if isinstance(value, str):
        for key, val in variables.items():
            value = value.replace("{{" + key + "}}", str(val))
        return value
    if isinstance(value, dict):
        return {k: subst(v, variables) for k, v in value.items()}
    if isinstance(value, list):
        return [subst(v, variables) for v in value]
    return value


try:
    from fastapi.testclient import TestClient

    for steps in payload["tests"]:
        mod = load_module()
        client = TestClient(mod.app, raise_server_exceptions=True)
        variables = {}
        results = []
        for st in steps:
            st = subst(st, variables)
            try:
                r = client.request(st["method"], st["path"], json=st.get("json"), headers=st.get("headers") or {})
                results.append({"status": r.status_code, "text": r.text[:5000]})
                if st.get("save"):
                    try:
                        data = r.json()
                        for name, key in st["save"].items():
                            variables[name] = data[key]
                    except Exception:  # noqa: BLE001
                        pass  # later steps will fail with a clear message
            except Exception as exc:  # noqa: BLE001
                # An unhandled error inside the student's route: report like a 500 and keep the message.
                msg = f"{type(exc).__name__}: {exc}"
                results.append({"status": 500, "text": msg, "exception": msg[:400]})
        out["tests"].append(results)
        engine = getattr(mod, "engine", None)
        if engine is not None:
            with contextlib.suppress(Exception):
                engine.dispose()
except BaseException:  # includes SyntaxError / SystemExit from student code
    out["error"] = tidy(traceback.format_exc())

print("@@RESULT@@" + json.dumps(out))
