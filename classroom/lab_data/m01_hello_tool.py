"""MCP Lab 1 · Hello Tool: your first MCP server with two tools."""
from .mcp_common import T, call, code_check, tools_list

SERVER = '''from mcp.server import MCPServer

mcp = MCPServer("hello-server")


#<<TODO "add" tool banao: do integers a aur b lo aur unka jod (a + b) return karo. Docstring zaroor likho: model usi se samajhta hai ki tool kya karta hai
@mcp.tool()
def add(a: int, b: int) -> int:
    """Do numbers ka jod nikalta hai (a + b)."""
    return a + b
#--stub
#>>


#<<TODO "greet" tool: name (str) aur optional language (str, default "english"). language "hindi" ho to "Namaste <name>!", warna "Hello <name>!" return karo
@mcp.tool()
def greet(name: str, language: str = "english") -> str:
    """Kisi ko greet karta hai. language "hindi" ya "english" ho sakti hai."""
    if language == "hindi":
        return f"Namaste {name}!"
    return f"Hello {name}!"
#--stub
#>>


if __name__ == "__main__":
    mcp.run()   # stdio: ye server stdout par SIRF protocol likhta hai. print() mat karna!
'''

LAB = {
    "id": "mcp-hello", "number": "01", "emoji": "👋", "short": "Hello Tool", "title": "Hello Tool: add + greet", "level": "Easy",
    "type": "mcp",
    "story": "🔌 Tumhara pehla **MCP server**! Ek MCP server AI ko **tools** (functions) deta hai. Python function likho, `@mcp.tool()` lagao, aur AI use khud bula sakta hai. Type hints se **input schema** apne aap ban jata hai.",
    "tasks": [
        "`add(a, b)` tool: do integers ka jod",
        "`greet(name, language=\"english\")` tool: `hindi` par `Namaste <name>!`, warna `Hello <name>!`",
        "Dono tools ke **docstring** likho (model unhi se tool chunta hai)",
        "Inspector mein **🔌 Connect** karo aur apne tools khud call karke dekho",
    ],
    "manual": ["Connect karne par Tools list mein add aur greet dikhein", "add ko {\"a\": 2, \"b\": 3} se call karo: 5 aaye", "Trace mein `tools/list` aur `tools/call` ke JSON-RPC messages dikhein", "add ko {\"a\": \"x\", \"b\": 1} bhejo: isError true aaye"],
    "hints": [
        "Decorator `@mcp.tool()` function ke theek upar lagta hai.",
        "Type hints (`a: int`) hi JSON schema banate hain. `int` → `\"type\": \"integer\"`.",
        "Default value wala argument (`language=\"english\"`) schema mein **required** nahi hota.",
        "Docstring function ki pehli line ka string hota hai: `\"\"\"Do numbers ka jod.\"\"\"`.",
    ],
    "files": {"server.py": SERVER},
    "backend_tests": [
        T("tools/list mein add aur greet", tools_list(names_include=["add", "greet"])),
        T("Dono tools ka description hai", tools_list(descriptions=["add", "greet"])),
        T("add: a, b integer aur required", tools_list(required={"add": ["a", "b"]}, props={"add": {"a": "integer", "b": "integer"}})),
        T("greet: sirf name required", tools_list(required={"greet": ["name"]}, props={"greet": {"name": "string", "language": "string"}})),
        T("add(2, 3) = 5", call("add", {"a": 2, "b": 3}, text="5")),
        T("add(-4, 1) = -3", call("add", {"a": -4, "b": 1}, text="-3")),
        T("greet (default english)", call("greet", {"name": "Ravi"}, text="Hello Ravi!")),
        T("greet hindi", call("greet", {"name": "Meena", "language": "hindi"}, text="Namaste Meena!")),
        T("add: pehle sahi (3), phir galat type → isError", call("add", {"a": 1, "b": 2}, text="3"), call("add", {"a": "x", "b": 1}, is_error=True)),
    ],
}
