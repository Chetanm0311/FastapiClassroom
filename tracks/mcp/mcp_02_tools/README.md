# 02 · Tools: AI ke haath 🛠️

## 📖 Story
Chotu ka bot ab sirf baat nahi karega, **kaam** karega: *"Running Shoes stock mein hain?"* → bot khud `check_stock("Running Shoes")` chalayega.
Magar bot ko kaise pata ki tool hai, kya karta hai, kaunse arguments leta hai? **Tum bas ek Python function likhte ho**, aur MCP baaki sab (description + schema) khud bana deta hai. 🎩

### 😄 Funny scene
![Tool ka kaam](story-scene.svg)

### 🛠️ Tool ka safar
![Tool flow](animation.svg)

## 🧠 Concept
```python
@mcp.tool()
def get_product(product_id: int) -> dict:
    """Ek product ki poori detail product_id se."""
    ...
```
| Python mein | MCP mein |
|---|---|
| function ka naam | tool ka `name` |
| **docstring** | `description`: **model isi se tool chunta hai!** |
| type hints (`product_id: int`) | `inputSchema` (JSON schema) |
| default value | argument **required nahi** |
| return type | `outputSchema` + `structuredContent` (agar typed ho) |
| `raise ToolError("...")` | result mein `isError: true` + saaf message |

### Achha tool kaisa ho (chhote model ke liye bhi)
| Rule | Kyun |
|---|---|
| **Description kaam aur kab-use-karna batayein** | model isi se chunta hai |
| **Simple arguments** (naam > id) | chhota model `id` galat bhar deta hai |
| **Saaf error message** (`"Product 99 nahi mila. search_products se dekho"`) | model padhke khud sudhaar leta hai |
| Ek tool = ek kaam | confusion kam |
| Typed return (Pydantic model) | machine-readable `structuredContent` |

### Teen tarah ki galti
| Galti | Kaun pakadta hai | Result |
|---|---|---|
| Tumhara `ToolError` | tumhara code | `isError: true`, tumhara message |
| Galat type (`"ek"` jahan `int` chahiye) | **SDK** (tumhara code chalta hi nahi) | `isError: true`, validation message |
| Tool ka naam galat | SDK | `Unknown tool` |

```mermaid
flowchart LR
    F[def + docstring + type hints] --> S[SDK: inputSchema banata hai]
    S --> L[tools/list]
    L --> M[🤖 Model chunta hai]
    M --> C[tools/call]
    C --> V{SDK: arguments sahi?}
    V -->|nahi| E[isError: true]
    V -->|haan| R[tumhara function] --> O[result]
```

## 🧑‍🍳 Code line by line
![Code walkthrough](code-walkthrough.svg)

## ▶ Demo chalao
**▶ Demo** tab: `search_products` ka **asli `inputSchema`**, success, aur teeno galtiyan (ToolError, galat type, galat naam) ek ek karke.

## ✍️ Practice (✍️ Exercise tab)
| Level | Kaam | Concept |
|---|---|---|
| 1 | `schema_from_params(params)` | type hints → JSON schema (required wagairah) |
| 2 | `tool_result(text, is_error)` | result ka shape |
| 3 | `call_tool_safely(fn, arguments)` | galti ko `isError` banana |

## 🧩 Micro Projects
**👋 Hello Tool** → **🔍 Shop Search** → **🛒 Cart Tools**: asli MCP tools likho aur Inspector mein chalao.

## 🎯 Quiz
1. Model tool kaise chunta hai? *(naam, description aur schema padhke)*
2. Default value wale argument ka schema mein kya hota hai? *(required nahi)*
3. Tool fail ho to exception kyun nahi phenkte? *(`ToolError` se `isError` result dena behtar: model sudhaar sakta hai, server crash nahi hota)*
