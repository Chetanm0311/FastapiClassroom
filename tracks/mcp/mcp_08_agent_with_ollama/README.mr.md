# 08 · Model स्वतः tool निवडतो: local Ollama + MCP 🤖🔧

## 🎯 तुम्ही काय शिकाल
- local model (Ollama वरील `llama3.2`) MCP tool स्वतः कसा निवडतो ते पाहणे.
- तीन भूमिका समजून घेणे: model, host आणि server.
- agent loop समजणे: tools ची यादी, model ला विचारणे, tool चालवणे, result परत देणे, अंतिम उत्तर मिळवणे.
- लहान model च्या नेहमीच्या चुका आणि चांगल्या tool design ने त्या कशा कमी होतात ते जाणून घेणे.

## 📖 गोष्ट
आतापर्यंत tools **आपण** (कोड) चालवत होतो. आता खरी जादू: **model** (`llama3.2`, तुमच्या laptop वर) tool स्वतः निवडेल.

Chotu ने विचारले: *"Running Shoes stock मध्ये आहेत का?"* model ने स्वतः `check_stock("Running Shoes")` निवडला. host ने तो MCP मधून चालवला, result model ला मिळाला, आणि model ने उत्तर लिहिले: *"Running Shoes सध्या stock मध्ये नाहीत."* ✅

हाच आहे **agent**: model, tools आणि एक loop.

### 😄 गमतीशीर प्रसंग
![तीन पात्रे](story-scene.svg)

## 🎬 ऍनिमेशन: agent चा flow
![Agent flow](animation.svg)

## 🛠 Setup
मॉड्यूल 07 प्रमाणेच: Ollama सुरू करा आणि `ollama pull llama3.2` चालवा (tool calling असलेला छोटा model). Classroom मधील **🦙 pill** Ollama तयार आहे की नाही ते दाखवतो.

```bash
ollama pull llama3.2
```
demo करून पाहताना Ollama app सुरू ठेवा.

## 🧠 तीन पात्रे (पुन्हा, आता खरी)
| पात्र | कोण | काय करते |
|---|---|---|
| **Model** | `llama3.2` (Ollama) | tools ची यादी **पाहतो** आणि ठरवतो: "मला या argument सह `check_stock` चालवायचा आहे" |
| **Host** | `mcp_host.py` (आपला कोड) | tools model ला दाखवतो, model ने मागितलेली call MCP मधून **चालवतो**, आणि result model ला परत देतो |
| **Server** | `shop_server.py` | खरे काम करतो |

## 👨‍🏫 Agent loop टप्प्याटप्प्याने बनवा
सहाय्यक functions `mcp_tools_to_ollama` आणि `run_agent` `mcp_host.py` मध्ये आहेत. demo त्यांना `shop_server.py` शी जोडतो.

### टप्पा 1 · Server शी जोडा आणि tools चे भाषांतर करा
```python
with McpClient([sys.executable, str(SERVER)]) as client:
    client.initialize()
    ollama_tools = mcp_tools_to_ollama(client.list_tools())
```
**समजावून सांगा:** host चे पहिले काम भाषांतर आहे. MCP tool (नाव, वर्णन, input schema) Ollama ची tool व्याख्या बनतो. model ला **फक्त** हीच यादी दिसते.

**करून पाहा:** demo चालवा आणि पहिल्या tool चा छापलेला JSON वाचा.

### टप्पा 2 · Model ला विचारा
```python
message = ollama_chat(messages, tools=tools)  # model ने tool मागितला का?
```
**समजावून सांगा:** host संभाषण आणि tools ची यादी Ollama ला पाठवतो. model ला tool हवा असेल तर उत्तरात `tool_calls` असतात.

### टप्पा 3 · Tool MCP मधून चालवा आणि result परत द्या
```python
for call in message["tool_calls"]:
    result = client.call_tool(name, args)               # खरे काम, MCP मधून
    messages.append({"role": "tool", "content": text})  # result परत model ला
final = ollama_chat(messages, tools=tools)              # आता उत्तर लिही
```
**समजावून सांगा:** model कधीही tool चालवत नाही. ते काम **host** करतो. result `role: "tool"` असलेल्या संदेशाच्या रूपात परत जातो, आणि model ला दुसरी call दिल्यावर अंतिम उत्तर मिळते.

