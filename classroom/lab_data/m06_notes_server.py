"""MCP Lab 6 · Notes server: tools that SAVE data to a file, plus a resource that reads it back."""
from .mcp_common import T, call, read, resources_list, tools_list

SERVER = '''import json
from pathlib import Path

from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError

mcp = MCPServer("notes-server")

NOTES_FILE = Path("notes.json")   # server ke folder mein save hota hai: server band hone par bhi data bacha rehta hai


def load_notes() -> list[dict]:
    return json.loads(NOTES_FILE.read_text(encoding="utf-8")) if NOTES_FILE.exists() else []


def save_notes(notes: list[dict]) -> None:
    NOTES_FILE.write_text(json.dumps(notes, ensure_ascii=False), encoding="utf-8")


#<<TODO Tool "add_note(title: str, body: str = "") -> str": title khaali (ya sirf spaces) ho to ToolError("title khaali nahi ho sakta"). Naya note {"id", "title", "body"} (id = aakhri id + 1, pehla note id 1) load_notes se list lo, jodo, save_notes se save karo aur f"Note #{id} save ho gaya" return karo
@mcp.tool()
def add_note(title: str, body: str = "") -> str:
    """Ek naya note save karta hai (title zaroori, body optional)."""
    if not title.strip():
        raise ToolError("title khaali nahi ho sakta")
    notes = load_notes()
    note_id = (notes[-1]["id"] + 1) if notes else 1
    notes.append({"id": note_id, "title": title.strip(), "body": body})
    save_notes(notes)
    return f"Note #{note_id} save ho gaya"
#--stub
#>>


@mcp.tool()
def list_notes() -> list[dict]:
    """Saare notes ki list."""
    return load_notes()


#<<TODO Tool "delete_note(note_id: int) -> str": note na mile to ToolError(f"Note #{note_id} nahi mila"). Warna hatao, save_notes karo aur f"Note #{note_id} hata diya" return karo
@mcp.tool()
def delete_note(note_id: int) -> str:
    """Ek note ko id se hatata hai."""
    notes = load_notes()
    remaining = [n for n in notes if n["id"] != note_id]
    if len(remaining) == len(notes):
        raise ToolError(f"Note #{note_id} nahi mila")
    save_notes(remaining)
    return f"Note #{note_id} hata diya"
#--stub
#>>


#<<TODO Resource "notes://all": saare notes ko text mein return karo, har note ek line: "#<id> <title>: <body>". Koi note nahi ho to "Abhi koi note nahi"
@mcp.resource("notes://all")
def all_notes() -> str:
    """Saare notes ek text mein."""
    notes = load_notes()
    if not notes:
        return "Abhi koi note nahi"
    return "\\n".join(f"#{n['id']} {n['title']}: {n['body']}" for n in notes)
#--stub
#>>


if __name__ == "__main__":
    mcp.run()
'''

LAB = {
    "id": "mcp-notes", "number": "06", "emoji": "📒", "short": "Notes Server", "title": "Notes Server (file mein save)", "level": "Medium", "type": "mcp",
    "story": "📒 Model ke liye **yaaddasht**: notes jo server band hone par bhi na jayein. Tools `notes.json` file mein likhte hain, aur ek **resource** (`notes://all`) saare notes ek saath padhne deta hai. Tool = likhna (kaam), resource = padhna (data): dono ka farak yahin samajh aata hai.",
    "tasks": [
        "`add_note(title, body=\"\")`: khaali title par error, warna file mein save (id 1 se)",
        "`delete_note(note_id)`: na mile to `ToolError`, warna hatao aur save",
        "Resource `notes://all`: saare notes ek text mein (`list_notes` tool pehle se hai)",
    ],
    "manual": ["`add_note {\"title\": \"Packing\", \"body\": \"Kal 10 box\"}`, phir `list_notes`", "Resources mein `notes://all` Read karo: tumhara note dikhe", "`delete_note {\"note_id\": 1}`, phir `notes://all` dobara Read karo", "`add_note {\"title\": \"  \"}`: **isError**"],
    "hints": [
        "`load_notes()` list deta hai, badlo, phir `save_notes(...)`: file mein likhna mat bhoolna.",
        "Naya id: `(notes[-1][\"id\"] + 1) if notes else 1`.",
        "Delete: `[n for n in notes if n[\"id\"] != note_id]` se naya list, lambai same ho to koi note mila hi nahi.",
        "Resource ek simple function hai jo text return kare: `\"\\n\".join(...)`.",
    ],
    "files": {"server.py": SERVER},
    "backend_tests": [
        T("Tools aur resource list mein", tools_list(names_include=["add_note", "list_notes", "delete_note"]), resources_list(uris_include=["notes://all"])),
        T("Dono tools ke descriptions", tools_list(descriptions=["add_note", "delete_note", "list_notes"])),
        T("add_note: sirf title required", tools_list(required={"add_note": ["title"]}, props={"add_note": {"title": "string", "body": "string"}})),
        T("Pehla note: #1", call("add_note", {"title": "Packing", "body": "Kal 10 box"}, text="Note #1 save ho gaya")),
        T("Doosra note: #2", call("add_note", {"title": "A"}), call("add_note", {"title": "B"}, text="Note #2 save ho gaya")),
        T("list_notes", call("add_note", {"title": "A", "body": "x"}), call("add_note", {"title": "B"}), call("list_notes", {}, structured={"result": [{"id": 1, "title": "A", "body": "x"}, {"id": 2, "title": "B", "body": ""}]})),
        T("Khaali list", call("list_notes", {}, structured={"result": []})),
        T("Khaali title → isError", call("add_note", {"title": "   "}, is_error=True, text_contains=["khaali"])),
        T("delete_note", call("add_note", {"title": "A"}), call("add_note", {"title": "B"}), call("delete_note", {"note_id": 1}, text="Note #1 hata diya"), call("list_notes", {}, structured={"result": [{"id": 2, "title": "B", "body": ""}]})),
        T("delete: jo nahi hai → isError", call("delete_note", {"note_id": 9}, is_error=True, text_contains=["9"])),
        T("id delete ke baad dobara use nahi", call("add_note", {"title": "A"}), call("add_note", {"title": "B"}), call("delete_note", {"note_id": 2}), call("add_note", {"title": "C"}, text="Note #2 save ho gaya")),
        T("Resource: khaali", read("notes://all", text="Abhi koi note nahi")),
        T("Resource: notes dikhein", call("add_note", {"title": "Packing", "body": "Kal 10 box"}), read("notes://all", text="#1 Packing: Kal 10 box")),
    ],
}
