# 05 · Chotu ला मिळाली खरी वही (Database Connection)

## 🎯 तुम्ही काय शिकाल
- SQLAlchemy वापरून FastAPI ला **SQLite** database शी जोडणे.
- SQLAlchemy model ने table आणि Pydantic schemas ने JSON चे स्वरूप सांगणे.
- `get_db` dependency ने प्रत्येक request ला स्वतःचा database session देणे.
- Rows तयार करणे, वाचणे, बदलणे आणि काढून टाकणे (CRUD), म्हणजे सर्व्हर restart नंतरही डेटा टिकतो.
- डुप्लिकेट असल्यास `409` आणि row सापडली नाही तर `404` परत देणे.

## 📖 गोष्ट
Chotu चा café आता दिवसभर ऑर्डर घेतो, पण सर्व्हर restart होताच त्याच्या Python lists नाहीशा होतात, सगळे विसरणाऱ्या सोनेरी माशासारख्या 🐟. त्याला हवा आहे एक **database**: कधीही काही न विसरणारी वही.

आपण **SQLite** (एकाच फाइलमधील database, काहीही install करावे लागत नाही) आणि **SQLAlchemy** (एक ORM, जो Python classes चे tables मध्ये आणि tables चे परत classes मध्ये रूपांतर करतो) वापरू.

## 🎬 ॲनिमेशन
### 😄 गोष्टीतील दृश्य
![सर्व्हर restart](story-scene.svg)

### 🗄️ डेटा कसा सेव्ह होतो
![Database मध्ये सेव्ह](animation.svg)

### 🧑‍🍳 Database चा कोड, ओळी ओळीने
![कोडचे स्पष्टीकरण](code-walkthrough.svg)

## 👨‍🏫 पाच टप्प्यांत बनवा
प्रत्येक टप्पा विद्यार्थ्यांसोबत लाइव्ह टाइप करा आणि पुढे जाण्यापूर्वी `/docs` मध्ये चालवून पाहा.

### टप्पा 1 · Database जोडा आणि table बनवा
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
**समजावून सांगा:** `engine` म्हणजे database ला जोडणारी फोन लाइन. `DrinkDB` म्हणजे table चा आराखडा. `create_all` table अजून नसेल तर तो तयार करतो.

**करून पाहा:** फाइल एकदा चालवा. `cafe.db` फाइल तयार होईल.

### टप्पा 2 · Pydantic schemas आणि session helper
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
**समजावून सांगा:** इथे तीन वेगळ्या गोष्टी आहेत: table (`DrinkDB`), आत येणारा फॉर्म (`DrinkCreate`) आणि बाहेर जाणारा फॉर्म (`DrinkOut`). `get_db` प्रत्येक request ला एक session देतो आणि काम झाल्यावर तो नेहमी बंद करतो.

### टप्पा 3 · POST: row लिहा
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
**समजावून सांगा:** `add` row ला प्रलंबित यादीत ठेवतो. `commit` ती कायमस्वरूपी करतो. `refresh` database ने तयार केलेली `id` परत वाचतो.

**करून पाहा:** तीन drinks जोडा. नंतर **सर्व्हर बंद करा आणि पुन्हा सुरू करा**, आणि पुढच्या टप्प्यावर जा.

### टप्पा 4 · GET: rows वाचा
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
**करून पाहा:** `GET /drinks` चालवा. restart नंतरही तिन्ही drinks परत मिळतात. 🎉

### टप्पा 5 · PUT आणि DELETE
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
**समजावून सांगा:** बदलण्यासाठी object चे attributes बदला आणि `commit` करा. काढण्यासाठी `db.delete` आणि मग `commit`.

> संपूर्ण चालणारा कोड `main.py` मध्ये आहे.

## 🧠 महत्त्वाचे मुद्दे
| संकल्पना | कशी लक्षात ठेवाल |
|---|---|
| `engine` | Database ची **फोन लाइन** 📞 |
| `Session` | एका request चे database शी **संभाषण** 💬 |
| `commit()` | **शाईने लिहिले**, आता पुसता येत नाही ✍️ |
| `refresh()` | नवीन **id** परत वाचा |
| SQLite फाइल | दुकानाची **वही** 📒 |

