# 07 · Grand Opening: The Full Chai Café API 🎉

## 📖 Story
Everything comes together. Customers browse drinks, place orders that **point to** drinks in the database, and Chotu sees the total bill. No sticky notes remain.

## 🗂️ Project structure
```
07_mini_project/
├── database.py   # engine, session, get_db
├── models.py     # SQLAlchemy tables
├── schemas.py    # Pydantic shapes
└── main.py       # endpoints
```
Why split files? Each file has **one job**, so a newbie can find things quickly.

## 🎬 Animation
### 😄 Funny scene
![Grand opening](story-scene.svg)

### 🧾 Order ka pipeline
![Order pipeline](animation.svg)

### 🧑‍🍳 place_order line by line
![Code walkthrough](code-walkthrough.svg)

## 👨‍🏫 Project 5 stage mein banao
Har file ka ek hi kaam hai. Is order mein banao:

### Stage 1 · `database.py` (phone line)
```python
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

engine = create_engine("sqlite:///./chai_cafe.db", connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine, autoflush=False)

class Base(DeclarativeBase):
    pass

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
```
🗣️ Bolo: *"Ye module 05 ka hi code hai. Bas alag file mein rakha."*

### Stage 2 · `models.py` (tables)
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
🗣️ Bolo: *"`ForeignKey` = order ki ek ungli drink ki taraf. Isse pata chalta hai kaunsi drink order hui."*

### Stage 3 · `schemas.py` (guard ke forms)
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
🗣️ Bolo: *"Customer sirf `drink_id` aur `qty` bhejta hai. `total` hum nikalenge, customer ko nikalne dena nahi hai 😄"*

### Stage 4 · `main.py` (drinks + orders)
```python
from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

import models, schemas
from database import Base, engine, get_db

Base.metadata.create_all(engine)
app = FastAPI(title="Chai Café API ☕")

@app.post("/drinks", response_model=schemas.DrinkOut, status_code=201)
def create_drink(data: schemas.DrinkCreate, db: Session = Depends(get_db)):
    if db.scalar(select(models.Drink).where(models.Drink.name == data.name)):
        raise HTTPException(status_code=409, detail="Drink pehle se hai")
    drink = models.Drink(**data.model_dump())
    db.add(drink)
    db.commit()
    db.refresh(drink)
    return drink

@app.post("/orders", response_model=schemas.OrderOut, status_code=201)
def place_order(data: schemas.OrderCreate, db: Session = Depends(get_db)):
    drink = db.get(models.Drink, data.drink_id)
    if drink is None:
        raise HTTPException(status_code=404, detail="Wo drink hai hi nahi")
    order = models.Order(drink_id=drink.id, qty=data.qty, total=drink.price * data.qty)
    db.add(order)
    db.commit()
    db.refresh(order)
    return order
```
🗣️ Bolo: *"`place_order` mein 4 kaam: drink dhundo, nahi mili to 404, total nikalo, save karke bill wapas do."*

### Stage 5 · Test karo
1. `POST /drinks` → `{"name": "Cold Coffee", "price": 60}`
2. `POST /orders` → `{"drink_id": 1, "qty": 3}`. Total `180` aana chahiye.
3. `POST /orders` → `{"drink_id": 99, "qty": 1}`. 404 aana chahiye.
4. `POST /orders` → `{"drink_id": 1, "qty": 50}`. 422 aana chahiye.

> Baaki endpoints (`GET`, `PUT`, `DELETE`) poore `main.py` mein hain. Chaaho to challenge ladder se khud likho.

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
One drink can be in many orders. Each order points to one drink via `drink_id`.

## ▶️ Run
```bash
cd 07_mini_project
uvicorn main:app --reload
```

## ✍️ Practice: khud likho (e-commerce)
Classroom (`http://127.0.0.1:9000`) mein is module ka **✍️ Exercise** tab kholo. Theme: Order system: place, stock, list, cancel, coupon. Editor mein code likho, **▶ Run tests** dabao, ✅/❌ dekho.

| Level | Kaam | Concept |
|---|---|---|
| 1 | `POST /orders` + total | 404, price × qty |
| 2 | Stock check aur ghatana | 409 |
| 3 | `GET /orders` + filter | query param |
| 4 | Cancel + stock wapas | `pop`, 204 |
| 5 | Coupon `SAVE10` 👑 | 400, business rule |

Atak jao to 💡 Hint, aakhir mein 👀 Solution. Neeche **🔍 Try** box mein apne code ko kisi bhi request se chala sakte ho.

## 🧪 Challenge ladder
1. 🟢 Create 3 drinks, place 2 orders, list orders.
2. 🟡 Add `PATCH /orders/{id}` to change quantity (recalculate total!).
3. 🟡 Add `GET /orders?drink_id=2` filter.
4. 🔴 Add a `status` field (`"preparing"`, `"served"`) with `Literal`, and `PUT /orders/{id}/serve`.
5. 🔴 Add `GET /stats` returning total revenue (use `func.sum`).

## 🎓 What you used
GET, POST, PUT, DELETE · path + query params · Pydantic validation · response models · SQLAlchemy · dependencies · status codes · error handling.
