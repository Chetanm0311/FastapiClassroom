"""Demo 01: MCP ka protocol: har JSON-RPC message apni aankhon se dekho."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from mcp_wire import McpClient

SERVER = HERE.parent / "shop_server.py"


def show(entries, start=0):
    for entry in entries[start:]:
        arrow = "→→→ client bheja " if entry["dir"].startswith("client") else "←←← server ne bheja"
        text = json.dumps(entry["message"], ensure_ascii=False)
        print(f"{arrow}: {text[:230]}{'…' if len(text) > 230 else ''}")
    print()


with McpClient([sys.executable, str(SERVER)]) as client:
    print("######## 1) HANDSHAKE: initialize (request) -> result -> initialized (notification)")
    client.initialize()
    show(client.trace)

    seen = len(client.trace)
    print("######## 2) tools/list: 'tumhare paas kaun se tools hain?' (ek tool ka hi hissa dikha rahe hain)")
    client.request("tools/list", {})
    show(client.trace, seen)

    seen = len(client.trace)
    print("######## 3) tools/call: 'check_stock chalao'")
    client.request("tools/call", {"name": "check_stock", "arguments": {"product_name": "keyboard"}})
    show(client.trace, seen)

    seen = len(client.trace)
    print("######## 4) Galti: aisa method jo hai hi nahi -> JSON-RPC 'error' (result nahi)")
    client.request("tools/dance", {})
    show(client.trace, seen)

    seen = len(client.trace)
    print("######## 5) Tool ki galti alag cheez hai: result ke andar 'isError': true (protocol theek, tool fail)")
    client.request("tools/call", {"name": "get_product", "arguments": {"product_id": 99}})
    show(client.trace, seen)

print("Yaad rakho: har request ka 'id' hota hai, jawab mein wahi id aati hai. Notification mein id nahi hoti, jawab bhi nahi.")
print("Aur stdout par sirf protocol: server ko kuch print karna ho to stderr par.")
