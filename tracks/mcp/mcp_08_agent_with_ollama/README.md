# 08 · Model khud tool chunta hai: local Ollama + MCP 🤖🔧

## 📖 Story
Ab tak **hum** (code) tools chalate the. Ab asli jaadu: **model** (llama3.2, tumhare laptop par) khud tool chunega!
Chotu ne bola: *"Running Shoes stock mein hain?"* Model ne khud `check_stock("Running Shoes")` chuna, host ne MCP se chalaya, result model ko mila, aur model ne jawab likha: *"Running Shoes abhi stock mein nahi hai."* ✅
Yehi hai **agent**: model + tools + loop.

### 😄 Funny scene
![Teen kirdaar](story-scene.svg)

### 🤖 Agent ka flow
![Agent flow](animation.svg)

## 🛠️ Setup
Module 7 jaisa: Ollama chalu aur `ollama pull llama3.2` (tool-calling wala chhota model). Classroom ka **🦙 pill** batata hai ready hai ya nahi.

## 🧠 Teen kirdaar (dobara, ab asli)
| Kirdaar | Kaun | Kya karta hai |
|---|---|---|
| **Model** | `llama3.2` (Ollama) | tools ki list **dekhta** hai, faisla karta hai: "mujhe `check_stock` chalana hai, argument ye" |
| **Host** | `mcp_host.py` (hamara code) | tools model ko dikhata hai, model ki maangi call **MCP se chalata** hai, result model ko wapas deta hai |
| **Server** | `shop_server.py` | asli kaam |

### Agent loop
```mermaid
sequenceDiagram
    participant U as User
    participant H as Host
    participant M as Model (Ollama)
    participant S as MCP Server
    U->>H: "Running Shoes stock mein?"
    H->>S: tools/list
    S-->>H: tools
    H->>M: sawaal + tools (Ollama format)
    M-->>H: tool_calls: check_stock("Running Shoes")
    H->>S: tools/call
    S-->>H: "abhi stock mein nahi hai"
    H->>M: tool result
    M-->>H: "Running Shoes abhi stock mein nahi hai."
    H-->>U: final jawab
```

```python
message = ollama_chat(messages, tools=tools)           # model ne tool manga?
for call in message["tool_calls"]:
    result = client.call_tool(name, args)              # MCP se asli kaam
    messages.append({"role": "tool", "content": text}) # result wapas model ko
final = ollama_chat(messages, tools=tools)             # ab jawab likho
```

### Asli sabak (chhote model ki galtiyan)
Hamare test mein `llama3.2` (3B) ne kabhi-kabhi ye kiya:
| Galti | Kya hua | Bachav |
|---|---|---|
| Galat argument | `product_id=None` bhej diya → `isError` | **naam se** kaam karne wale simple tools (`check_stock(product_name)`) |
| Error ignore | `isError` mila par jawab "banaya" (hallucination) | system prompt: *"tool error de to jawab mat banao"* |
| Out-of-scope sawaal | France ki capital par bhi tool bula diya | system prompt mein saaf rules |
| Hindi kamzor | tedha-medha Hindi | simple Hinglish (Roman) ya English |

> **Tool design ka seekh:** description saaf, arguments simple, errors saaf. Bada model kam galti karta hai, par ye rules sab par kaam aate hain.

## 🧑‍🍳 Code line by line
![Code walkthrough](code-walkthrough.svg)

## ▶ Demo chalao
**▶ Demo** tab. Ollama ready nahi to wo MCP tools ko model ke format mein badalke dikhata hai. Ready ho to **4 sawaal** (sahi tool, stock check, daam, aur out-of-scope) par model ke har `🔧 tool call` aur server ke jawab dikhte hain.

## 🔬 Apne server ko model se test karo
**🧩 Micro Projects → MCP** ke kisi bhi project mein **🔌 Connect** karne ke baad Inspector ke neeche **🤖 Model se pucho** box aata hai (jab Ollama ready ho). Apna sawaal likho aur dekho ki **tumhare server ke tools** par model kya karta hai. Tool ka description kharab hoga to model galat tool chunega: seedha asar dikhega!

## ✍️ Practice (✍️ Exercise tab)
| Level | Kaam | Concept |
|---|---|---|
| 1 | `mcp_tools_to_ollama(tools)` | MCP tools → Ollama tools format |
| 2 | `extract_tool_calls(message)` | model ki maangi calls nikalna |
| 3 | `followup_messages(messages, assistant_message, results)` | result wapas conversation mein |

## 🎯 Quiz
1. Model tool khud chalata hai? *(nahi: model sirf maangta hai, **host** chalata hai)*
2. Tool result model ko kaise milta hai? *(`role: "tool"` wala message)*
3. Model hallucinate kare to kya karein? *(saaf tool descriptions, simple arguments, system prompt mein rules, aur test)*
