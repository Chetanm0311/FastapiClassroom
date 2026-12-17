# 00 · MCP kya hai? AI ka USB-C 🔌

## 📖 Story
Chotu ke paas 3 AI apps hain (Kiro, Claude, ek chatbot) aur 4 cheezein jinse unhe baat karni hai (DesiKart database, Gmail, Calendar, Files).
Pehle har **app × har cheez** ka alag connector banana padta tha: **3 × 4 = 12 connector** 😵. Phir ek naya app aaya... fir 4 aur!
**MCP (Model Context Protocol)** ne kaha: *"Sab ek hi standard port use karo."* Ab har cheez ke liye **ek MCP server** banao (4), har app mein **ek MCP client** (3): **3 + 4 = 7**. Yehi hai **AI ka USB-C**.

### 😄 Funny scene
![USB-C for AI](story-scene.svg)

### 🔌 MCP ka safar
![MCP flow](animation.svg)

## 🧠 Teen kirdaar
| Kirdaar | Kaun | Kaam |
|---|---|---|
| **Host** | Kiro, Claude Desktop, Cursor, tumhari app | Model chalata hai, user se baat karta hai, MCP clients sambhalta hai |
| **Client** | Host ke andar, har server ke liye ek | Server se MCP protocol mein baat |
| **Server** | **Tum banaoge!** | Tools, resources, prompts offer karta hai |

## 🧰 Server teen cheezein de sakta hai
| | Kya hai | Kaun chunta hai | DesiKart example |
|---|---|---|---|
| **🔧 Tool** | ek **kaam** (function) | **Model** | `search_products(query)`, `check_stock(name)` |
| **📄 Resource** | padhne layak **data** (URI se) | **App / user** | `shop://policy/returns` |
| **💬 Prompt** | ready-made **template** | **User** | `/order_summary` |

```mermaid
flowchart LR
    U[🧑 User] --> H[🖥️ Host: Kiro]
    H --> M[🤖 Model]
    H --> C1[🔌 Client] --> S1[🛠️ Shop server]
    H --> C2[🔌 Client] --> S2[🛠️ Files server]
    S1 --> D[(🗄️ DesiKart data)]
```

> **API vs MCP?** REST API **programmers** ke liye hai (doc padhke code likhte hain). MCP **AI** ke liye hai: server khud bata deta hai "mere paas ye tools hain, ye arguments lete hain", model use padhke khud chunta hai.

## 🧑‍🍳 Code line by line
![Code walkthrough](code-walkthrough.svg)

```python
mcp = MCPServer("shop")

@mcp.tool()
def add(a: int, b: int) -> int:
    """Do numbers ka jod."""
    return a + b

mcp.run()      # stdio par protocol bolna shuru
```
> **Dhyan:** MCP SDK v2 mein class ka naam **`MCPServer`** hai (`from mcp.server import MCPServer`). Purane tutorials mein `FastMCP` milega: wo v1 ka naam tha.

## ▶ Demo chalao
**▶ Demo** tab: hum (client) ek **asli MCP server** (`shop_server.py`) chalate hain, handshake karte hain, aur uske **tools, resources aur prompts** list karke ek tool chalate hain. Sab asli protocol par.

## ✍️ Practice (✍️ Exercise tab)
| Level | Kaam | Concept |
|---|---|---|
| 1 | `primitive_for(need)` | action → tool, data → resource, template → prompt |
| 2 | `controlled_by(primitive)` | tool → model, resource → app, prompt → user |

## 🧩 Micro Project
**👋 Hello Tool**: apna pehla MCP server likho aur **Inspector** mein khud call karke dekho.

## 🎯 Quiz
1. MCP kaun si problem hal karta hai? *(N apps × M cheezein ke alag connectors ki)*
2. Tool aur Resource mein farak? *(tool kaam karta hai, model chunta hai; resource data deta hai, app chunta hai)*
3. Server kaun banata hai? *(tum: har data source / service ke liye ek)*
