"""Demo 07: security: path traversal ka hamla, uska bachav, aur server ko TEST karna."""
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
            text = text_of(result).strip().splitlines()[0][:60] if text_of(result).strip() else "(khaali)"
            verdict = "❌ LEAK!" if (not result.get("isError") and name != "todo.txt") else "✅"
            shown = name if len(name) <= 22 else name[:6] + "..." + name[-9:]
            print(f"  read_note({shown!r:26}) -> {'ERROR ' if result.get('isError') else ''}{text}   {verdict}")


print("Hamlawar (ya bhatka hua model) tool ko aisa 'name' bhejta hai jisme '../' hai, taaki notes folder se BAHAR ki file padh le.")
attack("unsafe")
attack("safe")

print("\n######## Server ko TEST karna: 6 line ka script (yahi checks CI mein bhi chalte hain)")
print("""    with McpClient([sys.executable, "notes_servers.py", "safe"]) as c:
        c.initialize()
        result = c.call_tool("read_note", {"name": "../secret.txt"})
        assert result["isError"], "path traversal band hona chahiye!"
""")
with McpClient([sys.executable, str(SERVER), "safe"]) as client:
    client.initialize()
    assert client.call_tool("read_note", {"name": "../secret.txt"})["isError"]
    print("Test pass ✅: safe server ne '../secret.txt' ko roka.")

print("\nChecklist: least privilege · inputs par bharosa nahi · risky tool se pehle user ki haan · secrets kabhi result mein nahi.")
