from fastapi import Depends, FastAPI, HTTPException
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import String, create_engine, select
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column, sessionmaker

# ---------- 1. Connect to the database ----------
engine = create_engine("sqlite:///./cafe.db", connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine, autoflush=False)


class Base(DeclarativeBase):
    pass


# ---------- 2. SQLAlchemy model = TABLE ----------
class DrinkDB(Base):
    __tablename__ = "drinks"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(50), unique=True)
    price: Mapped[float]


Base.metadata.create_all(engine)  # creates the table if it doesn't exist


# ---------- 3. Pydantic schemas = JSON shapes ----------
class DrinkCreate(BaseModel):
    name: str = Field(min_length=2, max_length=50)
    price: float = Field(gt=0)


class DrinkOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)  # read from DB objects
    id: int
    name: str
    price: float


# ---------- 4. Dependency: one session per request ----------
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


app = FastAPI(title="Chai Café · Database")


# ---------- 5. Endpoints ----------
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


@app.get("/drinks", response_model=list[DrinkOut])
def list_drinks(db: Session = Depends(get_db)):
    return db.scalars(select(DrinkDB)).all()


@app.get("/drinks/{drink_id}", response_model=DrinkOut)
def get_drink(drink_id: int, db: Session = Depends(get_db)):
    drink = db.get(DrinkDB, drink_id)
    if drink is None:
        raise HTTPException(status_code=404, detail="Drink not found")
    return drink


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