## 🔁 Request चा प्रवाह
```mermaid
flowchart LR
    C[Client] -->|JSON| API[FastAPI endpoint]
    API -->|तपासणी| P[Pydantic schema]
    P --> S[DB Session]
    S -->|SQLAlchemy model| DB[(cafe.db)]
    DB --> S --> API -->|response_model| C
```

## 🧩 तीन प्रकारच्या classes (यांची सरमिसळ करू नका)
| Class | Library | काम | उदाहरण |
|-------|---------|-----|---------|
| **Model** | SQLAlchemy | **table** चे वर्णन करतो | `DrinkDB` |
| **Schema (in)** | Pydantic | **येणारा** JSON तपासतो | `DrinkCreate` |
| **Schema (out)** | Pydantic | **जाणाऱ्या** JSON चे स्वरूप ठरवतो | `DrinkOut` |

Pydantic schema मधील `from_attributes=True` मुळे ती SQLAlchemy object मधून थेट डेटा वाचू शकते.

## 💻 Session ने CRUD
| क्रिया | कोड |
|--------|------|
| तयार करणे | `db.add(obj); db.commit(); db.refresh(obj)` |
| एक वाचणे | `db.get(DrinkDB, id)` |
| अनेक वाचणे | `db.scalars(select(DrinkDB)).all()` |
| बदलणे | attributes बदला, मग `db.commit()` |
| काढणे | `db.delete(obj); db.commit()` |

`get_db` dependency session उघडते, endpoint ला देते आणि `finally` मध्ये ती **नेहमी बंद करते**, error आला तरीही.

## ▶️ चालवून पाहा
```bash
cd 05_database
uvicorn main:app --reload
```
`cafe.db` फाइल तयार होईल. drinks जोडा, **सर्व्हर बंद करून पुन्हा सुरू करा**, आणि drinks अजूनही तिथेच असतील. 🎉

## ✍️ सराव: स्वतः लिहा (e-commerce)
Classroom (`http://127.0.0.1:9000`) मध्ये या मॉड्यूलचा **✍️ Exercise** tab उघडा. विषय आहे SQLite मधील `products` table. editor मध्ये कोड लिहा, **▶ Run tests** दाबा आणि ✅/❌ निकाल वाचा.

| पातळी | काम | संकल्पना |
|---|---|---|
| 1 | table बनवा आणि `POST` route | `add`, `commit`, `refresh` |
| 2 | database मधून `GET` | `db.get`, 404 |
| 3 | `PUT` ने बदल | `commit` |
| 4 | `DELETE` ने row काढा | `db.delete` |
| 5 | `category` आणि `max_price` ने शोध | SQL `where` |

अडल्यास 💡 Hint पाहा, आणि शेवटचा पर्याय म्हणून 👀 Solution. editor च्या खालील **🔍 Try** box मध्ये तुम्ही तुमच्या कोडला कोणतीही request पाठवू शकता.

## 🧪 स्वतः करून पाहा
1. तीन drinks `POST` करा, सर्व्हर restart करा, मग त्यांना `GET` करा.
2. एकच drink चे नाव दोनदा `POST` करा आणि `409` error वाचा.
3. `.where(DrinkDB.name.contains(name))` वापरून `GET /drinks/search?name=chai` endpoint जोडा.
4. VS Code च्या "SQLite Viewer" extension ने `cafe.db` पाहा.

## 🎯 प्रश्नमंजुषा
1. Session `finally` मध्ये का बंद करतात? *(error आला तरी connections लीक होऊ नयेत म्हणून)*
2. `commit` नंतर `db.refresh(obj)` का? *(तयार झालेली `id` लोड करण्यासाठी)*

## 🔌 दुसरा database वापरायचा आहे?
फक्त URL बदलतो, उदा. `postgresql+psycopg2://user:pass@localhost/cafe`, आणि त्याचा driver install करावा लागतो. `connect_args` काढून टाका, कारण ते फक्त SQLite साठी आहे.
