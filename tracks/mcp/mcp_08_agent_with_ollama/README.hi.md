# 08 · Model ख़ुद tool चुनता है: local Ollama + MCP 🤖🔧

## 🎯 आप क्या सीखेंगे
- देखना कि local model (Ollama पर `llama3.2`) MCP tool ख़ुद कैसे चुनता है।
- तीन भूमिकाएँ समझना: model, host और server।
- agent loop समझना: tools की सूची, model से पूछना, tool चलाना, result लौटाना, अंतिम उत्तर पाना।
- छोटे model की आम गलतियाँ और अच्छे tool design से उन्हें कम करने के तरीक़े जानना।

## 📖 कहानी
अब तक tools **हम** (कोड) चलाते थे। अब असली जादू: **model** (`llama3.2`, आपके laptop पर) tool ख़ुद चुनेगा।

Chotu ने पूछा: *"क्या Running Shoes stock में हैं?"* model ने ख़ुद `check_stock("Running Shoes")` चुना। host ने उसे MCP से चलाया, result model को मिला, और model ने उत्तर लिखा: *"Running Shoes अभी stock में नहीं हैं।"* ✅

यही है **agent**: model, tools और एक loop।

### 😄 मज़ेदार दृश्य
![तीन किरदार](story-scene.svg)

## 🎬 ऐनिमेशन: agent का flow
![Agent flow](animation.svg)

## 🛠 Setup
मॉड्यूल 07 जैसा: Ollama चालू करें और `ollama pull llama3.2` चलाएँ (tool calling वाला छोटा model)। Classroom का **🦙 pill** बताता है कि Ollama तैयार है या नहीं।

```bash
ollama pull llama3.2
```
demo आज़माते समय Ollama app चालू रखें।

## 🧠 तीन किरदार (फिर से, अब असली)
| किरदार | कौन | क्या करता है |
|---|---|---|
| **Model** | `llama3.2` (Ollama) | tools की सूची **देखता** है और तय करता है: "मुझे इस argument के साथ `check_stock` चलाना है" |
| **Host** | `mcp_host.py` (हमारा कोड) | tools model को दिखाता है, model की माँगी हुई call को MCP से **चलाता** है, और result model को लौटाता है |
| **Server** | `shop_server.py` | असली काम करता है |

## 👨‍🏫 Agent loop को चरणों में बनाएँ
सहायक functions `mcp_tools_to_ollama` और `run_agent` `mcp_host.py` में हैं। demo इन्हें `shop_server.py` से जोड़ता है।

### चरण 1 · Server से जुड़ें और tools का अनुवाद करें
```python
with McpClient([sys.executable, str(SERVER)]) as client:
    client.initialize()
    ollama_tools = mcp_tools_to_ollama(client.list_tools())
```
**समझाइए:** host का पहला काम अनुवाद है। MCP tool (नाम, विवरण, input schema) Ollama की tool परिभाषा बन जाता है। model को **सिर्फ़** यही सूची दिखती है।

**करके देखें:** demo चलाएँ और पहले tool का छपा हुआ JSON पढ़ें।

### चरण 2 · Model से पूछें
```python
message = ollama_chat(messages, tools=tools)  # क्या model ने tool माँगा?
```
**समझाइए:** host बातचीत और tools की सूची Ollama को भेजता है। model को tool चाहिए तो जवाब में `tool_calls` होता है।

### चरण 3 · Tool को MCP से चलाएँ और result लौटाएँ
```python
for call in message["tool_calls"]:
    result = client.call_tool(name, args)               # असली काम, MCP से
    messages.append({"role": "tool", "content": text})  # result वापस model को
final = ollama_chat(messages, tools=tools)              # अब उत्तर लिखो
```
**समझाइए:** model कभी tool नहीं चलाता। यह काम **host** करता है। result `role: "tool"` वाले संदेश के रूप में लौटता है, और model को दूसरी call देने पर अंतिम उत्तर मिलता है।

