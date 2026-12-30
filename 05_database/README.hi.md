# 05 · Chotu को मिली असली नोटबुक (Database Connection)

## 🎯 आप क्या सीखेंगे
- SQLAlchemy से FastAPI को **SQLite** database से जोड़ना।
- SQLAlchemy model से table और Pydantic schemas से JSON का रूप बताना।
- `get_db` dependency से हर request को अपना database session देना।
- Rows को बनाना, पढ़ना, बदलना और हटाना (CRUD), ताकि सर्वर restart के बाद भी डेटा बना रहे।
- डुप्लीकेट पर `409` और मौजूद न होने वाली row पर `404` लौटाना।

## 📖 कहानी
Chotu का café अब दिन भर ऑर्डर लेता है, लेकिन सर्वर restart होते ही उसकी Python lists मिट जाती हैं, बिल्कुल उस सुनहरी मछली की तरह जो सब भूल जाती है 🐟। उसे चाहिए एक **database**: ऐसी नोटबुक जो कभी कुछ नहीं भूलती।

हम **SQLite** (एक ही फ़ाइल में बना database, कुछ install नहीं करना) और **SQLAlchemy** (एक ORM, जो Python classes को tables में और tables को वापस classes में बदलता है) इस्तेमाल करेंगे।

## 🎬 ऐनिमेशन
### 😄 कहानी का दृश्य
![सर्वर restart](story-scene.svg)

### 🗄️ डेटा कैसे सेव होता है
![Database में सेव](animation.svg)

### 🧑‍🍳 Database का कोड, लाइन दर लाइन
![कोड की व्याख्या](code-walkthrough.svg)

## 👨‍🏫 पाँच चरणों में बनाएँ
हर चरण विद्यार्थियों के साथ लाइव टाइप करें और आगे बढ़ने से पहले `/docs` में चलाकर देखें।

### चरण 1 · Database जोड़ें और table बनाएँ
```python
from sqlalchemy import String, create_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker

engine = create_engine("sqlite:///./cafe.db", connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine, autoflush=False)


class Base(DeclarativeBase):
    pass


class DrinkDB(Base):
    __tablename__ = "drinks"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(50), unique=True)
    price: Mapped[float]


Base.metadata.create_all(engine)
```
**समझाइए:** `engine` database तक जाने वाली फ़ोन लाइन है। `DrinkDB` table का डिज़ाइन है। `create_all` table अभी न हो तो उसे बना देता है।

**करके देखें:** फ़ाइल को एक बार चलाएँ। `cafe.db` फ़ाइल बन जाएगी।

### चरण 2 · Pydantic schemas और session helper
```python
from fastapi import Depends, FastAPI, HTTPException
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import select
from sqlalchemy.orm import Session


class DrinkCreate(BaseModel):
    name: str = Field(min_length=2, max_length=50)
    price: float = Field(gt=0)


class DrinkOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    price: float


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


app = FastAPI()
```
**समझाइए:** यहाँ तीन अलग चीज़ें हैं: table (`DrinkDB`), अंदर आने वाला फ़ॉर्म (`DrinkCreate`) और बाहर जाने वाला फ़ॉर्म (`DrinkOut`)। `get_db` हर request को एक session देता है और काम के बाद उसे हमेशा बंद कर देता है।

### चरण 3 · POST: row लिखना
```python
@app.post("/drinks", response_model=DrinkOut, status_code=201)
def create_drink(drink: DrinkCreate, db: Session = Depends(get_db)):
    exists = db.scalar(select(DrinkDB).where(DrinkDB.name == drink.name))
    if exists:
        raise HTTPException(status_code=409, detail="This drink is already on the menu")
    new_drink = DrinkDB(**drink.model_dump())
    db.add(new_drink)
    db.commit()
    db.refresh(new_drink)
    return new_drink
```
**समझाइए:** `add` row को लंबित सूची में रखता है। `commit` उसे स्थायी बनाता है। `refresh` database द्वारा बनाई गई `id` को वापस पढ़ता है।

**करके देखें:** तीन drinks जोड़ें। फिर **सर्वर बंद करें और दोबारा चलाएँ**, और अगले चरण पर जाएँ।

### चरण 4 · GET: rows पढ़ना
```python
@app.get("/drinks", response_model=list[DrinkOut])
def list_drinks(db: Session = Depends(get_db)):
    return db.scalars(select(DrinkDB)).all()


@app.get("/drinks/{drink_id}", response_model=DrinkOut)
def get_drink(drink_id: int, db: Session = Depends(get_db)):
    drink = db.get(DrinkDB, drink_id)
    if drink is None:
        raise HTTPException(status_code=404, detail="Drink not found")
    return drink
```
**करके देखें:** `GET /drinks` चलाएँ। restart के बाद भी तीनों drinks वापस मिलती हैं। 🎉

