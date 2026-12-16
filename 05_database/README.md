# 05 · Chotu Gets a Real Notebook (Database Connection)

## 📖 Story
Chotu's Python lists vanish every time the server restarts, like a goldfish with amnesia 🐟. He needs a **database**: a notebook that never forgets.

We use **SQLite** (a database in one file, no install) and **SQLAlchemy** (translates Python classes ↔ tables).

## 🎬 Animation
### 😄 Funny scene
![Server restart](story-scene.svg)

### 🗄️ Data kaise save hota hai
![Database save](animation.svg)

### 🧑‍🍳 Database code line by line
![Code walkthrough](code-walkthrough.svg)

## 👨‍🏫 Code 5 stage mein banao

### Stage 1 · Database jodo aur table banao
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
🗣️ Bolo: *"`engine` = phone line. `DrinkDB` = table ka design. `create_all` = table nahi hai to abhi bana do."*
🧪 Ek baar run karo. `cafe.db` file ban jayegi.

### Stage 2 · Pydantic schemas + session helper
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
🗣️ Bolo: *"Teen alag cheezein: table (`DrinkDB`), andar ka form (`DrinkCreate`), bahar ka form (`DrinkOut`). `get_db` har request ko ek session deta hai aur kaam ke baad band kar deta hai."*

### Stage 3 · POST (row likho)
```python
@app.post("/drinks", response_model=DrinkOut, status_code=201)
def create_drink(drink: DrinkCreate, db: Session = Depends(get_db)):
    exists = db.scalar(select(DrinkDB).where(DrinkDB.name == drink.name))
    if exists:
        raise HTTPException(status_code=409, detail="Ye drink pehle se hai")
    new_drink = DrinkDB(**drink.model_dump())
    db.add(new_drink)
    db.commit()
    db.refresh(new_drink)
    return new_drink
```
🗣️ Bolo: *"`add` = likhne ke liye rakha. `commit` = pakka kar diya. `refresh` = database ne jo `id` di, wo wapas padho."*
🧪 Teen drinks daalo. **Server band karo, dobara chalao.** Ab agla stage.

### Stage 4 · GET (padhna)
```python
@app.get("/drinks", response_model=list[DrinkOut])
def list_drinks(db: Session = Depends(get_db)):
    return db.scalars(select(DrinkDB)).all()

@app.get("/drinks/{drink_id}", response_model=DrinkOut)
def get_drink(drink_id: int, db: Session = Depends(get_db)):
    drink = db.get(DrinkDB, drink_id)
    if drink is None:
        raise HTTPException(status_code=404, detail="Drink nahi mili")
    return drink
```
🧪 `GET /drinks`: restart ke baad bhi teeno drinks wapas milengi 🎉

### Stage 5 · PUT aur DELETE
```python
@app.put("/drinks/{drink_id}", response_model=DrinkOut)
def update_drink(drink_id: int, data: DrinkCreate, db: Session = Depends(get_db)):
    drink = db.get(DrinkDB, drink_id)
    if drink is None:
        raise HTTPException(status_code=404, detail="Drink nahi mili")
    drink.name = data.name
    drink.price = data.price
    db.commit()
    db.refresh(drink)
    return drink

@app.delete("/drinks/{drink_id}", status_code=204)
def delete_drink(drink_id: int, db: Session = Depends(get_db)):
    drink = db.get(DrinkDB, drink_id)
    if drink is None:
        raise HTTPException(status_code=404, detail="Drink nahi mili")
    db.delete(drink)
    db.commit()
```
🗣️ Bolo: *"Update mein object ke attribute badlo aur `commit` karo. Delete mein `db.delete` aur `commit`."*

> Poora chalne wala code `main.py` mein hai.

### 🧠 Yaad rakhne ke funde
| Cheez | Funny yaad |
|---|---|
| `engine` | Database ki **phone line** 📞 |
| `Session` | Ek request ki **baatcheet** 💬 |
| `commit()` | **Pakka likh diya**, ab mit nahi sakta ✍️ |
| `refresh()` | Naya **id** padh lo |
| SQLite file | Dukaan ki **notebook** 📒 |

## 🔁 Flow
```mermaid
flowchart LR
    C[Client] -->|JSON| API[FastAPI endpoint]
    API -->|validate| P[Pydantic schema]
    P --> S[DB Session]
    S -->|SQLAlchemy model| DB[(cafe.db)]
    DB --> S --> API -->|response_model| C
```

## 🧩 Three kinds of classes (don't mix them!)
| Class | Library | Job | Example |
|-------|---------|-----|---------|
| **Model** | SQLAlchemy | Describes a **table** | `DrinkDB` |
| **Schema (in)** | Pydantic | Checks **incoming** JSON | `DrinkCreate` |
| **Schema (out)** | Pydantic | Shapes **outgoing** JSON | `DrinkOut` |

## 💻 Key pieces

### 1. Engine: database ki phone line
```python
engine = create_engine("sqlite:///./cafe.db", connect_args={"check_same_thread": False})
```

### 2. Session: ek request ki database se baatcheet

### 3. `get_db` dependency: session kholo, endpoint ko do, **hamesha band karo**
```python
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.get("/drinks")
def list_drinks(db: Session = Depends(get_db)): ...
```

### 4. Session se CRUD
| Action | Code |
|--------|------|
| Create | `db.add(obj); db.commit(); db.refresh(obj)` |
| Read one | `db.get(DrinkDB, id)` |
| Read many | `db.scalars(select(DrinkDB)).all()` |
| Update | attributes badlo, phir `db.commit()` |
| Delete | `db.delete(obj); db.commit()` |

> `from_attributes=True` in the Pydantic schema lets it read data straight from a SQLAlchemy object.

## ▶️ Run
```bash
cd 05_database
uvicorn main:app --reload
```
A file `cafe.db` appears. Add drinks, **stop the server, start again**, and the drinks are still there. 🎉

## ✍️ Practice: khud likho (e-commerce)
Classroom (`http://127.0.0.1:9000`) mein is module ka **✍️ Exercise** tab kholo. Theme: `products` table SQLite mein. Editor mein code likho, **▶ Run tests** dabao, ✅/❌ dekho.

| Level | Kaam | Concept |
|---|---|---|
| 1 | Table banao + `POST` | `add`, `commit`, `refresh` |
| 2 | `GET` database se padho | `db.get`, 404 |
| 3 | `PUT` update | `commit` |
| 4 | `DELETE` row hatao | `db.delete` |
| 5 | Search: `category`, `max_price` | SQL `where` |

Atak jao to 💡 Hint, aakhir mein 👀 Solution. Neeche **🔍 Try** box mein apne code ko kisi bhi request se chala sakte ho.

## 🧪 Try it
1. POST 3 drinks, restart the server, GET them.
2. POST the same drink name twice. Read the 409 error.
3. Add a `GET /drinks/search?name=chai` endpoint using `.where(DrinkDB.name.contains(name))`.
4. Inspect `cafe.db` with the VS Code "SQLite Viewer" extension.

## 🎯 Quiz
1. Why close the session in `finally`? *(so connections never leak, even on errors)*
2. Why `db.refresh(obj)` after commit? *(to load the generated `id`)*

## 🔌 Using another database?
Only the URL changes: `postgresql+psycopg2://user:pass@localhost/cafe` (and install the driver). Remove `connect_args` (it's SQLite only).
