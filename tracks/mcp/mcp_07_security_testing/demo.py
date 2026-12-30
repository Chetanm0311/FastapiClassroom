"""Demo 07: security: a path traversal attack, its defence, and testing the server."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from mcp_wire import McpClient, text_of

SERVER = HERE / "notes_servers.py"


def attack(mode: str):
    print(f"\n######## {mode.upper()} server")
    with McpClient([sys.executable, str(SERVER), mode]) as client:
        client.initialize()
        for name in ("todo.txt", "../secret.txt", "../" * 15 + "etc/hosts"):
            result = client.call_tool("read_note", {"name": name})
            text = text_of(result).strip().splitlines()[0][:60] if text_of(result).strip() else "(empty)"
            verdict = "❌ LEAK!" if (not result.get("isError") and name != "todo.txt") else "✅"
            shown = name if len(name) <= 22 else name[:6] + "..." + name[-9:]
            print(f"  read_note({shown!r:26}) -> {'ERROR ' if result.get('isError') else ''}{text}   {verdict}")


print("An attacker (or a misled model) sends a tool a 'name' containing '../' to read a file OUTSIDE the notes folder.")
attack("unsafe")
attack("safe")

print("\n######## Testing the server: a 6-line script (the same checks can run in CI)")
print("""    with McpClient([sys.executable, "notes_servers.py", "safe"]) as c:
        c.initialize()
        result = c.call_tool("read_note", {"name": "../secret.txt"})
        assert result["isError"], "path traversal must be blocked!"
""")
with McpClient([sys.executable, str(SERVER), "safe"]) as client:
    client.initialize()
    assert client.call_tool("read_note", {"name": "../secret.txt"})["isError"]
    print("Test passed ✅: the safe server blocked '../secret.txt'.")

print("\nChecklist: least privilege · never trust inputs · ask the user before risky tools · never put secrets in results.")
