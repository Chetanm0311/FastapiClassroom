from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

import models
import schemas
from database import Base, engine, get_db

Base.metadata.create_all(engine)

app = FastAPI(title="Chai Café API ☕", description="The grand opening: drinks + orders")


@app.get("/")
def home():
    return {"message": "Welcome to Chai Café ☕. Visit /docs to order!"}


# ---------------- Drinks ----------------
@app.post("/drinks", response_model=schemas.DrinkOut, status_code=201, tags=["Drinks"])
def create_drink(data: schemas.DrinkCreate, db: Session = Depends(get_db)):
    if db.scalar(select(models.Drink).where(models.Drink.name == data.name)):
        raise HTTPException(status_code=409, detail="Drink already on the menu")
    drink = models.Drink(**data.model_dump())
    db.add(drink)
    db.commit()
    db.refresh(drink)
    return drink


@app.get("/drinks", response_model=list[schemas.DrinkOut], tags=["Drinks"])
def list_drinks(max_price: float | None = None, db: Session = Depends(get_db)):
    query = select(models.Drink)
    if max_price is not None:
        query = query.where(models.Drink.price <= max_price)
    return db.scalars(query).all()


@app.put("/drinks/{drink_id}", response_model=schemas.DrinkOut, tags=["Drinks"])
def update_drink(drink_id: int, data: schemas.DrinkCreate, db: Session = Depends(get_db)):
    drink = db.get(models.Drink, drink_id)
    if drink is None:
        raise HTTPException(status_code=404, detail="Drink not found")
    drink.name, drink.price = data.name, data.price
    db.commit()
    db.refresh(drink)
    return drink


@app.delete("/drinks/{drink_id}", status_code=204, tags=["Drinks"])
def delete_drink(drink_id: int, db: Session = Depends(get_db)):
    drink = db.get(models.Drink, drink_id)
    if drink is None:
        raise HTTPException(status_code=404, detail="Drink not found")
    if db.scalar(select(models.Order).where(models.Order.drink_id == drink_id)):
        raise HTTPException(status_code=409, detail="Drink has orders, can't delete it")
    db.delete(drink)
    db.commit()


# ---------------- Orders ----------------
@app.post("/orders", response_model=schemas.OrderOut, status_code=201, tags=["Orders"])
def place_order(data: schemas.OrderCreate, db: Session = Depends(get_db)):
    drink = db.get(models.Drink, data.drink_id)
    if drink is None:
        raise HTTPException(status_code=404, detail="That drink doesn't exist")
    order = models.Order(drink_id=drink.id, qty=data.qty, total=drink.price * data.qty)
    db.add(order)
    db.commit()
    db.refresh(order)
    return order


@app.get("/orders", response_model=list[schemas.OrderOut], tags=["Orders"])
def list_orders(db: Session = Depends(get_db)):
    return db.scalars(select(models.Order)).all()


@app.get("/orders/{order_id}", response_model=schemas.OrderOut, tags=["Orders"])
def get_order(order_id: int, db: Session = Depends(get_db)):
    order = db.get(models.Order, order_id)
    if order is None:
        raise HTTPException(status_code=404, detail="Order not found")
    return order


@app.delete("/orders/{order_id}", status_code=204, tags=["Orders"])
def cancel_order(order_id: int, db: Session = Depends(get_db)):
    order = db.get(models.Order, order_id)
    if order is None:
        raise HTTPException(status_code=404, detail="Order not found")
    db.delete(order)
    db.commit()
