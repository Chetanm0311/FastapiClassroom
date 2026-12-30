# 03 · Resources: वाचता येणारा डेटा 📚

## 🎯 तुम्ही काय शिकाल
- डेटा **tool** ऐवजी **resource** म्हणून केव्हा द्यावा हे समजून घेणे.
- एक fixed resource आणि `{placeholder}` असलेला **resource template** तयार करणे.
- URI ची रचना (`scheme://path`) आणि resources चे तीन methods वाचणे.
- अनोळखी URI वर **JSON-RPC error** येतो, `isError` असलेला result नाही, हे ओळखणे.

## 📖 गोष्ट
DesiKart ची return policy हा एक लांब मजकूर आहे. त्याचा tool करावा का? हे काही **काम** नाही, ही फक्त **वाचण्यासारखी गोष्ट** आहे. आणि 1,000 products साठी 1,000 tools बनवणे शहाणपणाचे नाही.

**Resource** या दोन्ही अडचणी सोडवतो. प्रत्येक गोष्टीला एक **पत्ता (URI)** मिळतो, जसा ग्रंथालयात पुस्तकांना क्रमांक असतो. app (किंवा user) कोणती गोष्ट वाचायची ते निवडतो. 📖

### 😄 गमतीशीर प्रसंग
![ग्रंथालय](story-scene.svg)

## 🎬 ॲनिमेशन
### ॲनिमेशन 1: resource कसा वाचला जातो
![Resource चा प्रवाह](animation.svg)

### ॲनिमेशन 2: कोड, ओळी ओळीने
![कोडचे स्पष्टीकरण](code-walkthrough.svg)

## 👨‍🏫 तीन टप्प्यांत resources बनवा
प्रत्येक टप्पा लाइव्ह टाइप करा आणि पुढे जाण्यापूर्वी MCP Inspector मध्ये तपासा.

### टप्पा 1 · एक fixed resource
```python
from mcp.server import MCPServer

mcp = MCPServer("desikart-shop")


@mcp.resource("shop://policy/returns")
def returns_policy() -> str:
    """The DesiKart return policy."""
    return "Products can be returned within 7 days of delivery if unused and in original packaging."
```
**समजावून सांगा:** `@mcp.resource(...)` मधील स्ट्रिंग म्हणजे **URI**, म्हणजे या डेटाचा कायमचा पत्ता. client ने तो URI वाचला तरच function चालतो, आणि त्याने परत दिलेली किंमत म्हणजेच मजकूर.

**करून पाहा:** Inspector मध्ये connect करा आणि `shop://policy/returns` वर **📖 Read** दाबा.

### टप्पा 2 · एक resource template
```python
@mcp.resource("shop://product/{product_id}")
def product_card(product_id: int) -> str:
    """A short text card for one product."""
    ...
```
**समजावून सांगा:** `{product_id}` ही रिकामी जागा (placeholder) आहे. एकच नियम प्रत्येक product साठी चालतो: `shop://product/1`, `shop://product/4` वगैरे. किंमत URI मधून घेतली जाते आणि type hint मुळे `int` मध्ये बदलून function ला मिळते.

**करून पाहा:** `shop://product/1` वाचा, नंतर `shop://product/4`.

### टप्पा 3 · अनोळखी URI
```python
@mcp.resource("shop://product/{product_id}")
def product_card(product_id: int) -> str:
    if product_id not in CATALOG:
        raise ValueError(f"Product {product_id} not found")
    p = CATALOG[product_id]
    return f"{p['name']} ({p['category']}): Rs {p['price']}, stock {p['stock']}"
```
**समजावून सांगा:** resource न सापडणे हे protocol पातळीवरचे अपयश आहे. client ला **JSON-RPC error** मिळतो. हे tool च्या अपयशापेक्षा वेगळे आहे, जे `isError` असलेल्या result ने कळवले जाते.

**करून पाहा:** `shop://product/99` आणि `shop://missing/item` वाचा आणि दोन्ही errors ची तुलना करा.

> या मॉड्यूलचा चालणारा server `tracks/mcp/shop_server.py` आहे.

## 🧠 महत्त्वाचे मुद्दे
| | Tool | Resource |
|---|---|---|
| हे काय आहे | एक **काम** (function) | **डेटा** (text किंवा blob) |
| कोण निवडतो | **model** | **app / user** |
| side effect | असू शकतो | नसावा (फक्त वाचणे) |
| उदाहरण | `check_stock(name)` | `shop://policy/returns` |

### URI ची रचना
`shop://product/7` मध्ये **scheme** `shop` आहे आणि **path** `product/7`. scheme तुम्ही स्वतः निवडता (`shop://`, `notes://`, `file://`).

| Method | काम |
|---|---|
| `resources/list` | fixed resources ची यादी |
| `resources/templates/list` | `{...}` असलेल्या templates ची यादी |
| `resources/read` | एक URI वाचणे. उत्तर: `contents: [{uri, mimeType, text}]` |

> अनोळखी URI वर **JSON-RPC error** येतो (resource सापडलेच नाही). `isError` असलेला result येत नाही. tool पेक्षा हाच फरक आहे.

## 🔁 प्रवाह
```mermaid
sequenceDiagram
    participant A as App
    participant S as Server
    A->>S: resources/list
    S-->>A: [shop://policy/returns, ...]
    A->>S: resources/read {uri: shop://product/7}
    S-->>A: contents: [{text: "Wireless Mouse ..."}]
```

## ▶️ चालवून पाहा
Classroom मध्ये या मॉड्यूलचा **▶ Demo** tab उघडा. त्यात fixed resource, template (`shop://product/1` आणि `shop://product/4`) आणि अनोळखी URI वर येणारा error दिसतो. terminal मधून चालवण्यासाठी:
```bash
cd tracks/mcp/mcp_03_resources
python demo.py
```

## ✍️ सराव (✍️ Exercise tab)
| पातळी | काम | संकल्पना |
|---|---|---|
| 1 | `parse_uri(uri)` | scheme आणि path |
| 2 | `match_template(template, uri)` | `{pid}` ची किंमत काढणे |
| 3 | `resource_contents(uri, text, mime)` | `resources/read` च्या उत्तराची रचना |

## 🧪 स्वतः करून पाहा: Micro Project
**📄 Store Policies:** Lab मध्ये तुमचे स्वतःचे resources आणि एक template लिहा, मग MCP Inspector मध्ये **📖 Read** दाबा.

## 🎯 प्रश्नमंजुषा
1. resource मध्ये side effect का नसावा? *(app तो कधीही वाचू शकते, म्हणून वाचल्याने user ला कळल्याशिवाय काहीही बदलू नये.)*
2. template चा फायदा काय? *(एका नियमात सर्व products.)*
3. resource आणि tool केव्हा निवडावे? *(डेटा वाचायचा असेल तर resource, काम करवायचे असेल तर tool.)*
