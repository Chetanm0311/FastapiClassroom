# 06 · The Strict Manager (Dependencies, Errors & Status Codes)

## 🎯 What you will learn
- Write reusable checks as **dependencies** and attach them with `Depends`.
- Validate query parameters with `Query` and read a request header with `Header`.
- Protect an endpoint with a gate that returns `401`.
- Define a custom exception and turn it into a friendly response.
- Choose the right **status code** for each situation.

## 📖 Story
The Chai Café is busy and Chotu has hired **Manager Sharma**. Before anyone enters the kitchen, Sharma runs a few checks:
1. "Do you have the staff key?" → a **dependency** that checks a header.
2. "Are you asking for page -3?" → a **dependency** that cleans up pagination.
3. "Burnt toast? That is not on the menu!" → a proper **error response**.

A **dependency** is reusable code that runs *before* your endpoint. Write it once and use it everywhere.

## 🎬 Animation 1: The manager's gate
![The manager's gate](story-scene.svg)

## 🎬 Animation 2: The flow through the gates
![Dependency gates](animation.svg)

## 🎬 Animation 3: A dependency, line by line
![Code walkthrough](code-walkthrough.svg)

## 👨‍🏫 Building the code in four stages
Type each stage live with the learners and try it in `/docs` before moving on.

### Stage 1 · The first dependency: pagination
```python
from typing import Annotated

from fastapi import Depends, FastAPI, Header, HTTPException, Query

app = FastAPI()

DRINKS = {
    1: "Masala Chai",
    2: "Cold Coffee",
    3: "Lemon Soda",
    4: "Filter Coffee",
    5: "Green Tea",
}


def pagination(
    skip: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=50)] = 10,
) -> dict[str, int]:
    return {"skip": skip, "limit": limit}


Page = Annotated[dict[str, int], Depends(pagination)]


@app.get("/drinks")
def list_drinks(page: Page):
    items = [{"id": drink_id, "name": name} for drink_id, name in DRINKS.items()]
    return items[page["skip"] : page["skip"] + page["limit"]]
```
**Explain:** `pagination` is a small helper that runs before the endpoint. `Depends` says: "run this first and give me what it returns." `Annotated` keeps the type and the dependency together, so the function signature stays clean.

**Try it:** open `/drinks?skip=2&limit=2`, then `/drinks?limit=500` and observe the `422` error.

### Stage 2 · The staff key check
```python
STAFF_KEY = "chai123"


def require_staff(x_staff_key: Annotated[str | None, Header()] = None) -> None:
    if x_staff_key != STAFF_KEY:
        raise HTTPException(status_code=401, detail="Staff only! Show your key 🔑")
```
**Explain:** this is the gate. If the header does not carry the right key, the dependency raises a `401` right here and the endpoint never runs. FastAPI reads `x_staff_key` from the `x-staff-key` header.

### Stage 3 · Attach the gate to an endpoint
```python
@app.delete("/drinks/{drink_id}", status_code=204, dependencies=[Depends(require_staff)])
def delete_drink(drink_id: int):
    if drink_id not in DRINKS:
        raise HTTPException(status_code=404, detail="No such drink")
    del DRINKS[drink_id]
```
**Explain:** write the gate once, then attach it to every endpoint that needs it. `dependencies=[...]` is used when the endpoint needs the check but not its return value.

**Try it:** in `/docs`, call DELETE without a header and get `401`. Add the header `x-staff-key: chai123` and get `204`.

### Stage 4 · Your own error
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
        content={"message": f"'{exc.item}'? We don't serve that. The toaster is on strike 🍞🔥"},
    )


@app.get("/drinks/{drink_id}")
def get_drink(drink_id: str):
    if drink_id == "burnt-toast":
        raise BurntToastError(drink_id)
    if not drink_id.isdigit() or int(drink_id) not in DRINKS:
        raise HTTPException(status_code=404, detail="No such drink")
    return {"id": int(drink_id), "name": DRINKS[int(drink_id)]}
```
**Explain:** raise your own exception anywhere in the code. The registered handler converts it into a consistent JSON response, so the endpoint stays free of response-building details.

**Try it:** open `/drinks/burnt-toast` and read the `418` reply.

> The complete, runnable version is in `main.py`.

## 🧠 Key takeaways
| Concept | How to remember it |
|---|---|
| `Depends(f)` | The **gate** before the endpoint 🚪 |
| `Header()` | The ticket the customer carries **in the pocket** |
| `401` | "**Who** are you?" |
| `403` | "I know you, but you may **not enter**" |
| `exception_handler` | Your own **error signboard** 🪧 |

## 🔁 Request flow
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
|---|---|---|
| 200 | OK | Here is your chai |
| 201 | Created | Order placed |
| 204 | No Content | Done, nothing to hand back |
| 400 | Bad Request | I cannot understand your order |
| 401 | Unauthorized | Who are you? |
| 403 | Forbidden | I know you, but staff only |
| 404 | Not Found | We do not have that |
| 409 | Conflict | It already exists |
| 422 | Unprocessable | Your order has invalid fields (FastAPI does this automatically) |
| 500 | Server Error | The kitchen is on fire 🔥 (our bug) |

## ▶️ Run it
```bash
cd 06_dependencies_errors
uvicorn main:app --reload
```
In `/docs`, `DELETE` needs the header `x-staff-key: chai123`. Try with and without it.

## ✍️ Practice: write it yourself (e-commerce)
Open the **✍️ Exercise** tab of this module in the Classroom (`http://127.0.0.1:9000`). Theme: pagination, an admin gate, your own error and the current user. Write the code in the editor, press **▶ Run tests** and read the ✅/❌ results.

| Level | Task | Concept |
|---|---|---|
| 1 | A pagination dependency | `Depends`, `Query` |
| 2 | An admin-key gate (401) | `Header` |
| 3 | `OutOfStockError` (409) | `exception_handler` |
| 4 | `get_current_user` | One dependency, many routes |

Use 💡 Hint when stuck and 👀 Solution as the last step. In the **🔍 Try** box below the editor you can run your code with any request.

## 🧪 Try it yourself
1. Call `GET /drinks?skip=2&limit=2`, then `limit=500` (422).
2. Call DELETE without a key (401), with a wrong key (401) and with `chai123` (204).
3. Call `GET /drinks/burnt-toast` to trigger the custom error.
4. Add a second dependency that logs every request path.

## 🎯 Quiz
1. What does `Depends` do? *(runs reusable code before the endpoint)*
2. 401 or 403: the server does not know who you are? *(401)*
3. 401 or 403: the server knows you but you are not allowed? *(403)*
