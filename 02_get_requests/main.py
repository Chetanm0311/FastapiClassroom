from fastapi import FastAPI, HTTPException

app = FastAPI(title="Chai Café · GET requests")

# Fake "database": just a Python list for now.
DRINKS = [
    {"id": 1, "name": "Masala Chai", "price": 20.0, "cold": False},
    {"id": 2, "name": "Cold Coffee", "price": 60.0, "cold": True},
    {"id": 3, "name": "Lemon Soda", "price": 30.0, "cold": True},
    {"id": 4, "name": "Filter Coffee", "price": 25.0, "cold": False},
]


@app.get("/drinks")
def list_drinks(cold: bool | None = None, max_price: float | None = None, limit: int = 10):
    """Query params: all optional. Try /drinks?cold=true&max_price=50"""
    result = DRINKS
    if cold is not None:
        result = [d for d in result if d["cold"] == cold]
    if max_price is not None:
        result = [d for d in result if d["price"] <= max_price]
    return result[:limit]


@app.get("/drinks/{drink_id}")
def get_drink(drink_id: int):
    """Path param: identifies exactly one drink."""
    for drink in DRINKS:
        if drink["id"] == drink_id:
            return drink
    raise HTTPException(status_code=404, detail="Sorry, we ran out of that drink 😅")
