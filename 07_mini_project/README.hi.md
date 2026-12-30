# 07 · भव्य उद्घाटन: पूरा Chai Café API 🎉

## 🎯 आप क्या सीखेंगे
- मॉड्यूल 01 से 06 की सारी बातें एक चलते हुए API में जोड़ना।
- प्रोजेक्ट को ऐसी फ़ाइलों में बाँटना जिनमें हर एक का एक ही काम हो: `database.py`, `models.py`, `schemas.py` और `main.py`।
- `ForeignKey` से दो tables जोड़ना, ताकि order किसी drink की ओर इशारा करे।
- client पर भरोसा करने के बजाय server पर मान निकालना (`total = price × qty`)।
- सही status codes लौटाना: `201`, `404`, `409`, `422`।

## 📖 कहानी
Chai Café के भव्य उद्घाटन का दिन है। Chotu ने जो कुछ सीखा, वह सब यहाँ एक साथ आ जाता है। ग्राहक drinks देखते हैं और ऐसे orders देते हैं जो database की drinks की **ओर इशारा** करते हैं, और Chotu को पूरा बिल तुरंत दिख जाता है। काउंटर से चिपकी पर्चियाँ हट चुकी हैं, और मैनेजर शर्मा आख़िरकार मुस्कुरा रहे हैं।

## 🗂️ प्रोजेक्ट की बनावट
```
07_mini_project/
├── database.py   # engine, session, get_db
├── models.py     # SQLAlchemy tables
├── schemas.py    # Pydantic shapes
└── main.py       # endpoints
```
फ़ाइलें अलग क्यों? हर फ़ाइल का **एक ही काम** है, इसलिए नए सीखने वाले को चीज़ें जल्दी मिल जाती हैं।

## 🎬 ऐनिमेशन 1: भव्य उद्घाटन
![भव्य उद्घाटन](story-scene.svg)

## 🎬 ऐनिमेशन 2: Order की पाइपलाइन
![Order की पाइपलाइन](animation.svg)

## 🎬 ऐनिमेशन 3: `place_order`, लाइन दर लाइन
![कोड की व्याख्या](code-walkthrough.svg)

## 👨‍🏫 प्रोजेक्ट पाँच चरणों में बनाएँ
हर फ़ाइल का एक ही काम है। इन्हें इसी क्रम में बनाएँ।

### चरण 1 · `database.py` (फ़ोन लाइन)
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
**समझाइए:** यह मॉड्यूल 05 का ही कोड है, जिसे अलग फ़ाइल में रखा गया है। `get_db` एक dependency है जो हर request के लिए एक session खोलती है और उसे हमेशा बंद करती है।

### चरण 2 · `models.py` (tables)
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
**समझाइए:** `ForeignKey` हर order को एक drink से जोड़ता है। इसी कड़ी से पता चलता है कि कौन सी drink मँगाई गई। `relationship()` से order के ज़रिए पूरा `Drink` object मिल जाता है।

### चरण 3 · `schemas.py` (भरने के फ़ॉर्म)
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
**समझाइए:** ग्राहक सिर्फ़ `drink_id` और `qty` भेजता है। `total` server निकालता है, इसलिए client कभी अपनी मर्ज़ी की कीमत तय नहीं कर सकता।

### चरण 4 · `main.py` (drinks और orders)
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
**समझाइए:** `place_order` चार काम करता है: drink ढूँढना, न मिले तो `404` देना, total निकालना, और order सेव करके बिल लौटाना। `DbSession` दोबारा इस्तेमाल होने वाला alias है, इसलिए हर endpoint में बस `db: DbSession` लिखना पड़ता है।

### चरण 5 · जाँचकर देखें
1. `{"name": "Cold Coffee", "price": 60}` के साथ `POST /drinks`।
2. `{"drink_id": 1, "qty": 3}` के साथ `POST /orders`। total `180` आना चाहिए।
3. `{"drink_id": 99, "qty": 1}` के साथ `POST /orders`। `404` आना चाहिए।
4. `{"drink_id": 1, "qty": 50}` के साथ `POST /orders`। `422` आना चाहिए।

**करके देखें:** चारों request `/docs` में इसी क्रम से चलाएँ और हर नतीजे को अपेक्षित नतीजे से मिलाएँ।

