"""Demo 03: resources: URI se padhne layak data (fixed resource aur template)."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from mcp_wire import McpClient

SERVER = HERE.parent / "shop_server.py"

with McpClient([sys.executable, str(SERVER)]) as client:
    client.initialize()

    print("=== 1) resources/list: fixed resources ===")
    for res in client.list_resources():
        print(f"  {res['uri']:28} name={res['name']}  mime={res.get('mimeType')}")

    print("\n=== 2) resources/templates/list: {placeholder} wale resources ===")
    for tpl in client.list_resource_templates():
        print(f"  {tpl['uriTemplate']:28} name={tpl['name']}")

    print("\n=== 3) resources/read: fixed URI ===")
    print(json.dumps(client.read_resource("shop://policy/returns"), ensure_ascii=False, indent=2))

    print("\n=== 4) resources/read: template (id URI se nikalti hai) ===")
    for pid in (1, 4):
        content = client.read_resource(f"shop://product/{pid}")["contents"][0]
        print(f"  shop://product/{pid}  ->  {content['text']}")

    print("\n=== 5) Galat URI: JSON-RPC error ===")
    reply = client.request("resources/read", {"uri": "shop://nahi/hai"})
    print("  error:", json.dumps(reply.get("error"), ensure_ascii=False)[:160])

print("\nTool vs Resource: tool = KAAM karwata hai (model chunta hai). Resource = DATA padhne ko deta hai (app / user chunta hai).")
