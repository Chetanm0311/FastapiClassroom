# 06 · खऱ्या जगातले Servers 🏪

## 🎯 तुम्ही काय शिकाल
- मोठा डेटा cursor वापरून **पान-दर-पान** परत देणे.
- model वाचून स्वतःला सुधारू शकेल असे **स्पष्ट errors** लिहिणे.
- f-string ऐवजी **`?` placeholders** वापरून database सुरक्षित ठेवणे.
- **typed output** (`structuredContent`) परत देणे आणि stdio व Streamable HTTP मधील फरक समजून घेणे.

## 📖 गोष्ट
आतापर्यंत आपल्या servers कडे 6 products चा एक छोटा dictionary होता. खऱ्या DesiKart कडे **8 लाख orders एका database** मध्ये आहेत.

model म्हणाला: *"सगळे orders दाखवा."* server ने **8 लाख rows** पाठवल्या. model चा context भरून गेला आणि बिल भरमसाट आले. 💥

खरे servers काही नियम पाळतात: **डेटा पान-दर-पान द्या, स्पष्ट error लिहा, database सुरक्षित ठेवा, आणि बाहेरची API fail झाली तर पुन्हा प्रयत्न करा.**

### 😄 गमतीशीर प्रसंग
![खरा डेटा](story-scene.svg)

## 🎬 ऍनिमेशन: खऱ्या server चा flow
![Real-world flow](animation.svg)

## 🧠 चार नियम
| नियम | का | कसे |
|---|---|---|
| **1. Pagination (cursor)** | मोठा डेटा model च्या context मध्ये मावत नाही | `list_orders(cursor)` कडून `{orders, next_cursor}` मिळते; `next_cursor` नसेल तर डेटा संपला |
| **2. स्पष्ट errors** | model संदेश वाचून स्वतःला सुधारतो | `ToolError("Order 9999 not found. Check list_orders for valid ids.")` |
| **3. सुरक्षित database** | tool च्या arguments वर विश्वास ठेवता येत नाही | SQL मध्ये **नेहमी `?` placeholder**, कधीही f-string नाही |
| **4. Crash-proof** | एका tool च्या चुकीमुळे संपूर्ण server पडू नये | `safe_tool` आणि retry (बाहेरच्या API साठी) |

## 👨‍🏫 Orders server टप्प्याटप्प्याने बनवा
संपूर्ण आवृत्ती `orders_server.py` मध्ये आहे.

### टप्पा 1 · Server आणि database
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
**समजावून सांगा:** खऱ्या order store च्या जागी येथे in-memory SQLite database आहे. `sqlite3.Row` मुळे प्रत्येक row ला dictionary मध्ये बदलणे सोपे होते.

### टप्पा 2 · Typed output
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
**समजावून सांगा:** tool चा return type Pydantic model असेल तर SDK `outputSchema` प्रसिद्ध करतो आणि text सोबत **`structuredContent`** (यंत्राला वाचता येणारा JSON) देखील परत देतो.

### टप्पा 3 · Cursor वापरून pagination
```python
@mcp.tool()
def list_orders(cursor: str | None = None, status: str | None = None) -> OrderPage:
    """List orders page by page (3 per page). Omit the cursor the first time; pass back
    'next_cursor' to get the next page. Optionally filter by status."""
    offset = int(cursor or 0)
    query, params = "SELECT * FROM orders", []
    if status:
        query += " WHERE status = ?"  # ? ने बांधा, कधीही f-string ने नाही
        params.append(status)
    rows = db.execute(
        query + " ORDER BY id LIMIT ? OFFSET ?", [*params, PAGE_SIZE + 1, offset]
    ).fetchall()
    page = [Order(**dict(r)) for r in rows[:PAGE_SIZE]]
    next_cursor = str(offset + PAGE_SIZE) if len(rows) > PAGE_SIZE else None
    return OrderPage(orders=page, next_cursor=next_cursor)
```
**समजावून सांगा:** query एक जास्तीची row (`PAGE_SIZE + 1`) मागवते. ती जास्तीची row मिळाली तर पुढचे पान आहे आणि `next_cursor` भरला जातो. नाहीतर तो `None` राहतो.

