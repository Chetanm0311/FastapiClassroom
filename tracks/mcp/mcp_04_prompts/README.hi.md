# 04 · Prompts: तैयार अनुरोध 💬

## 🎯 आप क्या सीखेंगे
- MCP **prompt** क्या है और उसे कौन चुनता है, यह समझाना।
- `@mcp.prompt()` और एक argument के साथ prompt बनाना।
- `prompts/list` और `prompts/get` का उपयोग करना और `messages` वाला जवाब पढ़ना।
- tool, resource और prompt में किसका नियंत्रण किसके पास है, इसकी तुलना करना।

## 📖 कहानी
DesiKart का विक्रेता रोज़ वही अनुरोध लिखता है: *"ऑर्डर 1042 का सारांश लिखो: items, कुल रकम, स्थिति। पहले tools से डेटा लाओ।"* बार-बार यही टाइप करना थका देता है। 😩

**Prompt** server का दिया हुआ एक **template** है। user उसे **command** की तरह चुनता है (जैसे `/order_summary`), `order_id` भरता है, और पूरा सही लिखा हुआ अनुरोध model तक पहुँच जाता है।

### 😄 मज़ेदार दृश्य
![तैयार अनुरोध](story-scene.svg)

## 🎬 ऐनिमेशन
### ऐनिमेशन 1: prompt कैसे इस्तेमाल होता है
![Prompt का प्रवाह](animation.svg)

### ऐनिमेशन 2: कोड, लाइन दर लाइन
![कोड की व्याख्या](code-walkthrough.svg)

## 👨‍🏫 तीन चरणों में prompt बनाएँ
हर चरण लाइव टाइप करें और आगे बढ़ने से पहले MCP Inspector में जाँचें।

### चरण 1 · सबसे छोटा prompt
```python
from mcp.server import MCPServer

mcp = MCPServer("desikart-shop")


@mcp.prompt()
def order_summary(order_id: int) -> str:
    """A prompt that asks for an order summary."""
    return f"Write a summary of order {order_id}: items, total, status."
```
**समझाइए:** `@mcp.prompt()` function को prompt के रूप में दर्ज करता है। type hint वाला argument वह खाना बन जाता है जिसे user को भरना है। लौटाई गई स्ट्रिंग संदेश का पाठ बनती है।

**करके देखें:** `prompts/list` चलाएँ और देखें कि `order_summary` के साथ `order_id` argument दिख रहा है।

### चरण 2 · messages प्राप्त करें
arguments के साथ `prompts/get` बुलाएँ। जवाब **messages की सूची** होता है:
```json
{
  "messages": [
    {"role": "user", "content": {"type": "text", "text": "Write a summary of order 1042..."}}
  ]
}
```
**समझाइए:** server model को नहीं बुलाता। वह सिर्फ़ messages लौटाता है। उन्हें model तक host भेजता है।

**करके देखें:** Inspector में `order_id=1042` के साथ **▶ Get** दबाएँ और raw JSON पढ़ें।

### चरण 3 · model को tools की ओर निर्देशित करें
```python
@mcp.prompt()
def order_summary(order_id: int) -> str:
    """A prompt that asks for an order summary."""
    return (
        f"Write a summary of order {order_id}: items, total amount and current status. "
        "Fetch the data with the necessary tools first."
    )
```
**समझाइए:** अच्छा prompt model को बताता है कि **कौन से tools इस्तेमाल करने हैं**। इससे जवाब ज़्यादा भरोसेमंद बनता है।

## 🧠 मुख्य बातें
| Method | काम |
|---|---|
| `prompts/list` | कौन से prompts हैं और उनके arguments क्या हैं |
| `prompts/get` | arguments भरकर **messages** प्राप्त करना |

### तीन primitives का नियंत्रण (याद रखें)
| Primitive | कौन चुनता है |
|---|---|
| 🔧 Tool | **Model** |
| 📄 Resource | **App** |
| 💬 Prompt | **User** |

> Prompt खुद **कुछ नहीं करता**। वह सिर्फ़ model के लिए लिखा गया template है।

## 🔁 प्रवाह
```mermaid
sequenceDiagram
    participant U as User
    participant H as Host UI
    participant S as Server
    U->>H: /order_summary order_id=1042
    H->>S: prompts/get
    S-->>H: messages [user: "Write a summary of order 1042..."]
    H->>H: messages को model तक भेजें
```

## ▶️ चलाकर देखें
Classroom में इस मॉड्यूल का **▶ Demo** tab खोलें। यह `prompts/list` चलाता है, `order_id` देकर `order_summary` माँगता है और raw JSON छापता है। terminal से चलाने के लिए:
```bash
cd tracks/mcp/mcp_04_prompts
python demo.py
```

## ✍️ अभ्यास (✍️ Exercise tab)
| स्तर | काम | अवधारणा |
|---|---|---|
| 1 | `prompt_arguments(template)` | `{name}` वाले placeholders ढूँढना |
| 2 | `render_prompt(template, **args)` | मान भरना, और कमी होने पर साफ़ error देना |
| 3 | `to_messages(text, role)` | `messages` की बनावट |

## 🧪 खुद करके देखें: Micro Project
**💬 Prompt Library:** Lab में अपने prompts लिखें, फिर MCP Inspector में **▶ Get** दबाएँ।

## 🎯 प्रश्नोत्तरी
1. prompt कौन चुनता है? *(user।)*
2. prompt और tool में क्या अंतर है? *(prompt एक template है और कुछ चलाता नहीं; tool काम करता है।)*
3. `prompts/get` क्या लौटाता है? *(messages की सूची।)*
