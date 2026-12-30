# 03 · ऑर्डर लेना, बदलना और रद्द करना (POST / PUT / PATCH / DELETE)

## 🎯 आप क्या सीखेंगे
- `POST` से resource बनाना और `201` लौटाना।
- Pydantic model से request body पढ़ना।
- `PUT` से पूरा resource बदलना।
- `PATCH` से सिर्फ़ कुछ fields बदलना।
- `DELETE` से resource हटाना और `204` लौटाना।

## 📖 कहानी
Chai Café में भीड़ है, और Chotu ने ऑर्डर चिपकने वाली पर्चियों पर लिखना बंद कर दिया है। अब ग्राहक ये कर सकते हैं:

- ऑर्डर **देना** → `POST`
- **पूरा** ऑर्डर बदलना ("2 चाय कर दो, बिना चीनी") → `PUT`
- **एक बात** बदलना ("बस अदरक डाल दो") → `PATCH`
- कहना "छोड़ो, मुझे देर हो रही है!" → `DELETE`

मॉड्यूल 02 में ग्राहक सिर्फ़ मेन्यू देख सकते थे। अब वे ऑर्डर रजिस्टर में दर्ज चीज़ें बदल भी सकते हैं।

## 🎬 ऐनिमेशन 1: कहानी का दृश्य
![ऑर्डर रजिस्टर](story-scene.svg)

## 🎬 ऐनिमेशन 2: methods पर एक नज़र
![HTTP methods](animation.svg)

## 🎬 ऐनिमेशन 3: POST का कोड, लाइन दर लाइन
![कोड की व्याख्या](code-walkthrough.svg)

## 👨‍🏫 API पाँच चरणों में बनाएँ
हर चरण के बाद `/docs` में **Try it out** दबाएँ।

### चरण 1 · POST (नया ऑर्डर)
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
**समझाइए:** `OrderIn` ऑर्डर का फ़ॉर्म है। client JSON भेजता है और FastAPI फ़ॉर्म भर देता है। status code `201` का मतलब है "बना दिया गया"।

**करके देखें:** body `{"item": "Masala Chai", "qty": 2}` भेजें। फिर `{"item": "Chai", "qty": "lots"}` भेजकर `422` error दिखाएँ। 😄

### चरण 2 · GET (पढ़ना)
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
**समझाइए:** यह वही `GET` है जो मॉड्यूल 02 में था, अब ऑर्डर रजिस्टर से पढ़ रहा है। छोटा helper `find_or_404` हर route में "नहीं मिला" की जाँच दोहराने से बचाता है।

### चरण 3 · PUT (पूरा ऑर्डर बदलना)
```python
@app.put("/orders/{order_id}")
def replace_order(order_id: int, order: OrderIn):
    find_or_404(order_id)
    ORDERS[order_id] = {"id": order_id, **order.model_dump()}
    return ORDERS[order_id]
```
**समझाइए:** `PUT` का मतलब है पुराना ऑर्डर फाड़कर नया लिखना। client को हर ज़रूरी field भेजना होगा।

### चरण 4 · PATCH (सिर्फ़ एक चीज़ बदलना)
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
**समझाइए:** `PATCH` सिर्फ़ वही बदलता है जो भेजा गया। `exclude_unset=True` का मतलब है: जो field client ने नहीं भेजी, उसे मत छुओ।

**करके देखें:** `PUT` और `PATCH` दोनों को `{"qty": 5}` भेजें। `PUT` `422` लौटाता है क्योंकि `item` नहीं है, और `PATCH` चल जाता है।

### चरण 5 · DELETE (ऑर्डर रद्द करना)
```python
@app.delete("/orders/{order_id}", status_code=204)
def delete_order(order_id: int):
    find_or_404(order_id)
    del ORDERS[order_id]
    return Response(status_code=204)
```
**समझाइए:** `204` का मतलब है "काम हो गया, और वापस भेजने के लिए कुछ नहीं बचा"।

**करके देखें:** ऑर्डर 1 हटाएँ, फिर `GET /orders/1` चलाकर `404` देखें।

> पूरा चलने योग्य संस्करण `main.py` में है।

