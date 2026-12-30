# 03 · Taking, Changing & Cancelling Orders (POST / PUT / PATCH / DELETE)

## 🎯 What you will learn
- Create a resource with `POST` and return `201`.
- Read a request body with a Pydantic model.
- Replace a whole resource with `PUT`.
- Change only some fields with `PATCH`.
- Remove a resource with `DELETE` and return `204`.

## 📖 Story
The Chai Café is busy, and Chotu has stopped writing orders on sticky notes. Customers can now:

- **Place** an order → `POST`
- Change the **whole** order ("make it 2 chai, no sugar") → `PUT`
- Change **one detail** ("just add ginger") → `PATCH`
- Say "forget it, I'm late!" → `DELETE`

In module 02 customers could only look at the menu. Now they can change what is in the order register.

## 🎬 Animation 1: The story scene
![Order register](story-scene.svg)

## 🎬 Animation 2: A quick look at the methods
![HTTP methods](animation.svg)

## 🎬 Animation 3: The POST code, line by line
![Code walkthrough](code-walkthrough.svg)

## 👨‍🏫 Building the API in five stages
After each stage, press **Try it out** in `/docs`.

### Stage 1 · POST (a new order)
```python
from fastapi import FastAPI, HTTPException, Response
from pydantic import BaseModel

app = FastAPI()


class OrderIn(BaseModel):
    item: str
    qty: int = 1
    note: str | None = None


ORDERS: dict[int, dict] = {}
next_id = 1


@app.post("/orders", status_code=201)
def create_order(order: OrderIn):
    global next_id
    new_order = {"id": next_id, **order.model_dump()}
    ORDERS[next_id] = new_order
    next_id += 1
    return new_order
```
**Explain:** `OrderIn` is the order form. The client sends JSON and FastAPI fills in the form. The status code `201` means "created".

**Try it:** send the body `{"item": "Masala Chai", "qty": 2}`. Then send `{"item": "Chai", "qty": "lots"}` and show the `422` error. 😄

### Stage 2 · GET (read)
```python
def find_or_404(order_id: int) -> dict:
    if order_id not in ORDERS:
        raise HTTPException(status_code=404, detail="Order not found. Lost the sticky note again?")
    return ORDERS[order_id]


@app.get("/orders")
def list_orders():
    return list(ORDERS.values())


@app.get("/orders/{order_id}")
def get_order(order_id: int):
    return find_or_404(order_id)
```
**Explain:** this is the same `GET` as in module 02, now reading from the order register. The small helper `find_or_404` avoids repeating the "not found" check in every route.

### Stage 3 · PUT (replace the whole order)
```python
@app.put("/orders/{order_id}")
def replace_order(order_id: int, order: OrderIn):
    find_or_404(order_id)
    ORDERS[order_id] = {"id": order_id, **order.model_dump()}
    return ORDERS[order_id]
```
**Explain:** `PUT` means tearing up the old order and writing a new one. The client must send every required field.

### Stage 4 · PATCH (change only one thing)
```python
class OrderPatch(BaseModel):
    item: str | None = None
    qty: int | None = None
    note: str | None = None


@app.patch("/orders/{order_id}")
def update_order(order_id: int, changes: OrderPatch):
    existing = find_or_404(order_id)
    existing.update(changes.model_dump(exclude_unset=True))
    return existing
```
**Explain:** `PATCH` changes only what was sent. `exclude_unset=True` means: do not touch any field the client did not send.

**Try it:** send `{"qty": 5}` to both `PUT` and `PATCH`. `PUT` returns `422` because `item` is missing, and `PATCH` works.

### Stage 5 · DELETE (cancel the order)
```python
@app.delete("/orders/{order_id}", status_code=204)
def delete_order(order_id: int):
    find_or_404(order_id)
    del ORDERS[order_id]
    return Response(status_code=204)
```
**Explain:** `204` means "done, and there is nothing left to send back".

**Try it:** delete order 1, then call `GET /orders/1` and observe the `404`.

> The complete, runnable version is in `main.py`.

## 🧠 Key takeaways
| Method | How to remember it |
|---|---|
| `POST` | Fill in a new **form** 📝 |
| `PUT` | **Tear up** the old one and write a new one ✏️ |
| `PATCH` | **Erase one line** and correct it 🧽 |
| `DELETE` | **Cancel the order**, I am running late 🏃 |

## 🧩 The CRUD cheat table
| Action | HTTP method | URL | Body? | Success code |
|--------|-------------|-----|-------|--------------|
| **C**reate | POST | `/orders` | yes | 201 Created |
| **R**ead | GET | `/orders`, `/orders/{id}` | no | 200 OK |
| **U**pdate (full) | PUT | `/orders/{id}` | yes (everything) | 200 OK |
| **U**pdate (part) | PATCH | `/orders/{id}` | yes (some fields) | 200 OK |
| **D**elete | DELETE | `/orders/{id}` | no | 204 No Content |

## 🔁 Request flow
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
The **request body** is described by a class. The next module explains this in depth.
```python
from pydantic import BaseModel


class OrderIn(BaseModel):
    item: str
    qty: int = 1


@app.post("/orders", status_code=201)
def create_order(order: OrderIn):  # FastAPI reads the JSON body into `order`
    ...
```

## ▶️ Run it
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

## ✍️ Practice: write it yourself (e-commerce)
Open the **✍️ Exercise** tab of this module in the Classroom (`http://127.0.0.1:9000`). The theme is a complete CRUD API for a product catalogue, kept in memory. Write the code in the editor, press **▶ Run tests**, and read the ✅/❌ results.

| Level | Task | Concept |
|---|---|---|
| 1 | `POST /products` | 201, `model_dump()` |
| 2 | `GET` the list and one product | 404 |
| 3 | `PUT` to replace a whole product | replace |
| 4 | `PATCH` to change only the price | `exclude_unset=True` |
| 5 | `DELETE` to remove a product | 204 |

Use 💡 Hint when stuck and 👀 Solution as the last step. In the **🔍 Try** box below the editor you can send any request to your own code.

## 🧪 Try it yourself
1. Create 3 orders, list them, update #2 with `PUT`, delete #1.
2. Send `{"item": "Chai", "qty": "lots"}` and read the `422` message.
3. `PUT` vs `PATCH`: send only `{"qty": 5}` to each. What differs?

## 🎯 Quiz
1. Which method creates a resource? Which one replaces everything? *(`POST`; `PUT`)*
2. Why does delete return `204`? *(it succeeded and there is nothing to send back)*
3. What does `exclude_unset=True` do? *(it leaves out fields the client did not send, so `PATCH` changes only those that were sent)*
