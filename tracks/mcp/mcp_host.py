"""A tiny MCP HOST: it connects a local Ollama model to an MCP server.

The three roles (this is the heart of MCP):
    MODEL   (llama3.2 via Ollama)  only SEES the tool list and decides: "I want to call search_products(...)"
    HOST    (this file)            shows the tools to the model, runs what the model asks, hands the result back
    SERVER  (shop_server.py)       the real tools, spoken to over MCP (tools/list, tools/call)

    with McpClient([sys.executable, "shop_server.py"]) as client:
        client.initialize()
        result = run_agent("Mouse kitne ka hai?", client)
        print(result["final"], result["steps"])
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "rag"))   # tracks/rag -> minirag (Ollama helpers)
from mcp_wire import McpError, text_of  # noqa: E402
from minirag import OllamaUnavailable, ollama_chat, ollama_chat_model  # noqa: E402,F401

SYSTEM = ("Tum DesiKart ke shopping assistant ho. Rules:\n"
          "1. Products, daam ya stock ke sawaal par HAMESHA pehle tool use karo. Kabhi products ya daam khud mat banao.\n"
          "2. Agar tool error de to jawab mat banao: sahi arguments ke saath dobara try karo, ya bolo ki pata nahi chala.\n"
          "3. Agar sawaal DesiKart se related nahi hai to bolo: 'Main sirf DesiKart ke baare mein madad kar sakta hu.'\n"
          "4. Jawab 1-2 chhote vaakya mein do, simple Hinglish (Roman letters) mein.")


def mcp_tools_to_ollama(tools: list[dict]) -> list[dict]:
    """MCP tool list (tools/list) -> the tool format Ollama's chat API understands."""
    converted = []
    for tool in tools:
        schema = {k: v for k, v in (tool.get("inputSchema") or {}).items() if k != "title"}
        schema.setdefault("type", "object")
        schema.setdefault("properties", {})
        converted.append({"type": "function", "function": {"name": tool["name"], "description": tool.get("description", ""), "parameters": schema}})
    return converted


def run_agent(question: str, client, model: str | None = None, max_steps: int = 5, system: str = SYSTEM, on_step=None) -> dict:
    """The agent loop: ask the model -> if it wants a tool, call it through MCP -> give the result back -> repeat."""
    tools = mcp_tools_to_ollama(client.list_tools())
    messages = [{"role": "system", "content": system}, {"role": "user", "content": question}]
    steps = []
    for _ in range(max_steps):
        message = ollama_chat(messages, tools=tools, model=model)
        calls = message.get("tool_calls") or []
        if not calls:
            return {"final": (message.get("content") or "").strip(), "steps": steps, "model": model or ollama_chat_model()}
        messages.append({"role": "assistant", "content": message.get("content", ""), "tool_calls": calls})
        for call in calls:
            name = call["function"]["name"]
            arguments = call["function"].get("arguments") or {}
            if isinstance(arguments, str):
                arguments = json.loads(arguments or "{}")
            try:
                result = client.call_tool(name, arguments)
                text, is_error = text_of(result), bool(result.get("isError"))
            except McpError as exc:
                text, is_error = f"MCP error: {exc}", True
            step = {"tool": name, "arguments": arguments, "result": text, "is_error": is_error}
            steps.append(step)
            if on_step:
                on_step(step)
            messages.append({"role": "tool", "tool_name": name, "content": text})
    return {"final": "(max steps ke baad ruk gaya)", "steps": steps, "model": model or ollama_chat_model()}
