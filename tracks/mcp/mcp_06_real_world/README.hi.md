# 06 · असली दुनिया के Servers 🏪

## 🎯 आप क्या सीखेंगे
- बड़े डेटा को cursor की मदद से **पेज-दर-पेज** लौटाना।
- ऐसे **साफ़ errors** लिखना जिन्हें model पढ़कर ख़ुद को सुधार सके।
- f-string की जगह **`?` placeholders** से database को सुरक्षित रखना।
- **typed output** (`structuredContent`) लौटाना और stdio तथा Streamable HTTP का अंतर समझना।

## 📖 कहानी
अब तक हमारे servers के पास 6 products का एक छोटा dictionary था। असली DesiKart के पास **8 लाख orders एक database** में हैं।

model ने कहा: *"सारे orders दिखाओ।"* server ने **8 लाख rows** भेज दीं। model का context भर गया और बिल भारी आया। 💥

असली servers कुछ नियमों का पालन करते हैं: **डेटा पेज-दर-पेज दें, साफ़ error लिखें, database को सुरक्षित रखें, और बाहरी API fail हो तो दोबारा कोशिश करें।**

### 😄 मज़ेदार दृश्य
![असली डेटा](story-scene.svg)

## 🎬 ऐनिमेशन: असली server का flow
![Real-world flow](animation.svg)

## 🧠 चार नियम
| नियम | क्यों | कैसे |
|---|---|---|
| **1. Pagination (cursor)** | बड़ा डेटा model के context में नहीं समाता | `list_orders(cursor)` से `{orders, next_cursor}` मिलता है; `next_cursor` न हो तो डेटा ख़त्म |
| **2. साफ़ errors** | model संदेश पढ़कर ख़ुद को सुधार लेता है | `ToolError("Order 9999 not found. Check list_orders for valid ids.")` |
| **3. सुरक्षित database** | tool के arguments पर भरोसा नहीं किया जा सकता | SQL में **हमेशा `?` placeholder**, कभी f-string नहीं |
| **4. Crash-proof** | एक tool की गलती से पूरा server न गिरे | `safe_tool` और retry (बाहरी API के लिए) |

## 👨‍🏫 Orders server को चरणों में बनाएँ
पूरा संस्करण `orders_server.py` में है।

### चरण 1 · Server और database
```python
import sqlite3

from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from pydantic import BaseModel

mcp = MCPServer("orders-server")

db = sqlite3.connect(":memory:", check_same_thread=False)
db.row_factory = sqlite3.Row
db.execute(
    "CREATE TABLE orders (id INTEGER PRIMARY KEY, customer TEXT, "
    "item TEXT, total INTEGER, status TEXT)"
)
```
**समझाइए:** असली order store की जगह यहाँ in-memory SQLite database है। `sqlite3.Row` से हर row को dictionary में बदलना आसान हो जाता है।

### चरण 2 · Typed output
```python
PAGE_SIZE = 3


class Order(BaseModel):
    id: int
    customer: str
    item: str
    total: int
    status: str


class OrderPage(BaseModel):
    orders: list[Order]
    next_cursor: str | None
```
**समझाइए:** जब tool का return type Pydantic model होता है, तो SDK एक `outputSchema` प्रकाशित करता है और text के साथ **`structuredContent`** (मशीन द्वारा पढ़ने योग्य JSON) भी लौटाता है।

### चरण 3 · Cursor से pagination
```python
@mcp.tool()
def list_orders(cursor: str | None = None, status: str | None = None) -> OrderPage:
    """List orders page by page (3 per page). Omit the cursor the first time; pass back
    'next_cursor' to get the next page. Optionally filter by status."""
    offset = int(cursor or 0)
    query, params = "SELECT * FROM orders", []
    if status:
        query += " WHERE status = ?"  # ? से बाँधें, कभी f-string से नहीं
        params.append(status)
    rows = db.execute(
        query + " ORDER BY id LIMIT ? OFFSET ?", [*params, PAGE_SIZE + 1, offset]
    ).fetchall()
    page = [Order(**dict(r)) for r in rows[:PAGE_SIZE]]
    next_cursor = str(offset + PAGE_SIZE) if len(rows) > PAGE_SIZE else None
    return OrderPage(orders=page, next_cursor=next_cursor)
```
**समझाइए:** query एक अतिरिक्त row (`PAGE_SIZE + 1`) माँगती है। वह अतिरिक्त row मिले तो अगला पेज मौजूद है और `next_cursor` भरा जाता है। वरना वह `None` रहता है।

