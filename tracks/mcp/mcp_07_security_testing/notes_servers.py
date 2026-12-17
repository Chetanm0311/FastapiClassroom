"""Do servers, EK hi tool 'read_note': pehla khatarnak (unsafe), doosra surakshit (safe). Demo inhe tod ke dikhata hai.

Chalao:  python notes_servers.py unsafe     ya     python notes_servers.py safe
"""
import sys
from pathlib import Path

from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError

NOTES_DIR = Path(__file__).resolve().parent / "notes"      # sirf yahin ke notes padhne chahiye
mode = sys.argv[1] if len(sys.argv) > 1 else "safe"
mcp = MCPServer(f"notes-{mode}")


def safe_join(base: Path, user_path: str) -> Path:
    """user_path ko base ke ANDAR hi rakho. '../' jaise jugaad se bahar nahi nikalne denge."""
    target = (base / user_path).resolve()
    if not target.is_relative_to(base.resolve()):
        raise ValueError("Bahar ka path mana hai")
    return target


@mcp.tool()
def read_note(name: str) -> str:
    """notes folder se ek note padho. name jaise 'todo.txt'."""
    try:
        path = (NOTES_DIR / name) if mode == "unsafe" else safe_join(NOTES_DIR, name)   # unsafe: seedha jod diya!
        return path.read_text(encoding="utf-8")
    except ValueError as exc:
        raise ToolError(str(exc))
    except OSError:
        raise ToolError(f"Note '{name}' nahi mila")


if __name__ == "__main__":
    mcp.run()