**करून पाहा:** `list_orders` ला कोणतेही arguments न देता चालवा, मग मिळालेला `next_cursor` परत पाठवा.

### टप्पा 4 · स्पष्ट errors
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
**समजावून सांगा:** `ToolError` मुळे `isError: true` असलेला result तयार होतो, ज्यात model ला वाचता येईल असा संदेश असतो. संदेश पुढचे पाऊल (`list_orders`) सांगतो, त्यामुळे model स्वतः सुधारणा करू शकतो.

### सुरक्षित विरुद्ध असुरक्षित SQL
```python
rows = db.execute("SELECT * FROM orders WHERE status = ?", [status])      # ✅ सुरक्षित
rows = db.execute(f"SELECT * FROM orders WHERE status = '{status}'")      # ❌ SQL injection
```

### बाहेरची API (async)
tool नेटवर्क call करत असेल (उदा. `httpx` ने), तेव्हा `async def` tool वापरा. timeout लावा, आणि retry **फक्त सुरक्षित कामांवर** (वाचणे) करा. पैसे भरणे किंवा order देणे यांसारख्या कामांवर कधीही नाही.

### Local विरुद्ध remote
| Transport | केव्हा |
|---|---|
| **stdio** | तुमच्या laptop वर; host server चालू करतो (या कोर्समध्ये हेच आहे) |
| **Streamable HTTP** | server एखाद्या URL वर आहे, अनेक जण वापरतात, आणि authentication हवे |

## 🧠 महत्त्वाचे मुद्दे
| संकल्पना | कशी लक्षात ठेवाल |
|---|---|
| `next_cursor` | मोठ्या पुस्तकातील खूण (bookmark) 🔖 |
| `ToolError` | model ला पुढचे पाऊल सांगणारी चिठ्ठी |
| `?` placeholder | डेटा कप्प्यात जातो, SQL म्हणून कधीच वाचला जात नाही |
| `structuredContent` | तेच उत्तर, जे यंत्रे वाचू शकतात |

## 🔁 Pagination चा flow
```mermaid
flowchart LR
    M[🤖 Model] -->|list_orders| T[🧰 Tool]
    T -->|SELECT ... LIMIT 3| D[(🗄 DB)]
    D --> T
    T -->|orders + next_cursor| M
    M -->|list_orders cursor=3| T
```

## 🎬 ऍनिमेशन: कोड, ओळ-दर-ओळ
![कोडची उकल](code-walkthrough.svg)

## ▶️ चालवून पाहा
Classroom मधील **▶ Demo** टॅब उघडा. तो `orders_server.py` (SQLite) वापरून दाखवतो: पान-दर-पान orders (cursor), filter, एक order, **स्पष्ट error**, आणि **SQL injection चा प्रयत्न**, जो `?` placeholder मुळे निष्फळ ठरतो.

terminal मधून चालवण्यासाठी:
```bash
cd tracks/mcp/mcp_06_real_world
python demo.py
```

## ✍️ सराव (✍ Exercise टॅब)
| पातळी | काम | नवी संकल्पना |
|---|---|---|
| 1 | `paginate(items, cursor, page_size)` | cursor वापरून पाने |
| 2 | `safe_tool(fn)` | exception चे result मध्ये रूपांतर |
| 3 | `retry(fn, times)` | काही वेळा पुन्हा प्रयत्न करणे |

## 🧪 स्वतः करून पाहा
1. MCP Inspector मध्ये `orders_server.py` शी जोडा आणि `next_cursor` `null` होईपर्यंत `list_orders` चालवा.
2. `get_order` ला `9999` द्या आणि error संदेश वाचा.
3. `list_orders` ला `status = "placed' OR '1'='1"` द्या आणि एकही order परत येत नाही हे पाहा.

## 🧩 Micro projects
**📒 Notes Server** (डेटा फाइलमध्ये साठवतो) आणि **🏁 DesiKart Assistant** (सगळे एकत्र).

## 🎯 Quiz
1. `next_cursor: null` म्हणजे काय? *(आणखी पाने नाहीत)*
2. SQL मध्ये f-string का नको? *(SQL injection: argument मुळे query बदलू शकते)*
3. Payment tool वर retry का नको? *(ग्राहकाकडून दोनदा पैसे कापले जाऊ शकतात)*
