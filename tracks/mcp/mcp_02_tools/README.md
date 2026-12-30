# 02 · Tools: The Hands of the AI 🛠

## 🎯 What you will learn
- How a plain Python function becomes an MCP tool.
- How the function name, docstring and type hints map to `name`, `description` and `inputSchema`.
- How to design tools that even a small model can use correctly.
- The three kinds of tool failure and who catches each one.

## 📖 Story
The DesiKart bot should no longer only chat. It should **act**: asked "Are Running Shoes in stock?", it runs `check_stock("Running Shoes")` by itself.

But how does the bot know the tool exists, what it does and which arguments it takes? **You only write a Python function**, and MCP generates the rest (the description and the schema). 🎩

### 😄 Funny scene
![What a tool does](story-scene.svg)

## 🎬 Animations
### 🛠 The tool journey
![Tool flow](animation.svg)

### 🧑‍🍳 The code, line by line
![Code walkthrough](code-walkthrough.svg)

## 🧠 Concept
| In Python | In MCP |
|---|---|
| Function name | Tool `name` |
| **Docstring** | `description`: **the model chooses the tool from this** |
| Type hints (`product_id: int`) | `inputSchema` (JSON schema) |
| Default value | The argument is **not required** |
| Return type | `outputSchema` + `structuredContent` (when typed) |
| `raise ToolError("...")` | `isError: true` in the result, with a clear message |

## 👨‍🏫 Building tools in three stages
### Stage 1 · A tool from a function
```python
from mcp.server import MCPServer

mcp = MCPServer("desikart-shop")


@mcp.tool()
def get_product(product_id: int) -> dict:
    """Return the full details of one product by its product_id."""
    return CATALOG[product_id]
```
**Explain:** the decorator registers the function. The client sees `get_product` with the description from the docstring and an `inputSchema` that requires an integer `product_id`.

### Stage 2 · Optional arguments
```python
@mcp.tool()
def search_products(query: str = "", max_price: int | None = None) -> list[dict]:
    """Search DesiKart products by name or category. An empty query returns everything."""
    found = [p for p in CATALOG.values() if query.lower() in (p["name"] + " " + p["category"]).lower()]
    if max_price is not None:
        found = [p for p in found if p["price"] <= max_price]
    return found
```
**Explain:** both arguments have default values, so neither is `required` in the schema. The model may call the tool with either one, both or none.

**Try it:** in the demo, check that `required` is empty in the `inputSchema` of `search_products`.

### Stage 3 · Clear errors with `ToolError`
```python
from mcp.server.mcpserver.exceptions import ToolError


@mcp.tool()
def get_product(product_id: int) -> dict:
    """Return the full details of one product by its product_id."""
    if product_id not in CATALOG:
        raise ToolError(f"Product {product_id} not found. Use search_products to find a valid id.")
    return CATALOG[product_id]
```
**Explain:** `ToolError` becomes a result with `isError: true` and your message. The model reads the message and can correct itself, and the server does not crash.

**Try it:** call `get_product` with `99`, then with `"one"`, then call a tool named `get_prodct`. Compare the three results.

> The complete server is in `shop_server.py` in the parent folder.

### What makes a good tool (even for a small model)
| Rule | Why |
|---|---|
| **The description says what the tool does and when to use it** | The model chooses from it |
| **Simple arguments** (a name rather than an id) | Small models often fill in an `id` incorrectly |
| **Clear error messages** (`"Product 99 not found. Use search_products"`) | The model reads them and corrects itself |
| One tool, one job | Less confusion |
| Typed return value (a Pydantic model) | Machine-readable `structuredContent` |

### Three kinds of failure
| Failure | Who catches it | Result |
|---|---|---|
| Your own `ToolError` | Your code | `isError: true` with your message |
| Wrong type (`"one"` where an `int` is needed) | **The SDK** (your code never runs) | `isError: true` with a validation message |
| Wrong tool name | The SDK | `Unknown tool` |

## 🧠 Key takeaways
| Concept | How to remember it |
|---|---|
| `@mcp.tool()` | The label that turns a function into a tool 🏷 |
| Docstring | The tool's sales pitch; the model reads it 📣 |
| Type hints | The input form; the SDK enforces it 📝 |
| Default value | An optional field on the form |
| `ToolError` | A polite "no" with a reason the model can act on |

## 🔁 Tool call flow
```mermaid
flowchart LR
    F[def + docstring + type hints] --> S[SDK builds inputSchema]
    S --> L[tools/list]
    L --> M[🤖 Model chooses]
    M --> C[tools/call]
    C --> V{SDK: are the arguments valid?}
    V -->|no| E[isError: true]
    V -->|yes| R[Your function] --> O[result]
```

## ▶️ Run it
Open the **▶ Demo** tab in the Classroom. It shows the real `inputSchema` of `search_products`, a success, and all three failures (`ToolError`, wrong type, wrong name), one by one.

From a terminal:
```bash
cd tracks/mcp/mcp_02_tools
python demo.py
```

## ✍️ Practice
Open the **✍ Exercise** tab of this module in the Classroom.

| Level | Task | New concept |
|---|---|---|
| 1 | `schema_from_params(params)` | Type hints → JSON schema (including `required`) |
| 2 | `tool_result(text, is_error)` | The shape of a result |
| 3 | `call_tool_safely(fn, arguments)` | Turning a failure into `isError` |

## 🧪 Try it yourself
Three micro projects: **👋 Hello Tool** → **🔍 Shop Search** → **🛒 Cart Tools**. Write real MCP tools and call them from the **MCP Inspector**.

## 🎯 Quiz
1. How does the model choose a tool? *(by reading its name, description and schema)*
2. What happens to an argument with a default value in the schema? *(it is not required)*
3. Why return `ToolError` instead of letting an exception escape? *(an `isError` result lets the model read the reason and retry, and the server does not crash)*
