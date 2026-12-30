# 02 · "What's on the Menu?" (GET Requests)

## 🎯 What you will learn
- Read data with `GET` and return it as JSON.
- Identify one item with a **path parameter** (`/drinks/2`).
- Filter a list with **query parameters** (`/drinks?cold=true`).
- Return a proper `404` when something does not exist.

## 📖 Story
It is a busy morning at the Chai Café. Customers keep asking the cashier three different kinds of questions:

- "Show me everything you have." → list all drinks.
- "Do you have drink number 2?" → one specific drink, a **path parameter**.
- "Only cold drinks, under ₹50, please." → a filtered list, **query parameters**.

None of these questions change the menu. Looking at a menu never edits it. That is exactly what `GET` means: **read only**.

## 🎬 Animation 1: What does GET mean?
![GET is a museum](get-museum.svg)

GET is a museum. You can look, but you cannot touch. Changing data is the job of POST, PUT and DELETE (module 03).

## 🎬 Animation 2: Parts of a URL (path vs query)
![Path vs query](animation.svg)

## 🎬 Animation 3: The GET code, line by line
![Code walkthrough](code-walkthrough.svg)

## 👨‍🏫 Building a GET API in four stages
Type each stage live with the learners and run it in `/docs` before moving on.

### Stage 1 · The smallest GET: the whole menu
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
**Explain:** `@app.get("/drinks")` is a signpost. When a client sends `GET /drinks`, FastAPI calls the function below it. Whatever the function returns is converted to JSON automatically.

### Stage 2 · Path parameter: one specific drink
```python
@app.get("/drinks/{drink_id}")
def get_drink(drink_id: int):
    for drink in DRINKS:
        if drink["id"] == drink_id:
            return drink
```
**Explain:** `{drink_id}` is a placeholder in the URL. The type hint `: int` tells FastAPI to accept only whole numbers and to convert the value for you.

**Try it:** open `/drinks/1`. Then open `/drinks/banana` and observe the `422` error. You wrote no validation code; the type hint did it.

### Stage 3 · Handle "not found" with a 404
```python
from fastapi import HTTPException


@app.get("/drinks/{drink_id}")
def get_drink(drink_id: int):
    for drink in DRINKS:
        if drink["id"] == drink_id:
            return drink
    raise HTTPException(status_code=404, detail="Drink not found")
```
**Explain:** if the loop finds nothing, do not stay silent. Raise an `HTTPException` so the client receives a clear `404` and a message.

**Try it:** open `/drinks/99`.

### Stage 4 · Query parameters: filtering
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
**Explain:** any function argument that does not appear in the path becomes a query parameter. `= None` makes it optional, so `/drinks` still works without any filter.

**Try it:** `/drinks?cold=true`, then `/drinks?cold=true&max_price=50`.

> The complete, runnable version is in `main.py`.

## 🧠 Key takeaways
| Concept | How to remember it |
|---|---|
| `@app.get("/x")` | The signpost outside the shop 🪧 |
| `def` function | The cook inside the kitchen 👨‍🍳 |
| `return {...}` | Serving the plate; FastAPI turns it into JSON 🍵 |
| Path parameter | **WHICH ONE?** (drink number 2) |
| Query parameter | **WHAT KIND?** (cold, cheap) |
| Type hint `: int` | The guard at the gate; wrong type means `422` 💂 |
| `HTTPException(404)` | The "sold out" board |

## 🔁 Request flow
```mermaid
flowchart LR
    R["GET /drinks?cold=true&max_price=50"] --> P{FastAPI reads the URL}
    P -->|path part| A["/drinks"]
    P -->|query part| B["cold=true, max_price=50"]
    A --> F[Function runs]
    B --> F
    F --> J[JSON response]
```

## 🧩 Path vs query
| Type | Looks like | Use it for | Example |
|---|---|---|---|
| Path parameter | `/drinks/2` | Identify **one resource** | `GET /drinks/2` |
| Query parameter | `/drinks?cold=true` | **Filter, sort, paginate** | `GET /drinks?max_price=50` |

## ▶️ Run it
```bash
cd 02_get_requests
uvicorn main:app --reload
```
Then open `http://127.0.0.1:8000/docs`.

## ✍️ Practice: write your own GET route
Open the **✍️ Exercise** tab of this module in the Classroom (`http://127.0.0.1:9000`). You will write query-parameter filters for a phone catalogue in the built-in editor, with nothing to install.

| Level | Task | New concept |
|---|---|---|
| 1 | Filter with `?brand=samsung` | One optional query parameter |
| 2 | `?min_price=` and `?max_price=` | `float` and the 422 error |
| 3 | `?location=pune` | Several filters together |
| 4 👑 | `in_stock` and `limit` (bonus: `Query(10, ge=1)`) | `bool`, default values, `Query` |

Write the code, press **▶ Run tests**, and read the ✅/❌ results. Use 💡 Hint when stuck and 👀 Solution as the last step.

## 🧪 Try it yourself
1. Call `GET /drinks`, then `GET /drinks?cold=true`, then `GET /drinks?cold=true&max_price=50`.
2. Call `GET /drinks/1`, then `/drinks/99` (404), then `/drinks/banana` (422).
3. Add a `limit` query parameter (default 10) that caps the number of results.

## 🎯 Quiz
1. Path or query: "find drink number 7"? *(path)*
2. Path or query: "sort by price"? *(query)*
3. Why does `/drinks/banana` fail? *(the type hint says `int`)*
