# 03 · Resources: Data That Can Be Read 📚

## 🎯 What you will learn
- Explain when to expose data as a **resource** instead of a **tool**.
- Define a fixed resource and a **resource template** with a `{placeholder}`.
- Read the URI structure (`scheme://path`) and the three resource methods.
- Recognize that an unknown URI returns a **JSON-RPC error**, not an `isError` result.

## 📖 Story
The DesiKart return policy is a long piece of text. Should it become a tool? It is not an **action**; it is something to **read**. Creating 1,000 tools for 1,000 products would make no sense either.

A **resource** handles both cases. Every item gets an **address (URI)**, like the catalogue numbers in a library. The app (or the user) chooses which item to read. 📖

### 😄 Funny scene
![Library](story-scene.svg)

## 🎬 Animations
### Animation 1: How a resource is read
![Resource flow](animation.svg)

### Animation 2: The code, line by line
![Code walkthrough](code-walkthrough.svg)

## 👨‍🏫 Building resources in three stages
Type each stage live and check it in the MCP Inspector before moving on.

### Stage 1 · A fixed resource
```python
from mcp.server import MCPServer

mcp = MCPServer("desikart-shop")


@mcp.resource("shop://policy/returns")
def returns_policy() -> str:
    """The DesiKart return policy."""
    return "Products can be returned within 7 days of delivery if unused and in original packaging."
```
**Explain:** the string in `@mcp.resource(...)` is the **URI**, the permanent address of this data. The function body runs only when a client reads that URI, and its return value becomes the content.

**Try it:** connect in the Inspector and press **📖 Read** on `shop://policy/returns`.

### Stage 2 · A resource template
```python
@mcp.resource("shop://product/{product_id}")
def product_card(product_id: int) -> str:
    """A short text card for one product."""
    ...
```
**Explain:** `{product_id}` is a placeholder. One rule serves every product: `shop://product/1`, `shop://product/4`, and so on. The value is taken from the URI and passed to the function, converted to `int` by the type hint.

**Try it:** read `shop://product/1`, then `shop://product/4`.

### Stage 3 · Unknown URI
```python
@mcp.resource("shop://product/{product_id}")
def product_card(product_id: int) -> str:
    if product_id not in CATALOG:
        raise ValueError(f"Product {product_id} not found")
    p = CATALOG[product_id]
    return f"{p['name']} ({p['category']}): Rs {p['price']}, stock {p['stock']}"
```
**Explain:** a missing resource is a protocol-level failure. The client receives a **JSON-RPC error**, which is different from a tool failure reported through an `isError` result.

**Try it:** read `shop://product/99` and `shop://missing/item` and compare the errors.

> The running server for this module is `tracks/mcp/shop_server.py`.

## 🧠 Key takeaways
| | Tool | Resource |
|---|---|---|
| What it is | An **action** (function) | **Data** (text or blob) |
| Who chooses it | The **model** | The **app / user** |
| Side effects | Allowed | Should not have any (read only) |
| Example | `check_stock(name)` | `shop://policy/returns` |

### URI structure
`shop://product/7` has the **scheme** `shop` and the **path** `product/7`. You choose the scheme yourself (`shop://`, `notes://`, `file://`).

| Method | Purpose |
|---|---|
| `resources/list` | List the fixed resources |
| `resources/templates/list` | List the templates that contain `{...}` |
| `resources/read` | Read one URI. Returns `contents: [{uri, mimeType, text}]` |

> An unknown URI produces a **JSON-RPC error** (the resource was not found). It does not produce an `isError` result. This is the difference from a tool.

## 🔁 Flow
```mermaid
sequenceDiagram
    participant A as App
    participant S as Server
    A->>S: resources/list
    S-->>A: [shop://policy/returns, ...]
    A->>S: resources/read {uri: shop://product/7}
    S-->>A: contents: [{text: "Wireless Mouse ..."}]
```

## ▶️ Run it
Open the **▶ Demo** tab of this module in the Classroom. It shows a fixed resource, the template (`shop://product/1` and `shop://product/4`), and the error for an unknown URI. To run it from a terminal:
```bash
cd tracks/mcp/mcp_03_resources
python demo.py
```

## ✍️ Practice (✍️ Exercise tab)
| Level | Task | Concept |
|---|---|---|
| 1 | `parse_uri(uri)` | Scheme and path |
| 2 | `match_template(template, uri)` | Extracting the value of `{pid}` |
| 3 | `resource_contents(uri, text, mime)` | The shape of a `resources/read` reply |

## 🧪 Try it yourself: Micro Project
**📄 Store Policies:** write your own resources and a template in the Lab, then press **📖 Read** in the MCP Inspector.

## 🎯 Quiz
1. Why should a resource have no side effects? *(The app may read it at any time, so reading must not change anything without the user knowing.)*
2. What is the benefit of a template? *(One rule serves all products.)*
3. When do you choose a resource and when a tool? *(Reading data is a resource; performing an action is a tool.)*
