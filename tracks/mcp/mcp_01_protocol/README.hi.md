# 01 · Protocol: JSON-RPC और stdio 🤝

## 🎯 आप क्या सीखेंगे
- JSON-RPC 2.0 के तीन प्रकार के message: request, response और notification।
- MCP handshake और उसके बाद messages का क्रम।
- stdio transport कैसे काम करता है, और server को stdout पर `print()` क्यों नहीं करना चाहिए।
- protocol error और tool error में अंतर।

## 📖 कहानी
दो लोग फ़ोन पर बात कर रहे हैं। पहले परिचय होता है ("नमस्ते, मैं रवि हूँ, आप कौन?"), उसके बाद असली बातचीत। MCP भी ऐसे ही चलता है: पहले **handshake**, फिर `tools/list`, फिर `tools/call`।

सबसे दिलचस्प बात यह है कि यह सब **सादे text की पंक्तियाँ** हैं, जिन्हें दो programs **stdin/stdout** के ज़रिए एक-दूसरे को भेजते हैं। इसमें कोई जादू नहीं है, सिर्फ़ JSON है। ✨

### 😄 मज़ेदार दृश्य
![पहली मुलाक़ात](story-scene.svg)

## 🎬 ऐनिमेशन
### 🤝 Handshake का प्रवाह
![Handshake का प्रवाह](animation.svg)

### 🧑‍🍳 कोड, पंक्ति दर पंक्ति
![कोड की व्याख्या](code-walkthrough.svg)

## 🧠 अवधारणा
**JSON-RPC 2.0** में तीन प्रकार के message होते हैं:

| Message | Keys | जवाब आता है? |
|---|---|---|
| **Request** | `jsonrpc`, **`id`**, `method`, `params` | हाँ, उसी `id` के साथ |
| **Response** | `jsonrpc`, `id`, **`result`** *या* **`error`** | नहीं |
| **Notification** | `jsonrpc`, `method` (**`id` नहीं**) | नहीं |

## 👨‍🏫 तीन चरणों में client का हिस्सा बनाएँ
### चरण 1 · एक request, एक पंक्ति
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
**समझाइए:** request में `id`, `method` और `params` होते हैं। stdio पर हर message JSON में बदलकर **एक ही पंक्ति** में लिखा जाता है और newline पर समाप्त होता है।

### चरण 2 · भेजें और जवाब पढ़ें
```python
proc.stdin.write(line)
proc.stdin.flush()
reply = json.loads(proc.stdout.readline())
```
**समझाइए:** `proc` वह server है जिसे subprocess के रूप में शुरू किया गया है। client server की **stdin** में लिखता है और उसकी **stdout** से एक पंक्ति पढ़ता है। जवाब में वही `id` आती है जो request में थी।

### चरण 3 · notification में `id` नहीं होती
```python
notification = {"jsonrpc": "2.0", "method": "notifications/initialized"}
proc.stdin.write(json.dumps(notification) + "\n")
```
**समझाइए:** notification बताती है कि "यह हो गया", और उसका उत्तर नहीं आता, इसलिए उसमें `id` नहीं होती।

**करके देखें:** demo चलाएँ और हर request की `id` उसके बाद आए जवाब में खोजें। फिर handshake का वह एक message ढूँढें जिसमें `id` नहीं है।

### Handshake (हमेशा सबसे पहले)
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
- client, server को **subprocess** के रूप में शुरू करता है।
- client → server का रास्ता server की **stdin** है। server → client का रास्ता server की **stdout** है।
- **हर message एक पंक्ति** का होता है, उसके बीच में newline नहीं होती।
- **server stdout पर सिर्फ़ protocol के message लिखे।** एक अनचाहा `print("hello")` भी protocol तोड़ देता है। logs **stderr** पर जाएँ।

### दो प्रकार की गलतियाँ (ये अलग चीज़ें हैं)
| | कहाँ दिखती है | मतलब |
|---|---|---|
| **Protocol error** | `error` key (`-32601 Method not found`) | request ही गलत थी |
| **Tool error** | `result` के अंदर `isError: true` | protocol सही था, पर tool विफल हुआ |

## 🧠 मुख्य बातें
| अवधारणा | कैसे याद रखें |
|---|---|
| Request | टोकन नंबर (`id`) वाला सवाल 🎫 |
| Response | उसी टोकन नंबर की मुहर लगा जवाब |
| Notification | पोस्टकार्ड: न टोकन, न जवाब 📮 |
| Handshake | असली बातचीत से पहले का परिचय |
| stdio | दो पाइप: एक अंदर, एक बाहर। इन्हें साफ़ रखें 🚰 |
| Protocol error बनाम tool error | गलत सवाल बनाम विफल काम |

## ▶️ चलाकर देखें
Classroom में **▶ Demo** tab खोलें। यह **असली messages** एक-एक करके दिखाता है, client → server और server → client: handshake, `tools/list`, `tools/call`, एक **protocol error** और एक **tool error**। यही messages आप **MCP Inspector** के 📡 JSON-RPC traffic में भी देखेंगे।

terminal से:
```bash
cd tracks/mcp/mcp_01_protocol
python demo.py
```

## ✍️ अभ्यास
Classroom में इस module का **✍ Exercise** tab खोलें।

| स्तर | कार्य | नई अवधारणा |
|---|---|---|
| 1 | `make_request(method, params, request_id)` | request की बनावट |
| 2 | `make_notification(method, params=None)` | बिना `id` का message |
| 3 | `encode_line(message)` | एक पंक्ति, एक newline |
| 4 | `parse_reply(line)` | result या error, और अमान्य input |

## 🧪 खुद करके देखें
1. MCP Inspector खोलें, shop server से जुड़ें और handshake के दौरान 📡 JSON-RPC traffic देखें।
2. किसी tool को गलत नाम से call करें, फिर गलत argument type के साथ call करें, और देखें कि हर error कहाँ दिखता है।

## 🎯 प्रश्नोत्तरी
1. notification में `id` क्यों नहीं होती? *(उसका जवाब नहीं आता)*
2. server `print()` करे तो क्या बिगड़ता है? *(stdout पर protocol messages के बीच अनचाहा text आ जाता है और client उसे parse नहीं कर पाता)*
3. `isError: true` और JSON-RPC `error` में क्या अंतर है? *(tool विफल हुआ बनाम request ही गलत थी)*
