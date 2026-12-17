"""Demo 08: MODEL khud tool chunta hai: local Ollama (llama3.2) + MCP server = asli AI agent."""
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

    print("=== 1) Host ka pehla kaam: MCP tools ko model ki bhasha mein badalna ===")
    ollama_tools = mcp_tools_to_ollama(client.list_tools())
    print(json.dumps(ollama_tools[0], ensure_ascii=False, indent=2)[:700])
    print(f"... ({len(ollama_tools)} tools). Model ko BAS ye list dikhti hai: naam, description, arguments.\n")

    if not ollama_ready():
        print("Ollama ready nahi hai, isliye model wala hissa skip. Setup:")
        print("   ollama pull llama3.2      (aur Ollama app chalu rakho)")
        print("Phir ye demo dobara chalao: dekhoge ki model khud tools chunta hai.")
        raise SystemExit(0)

    print(f"=== 2) Asli agent: model = {ollama_chat_model()} ===")
    for question in ["Mere paas 1000 rupaye hain. Electronics mein kya kharid sakta hu?",
                     "Running Shoes abhi stock mein hain kya?",
                     "Mechanical Keyboard ka daam kya hai?",
                     "France ki rajdhani kya hai?"]:
        started = time.time()
        print(f"\n👤 User : {question}")
        result = run_agent(question, client, on_step=lambda s: print(f"   🔧 model ne tool chuna: {s['tool']}({s['arguments']})\n      📥 server ka jawab: {s['result'][:90].replace(chr(10), ' ')!r}{'  ❌ isError' if s['is_error'] else ''}"))
        if not result["steps"]:
            print("   (model ne koi tool nahi chala)")
        print(f"🤖 Model: {result['final'][:240]}   [{time.time() - started:.1f}s]")

print("\nTeen kirdaar: MODEL sochta hai · HOST tools dikhata aur chalata hai · SERVER asli kaam karta hai.")
print("Chhota model galti kar sakta hai (galat argument, tool na chalana). Isliye tool simple rakho aur description saaf likho.")
