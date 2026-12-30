# 03 · ऑर्डर घेणे, बदलणे आणि रद्द करणे (POST / PUT / PATCH / DELETE)

## 🎯 तुम्ही काय शिकाल
- `POST` ने resource तयार करणे आणि `201` परत देणे.
- Pydantic model वापरून request body वाचणे.
- `PUT` ने संपूर्ण resource बदलणे.
- `PATCH` ने फक्त काही fields बदलणे.
- `DELETE` ने resource काढून टाकणे आणि `204` परत देणे.

## 📖 गोष्ट
Chai Café मध्ये गर्दी आहे, आणि Chotu ने ऑर्डर चिकटपट्टीच्या चिठ्ठ्यांवर लिहिणे बंद केले आहे. आता ग्राहक हे करू शकतात:

- ऑर्डर **देणे** → `POST`
- **संपूर्ण** ऑर्डर बदलणे ("2 चहा करा, साखर नको") → `PUT`
- **एकच गोष्ट** बदलणे ("फक्त आले घाला") → `PATCH`
- "राहू द्या, मला उशीर होतोय!" म्हणणे → `DELETE`

मॉड्यूल 02 मध्ये ग्राहक फक्त मेन्यू पाहू शकत होते. आता ते ऑर्डर रजिस्टरमधील नोंदी बदलू शकतात.

## 🎬 ॲनिमेशन 1: गोष्टीतील प्रसंग
![ऑर्डर रजिस्टर](story-scene.svg)

## 🎬 ॲनिमेशन 2: methods वर एक नजर
![HTTP methods](animation.svg)

## 🎬 ॲनिमेशन 3: POST चा कोड, ओळी ओळीने
![कोडचे स्पष्टीकरण](code-walkthrough.svg)

## 👨‍🏫 API पाच टप्प्यांत बनवा
प्रत्येक टप्प्यानंतर `/docs` मध्ये **Try it out** दाबा.

### टप्पा 1 · POST (नवीन ऑर्डर)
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
**समजावून सांगा:** `OrderIn` हा ऑर्डरचा फॉर्म आहे. client JSON पाठवतो आणि FastAPI फॉर्म भरतो. status code `201` म्हणजे "तयार केले".

**करून पाहा:** body `{"item": "Masala Chai", "qty": 2}` पाठवा. नंतर `{"item": "Chai", "qty": "lots"}` पाठवून `422` error दाखवा. 😄

### टप्पा 2 · GET (वाचणे)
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
**समजावून सांगा:** हा मॉड्यूल 02 मधीलच `GET` आहे, आता ऑर्डर रजिस्टरमधून वाचणारा. छोटा helper `find_or_404` प्रत्येक route मध्ये "सापडले नाही" ची तपासणी पुन्हा लिहिण्यापासून वाचवतो.

### टप्पा 3 · PUT (संपूर्ण ऑर्डर बदलणे)
```python
@app.put("/orders/{order_id}")
def replace_order(order_id: int, order: OrderIn):
    find_or_404(order_id)
    ORDERS[order_id] = {"id": order_id, **order.model_dump()}
    return ORDERS[order_id]
```
**समजावून सांगा:** `PUT` म्हणजे जुनी ऑर्डर फाडून नवी लिहिणे. client ने प्रत्येक आवश्यक field पाठवली पाहिजे.

### टप्पा 4 · PATCH (फक्त एक गोष्ट बदलणे)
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
**समजावून सांगा:** `PATCH` फक्त पाठवलेलेच बदलतो. `exclude_unset=True` म्हणजे: client ने न पाठवलेल्या field ला हात लावू नका.

**करून पाहा:** `PUT` आणि `PATCH` दोन्हींना `{"qty": 5}` पाठवा. `item` नसल्यामुळे `PUT` `422` परत देतो, आणि `PATCH` चालतो.

### टप्पा 5 · DELETE (ऑर्डर रद्द करणे)
```python
@app.delete("/orders/{order_id}", status_code=204)
def delete_order(order_id: int):
    find_or_404(order_id)
    del ORDERS[order_id]
    return Response(status_code=204)
```
**समजावून सांगा:** `204` म्हणजे "काम झाले, आणि परत पाठवण्यासाठी काहीही उरले नाही".

**करून पाहा:** ऑर्डर 1 काढून टाका, मग `GET /orders/1` चालवून `404` पाहा.

> संपूर्ण चालणारी आवृत्ती `main.py` मध्ये आहे.

