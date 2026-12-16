from fastapi import FastAPI, HTTPException, Response
from pydantic import BaseModel

app = FastAPI(title="Chai Café · POST/PUT/PATCH/DELETE")


class OrderIn(BaseModel):
    """What the customer sends us."""
    item: str
    qty: int = 1
    note: str | None = None


class OrderPatch(BaseModel):
    """For PATCH: every field optional."""
    item: str | None = None
    qty: int | None = None
    note: str | None = None


ORDERS: dict[int, dict] = {}   # fake database: id -> order
next_id = 1


def find_or_404(order_id: int) -> dict:
    if order_id not in ORDERS:
        raise HTTPException(status_code=404, detail="Order not found. Lost the sticky note again?")
    return ORDERS[order_id]


@app.post("/orders", status_code=201)
def create_order(order: OrderIn):
    global next_id
    new_order = {"id": next_id, **order.model_dump()}
    ORDERS[next_id] = new_order
    next_id += 1
    return new_order


@app.get("/orders")
def list_orders():
    return list(ORDERS.values())


@app.get("/orders/{order_id}")
def get_order(order_id: int):
    return find_or_404(order_id)


@app.put("/orders/{order_id}")
def replace_order(order_id: int, order: OrderIn):
    """PUT = replace the WHOLE order."""
    find_or_404(order_id)
    ORDERS[order_id] = {"id": order_id, **order.model_dump()}
    return ORDERS[order_id]


@app.patch("/orders/{order_id}")
def update_order(order_id: int, changes: OrderPatch):
    """PATCH = change only the fields that were sent."""
    existing = find_or_404(order_id)
    existing.update(changes.model_dump(exclude_unset=True))
    return existing


@app.delete("/orders/{order_id}", status_code=204)
def delete_order(order_id: int):
    find_or_404(order_id)
    del ORDERS[order_id]
    return Response(status_code=204)
