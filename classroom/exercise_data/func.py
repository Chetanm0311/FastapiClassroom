"""Helpers for FUNCTION exercises (RAG and MCP modules): the student writes Python functions, we call them.

A test is an expression evaluated after the student's code ran (each test in a fresh namespace):
    F("2 chunks", 'chunk_words("a b c", 2)', equals=["a b", "c"])
    F("raises", "raises(lambda: f(1))", setup="def raises(fn): ...", equals=True)
    F("any check", "f(3)", ok_expr="result > 2")
"""
_UNSET = object()


def F(label: str, expr: str, equals=_UNSET, ok_expr: str | None = None, setup: str | None = None, bonus: bool = False) -> dict:
    test = {"label": label, "expr": expr, "ok_expr": ok_expr, "setup": setup, "bonus": bonus}
    if equals is not _UNSET:
        test["equals"] = equals
    return test


def EX(id: str, title: str, story: str, task: list[str], hints: list[str], starter: str, solution: str,
       tests: list[dict], try_default: str = "") -> dict:
    return {"id": id, "title": title, "story": story, "task": task, "hints": hints, "starter": starter.strip("\n") + "\n",
            "solution": solution.strip("\n") + "\n", "tests": tests, "try_default": try_default}


def GROUP(exercises: list[dict], files: dict | None = None) -> dict:
    return {"kind": "func", "exercises": exercises, "data": None, "inject": None, "files": files or {}}


# Handy for tests that expect an exception
RAISES = '''def raises(fn, exc=Exception):
    try:
        fn()
    except exc:
        return True
    return False
'''
