# 06 · The Grumpy Manager (Dependencies, Errors & Status Codes)

## 📖 Story
Chotu hires **Manager Sharma**. Before anyone enters the kitchen, Sharma checks:
1. "Do you have the staff key?" → a **dependency** that checks a header
2. "Are you asking for page -3?" → a **dependency** that cleans pagination
3. "Burnt toast? Not on the menu!" → a proper **error response**

A **dependency** is reusable code that runs *before* your endpoint. Write it once and use it everywhere.

## 🎬 Animation
### 😄 Funny scene
![Manager ka gate](story-scene.svg)

### 🚪 Gates ka flow
![Dependency gates](animation.svg)

### 🧑‍🍳 Dependency line by line
![Code walkthrough](code-walkthrough.svg)

## 👨‍🏫 Code 4 stage mein banao

### Stage 1 · Pehli dependency: pagination
```python
from fastapi import Depends, FastAPI, Header, HTTPException, Query

app = FastAPI()

DRINKS = {1: "Masala Chai", 2: "Cold Coffee", 3: "Lemon Soda", 4: "Filter Coffee", 5: "Green Tea"}

def pagination(skip: int = Query(0, ge=0), limit: int = Query(10, ge=1, le=50)):
    return {"skip": skip, "limit": limit}

@app.get("/drinks")
def list_drinks(page: dict = Depends(pagination)):
    items = [{"id": k, "name": v} for k, v in DRINKS.items()]
    return items[page["skip"] : page["skip"] + page["limit"]]
```
🗣️ Bolo: *"`pagination` ek chhota helper hai jo endpoint se pehle chalta hai. `Depends` bolta hai: pehle isko chalao, jo mile wo mujhe do."*
🧪 `/drinks?skip=2&limit=2`, phir `limit=500` (422).

### Stage 2 · Manager ki key check
```python
def require_staff(x_staff_key: str | None = Header(default=None)):
    if x_staff_key != "chai123":
        raise HTTPException(status_code=401, detail="Staff only! Key dikhao 🔑")
```
🗣️ Bolo: *"Ye gate hai. Header mein sahi key nahi mili to yahin se 401 wapas. Endpoint tak jaata hi nahi."*

### Stage 3 · Gate endpoint par lagao
```python
@app.delete("/drinks/{drink_id}", status_code=204, dependencies=[Depends(require_staff)])
def delete_drink(drink_id: int):
    if drink_id not in DRINKS:
        raise HTTPException(status_code=404, detail="Aisi drink nahi hai")
    del DRINKS[drink_id]
```
🧪 `/docs` mein DELETE: bina header ke 401. Header `x-staff-key: chai123` ke saath 204.
🗣️ Bolo: *"Gate ek baar likha, ab jis endpoint par chahiye wahan laga do."*

### Stage 4 · Apna error banao
```python
from fastapi import Request
from fastapi.responses import JSONResponse

class BurntToastError(Exception):
    def __init__(self, item: str):
        self.item = item

@app.exception_handler(BurntToastError)
def burnt_toast_handler(request: Request, exc: BurntToastError):
    return JSONResponse(
        status_code=418,
        content={"message": f"'{exc.item}'? Toaster hadtal par hai 🍞🔥"},
    )

@app.get("/drinks/{drink_id}")
def get_drink(drink_id: str):
    if drink_id == "burnt-toast":
        raise BurntToastError(drink_id)
    if not drink_id.isdigit() or int(drink_id) not in DRINKS:
        raise HTTPException(status_code=404, detail="Aisi drink nahi hai")
    return {"id": int(drink_id), "name": DRINKS[int(drink_id)]}
```
🧪 `/drinks/burnt-toast` kholo aur 418 ka funny jawab dekho.

> Poora chalne wala code `main.py` mein hai.

### 🧠 Yaad rakhne ke funde
| Cheez | Funny yaad |
|---|---|
| `Depends(f)` | Endpoint se pehle ka **gate** 🚪 |
| `Header()` | Ticket jo customer **jeb mein** laata hai |
| `401` | "Tum **kaun** ho?" |
| `403` | "Jaanta hu, par **andar jaana mana hai**" |
| `exception_handler` | Apna **error ka board** 🪧 |

## 🔁 Flow
```mermaid
flowchart TD
    R[Request] --> D1[Depends: pagination]
    R --> D2[Depends: require_staff]
    D2 -->|bad key| E[401 Unauthorized]
    D2 -->|good key| F[Endpoint runs]
    D1 --> F
    F -->|not found| E2[404]
    F -->|ok| OK[200 / 201]
```

## 🧩 Status code cheat sheet
| Code | Name | Meaning in café words |
|------|------|-----------------------|
| 200 | OK | Here's your chai |
| 201 | Created | Order placed |
| 204 | No Content | Done, nothing to hand back |
| 400 | Bad Request | I can't understand your order |
| 401 | Unauthorized | Who are you? |
| 403 | Forbidden | I know you, but staff only |
| 404 | Not Found | We don't have that |
| 409 | Conflict | Already exists |
| 422 | Unprocessable | Your order has invalid fields (FastAPI auto) |
| 500 | Server Error | The kitchen is on fire 🔥 (our bug) |

## 💻 Code highlights
```python
def pagination(skip: int = 0, limit: int = Query(10, le=50)):
    return {"skip": skip, "limit": limit}

def require_staff(x_staff_key: str | None = Header(default=None)):
    if x_staff_key != "chai123":
        raise HTTPException(status_code=401, detail="Staff only!")

@app.get("/drinks")
def list_drinks(page: dict = Depends(pagination)): ...

@app.delete("/drinks/{id}", dependencies=[Depends(require_staff)])
def delete_drink(id: int): ...
```
Custom error handler: turn your own exception into a friendly response.

## ▶️ Run
```bash
cd 06_dependencies_errors
uvicorn main:app --reload
```
In `/docs`, `DELETE` needs header `x-staff-key: chai123`. Try with and without it.

## ✍️ Practice: khud likho (e-commerce)
Classroom (`http://127.0.0.1:9000`) mein is module ka **✍️ Exercise** tab kholo. Theme: Pagination, admin gate, apna error, current user. Editor mein code likho, **▶ Run tests** dabao, ✅/❌ dekho.

| Level | Kaam | Concept |
|---|---|---|
| 1 | Pagination dependency | `Depends`, `Query` |
| 2 | Admin key ka gate (401) | `Header` |
| 3 | `OutOfStockError` (409) | `exception_handler` |
| 4 | `get_current_user` | ek dependency, kai routes |

Atak jao to 💡 Hint, aakhir mein 👀 Solution. Neeche **🔍 Try** box mein apne code ko kisi bhi request se chala sakte ho.

## 🧪 Try it
1. `GET /drinks?skip=2&limit=2`, then `limit=500` (422).
2. DELETE without a key → 401. With wrong key → 401. With `chai123` → 204.
3. `GET /drinks/burnt-toast` triggers the custom error.
4. Add a second dependency that logs every request path.

## 🎯 Quiz
1. What does `Depends` do? *(runs reusable code before the endpoint)*
2. 401 vs 403? *(401: unknown who you are, 403: known but not allowed)*
