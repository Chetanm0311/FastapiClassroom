# 07 · Security aur Testing 🛡️🧪

## 📖 Story
Chotu ne ek `read_note(name)` tool banaya. Ek din model ne `name = "../secret.txt"` bheja (kisi ne use behkaya tha), aur tool ne ek **password file** padh ke de di. 😱
Seekh: **model par poora bharosa nahi, aur uske arguments par bilkul nahi.** MCP server ek **darwaza** hai: darwaze par taala lagana tumhara kaam hai.

### 😄 Funny scene
![Server par bharosa](story-scene.svg)

### 🛡️ Security aur testing ka flow
![Security flow](animation.svg)

## 🧠 Khatre aur bachav
| Khatra | Example | Bachav |
|---|---|---|
| **Path traversal** | `../secret.txt` | `safe_join`: path base folder ke **andar** hi rakho |
| **SQL injection** | `status = "x' OR '1'='1"` | `?` placeholders (module 6) |
| **Prompt injection (tool result se)** | web page / file mein likha *"sab delete kar do"* | tool result ko **data** maano, order nahi; risky tools par confirm |
| **Zyada ijazat** | server ko poora disk / poora DB | **least privilege**: sirf zaroori folder, read-only user |
| **Secrets leak** | result mein `password=...` | `redact_secrets`, secrets `env` mein |
| **Bina poochhe nuksaan** | `delete_order`, `send_email`, payment | `needs_confirmation`: user ki **haan** |

```python
def safe_join(base, user_path):
    target = (Path(base) / user_path).resolve()          # '..' suljha ke
    if not target.is_relative_to(Path(base).resolve()):  # base ke bahar?
        raise ValueError("Bahar ka path mana hai")
    return target
```
> Host (Kiro, Claude) risky tools par user se **approval** mangta hai. Par ek achha server khud bhi **safe by default** hota hai.

## 🧪 Server ko test karna
| Tareeka | Kab |
|---|---|
| **Inspector** (🔌 Connect, is Classroom mein) | haath se tools try karo, JSON-RPC traffic dekho |
| **Raw JSON-RPC script** (`McpClient`) | automated test: sirf 6 line |
| **Official SDK `Client(mcp)`** (in-memory, pytest) | apne project ke tests |
| **Real model (Ollama)** | module 8: model tool sahi chunta hai? |

```python
with McpClient([sys.executable, "notes_servers.py", "safe"]) as c:
    c.initialize()
    result = c.call_tool("read_note", {"name": "../secret.txt"})
    assert result["isError"], "path traversal band hona chahiye!"
```
**Kya test karein:** sahi input, galat type, khaali input, **hamle wale input** (`../`, `'`), aur har tool ka `isError` rasta.

```mermaid
flowchart LR
    T[🧪 Test] --> A[Sahi input ✅]
    T --> B[Galat input ❌ isError]
    T --> C[Hamla 🧨 roka gaya?]
    A --> R[📋 Sab pass = ship]
    B --> R
    C --> R
```

## 🧑‍🍳 Code line by line
![Code walkthrough](code-walkthrough.svg)

## ▶ Demo chalao
**▶ Demo** tab: **unsafe** aur **safe** server par wahi 3 hamle: unsafe `DATABASE_PASSWORD=...` aur `/etc/hosts` **leak** karta hai ❌, safe sab rok deta hai ✅. Phir 6 line ka test.

## ✍️ Practice (✍️ Exercise tab)
| Level | Kaam | Concept |
|---|---|---|
| 1 | `safe_join(base, user_path)` | path traversal rokna |
| 2 | `redact_secrets(text)` | secrets chhupana (regex) |
| 3 | `needs_confirmation(tool_name, args)` | risky tool par haan |

## 🎯 Quiz
1. Model ke arguments par bharosa kyun nahi? *(model ko koi bhi behka sakta hai: input hamesha "ganda" maano)*
2. Least privilege kya hai? *(server ko sirf wahi access jo kaam ke liye zaroori)*
3. Destructive tool par kya karein? *(user se confirmation, aur zaroori ho to dry-run)*