## 🧠 महत्त्वाचे मुद्दे
| Method | कशी लक्षात ठेवाल |
|---|---|
| `POST` | नवा **फॉर्म** भरणे 📝 |
| `PUT` | जुना **फाडून** नवा लिहिणे ✏️ |
| `PATCH` | **एक ओळ खोडून** दुरुस्त करणे 🧽 |
| `DELETE` | **ऑर्डर रद्द**, मला उशीर होतोय 🏃 |

## 🧩 CRUD चा तक्ता
| क्रिया | HTTP method | URL | Body? | यशाचा code |
|--------|-------------|-----|-------|--------------|
| **C**reate | POST | `/orders` | होय | 201 Created |
| **R**ead | GET | `/orders`, `/orders/{id}` | नाही | 200 OK |
| **U**pdate (संपूर्ण) | PUT | `/orders/{id}` | होय (सर्व काही) | 200 OK |
| **U**pdate (अंशतः) | PATCH | `/orders/{id}` | होय (काही fields) | 200 OK |
| **D**elete | DELETE | `/orders/{id}` | नाही | 204 No Content |

## 🔁 Request चा प्रवाह
```mermaid
sequenceDiagram
    participant C as ग्राहक
    participant API as FastAPI
    C->>API: POST /orders {"item":"Chai","qty":1}
    API-->>C: 201 {"id":1,...}
    C->>API: PUT /orders/1 {"item":"Chai","qty":2}
    API-->>C: 200 {"id":1,"qty":2}
    C->>API: DELETE /orders/1
    API-->>C: 204 (रिकामे)
    C->>API: GET /orders/1
    API-->>C: 404 Not Found
```

## 💻 कोडमधील महत्त्वाचे भाग
**request body** चे वर्णन एका class ने केले जाते. पुढील मॉड्यूल हे सविस्तर समजावून सांगते.
```python
from pydantic import BaseModel


class OrderIn(BaseModel):
    item: str
    qty: int = 1


@app.post("/orders", status_code=201)
def create_order(order: OrderIn):  # FastAPI reads the JSON body into `order`
    ...
```

## ▶️ चालवून पाहा
```bash
cd 03_post_put_delete
uvicorn main:app --reload
```
`/docs` मध्ये **POST /orders → Try it out → Execute** दाबा. किंवा curl वापरा:
```bash
curl -X POST http://127.0.0.1:8000/orders \
  -H "Content-Type: application/json" \
  -d '{"item": "Masala Chai", "qty": 2}'
```

## ✍️ सराव: स्वतः लिहा (e-commerce)
Classroom (`http://127.0.0.1:9000`) मध्ये या मॉड्यूलचा **✍️ Exercise** tab उघडा. थीम म्हणजे प्रोडक्ट कॅटलॉगसाठी संपूर्ण CRUD API, जो memory मध्ये राहतो. editor मध्ये कोड लिहा, **▶ Run tests** दाबा आणि ✅/❌ निकाल वाचा.

| पातळी | काम | संकल्पना |
|---|---|---|
| 1 | `POST /products` | 201, `model_dump()` |
| 2 | यादी आणि एका प्रोडक्टसाठी `GET` | 404 |
| 3 | संपूर्ण प्रोडक्ट बदलण्यासाठी `PUT` | बदलणे |
| 4 | फक्त किंमत बदलण्यासाठी `PATCH` | `exclude_unset=True` |
| 5 | प्रोडक्ट काढण्यासाठी `DELETE` | 204 |

अडल्यास 💡 Hint पाहा, आणि शेवटी 👀 Solution. editor खालील **🔍 Try** बॉक्समध्ये तुम्ही तुमच्या कोडला कोणतीही request पाठवू शकता.

## 🧪 स्वतः करून पाहा
1. 3 ऑर्डर तयार करा, त्यांची यादी पाहा, #2 `PUT` ने बदला, #1 काढून टाका.
2. `{"item": "Chai", "qty": "lots"}` पाठवा आणि `422` चा संदेश वाचा.
3. `PUT` आणि `PATCH`: दोन्हींना फक्त `{"qty": 5}` पाठवा. फरक काय दिसतो?

## 🎯 प्रश्नमंजुषा
1. कोणता method resource तयार करतो? कोणता सर्व काही बदलतो? *(`POST`; `PUT`)*
2. delete `204` का परत देतो? *(काम यशस्वी झाले आणि परत पाठवण्यासाठी काही नाही)*
3. `exclude_unset=True` काय करतो? *(client ने न पाठवलेल्या fields वगळतो, म्हणून `PATCH` फक्त पाठवलेल्या fields बदलतो)*
