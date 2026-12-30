"""Runs student code for FUNCTION exercises (RAG / MCP modules): call functions, compare results.

stdin JSON:
  {"code": "...", "files": {"minirag.py": "..."},
   "tests": [{"setup": "x = Foo()" | null, "expr": "chunk('abc', 2)", "ok_expr": "len(result) == 2" | null}],
   "lines": ["expr or statement", ...]}        # "try" mode: one shared namespace, results per line

Each test runs in a FRESH namespace (student code is executed again), so tests never affect each other.
stdout line:  @@RESULT@@{"error": null|str, "tests": [{"value":..., "repr":..., "exception":..., "ok_expr": bool|null}],
                         "lines": [{"repr":..., "stdout":..., "exception":...}]}
"""
import contextlib
import io
import json
import linecache
import os
import signal
import sys
import tempfile
import traceback

payload = json.load(sys.stdin)
code = payload["code"]
out = {"error": None, "tests": [], "lines": []}
workdir = tempfile.mkdtemp()
os.chdir(workdir)
sys.path.insert(0, workdir)
for rel, content in (payload.get("files") or {}).items():
    with open(os.path.join(workdir, rel), "w", encoding="utf-8") as fh:
        fh.write(content)
linecache.cache["main.py"] = (len(code), None, code.splitlines(True), "main.py")


def tidy(tb: str) -> str:
    i = tb.find('  File "main.py"')
    return (("Traceback (most recent call last):\n" + tb[i:]) if i != -1 else tb)[-1500:]


def jsonable(value):
    if isinstance(value, (str, int, float, bool)) or value is None:
        return value
    if isinstance(value, (list, tuple)):
        return [jsonable(v) for v in value]
    if isinstance(value, (set, frozenset)):
        return sorted(jsonable(v) for v in value)
    if isinstance(value, dict):
        return {str(k): jsonable(v) for k, v in value.items()}
    return {"__repr__": repr(value)[:200]}


class Timeout(Exception):
    pass


def _alarm(signum, frame):
    raise Timeout("Did not finish within 5 seconds. Is there an infinite loop?")


signal.signal(signal.SIGALRM, _alarm)


def fresh_namespace():
    ns = {"__name__": "student", "__file__": "main.py"}
    with contextlib.redirect_stdout(io.StringIO()):
        exec(compile(code, "main.py", "exec"), ns)
    return ns


def short_exc(exc: BaseException) -> str:
    return f"{type(exc).__name__}: {exc}"[:400]


try:
    compile(code, "main.py", "exec")  # a SyntaxError is reported once, clearly
    for test in payload.get("tests", []):
        entry = {"value": None, "repr": "", "exception": None, "ok_expr": None}
        signal.alarm(5)
        try:
            ns = fresh_namespace()
            if test.get("setup"):
                exec(test["setup"], ns)
            result = eval(test["expr"], ns)
            entry["value"] = jsonable(result)
            entry["repr"] = repr(result)[:300]
            if test.get("ok_expr"):
                entry["ok_expr"] = bool(eval(test["ok_expr"], {**ns, "result": result}))
        except Timeout as exc:
            entry["exception"] = short_exc(exc)
        except Exception as exc:  # noqa: BLE001 (student errors become a readable message)
            entry["exception"] = short_exc(exc)
        finally:
            signal.alarm(0)
        out["tests"].append(entry)

    if payload.get("lines"):
        signal.alarm(10)
        try:
            ns = fresh_namespace()
        except BaseException:  # noqa: BLE001
            signal.alarm(0)
            raise
        for line in payload["lines"]:
            entry = {"repr": None, "stdout": "", "exception": None}
            buf = io.StringIO()
            signal.alarm(5)
            try:
                with contextlib.redirect_stdout(buf):
                    try:
                        value = eval(compile(line, "<try>", "eval"), ns)
                        entry["repr"] = repr(value)[:800]
                    except SyntaxError:
                        exec(compile(line, "<try>", "exec"), ns)
            except Timeout as exc:
                entry["exception"] = short_exc(exc)
            except Exception as exc:  # noqa: BLE001
                entry["exception"] = short_exc(exc)
            finally:
                signal.alarm(0)
            entry["stdout"] = buf.getvalue()[:2000]
            out["lines"].append(entry)
except BaseException:  # SyntaxError / import error in the student's code itself
    out["error"] = tidy(traceback.format_exc())

print("@@RESULT@@" + json.dumps(out))