### चरण 5 · PUT और DELETE
```python
@app.put("/drinks/{drink_id}", response_model=DrinkOut)
def update_drink(drink_id: int, data: DrinkCreate, db: Session = Depends(get_db)):
    drink = db.get(DrinkDB, drink_id)
    if drink is None:
        raise HTTPException(status_code=404, detail="Drink not found")
    drink.name = data.name
    drink.price = data.price
    db.commit()
    db.refresh(drink)
    return drink


@app.delete("/drinks/{drink_id}", status_code=204)
def delete_drink(drink_id: int, db: Session = Depends(get_db)):
    drink = db.get(DrinkDB, drink_id)
    if drink is None:
        raise HTTPException(status_code=404, detail="Drink not found")
    db.delete(drink)
    db.commit()
```
**समझाइए:** बदलने के लिए object के attributes बदलें और `commit` करें। हटाने के लिए `db.delete` और फिर `commit`।

> पूरा चलने योग्य कोड `main.py` में है।

## 🧠 मुख्य बातें
| अवधारणा | कैसे याद रखें |
|---|---|
| `engine` | Database की **फ़ोन लाइन** 📞 |
| `Session` | एक request की database से **बातचीत** 💬 |
| `commit()` | **स्याही से लिख दिया**, अब मिट नहीं सकता ✍️ |
| `refresh()` | नई **id** वापस पढ़ लो |
| SQLite फ़ाइल | दुकान की **नोटबुक** 📒 |

## 🔁 Request का प्रवाह
```mermaid
flowchart LR
    C[Client] -->|JSON| API[FastAPI endpoint]
    API -->|जाँच| P[Pydantic schema]
    P --> S[DB Session]
    S -->|SQLAlchemy model| DB[(cafe.db)]
    DB --> S --> API -->|response_model| C
```

## 🧩 तीन तरह की classes (इन्हें मिलाएँ नहीं)
| Class | Library | काम | उदाहरण |
|-------|---------|-----|---------|
| **Model** | SQLAlchemy | **table** का वर्णन करता है | `DrinkDB` |
| **Schema (in)** | Pydantic | **आने वाले** JSON की जाँच करता है | `DrinkCreate` |
| **Schema (out)** | Pydantic | **जाने वाले** JSON का रूप तय करता है | `DrinkOut` |

Pydantic schema में `from_attributes=True` उसे SQLAlchemy object से सीधे डेटा पढ़ने देता है।

## 💻 Session से CRUD
| क्रिया | कोड |
|--------|------|
| बनाना | `db.add(obj); db.commit(); db.refresh(obj)` |
| एक पढ़ना | `db.get(DrinkDB, id)` |
| कई पढ़ना | `db.scalars(select(DrinkDB)).all()` |
| बदलना | attributes बदलें, फिर `db.commit()` |
| हटाना | `db.delete(obj); db.commit()` |

`get_db` dependency session खोलती है, उसे endpoint को देती है और `finally` में उसे **हमेशा बंद करती है**, error आने पर भी।

## ▶️ चलाकर देखें
```bash
cd 05_database
uvicorn main:app --reload
```
`cafe.db` फ़ाइल बन जाएगी। drinks जोड़ें, **सर्वर बंद करके दोबारा चलाएँ**, और drinks अब भी वहीं मिलेंगी। 🎉

## ✍️ अभ्यास: खुद लिखें (e-commerce)
Classroom (`http://127.0.0.1:9000`) में इस मॉड्यूल का **✍️ Exercise** tab खोलें। विषय है SQLite में `products` table। editor में कोड लिखें, **▶ Run tests** दबाएँ और ✅/❌ नतीजे पढ़ें।

| स्तर | काम | अवधारणा |
|---|---|---|
| 1 | table बनाएँ और `POST` route | `add`, `commit`, `refresh` |
| 2 | database से `GET` | `db.get`, 404 |
| 3 | `PUT` से बदलाव | `commit` |
| 4 | `DELETE` से row हटाएँ | `db.delete` |
| 5 | `category` और `max_price` से खोज | SQL `where` |

अटक जाएँ तो 💡 Hint देखें, और आख़िरी कदम के रूप में 👀 Solution। editor के नीचे **🔍 Try** बॉक्स में आप अपने कोड को कोई भी request भेज सकते हैं।

## 🧪 खुद करके देखें
1. तीन drinks `POST` करें, सर्वर restart करें, फिर उन्हें `GET` करें।
2. एक ही drink का नाम दो बार `POST` करें और `409` error पढ़ें।
3. `.where(DrinkDB.name.contains(name))` का उपयोग करके `GET /drinks/search?name=chai` endpoint जोड़ें।
4. VS Code के "SQLite Viewer" extension से `cafe.db` देखें।

## 🎯 प्रश्नोत्तरी
1. Session को `finally` में बंद क्यों करते हैं? *(ताकि error आने पर भी connections लीक न हों)*
2. `commit` के बाद `db.refresh(obj)` क्यों? *(ताकि बनी हुई `id` लोड हो जाए)*

## 🔌 कोई दूसरा database इस्तेमाल करना है?
सिर्फ़ URL बदलता है, जैसे `postgresql+psycopg2://user:pass@localhost/cafe`, और आप उसका driver install करते हैं। `connect_args` हटा दें, क्योंकि वह सिर्फ़ SQLite के लिए है।
