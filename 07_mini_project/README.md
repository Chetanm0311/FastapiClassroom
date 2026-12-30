# 07 · Grand Opening: The Full Chai Café API 🎉

## 🎯 What you will learn
- Combine everything from modules 01 to 06 into one working API.
- Split a project into files with one job each: `database.py`, `models.py`, `schemas.py` and `main.py`.
- Connect two tables with a `ForeignKey` so that an order points to a drink.
- Calculate a value on the server (`total = price × qty`) instead of trusting the client.
- Return the right status codes: `201`, `404`, `409`, `422`.

## 📖 Story
It is the grand opening day of the Chai Café. Everything Chotu learned comes together. Customers browse drinks and place orders that **point to** drinks in the database, and Chotu sees the total bill at once. The sticky notes on the counter are gone, and Manager Sharma finally smiles.

## 🗂️ Project structure
```
07_mini_project/
├── database.py   # engine, session, get_db
├── models.py     # SQLAlchemy tables
├── schemas.py    # Pydantic shapes
└── main.py       # endpoints
```
Why split the files? Each file has **one job**, so a beginner can find things quickly.

## 🎬 Animation 1: The grand opening
![Grand opening](story-scene.svg)

## 🎬 Animation 2: The order pipeline
![Order pipeline](animation.svg)

## 🎬 Animation 3: `place_order`, line by line
![Code walkthrough](code-walkthrough.svg)

## 👨‍🏫 Building the project in five stages
Each file has one job. Build them in this order.

### Stage 1 · `database.py` (the phone line)
```python
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

engine = create_engine("sqlite:///./chai_cafe.db", connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine, autoflush=False)


class Base(DeclarativeBase):
    pass


def get_db():
    """One DB session per request, always closed afterwards."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
```
**Explain:** this is the code from module 05, kept in its own file. `get_db` is a dependency that opens one session per request and always closes it.

### Stage 2 · `models.py` (the tables)
```python
from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database import Base


class Drink(Base):
    __tablename__ = "drinks"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(50), unique=True)
    price: Mapped[float]


class Order(Base):
    __tablename__ = "orders"

    id: Mapped[int] = mapped_column(primary_key=True)
    drink_id: Mapped[int] = mapped_column(ForeignKey("drinks.id"))
    qty: Mapped[int]
    total: Mapped[float]

    drink: Mapped[Drink] = relationship()
```
**Explain:** `ForeignKey` makes each order point to one drink. That link tells us which drink was ordered. `relationship()` lets you reach the full `Drink` object from an order.

### Stage 3 · `schemas.py` (the entry forms)
```python
from pydantic import BaseModel, ConfigDict, Field


class DrinkCreate(BaseModel):
    name: str = Field(min_length=2, max_length=50)
    price: float = Field(gt=0, le=1000)


class DrinkOut(DrinkCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int


class OrderCreate(BaseModel):
    drink_id: int
    qty: int = Field(default=1, ge=1, le=20)


class OrderOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    drink_id: int
    qty: int
    total: float
    drink: DrinkOut
```
**Explain:** the customer sends only `drink_id` and `qty`. The server calculates `total`, so the client can never set its own price.

### Stage 4 · `main.py` (drinks and orders)
```python
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

import models
import schemas
from database import Base, engine, get_db

Base.metadata.create_all(engine)

DbSession = Annotated[Session, Depends(get_db)]

app = FastAPI(title="Chai Café API ☕", description="The grand opening: drinks + orders")


@app.post("/drinks", response_model=schemas.DrinkOut, status_code=201, tags=["Drinks"])
def create_drink(data: schemas.DrinkCreate, db: DbSession):
    if db.scalar(select(models.Drink).where(models.Drink.name == data.name)):
        raise HTTPException(status_code=409, detail="Drink already on the menu")
    drink = models.Drink(**data.model_dump())
    db.add(drink)
    db.commit()
    db.refresh(drink)
    return drink


@app.post("/orders", response_model=schemas.OrderOut, status_code=201, tags=["Orders"])
def place_order(data: schemas.OrderCreate, db: DbSession):
    drink = db.get(models.Drink, data.drink_id)
    if drink is None:
        raise HTTPException(status_code=404, detail="That drink doesn't exist")
    order = models.Order(drink_id=drink.id, qty=data.qty, total=drink.price * data.qty)
    db.add(order)
    db.commit()
    db.refresh(order)
    return order
```
**Explain:** `place_order` does four things: find the drink, return `404` if it is missing, calculate the total, then save the order and return the bill. `DbSession` is a reusable alias, so each endpoint needs only `db: DbSession`.

