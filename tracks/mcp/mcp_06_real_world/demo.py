"""Demo 06: asli data ke saath MCP: database, pagination (cursor) aur saaf errors."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from mcp_wire import McpClient, text_of

SERVER = HERE / "orders_server.py"          # is module ka apna server (SQLite ke saath)

with McpClient([sys.executable, str(SERVER)]) as client:
    client.initialize()

    print("=== 1) Saare orders page-by-page (cursor) ===")
    cursor, page_no = None, 1
    while True:
        args = {"cursor": cursor} if cursor else {}
        data = client.call_tool("list_orders", args)["structuredContent"]
        ids = [o["id"] for o in data["orders"]]
        print(f"  page {page_no}: orders {ids}   next_cursor={data['next_cursor']!r}")
        cursor, page_no = data["next_cursor"], page_no + 1
        if cursor is None:
            break

    print("\n=== 2) Filter: sirf 'placed' orders ===")
    data = client.call_tool("list_orders", {"status": "placed"})["structuredContent"]
    print("  ", [(o["id"], o["customer"], o["item"]) for o in data["orders"]])

    print("\n=== 3) Ek order ===")
    print("  ", text_of(client.call_tool("get_order", {"order_id": 1002})).replace("\n", " "))

    print("\n=== 4) Nahi mila: saaf error jo MODEL padhke sudhaar sake ===")
    result = client.call_tool("get_order", {"order_id": 9999})
    print("   isError:", result["isError"], "|", text_of(result))

    print("\n=== 5) SQL injection ki koshish: ? placeholder ki wajah se bekaar ===")
    result = client.call_tool("list_orders", {"status": "placed' OR '1'='1"})
    print("   orders mile:", len(result["structuredContent"]["orders"]), "(0 hona chahiye)")

print("\nAsli server ke 4 rules: (1) page-by-page do, (2) error saaf likho, (3) SQL mein hamesha ? lagao, (4) tool ka description model ke liye likho.")