## 🧠 मुख्य बातें
| Method | कैसे याद रखें |
|---|---|
| `POST` | नया **फ़ॉर्म** भरना 📝 |
| `PUT` | पुराना **फाड़कर** नया लिखना ✏️ |
| `PATCH` | **एक लाइन मिटाकर** सुधारना 🧽 |
| `DELETE` | **ऑर्डर रद्द**, मुझे देर हो रही है 🏃 |

## 🧩 CRUD की तालिका
| क्रिया | HTTP method | URL | Body? | सफलता का code |
|--------|-------------|-----|-------|--------------|
| **C**reate | POST | `/orders` | हाँ | 201 Created |
| **R**ead | GET | `/orders`, `/orders/{id}` | नहीं | 200 OK |
| **U**pdate (पूरा) | PUT | `/orders/{id}` | हाँ (सब कुछ) | 200 OK |
| **U**pdate (आंशिक) | PATCH | `/orders/{id}` | हाँ (कुछ fields) | 200 OK |
| **D**elete | DELETE | `/orders/{id}` | नहीं | 204 No Content |

## 🔁 Request का प्रवाह
```mermaid
sequenceDiagram
    participant C as ग्राहक
    participant API as FastAPI
    C->>API: POST /orders {"item":"Chai","qty":1}
    API-->>C: 201 {"id":1,...}
    C->>API: PUT /orders/1 {"item":"Chai","qty":2}
    API-->>C: 200 {"id":1,"qty":2}
    C->>API: DELETE /orders/1
    API-->>C: 204 (खाली)
    C->>API: GET /orders/1
    API-->>C: 404 Not Found
```

## 💻 कोड की मुख्य बातें
**request body** का वर्णन एक class से होता है। अगला मॉड्यूल इसे विस्तार से समझाता है।
```python
from pydantic import BaseModel


class OrderIn(BaseModel):
    item: str
    qty: int = 1


@app.post("/orders", status_code=201)
def create_order(order: OrderIn):  # FastAPI reads the JSON body into `order`
    ...
```

## ▶️ चलाकर देखें
```bash
cd 03_post_put_delete
uvicorn main:app --reload
```
`/docs` में **POST /orders → Try it out → Execute** दबाएँ। या curl इस्तेमाल करें:
```bash
curl -X POST http://127.0.0.1:8000/orders \
  -H "Content-Type: application/json" \
  -d '{"item": "Masala Chai", "qty": 2}'
```

## ✍️ अभ्यास: खुद लिखें (e-commerce)
Classroom (`http://127.0.0.1:9000`) में इस मॉड्यूल का **✍️ Exercise** tab खोलें। थीम है प्रोडक्ट कैटलॉग का पूरा CRUD API, जो memory में रहता है। editor में कोड लिखें, **▶ Run tests** दबाएँ और ✅/❌ नतीजे पढ़ें।

| स्तर | काम | अवधारणा |
|---|---|---|
| 1 | `POST /products` | 201, `model_dump()` |
| 2 | सूची और एक प्रोडक्ट के लिए `GET` | 404 |
| 3 | पूरा प्रोडक्ट बदलने के लिए `PUT` | बदलना |
| 4 | सिर्फ़ कीमत बदलने के लिए `PATCH` | `exclude_unset=True` |
| 5 | प्रोडक्ट हटाने के लिए `DELETE` | 204 |

अटक जाएँ तो 💡 Hint देखें, और आख़िर में 👀 Solution। editor के नीचे **🔍 Try** बॉक्स में आप अपने कोड को कोई भी request भेज सकते हैं।

## 🧪 खुद करके देखें
1. 3 ऑर्डर बनाएँ, उनकी सूची देखें, #2 को `PUT` से बदलें, #1 हटाएँ।
2. `{"item": "Chai", "qty": "lots"}` भेजें और `422` का संदेश पढ़ें।
3. `PUT` बनाम `PATCH`: दोनों को सिर्फ़ `{"qty": 5}` भेजें। क्या अंतर दिखता है?

## 🎯 प्रश्नोत्तरी
1. कौन सा method resource बनाता है? कौन सा सब कुछ बदल देता है? *(`POST`; `PUT`)*
2. delete `204` क्यों लौटाता है? *(काम सफल रहा और वापस भेजने के लिए कुछ नहीं है)*
3. `exclude_unset=True` क्या करता है? *(जो fields client ने नहीं भेजीं उन्हें छोड़ देता है, इसलिए `PATCH` सिर्फ़ भेजी गई fields बदलता है)*
