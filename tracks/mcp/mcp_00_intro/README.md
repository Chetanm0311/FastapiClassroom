# 00 · What is MCP? The USB-C of AI 🔌

## 🎯 What you will learn
- Which problem the Model Context Protocol (MCP) solves.
- The three roles: **host**, **client** and **server**.
- The three things a server can offer: **tools**, **resources** and **prompts**, and who controls each.
- How small a working MCP server is.

## 📖 Story
DesiKart has three AI apps (Kiro, Claude and a support chatbot) and four systems they must talk to (the DesiKart database, Gmail, Calendar and Files).

Without a standard, every **app × system** pair needs its own connector: **3 × 4 = 12 connectors** 😵. When a fourth app arrives, that becomes 16.

**MCP (Model Context Protocol)** defines one standard port. Each system gets **one MCP server** (4), and each app gets **one MCP client** (3). The total is **3 + 4 = 7**. That is why MCP is called the **USB-C of AI**.

### 😄 Funny scene
![USB-C for AI](story-scene.svg)

## 🎬 Animations
### 🔌 The MCP journey
![MCP flow](animation.svg)

### 🧑‍🍳 The code, line by line
![Code walkthrough](code-walkthrough.svg)

## 🧠 The three roles
| Role | Who | Job |
|---|---|---|
| **Host** | Kiro, Claude Desktop, Cursor, your own app | Runs the model, talks to the user, manages the MCP clients |
| **Client** | Lives inside the host, one per server | Speaks the MCP protocol to its server |
| **Server** | **You will build this** | Offers tools, resources and prompts |

## 🧰 A server can offer three things
| | What it is | Who chooses it | DesiKart example |
|---|---|---|---|
| **🔧 Tool** | An **action** (a function) | The **model** | `search_products(query)`, `check_stock(name)` |
| **📄 Resource** | **Data** to read, addressed by a URI | The **app / user** | `shop://policy/returns` |
| **💬 Prompt** | A ready-made **template** | The **user** | `/order_summary` |

## 👨‍🏫 Building an MCP server in two stages
### Stage 1 · The smallest server
```python
from mcp.server import MCPServer

mcp = MCPServer("shop")


@mcp.tool()
def add(a: int, b: int) -> int:
    """Return the sum of two numbers."""
    return a + b


mcp.run()  # start speaking the protocol over stdio
```
**Explain:** `MCPServer("shop")` creates the server. `@mcp.tool()` registers the function as a tool. The function name becomes the tool name, the docstring becomes the description, and the type hints become the input schema. `mcp.run()` starts the protocol loop on stdin/stdout.

> **Note:** in MCP SDK v2 the class is named **`MCPServer`** (`from mcp.server import MCPServer`). Older tutorials use `FastMCP`, which was the v1 name.

### Stage 2 · Let a client discover it
**Explain:** a client never needs documentation for your server. It asks the server which tools, resources and prompts it has, and the server answers with names, descriptions and schemas. The model reads them and decides what to use.

**Try it:** run the demo below and compare its output with the three roles above.

> **API vs MCP?** A REST API is written for **programmers**, who read documentation and then write code. MCP is written for **AI**: the server describes itself ("these are my tools and these are their arguments"), and the model chooses on its own.

## 🧠 Key takeaways
| Concept | How to remember it |
|---|---|
| MCP | One standard port for every AI app, like USB-C 🔌 |
| Host | The app the user sees (Kiro, Claude Desktop) |
| Client | The adapter inside the host, one per server |
| Server | What you build; it wraps a data source or service |
| Tool | An action; the **model** chooses it |
| Resource | Data; the **app** chooses it |
| Prompt | A template; the **user** chooses it |

## 🔁 Architecture
```mermaid
flowchart LR
    U[🧑 User] --> H[🖥 Host: Kiro]
    H --> M[🤖 Model]
    H --> C1[🔌 Client] --> S1[🛠 Shop server]
    H --> C2[🔌 Client] --> S2[🛠 Files server]
    S1 --> D[(🗄 DesiKart data)]
```

## ▶️ Run it
Open the **▶ Demo** tab in the Classroom. The demo acts as a client: it starts a real MCP server (`shop_server.py`), performs the handshake, lists its **tools, resources and prompts**, and calls one tool. Everything runs over the real protocol.

To run it from a terminal:
```bash
cd tracks/mcp/mcp_00_intro
python demo.py
```

## ✍️ Practice
Open the **✍ Exercise** tab of this module in the Classroom.

| Level | Task | New concept |
|---|---|---|
| 1 | `primitive_for(need)` | Action → tool, data → resource, template → prompt |
| 2 | `controlled_by(primitive)` | Tool → model, resource → app, prompt → user |

## 🧪 Try it yourself
**👋 Hello Tool** micro project: write your first MCP server with one tool, then call it yourself from the **MCP Inspector**.

## 🎯 Quiz
1. Which problem does MCP solve? *(separate connectors for every combination of N apps and M systems)*
2. What is the difference between a tool and a resource? *(a tool performs an action and the model chooses it; a resource supplies data and the app chooses it)*
3. Who builds the server? *(you, one for each data source or service)*
