"""Demo 02: tools: schema kaise banta hai, success, aur teen tarah ki galtiyan."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from mcp_wire import McpClient, text_of

SERVER = HERE.parent / "shop_server.py"

with McpClient([sys.executable, str(SERVER)]) as client:
    client.initialize()

    print("=== 1) Python function -> JSON schema (type hints ka kamaal) ===")
    tool = next(t for t in client.list_tools() if t["name"] == "search_products")
    print("name        :", tool["name"])
    print("description :", tool["description"])
    print("inputSchema :", json.dumps(tool["inputSchema"], ensure_ascii=False))
    print("   -> 'required' khaali hai kyunki dono arguments ki default value hai.\n")

    print("=== 2) Success ===")
    result = client.call_tool("search_products", {"query": "shoes"})
    print("isError           :", result.get("isError"))
    print("text              :", text_of(result).replace("\n", " ")[:120])
    print("structuredContent :", json.dumps(result.get("structuredContent"), ensure_ascii=False)[:120], "\n")

    print("=== 3) Galti A: tool ne khud ToolError raise kiya (saaf wajah, model sudhaar sakta hai) ===")
    result = client.call_tool("get_product", {"product_id": 99})
    print("isError:", result.get("isError"), "|", text_of(result), "\n")

    print("=== 4) Galti B: galat type bheja (validation SDK karta hai, tumhara code chalta hi nahi) ===")
    result = client.call_tool("get_product", {"product_id": "ek"})
    print("isError:", result.get("isError"), "|", text_of(result).splitlines()[0], "\n")

    print("=== 5) Galti C: tool ka naam hi galat ===")
    result = client.call_tool("get_prodct", {"product_id": 1})
    print("isError:", result.get("isError"), "|", text_of(result))

print("\nSeekh: tool ki 'galti' ko isError ke roop mein wapas karo, taaki MODEL padhke dobara sahi try kar sake.")
