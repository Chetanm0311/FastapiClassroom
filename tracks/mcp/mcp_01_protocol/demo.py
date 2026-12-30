"""Demo 01: the MCP protocol. Watch every JSON-RPC message."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from mcp_wire import McpClient

SERVER = HERE.parent / "shop_server.py"


def show(entries, start=0):
    for entry in entries[start:]:
        arrow = "→→→ client sent  " if entry["dir"].startswith("client") else "←←← server replied"
        text = json.dumps(entry["message"], ensure_ascii=False)
        print(f"{arrow}: {text[:230]}{'…' if len(text) > 230 else ''}")
    print()


with McpClient([sys.executable, str(SERVER)]) as client:
    print("######## 1) HANDSHAKE: initialize (request) -> result -> initialized (notification)")
    client.initialize()
    show(client.trace)
    seen = len(client.trace)

    print("######## 2) tools/list: 'which tools do you have?' (only part of the reply is shown)")
    client.request("tools/list", {})
    show(client.trace, seen)
    seen = len(client.trace)

    print("######## 3) tools/call: 'run check_stock'")
    client.request("tools/call", {"name": "check_stock", "arguments": {"product_name": "keyboard"}})
    show(client.trace, seen)
    seen = len(client.trace)

    print("######## 4) Protocol error: a method that does not exist -> JSON-RPC 'error' (no result)")
    client.request("tools/dance", {})
    show(client.trace, seen)
    seen = len(client.trace)

    print("######## 5) A tool error is different: 'isError': true inside the result (protocol fine, tool failed)")
    client.request("tools/call", {"name": "get_product", "arguments": {"product_id": 99}})
    show(client.trace, seen)

print("Remember: every request has an 'id', and the reply carries the same id. A notification has no id and gets no reply.")
print("Also: stdout carries only the protocol. If the server needs to log, it writes to stderr.")
