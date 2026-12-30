# 06 · Real-World Servers 🏪

## 🎯 What you will learn
- Return large datasets **page by page** with a cursor.
- Write **clear errors** that the model can read and act on.
- Keep the database safe with **`?` placeholders** instead of f-strings.
- Return **typed output** (`structuredContent`) and know when to use stdio versus Streamable HTTP.

## 📖 Story
So far our servers held a small dictionary of 6 products. The real DesiKart keeps **800,000 orders in a database**.

The model asked: *"Show me all orders."* The server sent back **800,000 rows**. The model's context overflowed and the bill arrived. 💥

Real servers follow a few rules: **return data page by page, write clear errors, protect the database, and retry when an external API fails.**

### 😄 Funny scene
![Real data](story-scene.svg)

## 🎬 Animation: the flow of a real server
![Real-world flow](animation.svg)

## 🧠 Four rules
| Rule | Why | How |
|---|---|---|
| **1. Pagination (cursor)** | Large data does not fit in the model's context | `list_orders(cursor)` returns `{orders, next_cursor}`; no `next_cursor` means the end |
| **2. Clear errors** | The model reads the message and corrects itself | `ToolError("Order 9999 not found. Check list_orders for valid ids.")` |
| **3. Protected database** | Tool arguments cannot be trusted | **Always use `?` placeholders** in SQL, never f-strings |
| **4. Crash-proof** | One failing tool must not bring the server down | `safe_tool`, and retries (for external APIs) |

## 👨‍🏫 Building the orders server in stages
The complete version is in `orders_server.py`.

### Stage 1 · Server and database
```python
import sqlite3

from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from pydantic import BaseModel

mcp = MCPServer("orders-server")

db = sqlite3.connect(":memory:", check_same_thread=False)
db.row_factory = sqlite3.Row
db.execute(
    "CREATE TABLE orders (id INTEGER PRIMARY KEY, customer TEXT, "
    "item TEXT, total INTEGER, status TEXT)"
)
```
**Explain:** an in-memory SQLite database stands in for the real order store. `sqlite3.Row` lets us convert each row to a dictionary.

### Stage 2 · Typed output
```python
PAGE_SIZE = 3


class Order(BaseModel):
    id: int
    customer: str
    item: str
    total: int
    status: str


class OrderPage(BaseModel):
    orders: list[Order]
    next_cursor: str | None
```
**Explain:** when a tool's return type is a Pydantic model, the SDK publishes an `outputSchema` and also returns **`structuredContent`** (machine-readable JSON) alongside the text.

### Stage 3 · Pagination with a cursor
```python
@mcp.tool()
def list_orders(cursor: str | None = None, status: str | None = None) -> OrderPage:
    """List orders page by page (3 per page). Omit the cursor the first time; pass back
    'next_cursor' to get the next page. Optionally filter by status."""
    offset = int(cursor or 0)
    query, params = "SELECT * FROM orders", []
    if status:
        query += " WHERE status = ?"  # bind with ?, never an f-string
        params.append(status)
    rows = db.execute(
        query + " ORDER BY id LIMIT ? OFFSET ?", [*params, PAGE_SIZE + 1, offset]
    ).fetchall()
    page = [Order(**dict(r)) for r in rows[:PAGE_SIZE]]
    next_cursor = str(offset + PAGE_SIZE) if len(rows) > PAGE_SIZE else None
    return OrderPage(orders=page, next_cursor=next_cursor)
```
**Explain:** the query fetches one extra row (`PAGE_SIZE + 1`). If that extra row exists, there is another page and `next_cursor` is set. Otherwise it is `None`.

**Try it:** call `list_orders` with no arguments, then pass the returned `next_cursor` back.

### Stage 4 · Clear errors
```python
@mcp.tool()
def get_order(order_id: int) -> Order:
    """Full details of one order by order_id."""
    row = db.execute("SELECT * FROM orders WHERE id = ?", [order_id]).fetchone()
    if row is None:
        raise ToolError(f"Order {order_id} not found. Check list_orders for a valid id.")
    return Order(**dict(row))


if __name__ == "__main__":
    mcp.run()
```
**Explain:** a `ToolError` becomes a result with `isError: true` and a message the model can read. The message names the next step (`list_orders`), so the model can recover on its own.

### Safe versus unsafe SQL
```python
rows = db.execute("SELECT * FROM orders WHERE status = ?", [status])      # ✅ safe
rows = db.execute(f"SELECT * FROM orders WHERE status = '{status}'")      # ❌ SQL injection
```

### External APIs (async)
Use an `async def` tool when the tool makes a network call (for example with `httpx`). Set a timeout, and retry **only safe operations** (reads), never operations such as payments or placing orders.

### Local versus remote
| Transport | When to use it |
|---|---|
| **stdio** | On your laptop; the host starts the server (used in this course) |
| **Streamable HTTP** | The server lives at a URL, many people use it, and it needs authentication |

## 🧠 Key takeaways
| Concept | How to remember it |
|---|---|
| `next_cursor` | The bookmark in a long book 🔖 |
| `ToolError` | A note that tells the model what to try next |
| `?` placeholder | Data goes in the slot and is never read as SQL |
| `structuredContent` | The same answer, readable by machines |

## 🔁 Pagination flow
```mermaid
flowchart LR
    M[🤖 Model] -->|list_orders| T[🧰 Tool]
    T -->|SELECT ... LIMIT 3| D[(🗄 DB)]
    D --> T
    T -->|orders + next_cursor| M
    M -->|list_orders cursor=3| T
```

## 🎬 Animation: the code, line by line
![Code walkthrough](code-walkthrough.svg)

## ▶️ Run it
Open the **▶ Demo** tab in the Classroom. It uses `orders_server.py` (SQLite) to show: orders page by page (cursor), a filter, a single order, a **clear error**, and an **SQL injection attempt** that fails because of the `?` placeholder.

To run it from the terminal:
```bash
cd tracks/mcp/mcp_06_real_world
python demo.py
```

## ✍️ Practice (✍ Exercise tab)
| Level | Task | New concept |
|---|---|---|
| 1 | `paginate(items, cursor, page_size)` | Pages with a cursor |
| 2 | `safe_tool(fn)` | Turning an exception into a result |
| 3 | `retry(fn, times)` | Trying again a few times |

## 🧪 Try it yourself
1. Connect to `orders_server.py` in the MCP Inspector and call `list_orders` until `next_cursor` is `null`.
2. Call `get_order` with `9999` and read the error message.
3. Pass `status = "placed' OR '1'='1"` to `list_orders` and confirm that no orders are returned.

## 🧩 Micro projects
**📒 Notes Server** (saves to a data file) and **🏁 DesiKart Assistant** (everything combined).

## 🎯 Quiz
1. What does `next_cursor: null` mean? *(there are no more pages)*
2. Why not use an f-string in SQL? *(SQL injection: an argument can rewrite the query)*
3. Why not retry a payment tool? *(the customer could be charged twice)*
