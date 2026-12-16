# 03 · Taking, Changing & Cancelling Orders (POST / PUT / PATCH / DELETE)

## 📖 Story
Chotu stops using sticky notes. Now:
- A customer **places** an order → `POST`
- Changes the **whole** order ("make it 2 chai, no sugar") → `PUT`
- Changes **one detail** ("just add ginger") → `PATCH`
- Says "forget it, I'm late!" → `DELETE`

## 🎬 Animation
### 😄 Funny scene
![Order register](story-scene.svg)

### 🍽️ Methods ka quick look
![HTTP methods](animation.svg)

### 📝 POST ka code line by line
![Code walkthrough](code-walkthrough.svg)

## 👨‍🏫 Code 5 stage mein banao
Har stage ke baad `/docs` mein **Try it out** dabao.

### Stage 1 · POST (naya order)
```python
from fastapi import FastAPI, HTTPException, Response
from pydantic import BaseModel

app = FastAPI()

class OrderIn(BaseModel):
    item: str
    qty: int = 1
    note: str | None = None

ORDERS = {}
next_id = 1

@app.post("/orders", status_code=201)
def create_order(order: OrderIn):
    global next_id
    new_order = {"id": next_id, **order.model_dump()}
    ORDERS[next_id] = new_order
    next_id += 1
    return new_order
```
🗣️ Bolo: *"`OrderIn` order ka form hai. Customer JSON bhejta hai, FastAPI use form mein bhar deta hai. `201` ka matlab 'ban gaya'."*
🧪 Body: `{"item": "Masala Chai", "qty": 2}`. Phir `{"item": "Chai", "qty": "lots"}` bhejo aur 422 dikhao 😄

### Stage 2 · GET (padhna)
```python
@app.get("/orders")
def list_orders():
    return list(ORDERS.values())

@app.get("/orders/{order_id}")
def get_order(order_id: int):
    if order_id not in ORDERS:
        raise HTTPException(status_code=404, detail="Order nahi mila")
    return ORDERS[order_id]
```
🗣️ Bolo: *"Ye module 02 wala GET hi hai. Ab register mein se padh rahe hain."*

### Stage 3 · PUT (poora order badlo)
```python
@app.put("/orders/{order_id}")
def replace_order(order_id: int, order: OrderIn):
    if order_id not in ORDERS:
        raise HTTPException(status_code=404, detail="Order nahi mila")
    ORDERS[order_id] = {"id": order_id, **order.model_dump()}
    return ORDERS[order_id]
```
🗣️ Bolo: *"PUT = purana order phaad ke naya likhna. Saari fields bhejni padengi."*

### Stage 4 · PATCH (sirf ek cheez badlo)
```python
class OrderPatch(BaseModel):
    item: str | None = None
    qty: int | None = None
    note: str | None = None

@app.patch("/orders/{order_id}")
def update_order(order_id: int, changes: OrderPatch):
    if order_id not in ORDERS:
        raise HTTPException(status_code=404, detail="Order nahi mila")
    ORDERS[order_id].update(changes.model_dump(exclude_unset=True))
    return ORDERS[order_id]
```
🗣️ Bolo: *"PATCH = sirf wahi badlo jo bheja. `exclude_unset=True` ka matlab: jo field customer ne nahi bheji, use mat chhedo."*
🧪 PUT aur PATCH dono ko `{"qty": 5}` bhejo. PUT 422 dega, PATCH chalega.

### Stage 5 · DELETE (order cancel)
```python
@app.delete("/orders/{order_id}", status_code=204)
def delete_order(order_id: int):
    if order_id not in ORDERS:
        raise HTTPException(status_code=404, detail="Order nahi mila")
    del ORDERS[order_id]
    return Response(status_code=204)
```
🗣️ Bolo: *"204 = kaam ho gaya, ab bhejne ko kuch bacha nahi."*

> Poora chalne wala code `main.py` mein hai.

### 🧠 Yaad rakhne ke funde
| Method | Funny yaad |
|---|---|
| POST | Naya **form bharo** 📝 |
| PUT | Purana **phaado, naya likho** ✏️ |
| PATCH | Sirf **ek line mita ke sudharo** 🧽 |
| DELETE | **Order cancel**, bhai late ho raha hu 🏃 |

## 🧩 The CRUD cheat table
| Action | HTTP method | URL | Body? | Success code |
|--------|-------------|-----|-------|--------------|
| **C**reate | POST | `/orders` | yes | 201 Created |
| **R**ead | GET | `/orders`, `/orders/{id}` | no | 200 OK |
| **U**pdate (full) | PUT | `/orders/{id}` | yes (everything) | 200 OK |
| **U**pdate (part) | PATCH | `/orders/{id}` | yes (some fields) | 200 OK |
| **D**elete | DELETE | `/orders/{id}` | no | 204 No Content |

## 🔁 Flow
```mermaid
sequenceDiagram
    participant C as Customer
    participant API as FastAPI
    C->>API: POST /orders {"item":"Chai","qty":1}
    API-->>C: 201 {"id":1,...}
    C->>API: PUT /orders/1 {"item":"Chai","qty":2}
    API-->>C: 200 {"id":1,"qty":2}
    C->>API: DELETE /orders/1
    API-->>C: 204 (empty)
    C->>API: GET /orders/1
    API-->>C: 404 Not Found
```

## 💻 Code highlights
The **request body** is described by a class. (Next module explains it deeply.)
```python
from pydantic import BaseModel

class OrderIn(BaseModel):
    item: str
    qty: int = 1

@app.post("/orders", status_code=201)
def create_order(order: OrderIn):     # FastAPI reads JSON body into `order`
    ...
```

## ▶️ Run
```bash
cd 03_post_put_delete
uvicorn main:app --reload
```
In `/docs`, click **POST /orders → Try it out → Execute**. Or use curl:
```bash
curl -X POST http://127.0.0.1:8000/orders \
  -H "Content-Type: application/json" \
  -d '{"item": "Masala Chai", "qty": 2}'
```

## ✍️ Practice: khud likho (e-commerce)
Classroom (`http://127.0.0.1:9000`) mein is module ka **✍️ Exercise** tab kholo. Theme: Product catalogue ka poora CRUD (memory mein). Editor mein code likho, **▶ Run tests** dabao, ✅/❌ dekho.

| Level | Kaam | Concept |
|---|---|---|
| 1 | `POST /products` | 201, `model_dump()` |
| 2 | `GET` list aur ek product | 404 |
| 3 | `PUT` poora product badlo | replace |
| 4 | `PATCH` sirf price badlo | `exclude_unset=True` |
| 5 | `DELETE` product hatao | 204 |

Atak jao to 💡 Hint, aakhir mein 👀 Solution. Neeche **🔍 Try** box mein apne code ko kisi bhi request se chala sakte ho.

## 🧪 Try it
1. Create 3 orders, list them, update #2 with PUT, delete #1.
2. Send `{"item": "Chai", "qty": "lots"}` and read the 422 message.
3. PUT vs PATCH: send only `{"qty": 5}` to each. What differs?

## 🎯 Quiz
1. Which method creates? Which is "replace everything"? 
2. Why 204 for delete? *(success, nothing to send back)*
