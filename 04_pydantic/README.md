# 04 · The Strict Security Guard (Pydantic)

## 🎯 What you will learn
- Describe the shape of a request body with a Pydantic `BaseModel`.
- Add validation rules with `Field`.
- Restrict values with `Literal` and write your own `@field_validator`.
- Use separate input and output models so secrets never leave the API.
- Nest models and lists inside other models.

## 📖 Story
The Chai Café is growing, and the order slips arriving at the counter are getting messy. Chotu hires a guard named **Pydantic** who stands at the door and checks every slip:

- "Price is `-50`? Not today."
- "Customer name is empty? Please go home."
- "Email says `hello`? That is not an email."
- On the way out, the guard also makes sure no secrets, such as the owner's phone number, leave the café.

Bad data is stopped at the door, so the kitchen (your code) only ever sees clean data.

## 🎬 Animations
### 😄 The story scene
![The guard's form](story-scene.svg)

### 💂 What the guard does
![Pydantic guard](animation.svg)

### 🧑‍🍳 The model, line by line
![Code walkthrough](code-walkthrough.svg)

## 👨‍🏫 Building it in five stages
Type each stage live with the learners and run it in `/docs` before moving on.

### Stage 1 · The first model (types only)
```python
from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI()


class DrinkIn(BaseModel):
    name: str
    price: float


@app.post("/drinks", status_code=201)
def add_drink(drink: DrinkIn):
    return {"added": drink}
```
**Explain:** `BaseModel` gives the guard a rulebook. `price: float` means only a number is accepted.

**Try it:** send `{"name": "Chai", "price": "a lot"}` and read the `422` message together.

### Stage 2 · Add rules with `Field`
```python
from pydantic import BaseModel, Field


class DrinkIn(BaseModel):
    name: str = Field(min_length=2, max_length=40)
    price: float = Field(gt=0, le=500)
```
**Explain:** `gt=0` means greater than 0. `le=500` means 500 or less. `min_length=2` means at least 2 characters.

**Try it:** send `price: -5`, then `price: 9999`.

### Stage 3 · A fixed list of values and your own rule
```python
from typing import Literal

from pydantic import BaseModel, Field, field_validator


class DrinkIn(BaseModel):
    name: str = Field(min_length=2, max_length=40, examples=["Masala Chai"])
    price: float = Field(gt=0, le=500, description="Price in rupees")
    size: Literal["S", "M", "L"] = "M"

    @field_validator("name")
    @classmethod
    def no_water_please(cls, v: str) -> str:
        if v.lower() == "water":
            raise ValueError("We don't sell water. This is a café, not a tap.")
        return v.title()
```
**Explain:** `Literal` accepts only one of these three values. `field_validator` is the guard's own personal rule. It can also clean the value: here it returns the name in title case.

**Try it:** send `"name": "water"`, then `"size": "XL"`.

### Stage 4 · Separate input and output models (hide the password)
```python
from pydantic import BaseModel, EmailStr, Field


class CustomerIn(BaseModel):
    name: str = Field(min_length=2)
    email: EmailStr
    password: str = Field(min_length=6)


class CustomerOut(BaseModel):
    id: int
    name: str
    email: EmailStr


@app.post("/customers", response_model=CustomerOut, status_code=201)
def register_customer(customer: CustomerIn):
    # The returned dict contains the password on purpose.
    # response_model filters it out before it reaches the client.
    return {"id": 1, **customer.model_dump()}
```
**Explain:** the password comes in but never goes out. `response_model` is the guard's check at the exit.

**Try it:** look for the password in the response. It is not there. 🎉

### Stage 5 · A model inside a model (nested)
```python
class Address(BaseModel):
    street: str
    city: str


class OrderItem(BaseModel):
    drink: str
    qty: int = Field(default=1, ge=1, le=20)


class BigOrder(BaseModel):
    customer: str
    address: Address
    items: list[OrderItem] = Field(min_length=1)


@app.post("/big-orders")
def place_big_order(order: BigOrder):
    total_cups = sum(item.qty for item in order.items)
    return {"message": f"Delivering {total_cups} cups to {order.address.city} 🛵", "order": order}
```
**Explain:** a field can itself be a model, or a list of models. Pydantic checks every level, so a wrong `qty` deep inside `items` is still caught at the door.

**Try it:** send this body:
```json
{"customer": "Ravi", "address": {"street": "MG Road", "city": "Pune"},
 "items": [{"drink": "Chai", "qty": 2}, {"drink": "Coffee", "qty": 1}]}
```

> The complete, runnable version is in `main.py`.

## 🧠 Key takeaways
| Concept | How to remember it |
|---|---|
| `BaseModel` | The guard's **rulebook** 📕 |
| `Field(gt=0)` | "Must be **greater than** 0" |
| `Literal` | **Only these options** |
| `response_model` | The **check at the exit** 🔍 |
| 422 | "The form is filled in wrong, **go back**" |

## 🔁 Request flow
```mermaid
flowchart LR
    A[Client JSON] --> B{Pydantic guard}
    B -->|invalid| C[422 + clear error message]
    B -->|valid| D[Your function gets a clean Python object]
    D --> E[Return data]
    E --> F{response_model filter}
    F --> G[Safe JSON out]
```

## 🧩 Tools in the guard's belt
| Tool | Example | Meaning |
|------|---------|---------|
| Types | `price: float` | Must be a number |
| Optional | `note: str \| None = None` | Can be skipped |
| `Field` | `Field(gt=0, le=500)` | Greater than 0, at most 500 |
| `min_length` | `Field(min_length=2)` | At least 2 characters |
| Nested model | `address: Address` | A model inside a model |
| List | `items: list[Item]` | Many of something |
| `Literal` / Enum | `size: Literal["S","M","L"]` | Only these values |
| Validator | `@field_validator("name")` | Your own rule |
| `response_model` | `response_model=DrinkOut` | Filter what goes out |

## ▶️ Run it
```bash
cd 04_pydantic
uvicorn main:app --reload
```
Then open `http://127.0.0.1:8000/docs`.

## ✍️ Practice: write it yourself (e-commerce)
Open the **✍️ Exercise** tab of this module in the Classroom (`http://127.0.0.1:9000`). The theme is validating seller, customer and order data. Write the code in the editor, press **▶ Run tests**, and read the ✅/❌ results.

| Level | Task | Concept |
|---|---|---|
| 1 | Rules for a product (`Field`) | `gt`, `ge`, `min_length` |
| 2 | A `Literal` category and a `@field_validator` | your own rule |
| 3 | Register a user and hide the password | input/output models |
| 4 | An order: a model inside a model | nested models, lists |

Use 💡 Hint when stuck and 👀 Solution as the last step. In the **🔍 Try** box below the editor you can send any request to your own code.

## 🧪 Try it yourself
1. `POST /drinks` with `price: -5` and read the error.
2. `POST /drinks` with the name `"water"`.
3. `POST /customers` and check that the password is **not** in the response.
4. `POST /big-orders` with a nested `address` and a list of `items`.
5. Add a `calories` field with `ge=0`.

## 🎯 Quiz
1. Which status code does a failed validation return? *(422)*
2. Why have both `CustomerIn` and `CustomerOut`? *(to never leak passwords)*
3. What is `model_dump()` for? *(it converts a model to a dict)*
