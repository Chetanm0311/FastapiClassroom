# 00 · MCP क्या है? AI का USB-C 🔌

## 🎯 आप क्या सीखेंगे
- Model Context Protocol (MCP) किस समस्या को हल करता है।
- तीन भूमिकाएँ: **host**, **client** और **server**।
- server तीन चीज़ें दे सकता है: **tools**, **resources** और **prompts**, और हर एक को कौन नियंत्रित करता है।
- एक काम करने वाला MCP server कितना छोटा हो सकता है।

## 📖 कहानी
DesiKart के पास तीन AI apps हैं (Kiro, Claude और एक सपोर्ट chatbot) और चार सिस्टम हैं जिनसे उन्हें बात करनी है (DesiKart database, Gmail, Calendar और Files)।

किसी standard के बिना हर **app × सिस्टम** जोड़ी के लिए अलग connector बनाना पड़ता है: **3 × 4 = 12 connectors** 😵। चौथा app आते ही यह संख्या 16 हो जाती है।

**MCP (Model Context Protocol)** एक ही standard port तय करता है। हर सिस्टम के लिए **एक MCP server** (4) और हर app के लिए **एक MCP client** (3)। कुल **3 + 4 = 7**। इसीलिए MCP को **AI का USB-C** कहा जाता है।

### 😄 मज़ेदार दृश्य
![AI के लिए USB-C](story-scene.svg)

## 🎬 ऐनिमेशन
### 🔌 MCP की यात्रा
![MCP का प्रवाह](animation.svg)

### 🧑‍🍳 कोड, पंक्ति दर पंक्ति
![कोड की व्याख्या](code-walkthrough.svg)

## 🧠 तीन भूमिकाएँ
| भूमिका | कौन | काम |
|---|---|---|
| **Host** | Kiro, Claude Desktop, Cursor, आपका अपना app | model चलाता है, उपयोगकर्ता से बात करता है और MCP clients को संभालता है |
| **Client** | host के अंदर, हर server के लिए एक | अपने server से MCP protocol में बात करता है |
| **Server** | **इसे आप बनाएँगे** | tools, resources और prompts उपलब्ध कराता है |

## 🧰 एक server तीन चीज़ें दे सकता है
| | यह क्या है | कौन चुनता है | DesiKart उदाहरण |
|---|---|---|---|
| **🔧 Tool** | एक **कार्य** (function) | **Model** | `search_products(query)`, `check_stock(name)` |
| **📄 Resource** | पढ़ने योग्य **डेटा**, URI से पहचाना जाता है | **App / उपयोगकर्ता** | `shop://policy/returns` |
| **💬 Prompt** | पहले से तैयार **template** | **उपयोगकर्ता** | `/order_summary` |

## 👨‍🏫 दो चरणों में MCP server बनाएँ
### चरण 1 · सबसे छोटा server
```python
from mcp.server import MCPServer

mcp = MCPServer("shop")


@mcp.tool()
def add(a: int, b: int) -> int:
    """Return the sum of two numbers."""
    return a + b


mcp.run()  # start speaking the protocol over stdio
```
**समझाइए:** `MCPServer("shop")` server बनाता है। `@mcp.tool()` function को tool के रूप में register करता है। function का नाम tool का नाम बनता है, docstring description बनती है और type hints input schema बन जाते हैं। `mcp.run()` stdin/stdout पर protocol का loop शुरू करता है।

> **ध्यान दें:** MCP SDK v2 में class का नाम **`MCPServer`** है (`from mcp.server import MCPServer`)। पुराने tutorials में `FastMCP` मिलेगा, जो v1 का नाम था।

### चरण 2 · client को इसे खोजने दें
**समझाइए:** client को आपके server का documentation पढ़ने की ज़रूरत नहीं होती। वह server से पूछता है कि उसके पास कौन से tools, resources और prompts हैं, और server नाम, description और schema के साथ जवाब देता है। model उन्हें पढ़कर तय करता है कि क्या उपयोग करना है।

**करके देखें:** नीचे दिया गया demo चलाएँ और उसके आउटपुट को ऊपर की तीन भूमिकाओं से मिलाएँ।

> **API बनाम MCP?** REST API **प्रोग्रामर** के लिए बनी है: वे documentation पढ़कर code लिखते हैं। MCP **AI** के लिए बना है: server खुद बताता है ("ये मेरे tools हैं और ये उनके arguments हैं") और model अपने आप चुनता है।

## 🧠 मुख्य बातें
| अवधारणा | कैसे याद रखें |
|---|---|
| MCP | हर AI app के लिए एक ही standard port, USB-C की तरह 🔌 |
| Host | वह app जो उपयोगकर्ता को दिखता है (Kiro, Claude Desktop) |
| Client | host के अंदर का adapter, हर server के लिए एक |
| Server | जो आप बनाते हैं; यह किसी data source या service को लपेटता है |
| Tool | एक कार्य; **model** इसे चुनता है |
| Resource | डेटा; **app** इसे चुनता है |
| Prompt | एक template; **उपयोगकर्ता** इसे चुनता है |

## 🔁 आर्किटेक्चर
```mermaid
flowchart LR
    U[🧑 उपयोगकर्ता] --> H[🖥 Host: Kiro]
    H --> M[🤖 Model]
    H --> C1[🔌 Client] --> S1[🛠 Shop server]
    H --> C2[🔌 Client] --> S2[🛠 Files server]
    S1 --> D[(🗄 DesiKart डेटा)]
```

## ▶️ चलाकर देखें
Classroom में **▶ Demo** tab खोलें। यह demo एक client की तरह काम करता है: असली MCP server (`shop_server.py`) शुरू करता है, handshake करता है, उसके **tools, resources और prompts** की सूची निकालता है और एक tool चलाता है। सब कुछ असली protocol पर होता है।

terminal से चलाने के लिए:
```bash
cd tracks/mcp/mcp_00_intro
python demo.py
```

## ✍️ अभ्यास
Classroom में इस module का **✍ Exercise** tab खोलें।

| स्तर | कार्य | नई अवधारणा |
|---|---|---|
| 1 | `primitive_for(need)` | कार्य → tool, डेटा → resource, template → prompt |
| 2 | `controlled_by(primitive)` | tool → model, resource → app, prompt → उपयोगकर्ता |

## 🧪 खुद करके देखें
**👋 Hello Tool** मिनी प्रोजेक्ट: एक tool वाला अपना पहला MCP server लिखें, फिर **MCP Inspector** में उसे खुद call करके देखें।

## 🎯 प्रश्नोत्तरी
1. MCP कौन सी समस्या हल करता है? *(N apps और M सिस्टम के हर जोड़े के लिए अलग connectors की)*
2. tool और resource में क्या अंतर है? *(tool कार्य करता है और model उसे चुनता है; resource डेटा देता है और app उसे चुनता है)*
3. server कौन बनाता है? *(आप, हर data source या service के लिए एक)*
