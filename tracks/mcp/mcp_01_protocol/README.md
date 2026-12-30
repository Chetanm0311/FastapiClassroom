# 01 · The Protocol: JSON-RPC and stdio 🤝

## 🎯 What you will learn
- The three JSON-RPC 2.0 message types: request, response and notification.
- The MCP handshake and the order of messages that follows it.
- How the stdio transport works, and why a server must never `print()` to stdout.
- The difference between a protocol error and a tool error.

## 📖 Story
Two people meet on a phone call. First comes the introduction ("Hello, I am Ravi, who are you?"), and only then the real conversation. MCP works the same way: first the **handshake**, then `tools/list`, then `tools/call`.

The surprising part is that all of this is **plain lines of text** that two programs exchange over **stdin/stdout**. There is no magic, only JSON. ✨

### 😄 Funny scene
![The first meeting](story-scene.svg)

## 🎬 Animations
### 🤝 The handshake flow
![Handshake flow](animation.svg)

### 🧑‍🍳 The code, line by line
![Code walkthrough](code-walkthrough.svg)

## 🧠 Concept
**JSON-RPC 2.0** has three kinds of message:

| Message | Keys | Reply expected? |
|---|---|---|
| **Request** | `jsonrpc`, **`id`**, `method`, `params` | Yes, with the same `id` |
| **Response** | `jsonrpc`, `id`, **`result`** *or* **`error`** | No |
| **Notification** | `jsonrpc`, `method` (**no `id`**) | No |

## 👨‍🏫 Building the client side in three stages
### Stage 1 · One request, one line
```python
import json

message = {
    "jsonrpc": "2.0",
    "id": 1,
    "method": "tools/call",
    "params": {"name": "add", "arguments": {"a": 2, "b": 3}},
}
line = json.dumps(message) + "\n"
```
**Explain:** a request carries an `id`, a `method` and `params`. On stdio, each message is serialized to JSON on **a single line** and ends with a newline.

### Stage 2 · Send it and read the reply
```python
proc.stdin.write(line)
proc.stdin.flush()
reply = json.loads(proc.stdout.readline())
```
**Explain:** `proc` is the server, started as a subprocess. The client writes to the server's **stdin** and reads one line from its **stdout**. The reply carries the same `id` as the request.

### Stage 3 · A notification has no `id`
```python
notification = {"jsonrpc": "2.0", "method": "notifications/initialized"}
proc.stdin.write(json.dumps(notification) + "\n")
```
**Explain:** a notification says "this happened" and expects no answer, so it has no `id`.

**Try it:** run the demo and find the `id` of each request in the reply that follows it. Then find the one message in the handshake that has no `id`.

### The handshake (always first)
```mermaid
sequenceDiagram
    participant C as Client (Host)
    participant S as Server
    C->>S: initialize {protocolVersion, capabilities, clientInfo}
    S-->>C: result {protocolVersion, capabilities, serverInfo}
    C->>S: notifications/initialized
    C->>S: tools/list
    S-->>C: result {tools: [...]}
    C->>S: tools/call {name, arguments}
    S-->>C: result {content, isError}
```

### Transport: stdio
- The client starts the server as a **subprocess**.
- Client → server goes through the server's **stdin**. Server → client goes through the server's **stdout**.
- **Each message is one line**, with no newline inside it.
- **The server writes only protocol messages to stdout.** A stray `print("hello")` breaks the protocol. Logs go to **stderr**.

### Two kinds of error (they are different things)
| | Where it appears | Meaning |
|---|---|---|
| **Protocol error** | The `error` key (`-32601 Method not found`) | The request itself was wrong |
| **Tool error** | `isError: true` inside `result` | The protocol was fine, but the tool failed |

## 🧠 Key takeaways
| Concept | How to remember it |
|---|---|
| Request | A question with a ticket number (`id`) 🎫 |
| Response | The answer, stamped with the same ticket number |
| Notification | A postcard: no ticket, no reply 📮 |
| Handshake | The introduction before the real conversation |
| stdio | Two pipes: one in, one out. Keep them clean 🚰 |
| Protocol error vs tool error | Wrong question vs a failed task |

## ▶️ Run it
Open the **▶ Demo** tab in the Classroom. It shows the **real messages** one by one, client → server and server → client: the handshake, `tools/list`, `tools/call`, one **protocol error** and one **tool error**. You will see the same messages in the 📡 JSON-RPC traffic panel of the **MCP Inspector**.

From a terminal:
```bash
cd tracks/mcp/mcp_01_protocol
python demo.py
```

## ✍️ Practice
Open the **✍ Exercise** tab of this module in the Classroom.

| Level | Task | New concept |
|---|---|---|
| 1 | `make_request(method, params, request_id)` | The shape of a request |
| 2 | `make_notification(method, params=None)` | A message without an `id` |
| 3 | `encode_line(message)` | One line, one newline |
| 4 | `parse_reply(line)` | Result or error, and invalid input |

## 🧪 Try it yourself
1. Open the MCP Inspector, connect to the shop server and watch the 📡 JSON-RPC traffic during the handshake.
2. Call a tool with a wrong name, then with a wrong argument type, and compare where each error appears.

## 🎯 Quiz
1. Why does a notification have no `id`? *(it gets no reply)*
2. What breaks if the server calls `print()`? *(stray text appears on stdout between protocol messages and the client cannot parse it)*
3. What is the difference between `isError: true` and a JSON-RPC `error`? *(the tool failed vs the request itself was wrong)*
