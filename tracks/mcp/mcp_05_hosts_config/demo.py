"""Demo 05: how a host (Kiro / Claude Desktop / Cursor) reads mcp.json and launches a server, and the mistakes that commonly occur."""
import json
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from mcp_wire import McpClient, McpError

SERVER = (HERE.parent / "shop_server.py").resolve()

good = {"mcpServers": {"desikart": {"command": sys.executable, "args": [str(SERVER)], "env": {"SHOP_MODE": "demo"}}}}
bad_relative = {"mcpServers": {"desikart": {"command": sys.executable, "args": ["shop_server.py"]}}}   # relative path!

print("=== 1) Kiro config: .kiro/settings/mcp.json (Claude Desktop and Cursor use a similar file) ===")
print(json.dumps(good, indent=2))


def host_launch(config: dict, working_dir: str):
    """What a host does: read the config, start a subprocess from command + args, perform the handshake, list the tools."""
    for name, entry in config["mcpServers"].items():
        print(f"\n[host] '{name}' starting {entry['command']} {' '.join(entry['args'])}   (cwd={working_dir})")
        try:
            with McpClient([entry["command"], *entry["args"]], cwd=working_dir, env=entry.get("env"), timeout=6) as client:
                client.initialize()
                tools = [t["name"] for t in client.list_tools()]
                print(f"[host] 🟢 '{name}' connected. Tools: {tools}")
        except McpError as exc:
            first_line = str(exc).strip().splitlines()[-1] if str(exc).strip() else "(no details)"
            print(f"[host] 🔴 '{name}' failed to start -> {first_line[:140]}")


print("\n=== 2) Correct config (absolute path): works no matter which folder the host runs from ===")
host_launch(good, tempfile.gettempdir())

print("\n=== 3) Mistake: RELATIVE path. The host runs from its own folder, not from your project folder ===")
host_launch(bad_relative, tempfile.gettempdir())

print("\nRemember: (1) use an absolute path, (2) use the path of the correct (venv) Python, (3) the server must not print() to stdout,")
print("(4) after changing the config, reconnect or restart the server in the host.")
