"""Tiny helpers to describe exercises and their tests.

A test is a list of request steps run on ONE fresh copy of the student's app (state is shared
between steps of the same test, never between tests). Each step carries what we expect back:

    S("POST", "/products", {"name": "Mouse", "price": 799}, status=201, json_subset={"id": 1})

Supported expectations (status defaults to 200 when omitted):
    status, json_equals, json_subset, absent_keys, ids, ids_ordered, json_len,
    list_min_len, item_keys, empty_body
"""


def S(method: str, path: str, body=None, headers: dict | None = None, **expect) -> dict:
    return {"method": method, "path": path, "json": body, "headers": headers or {}, "expect": expect}


def T(label: str, *steps: dict, bonus: bool = False) -> dict:
    return {"label": label, "bonus": bonus, "steps": list(steps)}


def code(*parts: str) -> str:
    """Join code blocks with two blank lines (PEP 8 style)."""
    return "\n\n\n".join(p.strip("\n") for p in parts if p) + "\n"
