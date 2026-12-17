"""Demo 05: host (Kiro / Claude Desktop / Cursor) mcp.json padhke server kaise chalata hai: aur kaun si galtiyan aati hain."""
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

print("=== 1) Kiro ki config: .kiro/settings/mcp.json (Claude Desktop / Cursor mein bhi aisi hi) ===")
print(json.dumps(good, indent=2))


def host_launch(config: dict, working_dir: str):
    """Host ka kaam: config padho -> command + args se subprocess chalao -> handshake -> tools gino."""
    for name, entry in config["mcpServers"].items():
        print(f"\n[host] '{name}' start kar raha hu: {entry['command']} {' '.join(entry['args'])}   (cwd={working_dir})")
        try:
            with McpClient([entry["command"], *entry["args"]], cwd=working_dir, env=entry.get("env"), timeout=6) as client:
                client.initialize()
                tools = [t["name"] for t in client.list_tools()]
                print(f"[host] 🟢 '{name}' connected. Tools: {tools}")
        except McpError as exc:
            first_line = str(exc).strip().splitlines()[-1] if str(exc).strip() else "(koi detail nahi)"
            print(f"[host] 🔴 '{name}' start nahi hua -> {first_line[:140]}")


print("\n=== 2) Sahi config (absolute path): host kisi bhi folder se chalaye, chalta hai ===")
host_launch(good, tempfile.gettempdir())

print("\n=== 3) Galti: RELATIVE path. Host apne folder se chalata hai, tumhare project folder se nahi ===")
host_launch(bad_relative, tempfile.gettempdir())

print("\nYaad rakho: (1) absolute path, (2) sahi python (venv wala) ka path, (3) server stdout par print() na kare,")
print("(4) config badalne ke baad host mein server reconnect / restart karo.")
