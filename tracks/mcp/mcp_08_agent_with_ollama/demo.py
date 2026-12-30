"""Demo 08: the MODEL picks the tool itself: local Ollama (llama3.2) + MCP server = a real AI agent."""
import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from mcp_host import mcp_tools_to_ollama, run_agent
from mcp_wire import McpClient
from minirag import ollama_chat_model, ollama_ready

SERVER = HERE.parent / "shop_server.py"

with McpClient([sys.executable, str(SERVER)]) as client:
    client.initialize()

    print("=== 1) The host's first job: translate MCP tools into the model's format ===")
    ollama_tools = mcp_tools_to_ollama(client.list_tools())
    print(json.dumps(ollama_tools[0], ensure_ascii=False, indent=2)[:700])
    print(f"... ({len(ollama_tools)} tools). The model sees ONLY this list: name, description, arguments.\n")

    if not ollama_ready():
        print("Ollama is not ready, so the model part is skipped. Setup:")
        print("   ollama pull llama3.2      (and keep the Ollama app running)")
        print("Then run this demo again to watch the model choose tools itself.")
        raise SystemExit(0)

    print(f"=== 2) Asli agent: model = {ollama_chat_model()} ===")
    for question in ["I have 1000 rupees. What can I buy in Electronics?",
                     "Are Running Shoes in stock right now?",
                     "What is the price of the Mechanical Keyboard?",
                     "What is the capital of France?"]:
        started = time.time()
        print(f"\n👤 User : {question}")
        result = run_agent(question, client, on_step=lambda s: print(f"   🔧 model chose tool: {s['tool']}({s['arguments']})\n      📥 server replied: {s['result'][:90].replace(chr(10), ' ')!r}{'  ❌ isError' if s['is_error'] else ''}"))
        if not result["steps"]:
            print("   (the model called no tool)")
        print(f"🤖 Model: {result['final'][:240]}   [{time.time() - started:.1f}s]")

print("\nThree roles: the MODEL decides · the HOST shows and runs tools · the SERVER does the real work.")
print("A small model can make mistakes (wrong argument, not calling a tool). Keep tools simple and descriptions clear.")