### Agent loop
```mermaid
sequenceDiagram
    participant U as User
    participant H as Host
    participant M as Model (Ollama)
    participant S as MCP Server
    U->>H: "Running Shoes stock मध्ये आहेत का?"
    H->>S: tools/list
    S-->>H: tools
    H->>M: प्रश्न + tools (Ollama format)
    M-->>H: tool_calls: check_stock("Running Shoes")
    H->>S: tools/call
    S-->>H: "सध्या stock मध्ये नाहीत"
    H->>M: tool result
    M-->>H: "Running Shoes सध्या stock मध्ये नाहीत."
    H-->>U: अंतिम उत्तर
```

### खरा धडा: लहान model च्या चुका
आमच्या test मध्ये `llama3.2` (3B) ने कधी कधी हे केले:

| चूक | काय झाले | बचाव |
|---|---|---|
| चुकीचा argument | `product_id=None` पाठवला, त्यामुळे `isError` आला | **नावाने** चालणारे सोपे tools (`check_stock(product_name)`) |
| Error कडे दुर्लक्ष | `isError` मिळाला पण उत्तर "रचले" (hallucination) | system prompt: *"tool ने error दिला तर उत्तर रचू नको"* |
| कक्षेबाहेरचा प्रश्न | "फ्रान्सची राजधानी" साठीही tool बोलावला | system prompt मध्ये स्पष्ट नियम |
| कमकुवत हिंदी | विस्कळीत हिंदी | सोपे English |

> **Tool design चा धडा:** वर्णन स्पष्ट, arguments सोपे, errors स्पष्ट. मोठा model कमी चुका करतो, पण हे नियम प्रत्येक model साठी उपयोगी पडतात.

## 🧠 महत्त्वाचे मुद्दे
| संकल्पना | कशी लक्षात ठेवाल |
|---|---|
| Model | निर्णय घेणारा मेंदू 🧠 |
| Host | tools चालवणारा निरोप्या 🏃 |
| Server | काम करणारे दुकान 🏪 |
| `role: "tool"` संदेश | result model कडे असा परत जातो |
| Agent | Model + tools + loop |

## 🎬 ऍनिमेशन: कोड, ओळ-दर-ओळ
![कोडची उकल](code-walkthrough.svg)

## ▶️ चालवून पाहा
**▶ Demo** टॅब उघडा. Ollama तयार नसेल तर demo फक्त MCP tools model च्या format मध्ये कसे बदलतात ते दाखवतो. तयार असेल तर demo **4 प्रश्न** विचारतो (योग्य tool, stock तपासणी, किंमत, आणि कक्षेबाहेरचा प्रश्न) आणि model ची प्रत्येक `🔧 tool call` तसेच server चे उत्तर छापतो.

terminal मधून:
```bash
cd tracks/mcp/mcp_08_agent_with_ollama
python demo.py
```

## 🔬 आपला server model ने तपासा
**🧩 Micro Projects → MCP** मधील कोणत्याही project मध्ये **🔌 Connect** दाबल्यावर, Inspector च्या खाली **🤖 Model ला विचारा** बॉक्स येतो (Ollama तयार असेल तेव्हा). तुमचा प्रश्न लिहा आणि **तुमच्या server च्या tools** वर model काय करतो ते पाहा. tool चे वर्णन खराब असेल तर model चुकीचा tool निवडेल, म्हणजे परिणाम लगेच दिसतो.

## ✍️ सराव (✍ Exercise टॅब)
| पातळी | काम | नवी संकल्पना |
|---|---|---|
| 1 | `mcp_tools_to_ollama(tools)` | MCP tools → Ollama tools format |
| 2 | `extract_tool_calls(message)` | model ने मागितलेल्या calls काढणे |
| 3 | `followup_messages(messages, assistant_message, results)` | result संभाषणात परत जोडणे |

## 🧪 स्वतः करून पाहा
1. demo चालवा आणि चारही प्रश्नांची तुलना करा. कोणत्या प्रश्नासाठी tool ची गरज नाही?
2. एखाद्या Micro Project मध्ये मुद्दाम tool चे वर्णन अस्पष्ट करा आणि model ला प्रश्न विचारा. तो चुकीचा tool निवडतो का?
3. असा प्रश्न विचारा ज्यात tool error परत देतो, आणि model उत्तर रचतो का ते तपासा.

## 🎯 Quiz
1. model tool स्वतः चालवतो का? *(नाही: model फक्त मागतो, **host** चालवतो)*
2. tool चा result model पर्यंत कसा पोहोचतो? *(`role: "tool"` असलेल्या संदेशाने)*
3. model ने hallucinate केले तर काय करावे? *(स्पष्ट tool वर्णन, सोपे arguments, system prompt मध्ये नियम, आणि test)*
