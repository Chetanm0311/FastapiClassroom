# 01 · Protocol: JSON-RPC आणि stdio 🤝

## 🎯 तुम्ही काय शिकाल
- JSON-RPC 2.0 चे तीन प्रकारचे message: request, response आणि notification.
- MCP handshake आणि त्यानंतरचा messages चा क्रम.
- stdio transport कसा चालतो, आणि server ने stdout वर `print()` का करू नये.
- protocol error आणि tool error मधील फरक.

## 📖 गोष्ट
दोन माणसे फोनवर बोलत आहेत. आधी ओळख होते ("नमस्कार, मी रवी, तुम्ही कोण?"), मग खरे बोलणे सुरू होते. MCP सुद्धा असेच चालते: आधी **handshake**, मग `tools/list`, मग `tools/call`.

सर्वात मजेशीर गोष्ट म्हणजे हे सर्व **साध्या text च्या ओळी** आहेत, ज्या दोन programs **stdin/stdout** द्वारे एकमेकांना पाठवतात. यात जादू नाही, फक्त JSON आहे. ✨

### 😄 गंमतीशीर दृश्य
![पहिली भेट](story-scene.svg)

## 🎬 ॲनिमेशन
### 🤝 Handshake चा प्रवाह
![Handshake चा प्रवाह](animation.svg)

### 🧑‍🍳 कोड, ओळी ओळीने
![कोडचे स्पष्टीकरण](code-walkthrough.svg)

## 🧠 संकल्पना
**JSON-RPC 2.0** मध्ये तीन प्रकारचे message असतात:

| Message | Keys | उत्तर येते का? |
|---|---|---|
| **Request** | `jsonrpc`, **`id`**, `method`, `params` | हो, त्याच `id` सह |
| **Response** | `jsonrpc`, `id`, **`result`** *किंवा* **`error`** | नाही |
| **Notification** | `jsonrpc`, `method` (**`id` नाही**) | नाही |

## 👨‍🏫 तीन टप्प्यांत client चा भाग बनवा
### टप्पा 1 · एक request, एक ओळ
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
**समजावून सांगा:** request मध्ये `id`, `method` आणि `params` असतात. stdio वर प्रत्येक message JSON मध्ये रूपांतरित होऊन **एकाच ओळीत** लिहिला जातो आणि newline ने संपतो.

### टप्पा 2 · पाठवा आणि उत्तर वाचा
```python
proc.stdin.write(line)
proc.stdin.flush()
reply = json.loads(proc.stdout.readline())
```
**समजावून सांगा:** `proc` हा subprocess म्हणून सुरू केलेला server आहे. client server च्या **stdin** मध्ये लिहितो आणि त्याच्या **stdout** मधून एक ओळ वाचतो. उत्तरात request मधीलच `id` येते.

### टप्पा 3 · notification ला `id` नसते
```python
notification = {"jsonrpc": "2.0", "method": "notifications/initialized"}
proc.stdin.write(json.dumps(notification) + "\n")
```
**समजावून सांगा:** notification "हे घडले" असे कळवते, आणि त्याचे उत्तर येत नाही, म्हणून त्यात `id` नसते.

**करून पाहा:** demo चालवा आणि प्रत्येक request ची `id` त्यानंतरच्या उत्तरात शोधा. मग handshake मधील `id` नसलेला तो एक message शोधा.

### Handshake (नेहमी सर्वात आधी)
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
- client, server ला **subprocess** म्हणून सुरू करतो.
- client → server मार्ग server ची **stdin** आहे. server → client मार्ग server ची **stdout** आहे.
- **प्रत्येक message एक ओळ** असतो, त्याच्या मध्ये newline नसते.
- **server ने stdout वर फक्त protocol चे message लिहावेत.** एक अनावश्यक `print("hello")` सुद्धा protocol मोडतो. logs **stderr** वर जावेत.

### दोन प्रकारच्या चुका (या वेगळ्या गोष्टी आहेत)
| | कुठे दिसते | अर्थ |
|---|---|---|
| **Protocol error** | `error` key (`-32601 Method not found`) | request च चुकीची होती |
| **Tool error** | `result` च्या आत `isError: true` | protocol बरोबर होता, पण tool अयशस्वी झाला |

## 🧠 महत्त्वाचे मुद्दे
| संकल्पना | कशी लक्षात ठेवाल |
|---|---|
| Request | टोकन क्रमांक (`id`) असलेला प्रश्न 🎫 |
| Response | त्याच टोकन क्रमांकाचा शिक्का असलेले उत्तर |
| Notification | पोस्टकार्ड: टोकन नाही, उत्तर नाही 📮 |
| Handshake | खऱ्या बोलण्याआधीची ओळख |
| stdio | दोन नळ्या: एक आत, एक बाहेर. त्या स्वच्छ ठेवा 🚰 |
| Protocol error विरुद्ध tool error | चुकीचा प्रश्न विरुद्ध अयशस्वी काम |

## ▶️ चालवून पाहा
Classroom मध्ये **▶ Demo** tab उघडा. तो **खरे messages** एकेक करून दाखवतो, client → server आणि server → client: handshake, `tools/list`, `tools/call`, एक **protocol error** आणि एक **tool error**. हेच messages तुम्हाला **MCP Inspector** च्या 📡 JSON-RPC traffic मध्येही दिसतील.

terminal मधून:
```bash
cd tracks/mcp/mcp_01_protocol
python demo.py
```

## ✍️ सराव
Classroom मध्ये या module चा **✍ Exercise** tab उघडा.

| पातळी | काम | नवीन संकल्पना |
|---|---|---|
| 1 | `make_request(method, params, request_id)` | request ची रचना |
| 2 | `make_notification(method, params=None)` | `id` नसलेला message |
| 3 | `encode_line(message)` | एक ओळ, एक newline |
| 4 | `parse_reply(line)` | result किंवा error, आणि अवैध input |

## 🧪 स्वतः करून पाहा
1. MCP Inspector उघडा, shop server शी जोडा आणि handshake दरम्यानचा 📡 JSON-RPC traffic पाहा.
2. एखादा tool चुकीच्या नावाने call करा, मग चुकीच्या argument type सह call करा, आणि प्रत्येक error कुठे दिसतो ते तपासा.

## 🎯 प्रश्नमंजुषा
1. notification ला `id` का नसते? *(त्याचे उत्तर येत नाही)*
2. server ने `print()` केले तर काय बिघडते? *(stdout वर protocol messages च्या मध्ये अनावश्यक text येतो आणि client त्याचे parse करू शकत नाही)*
3. `isError: true` आणि JSON-RPC `error` मध्ये काय फरक आहे? *(tool अयशस्वी झाला विरुद्ध request च चुकीची होती)*
