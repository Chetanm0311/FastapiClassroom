"""Demo 06: MCP with real data: a database, cursor pagination and clear errors."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from mcp_wire import McpClient, text_of

SERVER = HERE / "orders_server.py"          # this module's own server (backed by SQLite)

with McpClient([sys.executable, str(SERVER)]) as client:
    client.initialize()

    print("=== 1) All orders, page by page (cursor) ===")
    cursor, page_no = None, 1
    while True:
        args = {"cursor": cursor} if cursor else {}
        data = client.call_tool("list_orders", args)["structuredContent"]
        ids = [o["id"] for o in data["orders"]]
        print(f"  page {page_no}: orders {ids}   next_cursor={data['next_cursor']!r}")
        cursor, page_no = data["next_cursor"], page_no + 1
        if cursor is None:
            break

    print("\n=== 2) Filter: only 'placed' orders ===")
    data = client.call_tool("list_orders", {"status": "placed"})["structuredContent"]
    print("  ", [(o["id"], o["customer"], o["item"]) for o in data["orders"]])

    print("\n=== 3) A single order ===")
    print("  ", text_of(client.call_tool("get_order", {"order_id": 1002})).replace("\n", " "))

    print("\n=== 4) Not found: a clear error the MODEL can read and correct ===")
    result = client.call_tool("get_order", {"order_id": 9999})
    print("   isError:", result["isError"], "|", text_of(result))

    print("\n=== 5) SQL injection attempt: neutralised by the ? placeholder ===")
    result = client.call_tool("list_orders", {"status": "placed' OR '1'='1"})
    print("   orders returned:", len(result["structuredContent"]["orders"]), "(expected 0)")

print("\nFour rules for real servers: (1) paginate, (2) write clear errors, (3) always use ? placeholders in SQL, (4) write tool descriptions for the model.")
