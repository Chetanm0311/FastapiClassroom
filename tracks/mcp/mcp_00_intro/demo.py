"""Demo 00: meet a real MCP server and see what it offers."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))                      # tracks/mcp/ -> mcp_wire.py
from mcp_wire import McpClient, text_of

SERVER = HERE.parent / "shop_server.py"                   # DesiKart sample server

print("We (the client) start this server as a subprocess and talk to it over stdin/stdout...\n")
with McpClient([sys.executable, str(SERVER)]) as client:
    info = client.initialize()
    print("=== 1) Handshake complete ===")
    print("Server name         :", info["serverInfo"]["name"])
    print("Protocol version    :", info["protocolVersion"])
    print("Server capabilities :", sorted(info["capabilities"]))

    print("\n=== 2) 🔧 TOOLS (the model calls these) ===")
    for tool in client.list_tools():
        args = ", ".join(tool["inputSchema"].get("properties", {}))
        print(f"  {tool['name']}({args})\n      {tool['description'][:90]}")

    print("\n=== 3) 📄 RESOURCES (the app reads these) ===")
    for res in client.list_resources():
        print(f"  {res['uri']}   ({res.get('name')})")
    for tpl in client.list_resource_templates():
        print(f"  {tpl['uriTemplate']}   (template)")

    print("\n=== 4) 💬 PROMPTS (the user picks these) ===")
    for prompt in client.list_prompts():
        print(f"  {prompt['name']}({', '.join(a['name'] for a in prompt.get('arguments', []))})")

    print("\n=== 5) Call one tool ===")
    result = client.call_tool("search_products", {"query": "mouse"})
    print("search_products(query='mouse') ->", text_of(result).replace("\n", " ")[:150])

print("\nThat is MCP: one standard way for any AI app to discover and use the tools, resources and prompts of any server.")
