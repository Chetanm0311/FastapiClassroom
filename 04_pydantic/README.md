# 04 · The Strict Security Guard (Pydantic)

## 📖 Story
Chotu hires a guard named **Pydantic** who stands at the door and checks every order slip:
- "Price is `-50`? Not today."
- "Customer name is empty? Go home."
- "Email says `hello`? That's not an email."
- Also, when leaving, the guard makes sure no secrets (like the owner's phone number) walk out.

Bad data is stopped at the door, so the kitchen (your code) only sees clean data.

## 🎬 Animation
### 😄 Funny scene
![Guard ka form](story-scene.svg)

### 💂 Guard ka kaam
![Pydantic guard](animation.svg)

### 🧑‍🍳 Model line by line
![Code walkthrough](code-walkthrough.svg)

## 👨‍🏫 Code 5 stage mein banao

### Stage 1 · Pehla model (sirf types)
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
🗣️ Bolo: *"`BaseModel` guard ko rulebook deta hai. `price: float` = number hi chalega."*
🧪 `{"name": "Chai", "price": "bahut"}` bhejo aur 422 ka message padhao.

### Stage 2 · Rules lagao (`Field`)
```python
from pydantic import BaseModel, Field

class DrinkIn(BaseModel):
    name: str = Field(min_length=2, max_length=40)
    price: float = Field(gt=0, le=500)
```
🗣️ Bolo: *"`gt=0` = 0 se bada. `le=500` = 500 ya usse kam. `min_length=2` = kam se kam 2 akshar."*
🧪 `price: -5` bhejo. Phir `price: 9999`.

### Stage 3 · Choti list aur apna rule
```python
from typing import Literal
from pydantic import field_validator

class DrinkIn(BaseModel):
    name: str = Field(min_length=2, max_length=40)
    price: float = Field(gt=0, le=500)
    size: Literal["S", "M", "L"] = "M"

    @field_validator("name")
    @classmethod
    def no_water_please(cls, v: str) -> str:
        if v.lower() == "water":
            raise ValueError("Ye café hai, nal nahi 🚰")
        return v.title()
```
🗣️ Bolo: *"`Literal` = sirf in teen mein se ek. `field_validator` = guard ka apna personal rule."*
🧪 `"name": "water"`, phir `"size": "XL"`.

### Stage 4 · Input aur Output model alag (password chhupao)
```python
from pydantic import EmailStr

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
    return {"id": 1, **customer.model_dump()}
```
🗣️ Bolo: *"Andar password aaya, par bahar nahi jayega. `response_model` bahar nikalte waqt talashi leta hai."*
🧪 Response mein password dhundo. Nahi milega 🎉

### Stage 5 · Model ke andar model (nested)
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
    return {"message": f"{total_cups} cups chal pade 🛵", "order": order}
```
🧪 Body:
```json
{"customer": "Ravi", "address": {"street": "MG Road", "city": "Pune"},
 "items": [{"drink": "Chai", "qty": 2}, {"drink": "Coffee", "qty": 1}]}
```
> Poora chalne wala code `main.py` mein hai.

### 🧠 Yaad rakhne ke funde
| Cheez | Funny yaad |
|---|---|
| `BaseModel` | Guard ki **rulebook** 📕 |
| `Field(gt=0)` | "0 se **bada** hona chahiye" |
| `Literal` | **Sirf in teen option** |
| `response_model` | Bahar jaate waqt **talashi** 🔍 |
| 422 | "Form galat bhara hai, **wapas jao**" |

## 🔁 Flow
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

## 💻 Code highlights
```python
class DrinkIn(BaseModel):
    name: str = Field(min_length=2, max_length=40, examples=["Masala Chai"])
    price: float = Field(gt=0, le=500)
    size: Literal["S", "M", "L"] = "M"

    @field_validator("name")
    @classmethod
    def no_water_please(cls, v):
        if v.lower() == "water":
            raise ValueError("We don't sell water. This is a café, not a tap.")
        return v.title()
```
Separate **input** and **output** models:
```python
class CustomerIn(BaseModel):   # has password
class CustomerOut(BaseModel):  # no password
@app.post("/customers", response_model=CustomerOut)
```

## ▶️ Run
```bash
cd 04_pydantic
uvicorn main:app --reload
```

## ✍️ Practice: khud likho (e-commerce)
Classroom (`http://127.0.0.1:9000`) mein is module ka **✍️ Exercise** tab kholo. Theme: Seller, customer aur order ka data validate karo. Editor mein code likho, **▶ Run tests** dabao, ✅/❌ dekho.

| Level | Kaam | Concept |
|---|---|---|
| 1 | Product ke rules (`Field`) | `gt`, `ge`, `min_length` |
| 2 | `Literal` category + `@field_validator` | apna rule |
| 3 | User register, password chhupao | input/output model |
| 4 | Order: model ke andar model | nested, list |

Atak jao to 💡 Hint, aakhir mein 👀 Solution. Neeche **🔍 Try** box mein apne code ko kisi bhi request se chala sakte ho.

## 🧪 Try it
1. POST `/drinks` with `price: -5`, read the error. 
2. POST with name `"water"`. 
3. POST `/customers` and check the password is **not** in the response.
4. POST `/big-orders` with nested `customer` and a list of `items`.
5. Add a `calories` field with `ge=0`.

## 🎯 Quiz
1. What status code does a failed validation give? *(422)*
2. Why have `CustomerIn` and `CustomerOut`? *(never leak passwords)*
3. What is `model_dump()` for? *(model → dict)*
