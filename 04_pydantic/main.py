from typing import Literal

from fastapi import FastAPI
from pydantic import BaseModel, EmailStr, Field, field_validator

app = FastAPI(title="Chai Café · Pydantic")


# ---------- 1. Field rules + custom validator ----------
class DrinkIn(BaseModel):
    name: str = Field(min_length=2, max_length=40, examples=["Masala Chai"])
    price: float = Field(gt=0, le=500, description="Price in rupees")
    size: Literal["S", "M", "L"] = "M"

    @field_validator("name")
    @classmethod
    def no_water_please(cls, v: str) -> str:
        if v.lower() == "water":
            raise ValueError("We don't sell water. This is a café, not a tap.")
        return v.title()


@app.post("/drinks", status_code=201)
def add_drink(drink: DrinkIn):
    return {"added": drink}


# ---------- 2. Input model vs output model (hide secrets) ----------
class CustomerIn(BaseModel):
    name: str = Field(min_length=2)
    email: EmailStr
    password: str = Field(min_length=6)


class CustomerOut(BaseModel):
    id: int
    name: str
    email: EmailStr


@app.post("/customers", response_model=CustomerOut, status_code=201)
def register_customer(customer: CustomerIn):
    # We return a dict that contains the password on purpose.
    # response_model filters it out before it reaches the client.
    return {"id": 1, **customer.model_dump()}


# ---------- 3. Nested models + lists ----------
class Address(BaseModel):
    street: str
    city: str


class OrderItem(BaseModel):
    drink: str
    qty: int = Field(default=1, ge=1, le=20)


class BigOrder(BaseModel):
    customer: str
    address: Address
    items: list[OrderItem] = Field(min_length=1)


@app.post("/big-orders")
def place_big_order(order: BigOrder):
    total_cups = sum(item.qty for item in order.items)
    return {"message": f"Delivering {total_cups} cups to {order.address.city} 🛵", "order": order}
