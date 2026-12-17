"""Shared pieces for the micro-projects (Labs).

Each project is written ONCE as a finished solution with TODO blocks marked like this:

    #<<TODO yahan kya karna hai          (use // for JS, <!-- ... --> for HTML)
    ...solution lines...
    #--stub
    ...lines that stay in the starter...  (optional)
    #>>

`solution_of()` removes the markers and keeps the solution lines.
`starter_of()` replaces the block with a "🎯 TODO" comment plus the stub lines.
Starter and solution therefore always match each other.
"""
import re

OPEN = re.compile(r"^(\s*)(#|//|<!--)\s*<<TODO\s+(.*?)\s*(?:-->)?\s*$")
STUB = re.compile(r"^\s*(?:#|//|<!--)\s*--stub\s*(?:-->)?\s*$")
CLOSE = re.compile(r"^\s*(?:#|//|<!--)\s*>>\s*(?:-->)?\s*$")


def _convert(text: str, mode: str) -> str:
    out: list[str] = []
    state = "normal"
    for line in text.split("\n"):
        if state == "normal":
            m = OPEN.match(line)
            if not m:
                out.append(line)
                continue
            state = "solution"
            if mode == "starter":
                indent, marker, msg = m.group(1), m.group(2), m.group(3)
                out.append(f"{indent}<!-- 🎯 TODO: {msg} -->" if marker == "<!--" else f"{indent}{marker} 🎯 TODO: {msg}")
        elif state == "solution":
            if STUB.match(line):
                state = "stub"
            elif CLOSE.match(line):
                state = "normal"
            elif mode == "solution":
                out.append(line)
        else:  # stub
            if CLOSE.match(line):
                state = "normal"
            elif mode == "starter":
                out.append(line)
    if state != "normal":
        raise ValueError("Unclosed <<TODO block")
    return "\n".join(out)


def solution_of(text: str) -> str:
    return _convert(text, "solution")


def starter_of(text: str) -> str:
    return _convert(text, "starter")


# ---------------------------------------------------------------- shared frontend bits
API_HELPER = '''// --- Helper: backend se baat karne ka chhota function (isko mat badlo) ---
async function api(path, method = "GET", body) {
  const headers = {};
  if (body) headers["Content-Type"] = "application/json";
  const token = localStorage.getItem("token");
  if (token) headers["Authorization"] = "Bearer " + token;
  const res = await fetch(path, { method, headers, body: body ? JSON.stringify(body) : undefined });
  const text = await res.text();
  const data = text ? JSON.parse(text) : null;
  if (!res.ok) {
    const d = data && data.detail;
    throw new Error(Array.isArray(d) ? d.map((x) => x.msg).join(", ") : d || "Kuch gadbad hui");
  }
  return data;
}
// --------------------------------------------------------------------------
'''

MOUNT = '''# ⚠️ Ye line hamesha sabse neeche rahe: isse frontend (static/ folder) serve hota hai
app.mount("/", StaticFiles(directory="static", html=True), name="static")'''

BASE_CSS = """* { box-sizing: border-box; }
body { margin: 0; font-family: -apple-system, "Segoe UI", Roboto, Arial, sans-serif; background: #eef4ff; color: #14213d; }
main, .card { max-width: 640px; margin: 24px auto; background: #fff; border-radius: 14px; padding: 18px 22px; box-shadow: 0 2px 10px #0b255a22; }
h1, h2 { margin-top: 0; color: #1e40af; }
h3 { color: #1e40af; }
input, select, textarea { width: 100%; padding: 9px 11px; margin: 4px 0 10px; border: 1px solid #c7d6f2; border-radius: 8px; font: inherit; }
input[type=checkbox], input[type=radio] { width: auto; margin: 0 6px 0 0; }
button { background: #2563eb; color: #fff; border: 0; padding: 9px 16px; border-radius: 8px; font: inherit; font-weight: 600; cursor: pointer; }
button:hover { background: #1d4ed8; }
button.small { padding: 4px 10px; font-size: 0.85em; }
button.danger { background: #dc2626; }
button.ghost { background: #e0e9ff; color: #1e40af; }
button:disabled { opacity: 0.5; cursor: not-allowed; }
.row { display: flex; gap: 10px; align-items: center; flex-wrap: wrap; }
.row > * { flex: 1; min-width: 120px; }
.muted { color: #5b6b8a; font-size: 0.9em; }
.error { color: #b91c1c; min-height: 1.2em; }
.ok { color: #15803d; }
ul.clean { list-style: none; padding: 0; margin: 0; }
ul.clean li { display: flex; align-items: center; justify-content: space-between; gap: 10px; padding: 8px 0; border-bottom: 1px solid #e3ebfb; }
.done { text-decoration: line-through; color: #8a97b3; }
table { width: 100%; border-collapse: collapse; }
th, td { text-align: left; padding: 7px 8px; border-bottom: 1px solid #e3ebfb; }
th { color: #1e40af; }
th.sortable { cursor: pointer; user-select: none; }
.grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(170px, 1fr)); gap: 12px; }
.item { border: 1px solid #d6e2f5; border-radius: 12px; padding: 12px; background: #f7faff; }
.badge { display: inline-block; padding: 2px 10px; border-radius: 999px; background: #dbe7ff; color: #1e40af; font-size: 0.8em; font-weight: 700; }
.badge.green { background: #d1fae5; color: #065f46; }
.badge.red { background: #fee2e2; color: #991b1b; }
.big { font-size: 2.4em; font-weight: 800; color: #1e40af; }
.bar-wrap { background: #e0e9ff; border-radius: 8px; overflow: hidden; margin: 4px 0 10px; }
.bar { background: #2563eb; color: #fff; padding: 4px 8px; font-size: 0.85em; white-space: nowrap; transition: width 0.4s; min-width: 2px; }
.steps { display: flex; gap: 6px; margin: 8px 0; }
.step { flex: 1; text-align: center; padding: 6px 2px; border-radius: 8px; background: #e5e7eb; color: #6b7280; font-size: 0.8em; }
.step.on { background: #2563eb; color: #fff; }
.step.cancelled { background: #fecaca; color: #991b1b; }
.kpis { display: grid; grid-template-columns: repeat(auto-fit, minmax(130px, 1fr)); gap: 10px; margin-bottom: 14px; }
.kpi { background: #f0f5ff; border-radius: 12px; padding: 10px 14px; }
.kpi b { display: block; font-size: 1.5em; color: #1e40af; }
"""


def page(title: str, body: str) -> str:
    return f"""<!DOCTYPE html>
<html lang="hi">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{title}</title>
  <link rel="stylesheet" href="/base.css">
</head>
<body>
{body}
  <script src="/app.js"></script>
</body>
</html>
"""


def S(method: str, path: str, body=None, headers: dict | None = None, save: dict | None = None, **expect) -> dict:
    """One request step. Expectations: status, json_equals, json_subset, json_paths, absent_keys, has_keys, ids, ids_ordered, ..."""
    return {"method": method, "path": path, "json": body, "headers": headers or {}, "save": save, "expect": expect}


def T(label: str, *steps: dict, bonus: bool = False) -> dict:
    return {"label": label, "bonus": bonus, "steps": list(steps)}


def check(label: str, file: str, pattern: str) -> dict:
    """A static frontend check: `pattern` (regex) must appear in `file` (comments are ignored)."""
    return {"label": label, "file": file, "pattern": pattern}
