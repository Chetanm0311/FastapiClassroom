# 02 · Tools: AI चे हात 🛠

## 🎯 तुम्ही काय शिकाल
- साधा Python function MCP tool कसा बनतो.
- function चे नाव, docstring आणि type hints हे `name`, `description` आणि `inputSchema` कसे बनतात.
- लहान model सुद्धा योग्य प्रकारे वापरू शकेल असे tools कसे डिझाइन करावेत.
- tool च्या तीन प्रकारच्या अपयशांना कोण पकडतो.

## 📖 गोष्ट
DesiKart चा bot आता फक्त गप्पा मारणार नाही, तो **काम** करेल. "Running Shoes स्टॉकमध्ये आहेत का?" असे विचारल्यावर तो स्वतः `check_stock("Running Shoes")` चालवेल.

पण tool अस्तित्वात आहे, तो काय करतो आणि कोणते arguments घेतो हे bot ला कसे समजते? **तुम्ही फक्त एक Python function लिहिता**, बाकी सर्व (description आणि schema) MCP स्वतः तयार करतो. 🎩

### 😄 गंमतीशीर दृश्य
![tool चे काम](story-scene.svg)

## 🎬 ॲनिमेशन
### 🛠 tool चा प्रवास
![Tool चा प्रवाह](animation.svg)

### 🧑‍🍳 कोड, ओळी ओळीने
![कोडचे स्पष्टीकरण](code-walkthrough.svg)

## 🧠 संकल्पना
| Python मध्ये | MCP मध्ये |
|---|---|
| function चे नाव | tool चे `name` |
| **Docstring** | `description`: **model यावरूनच tool निवडतो** |
| Type hints (`product_id: int`) | `inputSchema` (JSON schema) |
| Default value | argument **आवश्यक नाही** |
| Return type | `outputSchema` + `structuredContent` (typed असल्यास) |
| `raise ToolError("...")` | result मध्ये `isError: true` आणि स्पष्ट संदेश |

## 👨‍🏫 तीन टप्प्यांत tools बनवा
### टप्पा 1 · function पासून tool
```python
from mcp.server import MCPServer

mcp = MCPServer("desikart-shop")


@mcp.tool()
def get_product(product_id: int) -> dict:
    """Return the full details of one product by its product_id."""
    return CATALOG[product_id]
```
**समजावून सांगा:** decorator function ची नोंदणी करतो. client ला `get_product` दिसतो, त्याची description docstring मधून येते आणि `inputSchema` मध्ये पूर्णांक `product_id` आवश्यक असतो.

### टप्पा 2 · ऐच्छिक arguments
```python
@mcp.tool()
def search_products(query: str = "", max_price: int | None = None) -> list[dict]:
    """Search DesiKart products by name or category. An empty query returns everything."""
    found = [p for p in CATALOG.values() if query.lower() in (p["name"] + " " + p["category"]).lower()]
    if max_price is not None:
        found = [p for p in found if p["price"] <= max_price]
    return found
```
**समजावून सांगा:** दोन्ही arguments ना default value आहे, म्हणून schema मध्ये कोणताही `required` नाही. model हा tool त्यांपैकी एकासह, दोन्हींसह किंवा एकही न देता call करू शकतो.

**करून पाहा:** demo मध्ये `search_products` च्या `inputSchema` मधील `required` रिकामे आहे का ते तपासा.

### टप्पा 3 · `ToolError` ने स्पष्ट errors
```python
from mcp.server.mcpserver.exceptions import ToolError


@mcp.tool()
def get_product(product_id: int) -> dict:
    """Return the full details of one product by its product_id."""
    if product_id not in CATALOG:
        raise ToolError(f"Product {product_id} not found. Use search_products to find a valid id.")
    return CATALOG[product_id]
```
**समजावून सांगा:** `ToolError` चे रूपांतर `isError: true` आणि तुमचा संदेश असलेल्या result मध्ये होते. model तो संदेश वाचून स्वतःला सुधारू शकतो, आणि server crash होत नाही.

