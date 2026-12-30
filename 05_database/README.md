# 05 · Chotu Gets a Real Notebook (Database Connection)

## 🎯 What you will learn
- Connect FastAPI to a **SQLite** database with **SQLAlchemy**.
- Describe a table with a SQLAlchemy model and the JSON shapes with Pydantic schemas.
- Give every request its own database session with a `get_db` dependency.
- Create, read, update and delete rows (CRUD) so data survives a server restart.
- Return `409` for duplicates and `404` for missing rows.

## 📖 Story
Chotu's café now takes orders all day, but his Python lists vanish every time the server restarts, like a goldfish with amnesia 🐟. He needs a **database**: a notebook that never forgets.

We use **SQLite** (a database in a single file, with nothing to install) and **SQLAlchemy** (an ORM that translates Python classes into tables and back).

## 🎬 Animations
### 😄 The story scene
![Server restart](story-scene.svg)

### 🗄️ How the data is saved
![Database save](animation.svg)

### 🧑‍🍳 The database code, line by line
![Code walkthrough](code-walkthrough.svg)

## 👨‍🏫 Building it in five stages
Type each stage live with the learners and run it in `/docs` before moving on.

### Stage 1 · Connect the database and create a table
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
**Explain:** the `engine` is the phone line to the database. `DrinkDB` is the design of the table. `create_all` creates the table if it does not exist yet.

**Try it:** run the file once. A `cafe.db` file appears.

### Stage 2 · Pydantic schemas and the session helper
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
**Explain:** there are three separate things: the table (`DrinkDB`), the form that comes in (`DrinkCreate`) and the form that goes out (`DrinkOut`). `get_db` gives each request one session and always closes it afterwards.

### Stage 3 · POST: write a row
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
**Explain:** `add` puts the row in the pending list. `commit` makes it permanent. `refresh` reads back the `id` that the database generated.

**Try it:** add three drinks. Then **stop the server and start it again**, and move on to the next stage.

### Stage 4 · GET: read rows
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
**Try it:** call `GET /drinks`. After the restart, all three drinks are still there. 🎉

### Stage 5 · PUT and DELETE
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
**Explain:** to update, change the attributes of the object and call `commit`. To delete, call `db.delete` and then `commit`.

> The complete, runnable version is in `main.py`.

## 🧠 Key takeaways
| Concept | How to remember it |
|---|---|
| `engine` | The **phone line** to the database 📞 |
| `Session` | One request's **conversation** with the database 💬 |
| `commit()` | **Written in ink**, it cannot be undone ✍️ |
| `refresh()` | Read back the new **id** |
| SQLite file | The café's **notebook** 📒 |

## 🔁 Request flow
```mermaid
flowchart LR
    C[Client] -->|JSON| API[FastAPI endpoint]
    API -->|validate| P[Pydantic schema]
    P --> S[DB Session]
    S -->|SQLAlchemy model| DB[(cafe.db)]
    DB --> S --> API -->|response_model| C
```

## 🧩 Three kinds of classes (do not mix them)
| Class | Library | Job | Example |
|-------|---------|-----|---------|
| **Model** | SQLAlchemy | Describes a **table** | `DrinkDB` |
| **Schema (in)** | Pydantic | Checks **incoming** JSON | `DrinkCreate` |
| **Schema (out)** | Pydantic | Shapes **outgoing** JSON | `DrinkOut` |

`from_attributes=True` in the Pydantic schema lets it read data straight from a SQLAlchemy object.

## 💻 CRUD with a session
| Action | Code |
|--------|------|
| Create | `db.add(obj); db.commit(); db.refresh(obj)` |
| Read one | `db.get(DrinkDB, id)` |
| Read many | `db.scalars(select(DrinkDB)).all()` |
| Update | change the attributes, then `db.commit()` |
| Delete | `db.delete(obj); db.commit()` |

The `get_db` dependency opens a session, hands it to the endpoint and **always closes it** in `finally`, even when an error occurs.

## ▶️ Run it
```bash
cd 05_database
uvicorn main:app --reload
```
A file `cafe.db` appears. Add drinks, **stop the server, start it again**, and the drinks are still there. 🎉

## ✍️ Practice: write it yourself (e-commerce)
Open the **✍️ Exercise** tab of this module in the Classroom (`http://127.0.0.1:9000`). The theme is a `products` table in SQLite. Write the code in the editor, press **▶ Run tests**, and read the ✅/❌ results.

| Level | Task | Concept |
|---|---|---|
| 1 | Create the table and a `POST` route | `add`, `commit`, `refresh` |
| 2 | `GET` from the database | `db.get`, 404 |
| 3 | `PUT` update | `commit` |
| 4 | `DELETE` a row | `db.delete` |
| 5 | Search by `category` and `max_price` | SQL `where` |

Use 💡 Hint when stuck and 👀 Solution as the last step. In the **🔍 Try** box below the editor you can send any request to your own code.

## 🧪 Try it yourself
1. `POST` three drinks, restart the server, then `GET` them.
2. `POST` the same drink name twice and read the `409` error.
3. Add a `GET /drinks/search?name=chai` endpoint using `.where(DrinkDB.name.contains(name))`.
4. Inspect `cafe.db` with the VS Code "SQLite Viewer" extension.

## 🎯 Quiz
1. Why close the session in `finally`? *(so connections never leak, even on errors)*
2. Why call `db.refresh(obj)` after `commit`? *(to load the generated `id`)*

## 🔌 Using another database?
Only the URL changes, for example `postgresql+psycopg2://user:pass@localhost/cafe`, and you install the matching driver. Remove `connect_args`, because it is for SQLite only.
