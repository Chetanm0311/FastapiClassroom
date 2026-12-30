# 08 · The Model Chooses the Tool: Local Ollama + MCP 🤖🔧

## 🎯 What you will learn
- See how a local model (`llama3.2` on Ollama) picks an MCP tool by itself.
- Understand the three roles: model, host and server.
- Follow the agent loop: list tools, ask the model, run the tool, return the result, get the final answer.
- Learn the typical mistakes of a small model and how good tool design reduces them.

## 📖 Story
Until now **we** (the code) called the tools. Now for the real magic: the **model** (`llama3.2`, running on your laptop) will choose the tool itself.

Chotu asked: *"Are Running Shoes in stock?"* The model chose `check_stock("Running Shoes")` on its own. The host ran it through MCP, the result went back to the model, and the model answered: *"Running Shoes are currently out of stock."* ✅

That is an **agent**: a model, tools and a loop.

### 😄 Funny scene
![Three characters](story-scene.svg)

## 🎬 Animation: the agent flow
![Agent flow](animation.svg)

## 🛠 Setup
Same as module 07: start Ollama and run `ollama pull llama3.2` (a small model that supports tool calling). The **🦙 pill** in the Classroom shows whether Ollama is ready.

```bash
ollama pull llama3.2
```
Keep the Ollama app running while you try the demo.

## 🧠 The three characters (again, now for real)
| Character | Who | What it does |
|---|---|---|
| **Model** | `llama3.2` (Ollama) | **Sees** the list of tools and decides: "I need to run `check_stock` with this argument" |
| **Host** | `mcp_host.py` (our code) | Shows the tools to the model, **runs** the calls the model asks for through MCP, and returns the results to the model |
| **Server** | `shop_server.py` | Does the real work |

## 👨‍🏫 Building the agent loop in stages
The helpers `mcp_tools_to_ollama` and `run_agent` live in `mcp_host.py`. The demo wires them to `shop_server.py`.

### Stage 1 · Connect to the server and translate the tools
```python
with McpClient([sys.executable, str(SERVER)]) as client:
    client.initialize()
    ollama_tools = mcp_tools_to_ollama(client.list_tools())
```
**Explain:** the host's first job is translation. An MCP tool (name, description, input schema) becomes an Ollama tool definition. The model sees **only** this list.

**Try it:** run the demo and read the printed JSON of the first tool.

### Stage 2 · Ask the model
```python
message = ollama_chat(messages, tools=tools)  # did the model ask for a tool?
```
**Explain:** the host sends the conversation and the tool list to Ollama. If the model wants a tool, the reply contains `tool_calls`.

### Stage 3 · Run the tool through MCP and return the result
```python
for call in message["tool_calls"]:
    result = client.call_tool(name, args)               # the real work, via MCP
    messages.append({"role": "tool", "content": text})  # send the result back to the model
final = ollama_chat(messages, tools=tools)              # now write the answer
```
**Explain:** the model never runs a tool. The **host** does. The result goes back as a message with `role: "tool"`, and a second call to the model produces the final answer.

### The agent loop
```mermaid
sequenceDiagram
    participant U as User
    participant H as Host
    participant M as Model (Ollama)
    participant S as MCP Server
    U->>H: "Are Running Shoes in stock?"
    H->>S: tools/list
    S-->>H: tools
    H->>M: question + tools (Ollama format)
    M-->>H: tool_calls: check_stock("Running Shoes")
    H->>S: tools/call
    S-->>H: "currently out of stock"
    H->>M: tool result
    M-->>H: "Running Shoes are currently out of stock."
    H-->>U: final answer
```

### The real lesson: mistakes of a small model
In our tests, `llama3.2` (3B) sometimes did the following:

| Mistake | What happened | Defence |
|---|---|---|
| Wrong argument | Sent `product_id=None`, which produced `isError` | Simple tools that work **by name** (`check_stock(product_name)`) |
| Ignored error | Received `isError` but made up an answer (hallucination) | System prompt: *"if a tool returns an error, do not invent an answer"* |
| Out-of-scope question | Called a tool even for "capital of France" | Clear rules in the system prompt |
| Weak Hindi | Awkward Hindi output | Simple English |

> **Tool design lesson:** clear descriptions, simple arguments, clear errors. A bigger model makes fewer mistakes, but these rules help with every model.

## 🧠 Key takeaways
| Concept | How to remember it |
|---|---|
| Model | The brain that decides 🧠 |
| Host | The messenger that runs the tools 🏃 |
| Server | The shop that does the work 🏪 |
| `role: "tool"` message | How the result returns to the model |
| Agent | Model + tools + loop |

## 🎬 Animation: the code, line by line
![Code walkthrough](code-walkthrough.svg)

## ▶️ Run it
Open the **▶ Demo** tab. If Ollama is not ready, the demo only shows how MCP tools are converted into the model's format. If it is ready, the demo asks **4 questions** (right tool, stock check, price, and an out-of-scope question) and prints each `🔧 tool call` of the model together with the server's reply.

From the terminal:
```bash
cd tracks/mcp/mcp_08_agent_with_ollama
python demo.py
```

## 🔬 Test your own server with the model
After you press **🔌 Connect** in any project under **🧩 Micro Projects → MCP**, a **🤖 Ask the model** box appears below the Inspector (when Ollama is ready). Type a question and watch what the model does with **your server's tools**. If a tool description is poor, the model picks the wrong tool, so the effect is immediate.

## ✍️ Practice (✍ Exercise tab)
| Level | Task | New concept |
|---|---|---|
| 1 | `mcp_tools_to_ollama(tools)` | MCP tools → Ollama tools format |
| 2 | `extract_tool_calls(message)` | Extracting the calls the model asked for |
| 3 | `followup_messages(messages, assistant_message, results)` | Returning results to the conversation |

## 🧪 Try it yourself
1. Run the demo and compare the four questions. Which one needs no tool?
2. In a Micro Project, make a tool description vague on purpose and ask the model a question. Does it pick the wrong tool?
3. Ask a question where the tool returns an error and check whether the model invents an answer.

## 🎯 Quiz
1. Does the model run the tool itself? *(no: the model only asks, the **host** runs it)*
2. How does the tool result reach the model? *(as a message with `role: "tool"`)*
3. What if the model hallucinates? *(clear tool descriptions, simple arguments, rules in the system prompt, and testing)*
