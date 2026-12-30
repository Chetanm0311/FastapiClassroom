"""Demo 02: tools. How the schema is built, a success, and three kinds of errors."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from mcp_wire import McpClient, text_of

SERVER = HERE.parent / "shop_server.py"

with McpClient([sys.executable, str(SERVER)]) as client:
    client.initialize()

    print("=== 1) Python function -> JSON schema (powered by type hints) ===")
    tool = next(t for t in client.list_tools() if t["name"] == "search_products")
    print("name        :", tool["name"])
    print("description :", tool["description"])
    print("inputSchema :", json.dumps(tool["inputSchema"], ensure_ascii=False))
    print("   -> 'required' is empty because both arguments have default values.\n")

    print("=== 2) Success ===")
    result = client.call_tool("search_products", {"query": "shoes"})
    print("isError           :", result.get("isError"))
    print("text              :", text_of(result).replace("\n", " ")[:120])
    print("structuredContent :", json.dumps(result.get("structuredContent"), ensure_ascii=False)[:120], "\n")

    print("=== 3) Error A: the tool raised ToolError itself (clear reason, the model can correct itself) ===")
    result = client.call_tool("get_product", {"product_id": 99})
    print("isError:", result.get("isError"), "|", text_of(result), "\n")

    print("=== 4) Error B: wrong argument type (the SDK validates, your code never runs) ===")
    result = client.call_tool("get_product", {"product_id": "ek"})
    print("isError:", result.get("isError"), "|", text_of(result).splitlines()[0], "\n")

    print("=== 5) Error C: the tool name itself is wrong ===")
    result = client.call_tool("get_prodct", {"product_id": 1})
    print("isError:", result.get("isError"), "|", text_of(result))

print("\nTakeaway: return a tool failure as isError so the MODEL can read it and try again correctly.")
