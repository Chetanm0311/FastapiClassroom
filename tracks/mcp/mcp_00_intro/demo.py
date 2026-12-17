"""Demo 00: ek asli MCP server se milo: wo kya-kya offer karta hai?"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))                      # tracks/mcp/ -> mcp_wire.py
from mcp_wire import McpClient, text_of

SERVER = HERE.parent / "shop_server.py"                   # DesiKart ka sample server

print("Hum (client) is server ko subprocess ki tarah chalate hain aur stdin/stdout par baat karte hain...\n")
with McpClient([sys.executable, str(SERVER)]) as client:
    info = client.initialize()
    print("=== 1) Handshake ho gaya ===")
    print("Server ka naam      :", info["serverInfo"]["name"])
    print("Protocol version    :", info["protocolVersion"])
    print("Server kya de sakta :", sorted(info["capabilities"]))

    print("\n=== 2) 🔧 TOOLS (model chalata hai) ===")
    for tool in client.list_tools():
        args = ", ".join(tool["inputSchema"].get("properties", {}))
        print(f"  {tool['name']}({args})\n      {tool['description'][:90]}")

    print("\n=== 3) 📄 RESOURCES (app padhta hai) ===")
    for res in client.list_resources():
        print(f"  {res['uri']}   ({res.get('name')})")
    for tpl in client.list_resource_templates():
        print(f"  {tpl['uriTemplate']}   (template)")

    print("\n=== 4) 💬 PROMPTS (user chunta hai) ===")
    for prompt in client.list_prompts():
        print(f"  {prompt['name']}({', '.join(a['name'] for a in prompt.get('arguments', []))})")

    print("\n=== 5) Ek tool chalake dekho ===")
    result = client.call_tool("search_products", {"query": "mouse"})
    print("search_products(query='mouse') ->", text_of(result).replace("\n", " ")[:150])

print("\nYehi MCP hai: ek standard tareeka jisse koi bhi AI app kisi bhi server ke tools, resources aur prompts dhundh aur use kar sake.")
