# 06 · Asli duniya ke servers 🏪

## 📖 Story
Ab tak servers ke paas 6 products ka chhota sa dict tha. Asli DesiKart ke paas **8 lakh orders ek database** mein hain.
Model bola: *"Saare orders dikhao"* → server ne **8 lakh rows** bhej di → model ka dimaag phat gaya, bill aaya ₹₹₹. 💥
Asli servers ke kuch rules hote hain: **page-by-page do, saaf error likho, database ko surakshit rakho, aur bahar ki API fail ho to dobara try karo.**

### 😄 Funny scene
![Asli data](story-scene.svg)

### 🏪 Asli server ka flow
![Real world flow](animation.svg)

## 🧠 Chaar rules
| Rule | Kyun | Kaise |
|---|---|---|
| **1. Pagination (cursor)** | bada data model ke context mein nahi aata | `list_orders(cursor)` → `{orders, next_cursor}`; `next_cursor` na ho to khatam |
| **2. Saaf errors** | model padhke khud sudharta hai | `ToolError("Order 9999 nahi mila. list_orders se dekho")` |
| **3. Surakshit database** | tool ke arguments par bharosa nahi | SQL mein **hamesha `?` placeholder**, kabhi f-string nahi |
| **4. Crash-proof** | ek tool ki galti server na giraye | `safe_tool`, retry (bahar ki API ke liye) |

```python
rows = db.execute("SELECT * FROM orders WHERE status = ?", [status])      # ✅ surakshit
rows = db.execute(f"SELECT * FROM orders WHERE status = '{status}'")      # ❌ SQL injection
```

### Typed output
Tool ka return type Pydantic model rakho to SDK `outputSchema` aur **`structuredContent`** bhi deta hai (machine-readable JSON), text ke saath:
```python
class OrderPage(BaseModel):
    orders: list[Order]
    next_cursor: str | None
```

### Bahar ki API (async)
`async def` tool use karo jab network call ho (httpx). Timeout lagao, aur retry **sirf safe cheezon** par (padhna), paisa/order jaisi cheezon par nahi.

### Local vs Remote
| Transport | Kab |
|---|---|
| **stdio** | tumhare laptop par, host server ko chalata hai (is course ka) |
| **Streamable HTTP** | server kisi URL par, kai log use karein, auth chahiye |

```mermaid
flowchart LR
    M[🤖 Model] -->|list_orders| T[🧰 Tool]
    T -->|SELECT ... LIMIT 3| D[(🗄️ DB)]
    D --> T
    T -->|orders + next_cursor| M
    M -->|list_orders cursor=3| T
```

## 🧑‍🍳 Code line by line
![Code walkthrough](code-walkthrough.svg)

## ▶ Demo chalao
**▶ Demo** tab: `orders_server.py` (SQLite) se: page-by-page orders (cursor), filter, ek order, **saaf error**, aur **SQL injection ki koshish** jo `?` ki wajah se bekaar jati hai.

## ✍️ Practice (✍️ Exercise tab)
| Level | Kaam | Concept |
|---|---|---|
| 1 | `paginate(items, cursor, page_size)` | cursor se pages |
| 2 | `safe_tool(fn)` | galti ko result mein badalna |
| 3 | `retry(fn, times)` | kuch baar dobara try |

## 🧩 Micro Projects
**📒 Notes Server** (data file mein save) aur **🏁 DesiKart Assistant** (sab kuch milake).

## 🎯 Quiz
1. `next_cursor: null` ka matlab? *(aur page nahi hai)*
2. SQL mein f-string kyun nahi? *(SQL injection: argument se query badal sakti hai)*
3. Payment tool par retry kyun nahi? *(do baar paisa kat sakta hai)*
