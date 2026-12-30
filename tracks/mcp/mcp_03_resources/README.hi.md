# 03 · Resources: पढ़ने योग्य डेटा 📚

## 🎯 आप क्या सीखेंगे
- यह समझना कि डेटा को **tool** की जगह **resource** के रूप में कब देना चाहिए।
- एक fixed resource और `{placeholder}` वाला **resource template** बनाना।
- URI की बनावट (`scheme://path`) और resources के तीन methods पढ़ना।
- यह पहचानना कि अनजान URI पर **JSON-RPC error** आता है, `isError` वाला result नहीं।

## 📖 कहानी
DesiKart की return policy एक लंबा पाठ है। क्या इसे tool बना देना चाहिए? यह कोई **काम** नहीं है, यह सिर्फ़ **पढ़ने की चीज़** है। और 1,000 products के लिए 1,000 tools बनाना भी समझदारी नहीं है।

**Resource** दोनों समस्याएँ सुलझाता है। हर चीज़ को एक **पता (URI)** मिलता है, जैसे पुस्तकालय में किताबों के क्रमांक। app (या user) चुनता है कि कौन सी चीज़ पढ़नी है। 📖

### 😄 मज़ेदार दृश्य
![पुस्तकालय](story-scene.svg)

## 🎬 ऐनिमेशन
### ऐनिमेशन 1: resource कैसे पढ़ा जाता है
![Resource का प्रवाह](animation.svg)

### ऐनिमेशन 2: कोड, लाइन दर लाइन
![कोड की व्याख्या](code-walkthrough.svg)

## 👨‍🏫 तीन चरणों में resources बनाएँ
हर चरण लाइव टाइप करें और आगे बढ़ने से पहले MCP Inspector में जाँचें।

### चरण 1 · एक fixed resource
```python
from mcp.server import MCPServer

mcp = MCPServer("desikart-shop")


@mcp.resource("shop://policy/returns")
def returns_policy() -> str:
    """The DesiKart return policy."""
    return "Products can be returned within 7 days of delivery if unused and in original packaging."
```
**समझाइए:** `@mcp.resource(...)` में लिखी स्ट्रिंग **URI** है, यानी इस डेटा का स्थायी पता। function तभी चलता है जब कोई client उस URI को पढ़ता है, और उसका लौटाया मान ही सामग्री बनता है।

**करके देखें:** Inspector में connect करें और `shop://policy/returns` पर **📖 Read** दबाएँ।

### चरण 2 · एक resource template
```python
@mcp.resource("shop://product/{product_id}")
def product_card(product_id: int) -> str:
    """A short text card for one product."""
    ...
```
**समझाइए:** `{product_id}` एक placeholder है। एक ही नियम हर product के काम आता है: `shop://product/1`, `shop://product/4` आदि। मान URI से लिया जाता है और type hint के कारण `int` में बदलकर function को मिलता है।

**करके देखें:** `shop://product/1` पढ़ें, फिर `shop://product/4`।

### चरण 3 · अनजान URI
```python
@mcp.resource("shop://product/{product_id}")
def product_card(product_id: int) -> str:
    if product_id not in CATALOG:
        raise ValueError(f"Product {product_id} not found")
    p = CATALOG[product_id]
    return f"{p['name']} ({p['category']}): Rs {p['price']}, stock {p['stock']}"
```
**समझाइए:** resource न मिलना protocol स्तर की विफलता है। client को **JSON-RPC error** मिलता है। यह उस tool विफलता से अलग है जो `isError` वाले result से बताई जाती है।

**करके देखें:** `shop://product/99` और `shop://missing/item` पढ़ें और दोनों errors की तुलना करें।

> इस मॉड्यूल का चलने वाला server `tracks/mcp/shop_server.py` है।

## 🧠 मुख्य बातें
| | Tool | Resource |
|---|---|---|
| यह क्या है | एक **काम** (function) | **डेटा** (text या blob) |
| कौन चुनता है | **model** | **app / user** |
| side effect | हो सकता है | नहीं होना चाहिए (सिर्फ़ पढ़ना) |
| उदाहरण | `check_stock(name)` | `shop://policy/returns` |

### URI की बनावट
`shop://product/7` में **scheme** `shop` है और **path** `product/7`। scheme आप खुद चुनते हैं (`shop://`, `notes://`, `file://`)।

| Method | काम |
|---|---|
| `resources/list` | fixed resources की सूची |
| `resources/templates/list` | `{...}` वाले templates की सूची |
| `resources/read` | एक URI पढ़ना। जवाब: `contents: [{uri, mimeType, text}]` |

> अनजान URI पर **JSON-RPC error** आता है (resource मिला ही नहीं)। `isError` वाला result नहीं आता। tool से यही अंतर है।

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

## ▶️ चलाकर देखें
Classroom में इस मॉड्यूल का **▶ Demo** tab खोलें। इसमें fixed resource, template (`shop://product/1` और `shop://product/4`) और अनजान URI पर आने वाला error दिखता है। terminal से चलाने के लिए:
```bash
cd tracks/mcp/mcp_03_resources
python demo.py
```

## ✍️ अभ्यास (✍️ Exercise tab)
| स्तर | काम | अवधारणा |
|---|---|---|
| 1 | `parse_uri(uri)` | scheme और path |
| 2 | `match_template(template, uri)` | `{pid}` का मान निकालना |
| 3 | `resource_contents(uri, text, mime)` | `resources/read` के जवाब की बनावट |

## 🧪 खुद करके देखें: Micro Project
**📄 Store Policies:** Lab में अपने resources और एक template लिखें, फिर MCP Inspector में **📖 Read** दबाएँ।

## 🎯 प्रश्नोत्तरी
1. resource में side effect क्यों नहीं होना चाहिए? *(app इसे कभी भी पढ़ सकती है, इसलिए पढ़ने से user की जानकारी के बिना कुछ नहीं बदलना चाहिए।)*
2. template का फ़ायदा क्या है? *(एक नियम से सभी products।)*
3. resource और tool कब चुनें? *(डेटा पढ़ना हो तो resource, काम करवाना हो तो tool।)*
