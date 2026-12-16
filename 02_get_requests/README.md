# 02 · "What's on the Menu?" (GET Requests)

## 📖 Story
Customers keep asking:
- "Show me everything!" → list all drinks
- "Do you have drink number 2?" → **path parameter**
- "Only cold drinks, max ₹50 please" → **query parameters**

`GET` = **read only**. Looking at the menu never changes the menu.

## 🎬 Animation 1: GET kya hota hai?
![GET museum](get-museum.svg)

GET = museum. **Dekh sakte ho, chhu nahi sakte.** Data badalna hai? Wo POST/PUT/DELETE ka kaam hai (module 03).

## 🎬 Animation 2: URL ke hisse (Path vs Query)
![Path vs query](animation.svg)

## 🎬 Animation 3: GET ka code, line by line
![Code walkthrough](code-walkthrough.svg)

## 👨‍🏫 GET API ka code: 4 stage mein banate hain
Seekhne wale ke saath **ek ek stage type karo** aur har stage ke baad `/docs` mein chalao.

### Stage 1 · Sabse chhota GET (poora menu)
```python
from fastapi import FastAPI

app = FastAPI()

DRINKS = [
    {"id": 1, "name": "Masala Chai", "price": 20.0, "cold": False},
    {"id": 2, "name": "Cold Coffee", "price": 60.0, "cold": True},
]

@app.get("/drinks")
def list_drinks():
    return DRINKS
```
🗣️ Bolo: *"`@app.get` ek board hai: jab koi GET /drinks bole, neeche wala function chalao. `return` mein list do, FastAPI use JSON bana dega."*

### Stage 2 · Path param (ek khaas drink)
```python
@app.get("/drinks/{drink_id}")
def get_drink(drink_id: int):
    for drink in DRINKS:
        if drink["id"] == drink_id:
            return drink
```
🗣️ Bolo: *"`{drink_id}` khali jagah hai. `: int` ka matlab sirf number chalega."*
🧪 Test: `/drinks/1` chalao. Phir `/drinks/banana` chalao aur 422 error dikhao 😄

### Stage 3 · Not found (404)
```python
from fastapi import HTTPException

@app.get("/drinks/{drink_id}")
def get_drink(drink_id: int):
    for drink in DRINKS:
        if drink["id"] == drink_id:
            return drink
    raise HTTPException(status_code=404, detail="Sorry, ye drink khatam ho gayi 😅")
```
🗣️ Bolo: *"Agar drink mili hi nahi, to chup nahi rehna. 404 bolo."*
🧪 Test: `/drinks/99`

### Stage 4 · Query param (filter)
```python
@app.get("/drinks")
def list_drinks(cold: bool | None = None, max_price: float | None = None):
    result = DRINKS
    if cold is not None:
        result = [d for d in result if d["cold"] == cold]
    if max_price is not None:
        result = [d for d in result if d["price"] <= max_price]
    return result
```
🗣️ Bolo: *"Jo function argument URL path mein nahi hai, wo apne aap query param ban jata hai. `= None` ka matlab optional."*
🧪 Test: `/drinks?cold=true`, phir `/drinks?cold=true&max_price=50`

> Poora chalne wala code `main.py` mein hai.

## 🧠 Yaad rakhne ke funde
| Cheez | Funny yaad |
|---|---|
| `@app.get("/x")` | Dukaan ke bahar ka **board** 🪧 |
| `def` function | Andar baitha **cook** 👨‍🍳 |
| `return {...}` | Thali mein khana parosna 🍵 (JSON ban jata hai) |
| Path param | **KAUN?** (drink number 2) |
| Query param | **KAISA?** (thanda, sasta) |
| Type hint `: int` | Gate par **guard** (galat type = 422) 💂 |
| `HTTPException(404)` | "Ye item khatam ho gaya" board |

## 🔁 Flow
```mermaid
flowchart LR
    R["GET /drinks?cold=true&max_price=50"] --> P{FastAPI reads URL}
    P -->|path part| A["/drinks"]
    P -->|query part| B["cold=true, max_price=50"]
    A --> F[function runs]
    B --> F
    F --> J[JSON response]
```

## 🧩 Path vs Query
| Type | Looks like | Use for | Example |
|------|-----------|---------|---------|
| Path param | `/drinks/2` | Identify **one thing** | `GET /drinks/2` |
| Query param | `/drinks?cold=true` | **Filter / sort / page** | `GET /drinks?max_price=50` |

## 💻 Code highlights
```python
@app.get("/drinks/{drink_id}")          # path param
def get_drink(drink_id: int):           # type hint = auto validation!
    ...

@app.get("/drinks")
def list_drinks(cold: bool | None = None, max_price: float | None = None):  # query params
    ...
```
Type hints are magic: `/drinks/banana` → FastAPI replies **422** because `banana` isn't an `int`. You wrote zero validation code.

## ▶️ Run
```bash
cd 02_get_requests
uvicorn main:app --reload
```

## ✍️ Practice: apna GET route khud likho
Classroom (`http://127.0.0.1:9000`) mein is module ka **✍️ Exercise** tab kholo. Wahan phones ki list par query-param filters likhne hain, editor mein, bina kuch install kiye:

| Level | Kaam | Naya concept |
|---|---|---|
| 1 | `?brand=samsung` se filter | ek optional query param |
| 2 | `?min_price=` aur `?max_price=` | `float` aur 422 error |
| 3 | `?location=pune` | kai filters ek saath |
| 4 👑 | `in_stock` aur `limit` (bonus: `Query(10, ge=1)`) | `bool`, default value, `Query` |

Code likho → **▶ Run tests** dabao → ✅/❌ dekho. Atak jao to 💡 Hint, aakhir mein 👀 Solution.

## 🧪 Try it
1. `GET /drinks`, then `GET /drinks?cold=true`, then `GET /drinks?cold=true&max_price=50`
2. `GET /drinks/1`, then `/drinks/99` (404), then `/drinks/banana` (422)
3. Add `limit` query param (default 10) to cap the number of results.

## 🎯 Quiz
1. Path or query: "find drink number 7"? *(path)*
2. Path or query: "sort by price"? *(query)*
3. Why does `/drinks/banana` fail? *(type hint says int)*
