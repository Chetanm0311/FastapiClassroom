# 01 · Protocol: JSON-RPC aur stdio 🤝

## 📖 Story
Do log phone par baat kar rahe hain: **pehle "Hello, main Ravi, aap kaun?"** (introduction), phir kaam ki baat. MCP bhi aisa hi hai. Pehle **handshake**, phir **tools/list**, phir **tools/call**.
Aur sabse mazedaar: ye sab **sirf text ki lines** hain jo do programs ek doosre ko **stdin/stdout** se bhejte hain. Jaadu nahi, bas JSON. ✨

### 😄 Funny scene
![Pehli mulaqat](story-scene.svg)

### 🤝 Handshake ka flow
![Handshake flow](animation.svg)

## 🧠 Concept
**JSON-RPC 2.0** teen tarah ke message:
| Message | Keys | Jawab? |
|---|---|---|
| **Request** | `jsonrpc`, **`id`**, `method`, `params` | haan: wahi `id` wala |
| **Response** | `jsonrpc`, `id`, **`result`** *ya* **`error`** | |
| **Notification** | `jsonrpc`, `method` (**`id` nahi**) | nahi |

### Handshake (hamesha pehle)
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
- Client server ko **subprocess** ki tarah chalata hai.
- Client → server: server ki **stdin**. Server → client: server ki **stdout**.
- **Har message ek line** (beech mein newline nahi).
- **Server stdout par sirf protocol likhe.** `print("hello")` ne protocol tod diya! Logs **stderr** par.

### Do tarah ki galtiyan (alag cheezein!)
| | Kahan dikhta hai | Matlab |
|---|---|---|
| **Protocol error** | `error` key (`-32601 Method not found`) | request hi galat thi |
| **Tool error** | `result` ke andar `isError: true` | protocol theek, tool fail hua |

## 🧑‍🍳 Code line by line
![Code walkthrough](code-walkthrough.svg)

```python
msg = {"jsonrpc": "2.0", "id": 1, "method": "tools/call",
       "params": {"name": "add", "arguments": {"a": 2, "b": 3}}}
proc.stdin.write(json.dumps(msg) + "\n")
reply = json.loads(proc.stdout.readline())
```

## ▶ Demo chalao
**▶ Demo** tab: **asli messages** (client → server aur server → client) ek ek karke: handshake, `tools/list`, `tools/call`, ek **protocol error** aur ek **tool error**. Isi ko tum **Inspector** ke 📡 JSON-RPC traffic mein bhi dekhoge.

## ✍️ Practice (✍️ Exercise tab)
| Level | Kaam | Concept |
|---|---|---|
| 1 | `make_request(method, params, request_id)` | request ka dhancha |
| 2 | `make_notification(method, params=None)` | bina `id` |
| 3 | `encode_line(message)` | ek line, ek newline |
| 4 | `parse_reply(line)` | result ya error, galat input |

## 🎯 Quiz
1. Notification mein `id` kyun nahi? *(uska jawab nahi aata)*
2. Server `print()` kare to kya bigadta hai? *(stdout par protocol ke beech kachra aata hai, client parse nahi kar pata)*
3. `isError: true` aur JSON-RPC `error` mein farak? *(tool fail vs request hi galat)*
