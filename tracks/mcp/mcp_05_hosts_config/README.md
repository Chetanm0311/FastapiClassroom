# 05 · Host and Config: Connect Your Server to Kiro / Claude ⚙️

## 🎯 What you will learn
- Write an `mcp.json` entry with `command`, `args` and `env`.
- Know where Kiro, Claude Desktop and Cursor look for their config.
- Recognize the most common configuration mistakes and their fixes.
- Debug a server that does not appear in the host.

## 📖 Story
A DesiKart developer built a server that runs fine in the terminal. In Kiro, however, **no tools appeared**. 😤

After three hours the cause turned up: the config contained `"args": ["shop_server.py"]`, a **relative path**. The host (Kiro) starts the server from **its own folder**, not from the developer's project folder. The file was never found, and the server exited without a message.

Lesson: the host must be told everything explicitly: which command, which file, which environment variables.

### 😄 Funny scene
![Config mistakes](story-scene.svg)

## 🎬 Animations
### Animation 1: How a host starts a server
![Host flow](animation.svg)

### Animation 2: The config, line by line
![Code walkthrough](code-walkthrough.svg)

## 👨‍🏫 Writing the config in three stages

### Stage 1 · The minimal entry
```json
{
  "mcpServers": {
    "desikart": {
      "command": "/abs/path/to/venv/bin/python",
      "args": ["/abs/path/to/shop_server.py"]
    }
  }
}
```
**Explain:** the host runs `command` with `args` as a subprocess and talks to it over stdio using JSON-RPC. Both paths are **absolute**.

**Try it:** run the same command in a terminal: `python /abs/path/to/shop_server.py`. It should wait silently for input.

### Stage 2 · Add environment variables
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
**Explain:** `env` is where settings and secrets belong. Keep them out of the code and out of git.

### Stage 3 · Place the file where the host reads it
| Host | Config file |
|---|---|
| **Kiro** | Workspace: `.kiro/settings/mcp.json`, or user: `~/.kiro/settings/mcp.json` |
| **Claude Desktop** | `claude_desktop_config.json` |
| **Cursor** | `.cursor/mcp.json` |

The format is almost identical in all of them.

**Try it:** run the **▶ Demo** and compare the working config with the relative-path config.

## 🧠 Key takeaways
| Key | Meaning |
|---|---|
| `mcpServers` | A dictionary of all servers (you choose the names) |
| `command` | The program to run (`python`, `uvx`, `npx`, ...) |
| `args` | Arguments for that program (**the full path of the script**) |
| `env` | Environment variables (secrets go here, not in code) |

### The most common mistakes
| Mistake | Symptom | Fix |
|---|---|---|
| **Relative path** | The server silently fails to start | Use an **absolute** path |
| Wrong Python | `ModuleNotFoundError: mcp` | Use the full path of the venv Python |
| Server calls `print()` | "invalid JSON" or no connection | Write logs to **stderr** only |
| No restart after a config change | The old server is still running | **Reconnect or restart** the server in the host |
| Secrets in code | Risk of a leak | Put them in `env`, never in git |

### How to debug
1. Run exactly the command from the config in a terminal (`python /abs/server.py`). Does it run?
2. Connect with the **Inspector** (🔌 Connect in this Classroom). Are the tools listed?
3. Read the host's MCP logs.

## 🔁 Flow
```mermaid
flowchart LR
    C[📄 mcp.json] --> H[🖥 Host]
    H -->|subprocess| S[🛠 python server.py]
    H <-->|stdin / stdout JSON-RPC| S
    S --> T[🟢 Tools appear in the list]
```

## ▶️ Run it
Open the **▶ Demo** tab of this module in the Classroom. It builds the **real config** for your machine, launches the server the way a host would (🟢 connected), and then shows the **relative path** mistake, where the server **fails to start** (🔴). To run it from a terminal:
```bash
cd tracks/mcp/mcp_05_hosts_config
python demo.py
```

## ✍️ Practice (✍️ Exercise tab)
| Level | Task | Concept |
|---|---|---|
| 1 | `build_server_config(name, command, args, env)` | Building a config |
| 2 | `merge_configs(base, override)` | Merging global and project config |
| 3 | `validate_config(cfg)` | Catching mistakes |

## 🧪 Try it yourself
1. Copy the working config from the demo into `.kiro/settings/mcp.json` with your own absolute paths.
2. Change `args` to a relative path and observe the failure in the host logs.
3. Add a `print("hello")` to a copy of a server and see why stdout must stay clean.

## 🎯 Quiz
1. Why does a relative path fail? *(The host starts the server from its own working folder.)*
2. Where do secrets belong? *(In `env`, not in code or git.)*
3. The server will not connect. What is the first step? *(Run the same command in a terminal.)*
