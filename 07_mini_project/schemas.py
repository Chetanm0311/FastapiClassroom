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
