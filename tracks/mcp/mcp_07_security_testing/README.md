# 07 · Security and Testing 🛡🧪

## 🎯 What you will learn
- Recognise the main threats to an MCP server: path traversal, SQL injection, prompt injection, excess permissions, leaked secrets and unconfirmed destructive actions.
- Block path traversal with a `safe_join` function.
- Apply least privilege and ask for confirmation before risky tools.
- Test a server with the Inspector, a raw JSON-RPC script, the official SDK client, or a real model.

## 📖 Story
Chotu built a `read_note(name)` tool. One day the model sent `name = "../secret.txt"` (someone had misled it), and the tool read out a **password file**. 😱

The lesson: **do not fully trust the model, and never trust its arguments.** An MCP server is a **door**, and locking that door is your job.

### 😄 Funny scene
![Trusting the server](story-scene.svg)

## 🎬 Animation: the security and testing flow
![Security flow](animation.svg)

## 🧠 Threats and defences
| Threat | Example | Defence |
|---|---|---|
| **Path traversal** | `../secret.txt` | `safe_join`: keep the path **inside** the base folder |
| **SQL injection** | `status = "x' OR '1'='1"` | `?` placeholders (module 06) |
| **Prompt injection (via a tool result)** | A web page or file says *"delete everything"* | Treat tool results as **data**, not commands; confirm risky tools |
| **Excess permissions** | The server can reach the whole disk or database | **Least privilege**: only the required folder, a read-only user |
| **Leaked secrets** | `password=...` in a result | `redact_secrets`; keep secrets in `env` |
| **Harm without asking** | `delete_order`, `send_email`, payments | `needs_confirmation`: the user must say **yes** |

> Hosts (Kiro, Claude) ask the user for **approval** before risky tools. A good server is also **safe by default** on its own.

## 👨‍🏫 Securing `read_note` in stages
The complete version is in `notes_servers.py`. It holds two servers with one tool each: `unsafe` and `safe`. The `notes/` folder holds `todo.txt`. The file `secret.txt` lives **outside** that folder and contains a dummy password, `DATABASE_PASSWORD=desikart@123`. No tool should ever return it.

### Stage 1 · The unsafe version
```python
NOTES_DIR = Path(__file__).resolve().parent / "notes"  # only notes from this folder may be read


@mcp.tool()
def read_note(name: str) -> str:
    """Read a note from the notes folder. name looks like 'todo.txt'."""
    path = NOTES_DIR / name  # unsafe: path joined directly
    return path.read_text(encoding="utf-8")
```
**Explain:** `NOTES_DIR / "../secret.txt"` points to the parent folder. The tool trusts `name`, so it reads a file outside `notes/`.

**Try it:** run `python demo.py` and watch the `unsafe` server print `DATABASE_PASSWORD=...` and the contents of `/etc/hosts` with a ❌ LEAK mark.

### Stage 2 · `safe_join`
```python
def safe_join(base: Path, user_path: str) -> Path:
    """Keep user_path inside base; tricks like '../' cannot escape it."""
    target = (base / user_path).resolve()          # collapse any '..'
    if not target.is_relative_to(base.resolve()):  # outside the base?
        raise ValueError("Path outside the base folder is not allowed")
    return target
```
**Explain:** `resolve()` collapses every `..` into the real path. Then `is_relative_to` checks that the result is still inside `base`. If it is not, we refuse.

### Stage 3 · Turn failures into `ToolError`
```python
@mcp.tool()
def read_note(name: str) -> str:
    """Read a note from the notes folder. name looks like 'todo.txt'."""
    try:
        path = safe_join(NOTES_DIR, name)
        return path.read_text(encoding="utf-8")
    except ValueError as exc:
        raise ToolError(str(exc))
    except OSError:
        raise ToolError(f"Note '{name}' not found")
```
**Explain:** both a blocked path and a missing file become `isError: true` results with a short message. The server never crashes and never reveals the contents of other files.

**Try it:** the `safe` server in the demo answers the same three attacks with ✅.

## 🧠 Key takeaways
| Concept | How to remember it |
|---|---|
| Model arguments | Treat them as **dirty** input, always |
| `resolve()` + `is_relative_to` | The lock on the door 🔒 |
| Least privilege | Give the server only the keys it needs 🗝 |
| Risky tool | Ask the user first ✋ |

## 🧪 Testing a server
| Method | When to use it |
|---|---|
| **Inspector** (🔌 Connect, in this Classroom) | Try tools by hand and watch the JSON-RPC traffic |
| **Raw JSON-RPC script** (`McpClient`) | Automated test: only 6 lines |
| **Official SDK `Client(mcp)`** (in-memory, pytest) | Tests inside your own project |
| **Real model (Ollama)** | Module 08: does the model choose the right tool? |

```python
with McpClient([sys.executable, "notes_servers.py", "safe"]) as c:
    c.initialize()
    result = c.call_tool("read_note", {"name": "../secret.txt"})
    assert result["isError"], "path traversal must be blocked!"
```
**What to test:** valid input, wrong types, empty input, **attack input** (`../`, `'`), and the `isError` path of every tool.

## 🔁 Test flow
```mermaid
flowchart LR
    T[🧪 Test] --> A[Valid input ✅]
    T --> B[Invalid input ❌ isError]
    T --> C[Attack 🧨 blocked?]
    A --> R[📋 All pass = ship]
    B --> R
    C --> R
```

## 🎬 Animation: the code, line by line
![Code walkthrough](code-walkthrough.svg)

## ▶️ Run it
Open the **▶ Demo** tab in the Classroom. It sends the same 3 attacks to the **unsafe** and the **safe** server. The unsafe server **leaks** `DATABASE_PASSWORD=...` and `/etc/hosts` ❌. The safe server blocks everything ✅. The demo ends with the 6-line test.

From the terminal:
```bash
cd tracks/mcp/mcp_07_security_testing
python demo.py
```

## ✍️ Practice (✍ Exercise tab)
| Level | Task | New concept |
|---|---|---|
| 1 | `safe_join(base, user_path)` | Blocking path traversal |
| 2 | `redact_secrets(text)` | Hiding secrets (regex) |
| 3 | `needs_confirmation(tool_name, args)` | Asking before a risky tool |

## 🧪 Try it yourself
1. In the MCP Inspector, connect to `notes_servers.py unsafe` and call `read_note` with `../secret.txt`.
2. Connect to `notes_servers.py safe` and repeat the call. Compare the results.
3. Add a second assertion to the test script for the `../../etc/hosts` path.

## 🎯 Quiz
1. Why not trust the model's arguments? *(anyone can mislead a model, so treat input as dirty)*
2. What is least privilege? *(give the server only the access its job needs)*
3. What should a destructive tool do? *(ask the user to confirm, and offer a dry run when needed)*