**करके देखें:** `list_orders` को बिना arguments के चलाएँ, फिर मिला हुआ `next_cursor` वापस भेजें।

### चरण 4 · साफ़ errors
```python
@mcp.tool()
def get_order(order_id: int) -> Order:
    """Full details of one order by order_id."""
    row = db.execute("SELECT * FROM orders WHERE id = ?", [order_id]).fetchone()
    if row is None:
        raise ToolError(f"Order {order_id} not found. Check list_orders for a valid id.")
    return Order(**dict(row))


if __name__ == "__main__":
    mcp.run()
```
**समझाइए:** `ToolError` से `isError: true` वाला result बनता है, जिसमें model के पढ़ने लायक संदेश होता है। संदेश अगला कदम (`list_orders`) बताता है, इसलिए model ख़ुद सुधार कर लेता है।

### सुरक्षित बनाम असुरक्षित SQL
```python
rows = db.execute("SELECT * FROM orders WHERE status = ?", [status])      # ✅ सुरक्षित
rows = db.execute(f"SELECT * FROM orders WHERE status = '{status}'")      # ❌ SQL injection
```

### बाहरी API (async)
जब tool नेटवर्क call करता हो (जैसे `httpx` से), तब `async def` tool इस्तेमाल करें। timeout लगाएँ, और retry **सिर्फ़ सुरक्षित कामों** (पढ़ने) पर करें। भुगतान या order देने जैसे कामों पर कभी नहीं।

### Local बनाम remote
| Transport | कब |
|---|---|
| **stdio** | आपके laptop पर; host server को चलाता है (इस कोर्स में यही है) |
| **Streamable HTTP** | server किसी URL पर है, कई लोग इस्तेमाल करते हैं, और authentication चाहिए |

## 🧠 मुख्य बातें
| अवधारणा | कैसे याद रखें |
|---|---|
| `next_cursor` | लंबी किताब में लगा बुकमार्क 🔖 |
| `ToolError` | model को अगला कदम बताने वाली पर्ची |
| `?` placeholder | डेटा खाने में जाता है, SQL की तरह कभी पढ़ा नहीं जाता |
| `structuredContent` | वही उत्तर, जिसे मशीनें पढ़ सकें |

## 🔁 Pagination का flow
```mermaid
flowchart LR
    M[🤖 Model] -->|list_orders| T[🧰 Tool]
    T -->|SELECT ... LIMIT 3| D[(🗄 DB)]
    D --> T
    T -->|orders + next_cursor| M
    M -->|list_orders cursor=3| T
```

## 🎬 ऐनिमेशन: कोड, लाइन दर लाइन
![कोड की व्याख्या](code-walkthrough.svg)

## ▶️ चलाकर देखें
Classroom में **▶ Demo** टैब खोलें। यह `orders_server.py` (SQLite) से दिखाता है: पेज-दर-पेज orders (cursor), filter, एक order, **साफ़ error**, और **SQL injection की कोशिश** जो `?` placeholder की वजह से बेअसर हो जाती है।

terminal से चलाने के लिए:
```bash
cd tracks/mcp/mcp_06_real_world
python demo.py
```

## ✍️ अभ्यास (✍ Exercise टैब)
| स्तर | काम | नई अवधारणा |
|---|---|---|
| 1 | `paginate(items, cursor, page_size)` | cursor से पेज |
| 2 | `safe_tool(fn)` | exception को result में बदलना |
| 3 | `retry(fn, times)` | कुछ बार दोबारा कोशिश करना |

## 🧪 ख़ुद करके देखें
1. MCP Inspector में `orders_server.py` से जुड़ें और `next_cursor` के `null` होने तक `list_orders` चलाएँ।
2. `get_order` को `9999` के साथ चलाएँ और error संदेश पढ़ें।
3. `list_orders` को `status = "placed' OR '1'='1"` दें और देखें कि कोई order नहीं लौटता।

## 🧩 Micro projects
**📒 Notes Server** (डेटा फ़ाइल में सहेजता है) और **🏁 DesiKart Assistant** (सब कुछ मिलाकर)।

## 🎯 Quiz
1. `next_cursor: null` का मतलब क्या है? *(कोई और पेज नहीं है)*
2. SQL में f-string क्यों नहीं? *(SQL injection: argument से query बदल सकती है)*
3. Payment tool पर retry क्यों नहीं? *(ग्राहक से दो बार पैसे कट सकते हैं)*
