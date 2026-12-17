# 05 · Host aur config: server ko Kiro / Claude mein jodo ⚙️

## 📖 Story
Chotu ne server banaya, terminal mein chalta hai. Par Kiro mein **tools dikh hi nahi rahe**! 😤
3 ghante baad pata chala: config mein `"args": ["shop_server.py"]` likha tha: **relative path**. Host (Kiro) server ko **apne folder** se chalata hai, Chotu ke project folder se nahi. File mili hi nahi, server chupchaap mar gaya.
Seekh: host ko server **bilkul saaf** batana padta hai: kaunsa command, kaunsa file, kaunse environment variables.

### 😄 Funny scene
![Config ki galtiyan](story-scene.svg)

### ⚙️ Host server ko kaise chalata hai
![Host flow](animation.svg)

## 🧠 Concept: `mcp.json`
```json
{
  "mcpServers": {
    "desikart": {
      "command": "/abs/path/to/venv/bin/python",
      "args": ["/abs/path/to/shop_server.py"],
      "env": { "SHOP_MODE": "demo" }
    }
  }
}
```
| Key | Matlab |
|---|---|
| `mcpServers` | saare servers ka dict (naam tum chunte ho) |
| `command` | kaunsa program chalana hai (`python`, `uvx`, `npx`, ...) |
| `args` | us program ko diye jaane wale arguments (**script ka poora path**) |
| `env` | environment variables (secrets yahin, code mein nahi) |

### Kahan rakhein?
| Host | Config file |
|---|---|
| **Kiro** | workspace: `.kiro/settings/mcp.json`, ya user: `~/.kiro/settings/mcp.json` |
| **Claude Desktop** | `claude_desktop_config.json` |
| **Cursor** | `.cursor/mcp.json` |
(Format sab mein lagbhag ek jaisa hai.)

### Sabse aam galtiyan
| Galti | Lakshan | Fix |
|---|---|---|
| **Relative path** | server chupchaap start nahi hota | **absolute** path |
| Galat python | `ModuleNotFoundError: mcp` | venv wale python ka poora path |
| Server `print()` karta hai | "invalid JSON" / connect nahi | logs sirf **stderr** par |
| Config badli par restart nahi | purana server chal raha | host mein server **reconnect/restart** |
| Secrets code mein | leak ka khatra | `env` mein, git mein mat daalo |

### Debug karne ka tareeka
1. Terminal mein wahi command chalao jo config mein hai (`python /abs/server.py`): chal raha hai?
2. **Inspector** (is Classroom mein 🔌 Connect) mein tools dikhte hain?
3. Host ke MCP logs padho.

```mermaid
flowchart LR
    C[📄 mcp.json] --> H[🖥️ Host]
    H -->|subprocess| S[🛠️ python server.py]
    H <-->|stdin / stdout JSON-RPC| S
    S --> T[🟢 Tools list mein]
```

## 🧑‍🍳 Code line by line
![Code walkthrough](code-walkthrough.svg)

## ▶ Demo chalao
**▶ Demo** tab: tumhare machine ka **asli config** banta hai, ek **host jaisa launcher** use padhke server chalata hai (🟢 connected), aur phir **relative path** wali galti se server **start nahi hota** (🔴).

## ✍️ Practice (✍️ Exercise tab)
| Level | Kaam | Concept |
|---|---|---|
| 1 | `build_server_config(name, command, args, env)` | config banana |
| 2 | `merge_configs(base, override)` | global + project config milana |
| 3 | `validate_config(cfg)` | galtiyan pakadna |

## 🎯 Quiz
1. Relative path kyun fail? *(host apne working folder se chalata hai)*
2. Secrets kahan rakhein? *(`env` mein, code/git mein nahi)*
3. Server connect nahi ho raha, pehla kadam? *(wahi command terminal mein chalao)*
