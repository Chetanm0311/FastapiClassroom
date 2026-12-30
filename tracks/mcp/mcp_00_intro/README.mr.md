# 00 · MCP म्हणजे काय? AI चा USB-C 🔌

## 🎯 तुम्ही काय शिकाल
- Model Context Protocol (MCP) कोणती समस्या सोडवतो.
- तीन भूमिका: **host**, **client** आणि **server**.
- server तीन गोष्टी देऊ शकतो: **tools**, **resources** आणि **prompts**, आणि प्रत्येकावर कोणाचे नियंत्रण असते.
- काम करणारा MCP server किती छोटा असू शकतो.

## 📖 गोष्ट
DesiKart कडे तीन AI apps आहेत (Kiro, Claude आणि एक सपोर्ट chatbot) आणि चार सिस्टम आहेत ज्यांच्याशी त्यांना बोलायचे आहे (DesiKart database, Gmail, Calendar आणि Files).

कोणताही standard नसेल तर प्रत्येक **app × सिस्टम** जोडीसाठी वेगळा connector बनवावा लागतो: **3 × 4 = 12 connectors** 😵. चौथा app आला की ही संख्या 16 होते.

**MCP (Model Context Protocol)** एकच standard port ठरवतो. प्रत्येक सिस्टमसाठी **एक MCP server** (4) आणि प्रत्येक app साठी **एक MCP client** (3). एकूण **3 + 4 = 7**. म्हणूनच MCP ला **AI चा USB-C** म्हणतात.

### 😄 गंमतीशीर दृश्य
![AI साठी USB-C](story-scene.svg)

## 🎬 ॲनिमेशन
### 🔌 MCP चा प्रवास
![MCP चा प्रवाह](animation.svg)

### 🧑‍🍳 कोड, ओळी ओळीने
![कोडचे स्पष्टीकरण](code-walkthrough.svg)

## 🧠 तीन भूमिका
| भूमिका | कोण | काम |
|---|---|---|
| **Host** | Kiro, Claude Desktop, Cursor, तुमचा स्वतःचा app | model चालवतो, वापरकर्त्याशी बोलतो आणि MCP clients सांभाळतो |
| **Client** | host च्या आत, प्रत्येक server साठी एक | आपल्या server शी MCP protocol मध्ये बोलतो |
| **Server** | **हे तुम्ही बनवाल** | tools, resources आणि prompts उपलब्ध करून देतो |

## 🧰 एक server तीन गोष्टी देऊ शकतो
| | हे काय आहे | कोण निवडतो | DesiKart उदाहरण |
|---|---|---|---|
| **🔧 Tool** | एक **कृती** (function) | **Model** | `search_products(query)`, `check_stock(name)` |
| **📄 Resource** | वाचण्यासाठी **डेटा**, URI ने ओळखला जातो | **App / वापरकर्ता** | `shop://policy/returns` |
| **💬 Prompt** | आधीच तयार **template** | **वापरकर्ता** | `/order_summary` |

## 👨‍🏫 दोन टप्प्यांत MCP server बनवा
### टप्पा 1 · सर्वात छोटा server
```python
from mcp.server import MCPServer

mcp = MCPServer("shop")


@mcp.tool()
def add(a: int, b: int) -> int:
    """Return the sum of two numbers."""
    return a + b


mcp.run()  # start speaking the protocol over stdio
```
**समजावून सांगा:** `MCPServer("shop")` server तयार करतो. `@mcp.tool()` function ला tool म्हणून register करतो. function चे नाव tool चे नाव होते, docstring ही description होते आणि type hints मधून input schema तयार होतो. `mcp.run()` stdin/stdout वर protocol चा loop सुरू करतो.

> **लक्षात ठेवा:** MCP SDK v2 मध्ये class चे नाव **`MCPServer`** आहे (`from mcp.server import MCPServer`). जुन्या tutorials मध्ये `FastMCP` दिसेल, ते v1 चे नाव होते.

### टप्पा 2 · client ला ते शोधू द्या
**समजावून सांगा:** client ला तुमच्या server चे documentation वाचावे लागत नाही. तो server ला विचारतो की त्याच्याकडे कोणते tools, resources आणि prompts आहेत, आणि server नाव, description आणि schema सह उत्तर देतो. model ते वाचून काय वापरायचे ते ठरवतो.

**करून पाहा:** खालील demo चालवा आणि त्याचे आउटपुट वरील तीन भूमिकांशी पडताळून पाहा.

> **API विरुद्ध MCP?** REST API **प्रोग्रामरसाठी** आहे: ते documentation वाचून code लिहितात. MCP **AI साठी** आहे: server स्वतःच सांगतो ("हे माझे tools आहेत आणि हे त्यांचे arguments") आणि model स्वतः निवड करतो.

## 🧠 महत्त्वाचे मुद्दे
| संकल्पना | कशी लक्षात ठेवाल |
|---|---|
| MCP | प्रत्येक AI app साठी एकच standard port, USB-C सारखा 🔌 |
| Host | वापरकर्त्याला दिसणारा app (Kiro, Claude Desktop) |
| Client | host च्या आतील adapter, प्रत्येक server साठी एक |
| Server | तुम्ही बनवता ते; ते एखादा data source किंवा service गुंडाळते |
| Tool | एक कृती; **model** ती निवडतो |
| Resource | डेटा; **app** तो निवडतो |
| Prompt | एक template; **वापरकर्ता** तो निवडतो |

## 🔁 आर्किटेक्चर
```mermaid
flowchart LR
    U[🧑 वापरकर्ता] --> H[🖥 Host: Kiro]
    H --> M[🤖 Model]
    H --> C1[🔌 Client] --> S1[🛠 Shop server]
    H --> C2[🔌 Client] --> S2[🛠 Files server]
    S1 --> D[(🗄 DesiKart डेटा)]
```

## ▶️ चालवून पाहा
Classroom मध्ये **▶ Demo** tab उघडा. हा demo client सारखा काम करतो: खरा MCP server (`shop_server.py`) सुरू करतो, handshake करतो, त्याचे **tools, resources आणि prompts** यांची यादी काढतो आणि एक tool चालवतो. सर्व काही खऱ्या protocol वर चालते.

terminal मधून चालवण्यासाठी:
```bash
cd tracks/mcp/mcp_00_intro
python demo.py
```

## ✍️ सराव
Classroom मध्ये या module चा **✍ Exercise** tab उघडा.

| पातळी | काम | नवीन संकल्पना |
|---|---|---|
| 1 | `primitive_for(need)` | कृती → tool, डेटा → resource, template → prompt |
| 2 | `controlled_by(primitive)` | tool → model, resource → app, prompt → वापरकर्ता |

## 🧪 स्वतः करून पाहा
**👋 Hello Tool** मिनी प्रोजेक्ट: एक tool असलेला तुमचा पहिला MCP server लिहा, मग **MCP Inspector** मध्ये तो स्वतः call करून पाहा.

## 🎯 प्रश्नमंजुषा
1. MCP कोणती समस्या सोडवतो? *(N apps आणि M सिस्टमच्या प्रत्येक जोडीसाठी वेगळे connectors बनवण्याची)*
2. tool आणि resource मध्ये काय फरक आहे? *(tool कृती करतो आणि model तो निवडतो; resource डेटा देतो आणि app तो निवडतो)*
3. server कोण बनवतो? *(तुम्ही, प्रत्येक data source किंवा service साठी एक)*
