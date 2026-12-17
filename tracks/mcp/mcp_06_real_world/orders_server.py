"""Asli-jaisa server: orders ek (in-memory) SQLite database mein, pagination, aur saaf errors."""
import sqlite3

from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from pydantic import BaseModel

mcp = MCPServer("orders-server")

db = sqlite3.connect(":memory:", check_same_thread=False)
db.row_factory = sqlite3.Row
db.execute("CREATE TABLE orders (id INTEGER PRIMARY KEY, customer TEXT, item TEXT, total INTEGER, status TEXT)")
db.executemany("INSERT INTO orders VALUES (?, ?, ?, ?, ?)", [
    (1001, "Ravi", "Wireless Mouse", 799, "delivered"), (1002, "Meena", "Cotton T-Shirt", 499, "shipped"),
    (1003, "Ravi", "USB-C Cable", 199, "placed"), (1004, "Sita", "Running Shoes", 1999, "delivered"),
    (1005, "Arjun", "Basmati Rice 5kg", 650, "cancelled"), (1006, "Meena", "Mechanical Keyboard", 2499, "shipped"),
    (1007, "Ravi", "Basmati Rice 5kg", 650, "placed"), (1008, "Sita", "Cotton T-Shirt", 499, "delivered"),
])
db.commit()
PAGE_SIZE = 3


class Order(BaseModel):
    id: int
    customer: str
    item: str
    total: int
    status: str


class OrderPage(BaseModel):
    """Typed return = SDK 'outputSchema' banata hai aur jawab mein 'structuredContent' bhi deta hai (machine-readable)."""
    orders: list[Order]
    next_cursor: str | None


@mcp.tool()
def list_orders(cursor: str | None = None, status: str | None = None) -> OrderPage:
    """Orders ki list, PAGE-BY-PAGE (har page mein 3). Pehli baar cursor mat do; jawab mein 'next_cursor' aaye to wahi agle page ke liye do. status se filter kar sakte ho (placed/shipped/delivered/cancelled)."""
    offset = int(cursor or 0)
    query, params = "SELECT * FROM orders", []
    if status:
        query += " WHERE status = ?"          # ? se bharo, kabhi f-string se nahi (SQL injection se bachav)
        params.append(status)
    rows = db.execute(query + " ORDER BY id LIMIT ? OFFSET ?", [*params, PAGE_SIZE + 1, offset]).fetchall()
    page = [Order(**dict(r)) for r in rows[:PAGE_SIZE]]
    return OrderPage(orders=page, next_cursor=str(offset + PAGE_SIZE) if len(rows) > PAGE_SIZE else None)


@mcp.tool()
def get_order(order_id: int) -> Order:
    """Ek order ki poori detail order_id se."""
    row = db.execute("SELECT * FROM orders WHERE id = ?", [order_id]).fetchone()
    if row is None:
        raise ToolError(f"Order {order_id} nahi mila. list_orders se sahi id dekho.")
    return Order(**dict(row))


if __name__ == "__main__":
    mcp.run()
