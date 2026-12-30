# 07 · भव्य उद्घाटन: संपूर्ण Chai Café API 🎉

## 🎯 तुम्ही काय शिकाल
- मॉड्यूल 01 ते 06 मधील सर्व गोष्टी एका चालणाऱ्या API मध्ये एकत्र करणे.
- प्रोजेक्टची अशा फाइल्समध्ये विभागणी करणे ज्यांपैकी प्रत्येकीचे एकच काम आहे: `database.py`, `models.py`, `schemas.py` आणि `main.py`.
- `ForeignKey` ने दोन tables जोडणे, म्हणजे order एका drink कडे निर्देश करेल.
- client वर विश्वास ठेवण्याऐवजी server वर मूल्य काढणे (`total = price × qty`).
- योग्य status codes परत देणे: `201`, `404`, `409`, `422`.

## 📖 गोष्ट
Chai Café च्या भव्य उद्घाटनाचा दिवस आहे. Chotu ने जे काही शिकले ते सर्व इथे एकत्र येते. ग्राहक drinks पाहतात आणि database मधील drinks कडे **निर्देश करणारे** orders देतात, आणि Chotu ला संपूर्ण बिल लगेच दिसते. काउंटरवरच्या चिठ्ठ्या आता गेल्या आहेत, आणि मॅनेजर शर्मा शेवटी हसत आहेत.

## 🗂️ प्रोजेक्टची रचना
```
07_mini_project/
├── database.py   # engine, session, get_db
├── models.py     # SQLAlchemy tables
├── schemas.py    # Pydantic shapes
└── main.py       # endpoints
```
फाइल्स वेगळ्या का? प्रत्येक फाइलचे **एकच काम** आहे, त्यामुळे नवशिक्याला गोष्टी पटकन सापडतात.

## 🎬 ॲनिमेशन 1: भव्य उद्घाटन
![भव्य उद्घाटन](story-scene.svg)

## 🎬 ॲनिमेशन 2: Order ची पाइपलाइन
![Order ची पाइपलाइन](animation.svg)

## 🎬 ॲनिमेशन 3: `place_order`, ओळी ओळीने
![कोडचे स्पष्टीकरण](code-walkthrough.svg)

## 👨‍🏫 प्रोजेक्ट पाच टप्प्यांत बनवा
प्रत्येक फाइलचे एकच काम आहे. त्या याच क्रमाने बनवा.

### टप्पा 1 · `database.py` (फोन लाइन)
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
**समजावून सांगा:** हा मॉड्यूल 05 मधलाच कोड आहे, जो वेगळ्या फाइलमध्ये ठेवला आहे. `get_db` ही एक dependency आहे जी प्रत्येक request साठी एक session उघडते आणि ती नेहमी बंद करते.

### टप्पा 2 · `models.py` (tables)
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
**समजावून सांगा:** `ForeignKey` प्रत्येक order ला एका drink शी जोडतो. या दुव्यामुळे कोणती drink मागवली ते कळते. `relationship()` मुळे order मधून पूर्ण `Drink` object मिळतो.

### टप्पा 3 · `schemas.py` (भरायचे फॉर्म)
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
**समजावून सांगा:** ग्राहक फक्त `drink_id` आणि `qty` पाठवतो. `total` server काढतो, त्यामुळे client स्वतःच्या मनाची किंमत कधीच ठरवू शकत नाही.

### टप्पा 4 · `main.py` (drinks आणि orders)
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
**समजावून सांगा:** `place_order` चार कामे करतो: drink शोधणे, न सापडल्यास `404` देणे, total काढणे, आणि order सेव्ह करून बिल परत देणे. `DbSession` हा पुन्हा वापरता येणारा alias आहे, म्हणून प्रत्येक endpoint मध्ये फक्त `db: DbSession` लिहावे लागते.

### टप्पा 5 · तपासून पाहा
1. `{"name": "Cold Coffee", "price": 60}` सह `POST /drinks`.
2. `{"drink_id": 1, "qty": 3}` सह `POST /orders`. total `180` यायला हवा.
3. `{"drink_id": 99, "qty": 1}` सह `POST /orders`. `404` यायला हवा.
4. `{"drink_id": 1, "qty": 50}` सह `POST /orders`. `422` यायला हवा.

**करून पाहा:** चारही request `/docs` मध्ये याच क्रमाने चालवा आणि प्रत्येक निकाल अपेक्षित निकालाशी जुळवा.

