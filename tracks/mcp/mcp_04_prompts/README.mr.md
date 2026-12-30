# 04 · Prompts: तयार विनंत्या 💬

## 🎯 तुम्ही काय शिकाल
- MCP **prompt** म्हणजे काय आणि तो कोण निवडतो हे समजावून सांगणे.
- `@mcp.prompt()` आणि एका argument सह prompt तयार करणे.
- `prompts/list` आणि `prompts/get` वापरणे आणि `messages` असलेले उत्तर वाचणे.
- tool, resource आणि prompt यांवर कोणाचे नियंत्रण असते याची तुलना करणे.

## 📖 गोष्ट
DesiKart चा विक्रेता रोज तीच विनंती लिहितो: *"ऑर्डर 1042 चा सारांश लिहा: items, एकूण रक्कम, स्थिती. आधी tools वापरून डेटा आणा."* हेच पुन्हा पुन्हा टाइप करणे कंटाळवाणे आहे. 😩

**Prompt** हा server ने दिलेला **template** आहे. user तो **command** सारखा निवडतो (उदा. `/order_summary`), `order_id` भरतो, आणि संपूर्ण योग्य लिहिलेली विनंती model कडे जाते.

### 😄 गमतीशीर प्रसंग
![तयार विनंती](story-scene.svg)

## 🎬 ॲनिमेशन
### ॲनिमेशन 1: prompt कसा वापरला जातो
![Prompt चा प्रवाह](animation.svg)

### ॲनिमेशन 2: कोड, ओळी ओळीने
![कोडचे स्पष्टीकरण](code-walkthrough.svg)

## 👨‍🏫 तीन टप्प्यांत prompt बनवा
प्रत्येक टप्पा लाइव्ह टाइप करा आणि पुढे जाण्यापूर्वी MCP Inspector मध्ये तपासा.

### टप्पा 1 · सर्वात छोटा prompt
```python
from mcp.server import MCPServer

mcp = MCPServer("desikart-shop")


@mcp.prompt()
def order_summary(order_id: int) -> str:
    """A prompt that asks for an order summary."""
    return f"Write a summary of order {order_id}: items, total, status."
```
**समजावून सांगा:** `@mcp.prompt()` function ला prompt म्हणून नोंदवतो. type hint असलेला argument हा user ने भरायचा रकाना बनतो. परत दिलेली स्ट्रिंग म्हणजे संदेशाचा मजकूर.

**करून पाहा:** `prompts/list` चालवा आणि `order_summary` सोबत `order_id` argument दिसतो का ते पाहा.

### टप्पा 2 · messages मिळवा
arguments सह `prompts/get` बोलवा. उत्तर म्हणजे **messages ची यादी**:
```json
{
  "messages": [
    {"role": "user", "content": {"type": "text", "text": "Write a summary of order 1042..."}}
  ]
}
```
**समजावून सांगा:** server model ला बोलवत नाही. तो फक्त messages परत देतो. ते model कडे host पाठवतो.

**करून पाहा:** Inspector मध्ये `order_id=1042` सह **▶ Get** दाबा आणि raw JSON वाचा.

### टप्पा 3 · model ला tools कडे वळवा
```python
@mcp.prompt()
def order_summary(order_id: int) -> str:
    """A prompt that asks for an order summary."""
    return (
        f"Write a summary of order {order_id}: items, total amount and current status. "
        "Fetch the data with the necessary tools first."
    )
```
**समजावून सांगा:** चांगला prompt model ला सांगतो की **कोणते tools वापरायचे**. त्यामुळे उत्तर अधिक विश्वासार्ह होते.

## 🧠 महत्त्वाचे मुद्दे
| Method | काम |
|---|---|
| `prompts/list` | कोणते prompts आहेत आणि त्यांचे arguments कोणते |
| `prompts/get` | arguments भरून **messages** मिळवणे |

### तीन primitives चे नियंत्रण (लक्षात ठेवा)
| Primitive | कोण निवडतो |
|---|---|
| 🔧 Tool | **Model** |
| 📄 Resource | **App** |
| 💬 Prompt | **User** |

> Prompt स्वतः **काहीही करत नाही**. तो फक्त model साठी लिहिलेला template आहे.

## 🔁 प्रवाह
```mermaid
sequenceDiagram
    participant U as User
    participant H as Host UI
    participant S as Server
    U->>H: /order_summary order_id=1042
    H->>S: prompts/get
    S-->>H: messages [user: "Write a summary of order 1042..."]
    H->>H: messages model कडे पाठवा
```

## ▶️ चालवून पाहा
Classroom मध्ये या मॉड्यूलचा **▶ Demo** tab उघडा. तो `prompts/list` चालवतो, `order_id` देऊन `order_summary` मागवतो आणि raw JSON छापतो. terminal मधून चालवण्यासाठी:
```bash
cd tracks/mcp/mcp_04_prompts
python demo.py
```

## ✍️ सराव (✍️ Exercise tab)
| पातळी | काम | संकल्पना |
|---|---|---|
| 1 | `prompt_arguments(template)` | `{name}` असलेले placeholders शोधणे |
| 2 | `render_prompt(template, **args)` | किमती भरणे, आणि काही कमी असल्यास स्पष्ट error देणे |
| 3 | `to_messages(text, role)` | `messages` ची रचना |

## 🧪 स्वतः करून पाहा: Micro Project
**💬 Prompt Library:** Lab मध्ये तुमचे स्वतःचे prompts लिहा, मग MCP Inspector मध्ये **▶ Get** दाबा.

## 🎯 प्रश्नमंजुषा
1. prompt कोण निवडतो? *(user.)*
2. prompt आणि tool मध्ये काय फरक आहे? *(prompt हा template आहे आणि तो काही चालवत नाही; tool काम करतो.)*
3. `prompts/get` काय परत देतो? *(messages ची यादी.)*
