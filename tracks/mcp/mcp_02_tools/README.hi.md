# 02 · Tools: AI के हाथ 🛠

## 🎯 आप क्या सीखेंगे
- एक सामान्य Python function MCP tool कैसे बनता है।
- function का नाम, docstring और type hints कैसे `name`, `description` और `inputSchema` बनते हैं।
- ऐसे tools कैसे डिज़ाइन करें जिन्हें छोटा model भी सही ढंग से इस्तेमाल कर सके।
- tool की तीन प्रकार की विफलताएँ और उन्हें कौन पकड़ता है।

## 📖 कहानी
DesiKart का bot अब सिर्फ़ बातचीत नहीं करेगा, वह **काम** करेगा। "क्या Running Shoes स्टॉक में हैं?" पूछने पर वह खुद `check_stock("Running Shoes")` चलाएगा।

लेकिन bot को कैसे पता चलता है कि tool मौजूद है, वह क्या करता है और कौन से arguments लेता है? **आप सिर्फ़ एक Python function लिखते हैं**, बाकी सब (description और schema) MCP खुद बना देता है। 🎩

### 😄 मज़ेदार दृश्य
![tool का काम](story-scene.svg)

## 🎬 ऐनिमेशन
### 🛠 tool की यात्रा
![Tool का प्रवाह](animation.svg)

### 🧑‍🍳 कोड, पंक्ति दर पंक्ति
![कोड की व्याख्या](code-walkthrough.svg)

## 🧠 अवधारणा
| Python में | MCP में |
|---|---|
| function का नाम | tool का `name` |
| **Docstring** | `description`: **model इसी से tool चुनता है** |
| Type hints (`product_id: int`) | `inputSchema` (JSON schema) |
| Default value | argument **ज़रूरी नहीं** |
| Return type | `outputSchema` + `structuredContent` (typed होने पर) |
| `raise ToolError("...")` | result में `isError: true` और साफ़ संदेश |

## 👨‍🏫 तीन चरणों में tools बनाएँ
### चरण 1 · function से tool
```python
from mcp.server import MCPServer

mcp = MCPServer("desikart-shop")


@mcp.tool()
def get_product(product_id: int) -> dict:
    """Return the full details of one product by its product_id."""
    return CATALOG[product_id]
```
**समझाइए:** decorator function को register करता है। client को `get_product` दिखता है, जिसकी description docstring से आती है और `inputSchema` में पूर्णांक `product_id` ज़रूरी होता है।

### चरण 2 · वैकल्पिक arguments
```python
@mcp.tool()
def search_products(query: str = "", max_price: int | None = None) -> list[dict]:
    """Search DesiKart products by name or category. An empty query returns everything."""
    found = [p for p in CATALOG.values() if query.lower() in (p["name"] + " " + p["category"]).lower()]
    if max_price is not None:
        found = [p for p in found if p["price"] <= max_price]
    return found
```
**समझाइए:** दोनों arguments की default value है, इसलिए schema में कोई भी `required` नहीं है। model tool को इनमें से एक, दोनों या कोई भी न देकर call कर सकता है।

**करके देखें:** demo में जाँचें कि `search_products` के `inputSchema` में `required` खाली है।

### चरण 3 · `ToolError` से साफ़ errors
```python
from mcp.server.mcpserver.exceptions import ToolError


@mcp.tool()
def get_product(product_id: int) -> dict:
    """Return the full details of one product by its product_id."""
    if product_id not in CATALOG:
        raise ToolError(f"Product {product_id} not found. Use search_products to find a valid id.")
    return CATALOG[product_id]
```
**समझाइए:** `ToolError` एक ऐसा result बन जाता है जिसमें `isError: true` और आपका संदेश होता है। model संदेश पढ़कर खुद को सुधार सकता है, और server crash नहीं होता।

**करके देखें:** `get_product` को `99` के साथ call करें, फिर `"one"` के साथ, फिर `get_prodct` नाम के tool को call करें। तीनों नतीजों की तुलना करें।

> पूरा server parent folder की `shop_server.py` में है।

### अच्छा tool कैसा हो (छोटे model के लिए भी)
| नियम | क्यों |
|---|---|
| **description बताए कि tool क्या करता है और कब उपयोग करना है** | model इसी से चुनता है |
| **सरल arguments** (id की जगह नाम) | छोटे model अक्सर `id` गलत भर देते हैं |
| **साफ़ error संदेश** (`"Product 99 not found. Use search_products"`) | model पढ़कर खुद सुधार लेता है |
| एक tool, एक काम | भ्रम कम होता है |
| Typed return value (Pydantic model) | मशीन द्वारा पढ़ने योग्य `structuredContent` |

### तीन प्रकार की विफलताएँ
| विफलता | कौन पकड़ता है | नतीजा |
|---|---|---|
| आपका अपना `ToolError` | आपका code | `isError: true` और आपका संदेश |
| गलत type (`int` की जगह `"one"`) | **SDK** (आपका code चलता ही नहीं) | `isError: true` और validation संदेश |
| गलत tool नाम | SDK | `Unknown tool` |

## 🧠 मुख्य बातें
| अवधारणा | कैसे याद रखें |
|---|---|
| `@mcp.tool()` | वह लेबल जो function को tool बनाता है 🏷 |
| Docstring | tool का विज्ञापन; model इसे पढ़ता है 📣 |
| Type hints | input का फ़ॉर्म; SDK इसे लागू करता है 📝 |
| Default value | फ़ॉर्म का वैकल्पिक खाना |
| `ToolError` | कारण के साथ विनम्र "नहीं", जिस पर model कार्रवाई कर सके |

## 🔁 Tool call का प्रवाह
```mermaid
flowchart LR
    F[def + docstring + type hints] --> S[SDK inputSchema बनाता है]
    S --> L[tools/list]
    L --> M[🤖 Model चुनता है]
    M --> C[tools/call]
    C --> V{SDK: क्या arguments सही हैं?}
    V -->|नहीं| E[isError: true]
    V -->|हाँ| R[आपका function] --> O[result]
```

## ▶️ चलाकर देखें
Classroom में **▶ Demo** tab खोलें। यह `search_products` का असली `inputSchema`, एक सफल call और तीनों विफलताएँ (`ToolError`, गलत type, गलत नाम) एक-एक करके दिखाता है।

terminal से:
```bash
cd tracks/mcp/mcp_02_tools
python demo.py
```

## ✍️ अभ्यास
Classroom में इस module का **✍ Exercise** tab खोलें।

| स्तर | कार्य | नई अवधारणा |
|---|---|---|
| 1 | `schema_from_params(params)` | Type hints → JSON schema (`required` सहित) |
| 2 | `tool_result(text, is_error)` | result की बनावट |
| 3 | `call_tool_safely(fn, arguments)` | विफलता को `isError` में बदलना |

## 🧪 खुद करके देखें
तीन मिनी प्रोजेक्ट: **👋 Hello Tool** → **🔍 Shop Search** → **🛒 Cart Tools**। असली MCP tools लिखें और उन्हें **MCP Inspector** में चलाएँ।

## 🎯 प्रश्नोत्तरी
1. model tool कैसे चुनता है? *(उसका नाम, description और schema पढ़कर)*
2. default value वाले argument का schema में क्या होता है? *(वह ज़रूरी नहीं होता)*
3. exception बाहर निकलने देने के बजाय `ToolError` क्यों? *(`isError` result से model कारण पढ़कर दोबारा कोशिश कर सकता है, और server crash नहीं होता)*
