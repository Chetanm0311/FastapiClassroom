"""Demo 04: prompts: ready-made templates provided by the server."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from mcp_wire import McpClient

SERVER = HERE.parent / "shop_server.py"

with McpClient([sys.executable, str(SERVER)]) as client:
    client.initialize()

    print("=== 1) prompts/list ===")
    for prompt in client.list_prompts():
        print(json.dumps(prompt, ensure_ascii=False))

    print("\n=== 2) prompts/get: fetch the template with arguments ===")
    result = client.get_prompt("order_summary", {"order_id": "1042"})
    print("description:", result.get("description"))
    for message in result["messages"]:
        print(f"  [{message['role']}] {message['content']['text']}")

    print("\n=== 3) Raw JSON ===")
    print(json.dumps(result, ensure_ascii=False, indent=2))

print("\nWho chooses a prompt? The USER (or the UI), for example through a slash command. The MODEL chooses a tool. The APP chooses a resource.")
print("A prompt does nothing by itself: it is only a template for the messages sent to the model.")