### Agent loop
```mermaid
sequenceDiagram
    participant U as User
    participant H as Host
    participant M as Model (Ollama)
    participant S as MCP Server
    U->>H: "क्या Running Shoes stock में हैं?"
    H->>S: tools/list
    S-->>H: tools
    H->>M: प्रश्न + tools (Ollama format)
    M-->>H: tool_calls: check_stock("Running Shoes")
    H->>S: tools/call
    S-->>H: "अभी stock में नहीं हैं"
    H->>M: tool result
    M-->>H: "Running Shoes अभी stock में नहीं हैं।"
    H-->>U: अंतिम उत्तर
```

### असली सबक: छोटे model की गलतियाँ
हमारे test में `llama3.2` (3B) ने कभी-कभी ये किया:

| गलती | क्या हुआ | बचाव |
|---|---|---|
| ग़लत argument | `product_id=None` भेज दिया, जिससे `isError` आया | **नाम से** काम करने वाले सरल tools (`check_stock(product_name)`) |
| Error की अनदेखी | `isError` मिला पर उत्तर "गढ़" दिया (hallucination) | system prompt: *"tool error दे तो उत्तर मत गढ़ो"* |
| दायरे से बाहर का प्रश्न | "फ़्रांस की राजधानी" पर भी tool बुला लिया | system prompt में स्पष्ट नियम |
| कमज़ोर हिंदी | टूटी-फूटी हिंदी | सरल English |

> **Tool design की सीख:** विवरण साफ़, arguments सरल, errors स्पष्ट। बड़ा model कम गलतियाँ करता है, पर ये नियम हर model के काम आते हैं।

## 🧠 मुख्य बातें
| अवधारणा | कैसे याद रखें |
|---|---|
| Model | फ़ैसला करने वाला दिमाग़ 🧠 |
| Host | tools चलाने वाला संदेशवाहक 🏃 |
| Server | काम करने वाली दुकान 🏪 |
| `role: "tool"` संदेश | result model तक ऐसे लौटता है |
| Agent | Model + tools + loop |

## 🎬 ऐनिमेशन: कोड, लाइन दर लाइन
![कोड की व्याख्या](code-walkthrough.svg)

## ▶️ चलाकर देखें
**▶ Demo** टैब खोलें। Ollama तैयार नहीं है तो demo सिर्फ़ यह दिखाता है कि MCP tools को model के format में कैसे बदला जाता है। तैयार है तो demo **4 प्रश्न** पूछता है (सही tool, stock जाँच, दाम, और दायरे से बाहर का प्रश्न) और model की हर `🔧 tool call` तथा server का उत्तर छापता है।

terminal से:
```bash
cd tracks/mcp/mcp_08_agent_with_ollama
python demo.py
```

## 🔬 अपने server को model से test करें
**🧩 Micro Projects → MCP** के किसी भी project में **🔌 Connect** दबाने के बाद, Inspector के नीचे **🤖 Model से पूछें** बॉक्स आता है (जब Ollama तैयार हो)। अपना प्रश्न लिखें और देखें कि **आपके server के tools** पर model क्या करता है। tool का विवरण ख़राब हुआ तो model ग़लत tool चुनेगा, यानी असर तुरंत दिखता है।

## ✍️ अभ्यास (✍ Exercise टैब)
| स्तर | काम | नई अवधारणा |
|---|---|---|
| 1 | `mcp_tools_to_ollama(tools)` | MCP tools → Ollama tools format |
| 2 | `extract_tool_calls(message)` | model की माँगी हुई calls निकालना |
| 3 | `followup_messages(messages, assistant_message, results)` | result को बातचीत में वापस जोड़ना |

## 🧪 ख़ुद करके देखें
1. demo चलाएँ और चारों प्रश्नों की तुलना करें। किस प्रश्न के लिए tool की ज़रूरत नहीं?
2. किसी Micro Project में जान-बूझकर tool का विवरण अस्पष्ट कर दें और model से प्रश्न पूछें। क्या वह ग़लत tool चुनता है?
3. ऐसा प्रश्न पूछें जिसमें tool error लौटाए, और देखें कि model उत्तर गढ़ता है या नहीं।

## 🎯 Quiz
1. क्या model tool ख़ुद चलाता है? *(नहीं: model सिर्फ़ माँगता है, **host** चलाता है)*
2. tool का result model तक कैसे पहुँचता है? *(`role: "tool"` वाले संदेश से)*
3. model hallucinate करे तो क्या करें? *(साफ़ tool विवरण, सरल arguments, system prompt में नियम, और test)*