### Stage 5 · Test it
1. `POST /drinks` with `{"name": "Cold Coffee", "price": 60}`.
2. `POST /orders` with `{"drink_id": 1, "qty": 3}`. The total should be `180`.
3. `POST /orders` with `{"drink_id": 99, "qty": 1}`. Expect `404`.
4. `POST /orders` with `{"drink_id": 1, "qty": 50}`. Expect `422`.

**Try it:** run the four requests in `/docs` in this order and compare each result with the expected one.

> The remaining endpoints (`GET`, `PUT`, `DELETE`) are in the full `main.py`. Write them yourself with the challenge ladder if you like.

## 🧠 Key takeaways
| Concept | How to remember it |
|---|---|
| `database.py` | The phone line to the storage room 📞 |
| `models.py` | The shelves where data is stored 🗄️ |
| `schemas.py` | The forms the guard checks 📋 |
| `ForeignKey` | The order slip points to one drink 👉 |
| `total = price × qty` | The server does the math, not the customer 🧮 |
| `DbSession` | One session per request, always closed 🔒 |

## 🔁 Flow: placing an order
```mermaid
sequenceDiagram
    participant C as Customer
    participant API as POST /orders
    participant P as Pydantic
    participant DB as SQLite
    C->>API: {"drink_id": 2, "qty": 3}
    API->>P: validate (qty 1-20?)
    P-->>API: OK
    API->>DB: does drink 2 exist?
    DB-->>API: yes (Cold Coffee ₹60)
    API->>DB: save order, total = 180
    API-->>C: 201 {"id": 1, "total": 180, ...}
```

## 🧩 Data relationship
```mermaid
erDiagram
    DRINK ||--o{ ORDER : "is ordered in"
    DRINK { int id PK
            string name
            float price }
    ORDER { int id PK
            int drink_id FK
            int qty
            float total }
```
One drink can appear in many orders. Each order points to one drink through `drink_id`.

## ▶️ Run it
```bash
cd 07_mini_project
uvicorn main:app --reload
```
Then open `http://127.0.0.1:8000/docs`. The first run creates the `chai_cafe.db` file.

## ✍️ Practice: write it yourself (e-commerce)
Open the **✍️ Exercise** tab of this module in the Classroom (`http://127.0.0.1:9000`). Theme: an order system with placing, stock, listing, cancelling and a coupon. Write the code in the editor, press **▶ Run tests** and read the ✅/❌ results.

| Level | Task | Concept |
|---|---|---|
| 1 | `POST /orders` with a total | 404, price × qty |
| 2 | Check stock and reduce it | 409 |
| 3 | `GET /orders` with a filter | Query parameter |
| 4 | Cancel and restore stock | `pop`, 204 |
| 5 | Coupon `SAVE10` 👑 | 400, business rule |

Use 💡 Hint when stuck and 👀 Solution as the last step. In the **🔍 Try** box below the editor you can run your code with any request.

## 🧪 Challenge ladder
1. 🟢 Create 3 drinks, place 2 orders and list the orders.
2. 🟡 Add `PATCH /orders/{id}` to change the quantity (recalculate the total).
3. 🟡 Add a `GET /orders?drink_id=2` filter.
4. 🔴 Add a `status` field (`"preparing"`, `"served"`) with `Literal`, and `PUT /orders/{id}/serve`.
5. 🔴 Add `GET /stats` that returns the total revenue (use `func.sum`).

## 🎓 What you used
GET, POST, PUT, DELETE · path and query parameters · Pydantic validation · response models · SQLAlchemy · dependencies · status codes · error handling.

## 🎯 Quiz
1. Why does the client not send `total`? *(the server calculates it, so the client cannot set its own price)*
2. Which status code does an order for a missing drink return? *(404)*
3. What does `ForeignKey("drinks.id")` do? *(links each order to one row in `drinks`)*