> बाक़ी endpoints (`GET`, `PUT`, `DELETE`) पूरे `main.py` में हैं। चाहें तो नीचे की चुनौती-सीढ़ी से उन्हें खुद लिखें।

## 🧠 मुख्य बातें
| अवधारणा | कैसे याद रखें |
|---|---|
| `database.py` | भंडार-घर की फ़ोन लाइन 📞 |
| `models.py` | वे अलमारियाँ जहाँ डेटा रखा जाता है 🗄️ |
| `schemas.py` | पहरेदार जो फ़ॉर्म जाँचता है 📋 |
| `ForeignKey` | order की पर्ची एक drink की ओर इशारा करती है 👉 |
| `total = price × qty` | हिसाब server करता है, ग्राहक नहीं 🧮 |
| `DbSession` | हर request के लिए एक session, हमेशा बंद 🔒 |

## 🔁 प्रवाह: Order देना
```mermaid
sequenceDiagram
    participant C as ग्राहक
    participant API as POST /orders
    participant P as Pydantic
    participant DB as SQLite
    C->>API: {"drink_id": 2, "qty": 3}
    API->>P: validation (qty 1-20?)
    P-->>API: ठीक है
    API->>DB: क्या drink 2 मौजूद है?
    DB-->>API: हाँ (Cold Coffee ₹60)
    API->>DB: order सेव करो, total = 180
    API-->>C: 201 {"id": 1, "total": 180, ...}
```

## 🧩 डेटा का संबंध
```mermaid
erDiagram
    DRINK ||--o{ ORDER : "इसमें मँगाई जाती है"
    DRINK { int id PK
            string name
            float price }
    ORDER { int id PK
            int drink_id FK
            int qty
            float total }
```
एक drink कई orders में आ सकती है। हर order `drink_id` के ज़रिए एक drink की ओर इशारा करता है।

## ▶️ चलाकर देखें
```bash
cd 07_mini_project
uvicorn main:app --reload
```
फिर `http://127.0.0.1:8000/docs` खोलें। पहली बार चलाने पर `chai_cafe.db` फ़ाइल बनती है।

## ✍️ अभ्यास: खुद लिखें (e-commerce)
Classroom (`http://127.0.0.1:9000`) में इस मॉड्यूल का **✍️ Exercise** tab खोलें। विषय: order प्रणाली, जिसमें order देना, stock, सूची, रद्द करना और coupon है। editor में कोड लिखें, **▶ Run tests** दबाएँ और ✅/❌ नतीजे पढ़ें।

| स्तर | काम | अवधारणा |
|---|---|---|
| 1 | total के साथ `POST /orders` | 404, price × qty |
| 2 | stock जाँचना और घटाना | 409 |
| 3 | फ़िल्टर के साथ `GET /orders` | query parameter |
| 4 | रद्द करना और stock लौटाना | `pop`, 204 |
| 5 | Coupon `SAVE10` 👑 | 400, business rule |

अटक जाएँ तो 💡 Hint देखें, और आख़िर में 👀 Solution। editor के नीचे **🔍 Try** box में आप अपने कोड को किसी भी request से चला सकते हैं।

## 🧪 चुनौती-सीढ़ी
1. 🟢 3 drinks बनाएँ, 2 orders दें और orders की सूची देखें।
2. 🟡 मात्रा बदलने के लिए `PATCH /orders/{id}` जोड़ें (total दोबारा निकालें)।
3. 🟡 `GET /orders?drink_id=2` फ़िल्टर जोड़ें।
4. 🔴 `Literal` के साथ `status` फ़ील्ड (`"preparing"`, `"served"`) और `PUT /orders/{id}/serve` जोड़ें।
5. 🔴 कुल कमाई लौटाने वाला `GET /stats` जोड़ें (`func.sum` इस्तेमाल करें)।

## 🎓 आपने क्या-क्या इस्तेमाल किया
GET, POST, PUT, DELETE · path और query parameters · Pydantic validation · response models · SQLAlchemy · dependencies · status codes · error handling।

## 🎯 प्रश्नोत्तरी
1. client `total` क्यों नहीं भेजता? *(server उसे निकालता है, इसलिए client अपनी कीमत तय नहीं कर सकता)*
2. मौजूद न होने वाली drink के order पर कौन सा status code मिलता है? *(404)*
3. `ForeignKey("drinks.id")` क्या करता है? *(हर order को `drinks` की एक पंक्ति से जोड़ता है)*
