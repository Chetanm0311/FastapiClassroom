from fastapi import Depends, FastAPI, Header, HTTPException, Query, Request
from fastapi.responses import JSONResponse

app = FastAPI(title="Chai Café · Dependencies & Errors")

DRINKS = {
    1: "Masala Chai",
    2: "Cold Coffee",
    3: "Lemon Soda",
    4: "Filter Coffee",
    5: "Green Tea",
}


# ---------- Custom exception + handler ----------
class BurntToastError(Exception):
    def __init__(self, item: str):
        self.item = item


@app.exception_handler(BurntToastError)
def burnt_toast_handler(request: Request, exc: BurntToastError):
    return JSONResponse(
        status_code=418,
        content={"message": f"'{exc.item}'? We don't serve that. The toaster is on strike 🍞🔥"},
    )


# ---------- Dependencies ----------
def pagination(skip: int = Query(0, ge=0), limit: int = Query(10, ge=1, le=50)):
    return {"skip": skip, "limit": limit}


def require_staff(x_staff_key: str | None = Header(default=None)):
    if x_staff_key != "chai123":
        raise HTTPException(status_code=401, detail="Staff only! Show your key 🔑")


# ---------- Endpoints ----------
@app.get("/drinks")
def list_drinks(page: dict = Depends(pagination)):
    items = [{"id": k, "name": v} for k, v in DRINKS.items()]
    return items[page["skip"] : page["skip"] + page["limit"]]


@app.get("/drinks/{drink_id}")
def get_drink(drink_id: str):
    if drink_id == "burnt-toast":
        raise BurntToastError(drink_id)
    if not drink_id.isdigit() or int(drink_id) not in DRINKS:
        raise HTTPException(status_code=404, detail="No such drink")
    return {"id": int(drink_id), "name": DRINKS[int(drink_id)]}


@app.delete("/drinks/{drink_id}", status_code=204, dependencies=[Depends(require_staff)])
def delete_drink(drink_id: int):
    if drink_id not in DRINKS:
        raise HTTPException(status_code=404, detail="No such drink")
    del DRINKS[drink_id]