> उर्वरित endpoints (`GET`, `PUT`, `DELETE`) संपूर्ण `main.py` मध्ये आहेत. हवे असल्यास खालील आव्हान-शिडीतून ते स्वतः लिहा.

## 🧠 महत्त्वाचे मुद्दे
| संकल्पना | कशी लक्षात ठेवाल |
|---|---|
| `database.py` | गोदामाची फोन लाइन 📞 |
| `models.py` | डेटा ठेवण्याची कपाटे 🗄️ |
| `schemas.py` | पहारेकरी तपासतो ते फॉर्म 📋 |
| `ForeignKey` | order ची चिठ्ठी एका drink कडे निर्देश करते 👉 |
| `total = price × qty` | हिशोब server करतो, ग्राहक नाही 🧮 |
| `DbSession` | प्रत्येक request साठी एक session, नेहमी बंद 🔒 |

## 🔁 प्रवाह: Order देणे
```mermaid
sequenceDiagram
    participant C as ग्राहक
    participant API as POST /orders
    participant P as Pydantic
    participant DB as SQLite
    C->>API: {"drink_id": 2, "qty": 3}
    API->>P: validation (qty 1-20?)
    P-->>API: ठीक आहे
    API->>DB: drink 2 अस्तित्वात आहे का?
    DB-->>API: होय (Cold Coffee ₹60)
    API->>DB: order सेव्ह करा, total = 180
    API-->>C: 201 {"id": 1, "total": 180, ...}
```

## 🧩 डेटाचा संबंध
```mermaid
erDiagram
    DRINK ||--o{ ORDER : "यात मागवली जाते"
    DRINK { int id PK
            string name
            float price }
    ORDER { int id PK
            int drink_id FK
            int qty
            float total }
```
एक drink अनेक orders मध्ये येऊ शकते. प्रत्येक order `drink_id` द्वारे एका drink कडे निर्देश करतो.

## ▶️ चालवून पाहा
```bash
cd 07_mini_project
uvicorn main:app --reload
```
मग `http://127.0.0.1:8000/docs` उघडा. पहिल्यांदा चालवल्यावर `chai_cafe.db` फाइल तयार होते.

## ✍️ सराव: स्वतः लिहा (e-commerce)
Classroom (`http://127.0.0.1:9000`) मध्ये या मॉड्यूलचा **✍️ Exercise** tab उघडा. विषय: order प्रणाली, ज्यात order देणे, stock, यादी, रद्द करणे आणि coupon आहे. editor मध्ये कोड लिहा, **▶ Run tests** दाबा आणि ✅/❌ निकाल वाचा.

| पातळी | काम | संकल्पना |
|---|---|---|
| 1 | total सह `POST /orders` | 404, price × qty |
| 2 | stock तपासणे आणि कमी करणे | 409 |
| 3 | फिल्टरसह `GET /orders` | query parameter |
| 4 | रद्द करणे आणि stock परत करणे | `pop`, 204 |
| 5 | Coupon `SAVE10` 👑 | 400, business rule |

अडल्यास 💡 Hint पाहा, आणि शेवटी 👀 Solution. editor खालील **🔍 Try** box मध्ये तुम्ही तुमचा कोड कोणत्याही request ने चालवू शकता.

## 🧪 आव्हान-शिडी
1. 🟢 3 drinks तयार करा, 2 orders द्या आणि orders ची यादी पाहा.
2. 🟡 प्रमाण बदलण्यासाठी `PATCH /orders/{id}` जोडा (total पुन्हा काढा).
3. 🟡 `GET /orders?drink_id=2` फिल्टर जोडा.
4. 🔴 `Literal` सह `status` field (`"preparing"`, `"served"`) आणि `PUT /orders/{id}/serve` जोडा.
5. 🔴 एकूण कमाई परत देणारा `GET /stats` जोडा (`func.sum` वापरा).

## 🎓 तुम्ही काय काय वापरले
GET, POST, PUT, DELETE · path आणि query parameters · Pydantic validation · response models · SQLAlchemy · dependencies · status codes · error handling.

## 🎯 प्रश्नमंजुषा
1. client `total` का पाठवत नाही? *(server तो काढतो, त्यामुळे client स्वतःची किंमत ठरवू शकत नाही)*
2. अस्तित्वात नसलेल्या drink च्या order वर कोणता status code मिळतो? *(404)*
3. `ForeignKey("drinks.id")` काय करतो? *(प्रत्येक order ला `drinks` मधील एका ओळीशी जोडतो)*