**करून पाहा:** `get_product` ला `99` सह call करा, मग `"one"` सह, मग `get_prodct` नावाचा tool call करा. तिन्ही निकालांची तुलना करा.

> संपूर्ण server parent folder मधील `shop_server.py` मध्ये आहे.

### चांगला tool कसा असावा (लहान model साठीही)
| नियम | कारण |
|---|---|
| **description मध्ये tool काय करतो आणि कधी वापरायचा ते असावे** | model त्यावरूनच निवडतो |
| **सोपे arguments** (id पेक्षा नाव) | लहान model अनेकदा `id` चुकीचा भरतात |
| **स्पष्ट error संदेश** (`"Product 99 not found. Use search_products"`) | model वाचून स्वतः सुधारणा करतो |
| एक tool, एक काम | गोंधळ कमी होतो |
| Typed return value (Pydantic model) | यंत्राला वाचता येणारे `structuredContent` |

### तीन प्रकारची अपयशे
| अपयश | कोण पकडतो | निकाल |
|---|---|---|
| तुमचा स्वतःचा `ToolError` | तुमचा code | `isError: true` आणि तुमचा संदेश |
| चुकीचा type (`int` हवा तिथे `"one"`) | **SDK** (तुमचा code चालतच नाही) | `isError: true` आणि validation संदेश |
| चुकीचे tool नाव | SDK | `Unknown tool` |

## 🧠 महत्त्वाचे मुद्दे
| संकल्पना | कशी लक्षात ठेवाल |
|---|---|
| `@mcp.tool()` | function ला tool बनवणारे लेबल 🏷 |
| Docstring | tool ची जाहिरात; model ती वाचतो 📣 |
| Type hints | input चा फॉर्म; SDK तो लागू करतो 📝 |
| Default value | फॉर्मवरील ऐच्छिक रकाना |
| `ToolError` | कारणासह सभ्य "नाही", ज्यावर model कृती करू शकतो |

## 🔁 Tool call चा प्रवाह
```mermaid
flowchart LR
    F[def + docstring + type hints] --> S[SDK inputSchema तयार करतो]
    S --> L[tools/list]
    L --> M[🤖 Model निवडतो]
    M --> C[tools/call]
    C --> V{SDK: arguments बरोबर आहेत का?}
    V -->|नाही| E[isError: true]
    V -->|हो| R[तुमचा function] --> O[result]
```

## ▶️ चालवून पाहा
Classroom मध्ये **▶ Demo** tab उघडा. तो `search_products` चा खरा `inputSchema`, एक यशस्वी call आणि तिन्ही अपयशे (`ToolError`, चुकीचा type, चुकीचे नाव) एकेक करून दाखवतो.

terminal मधून:
```bash
cd tracks/mcp/mcp_02_tools
python demo.py
```

## ✍️ सराव
Classroom मध्ये या module चा **✍ Exercise** tab उघडा.

| पातळी | काम | नवीन संकल्पना |
|---|---|---|
| 1 | `schema_from_params(params)` | Type hints → JSON schema (`required` सह) |
| 2 | `tool_result(text, is_error)` | result ची रचना |
| 3 | `call_tool_safely(fn, arguments)` | अपयशाचे `isError` मध्ये रूपांतर |

## 🧪 स्वतः करून पाहा
तीन मिनी प्रोजेक्ट: **👋 Hello Tool** → **🔍 Shop Search** → **🛒 Cart Tools**. खरे MCP tools लिहा आणि ते **MCP Inspector** मध्ये चालवा.

## 🎯 प्रश्नमंजुषा
1. model tool कसा निवडतो? *(त्याचे नाव, description आणि schema वाचून)*
2. default value असलेल्या argument चे schema मध्ये काय होते? *(तो आवश्यक राहत नाही)*
3. exception बाहेर जाऊ देण्याऐवजी `ToolError` का? *(`isError` result मुळे model कारण वाचून पुन्हा प्रयत्न करू शकतो, आणि server crash होत नाही)*
