"""Module 07 · Mini project: an order system (place, stock, list, cancel, coupon)."""
from .common import S, T, code


def head(coupon: bool = False) -> str:
    extra = "    coupon: str | None = None\n" if coupon else ""
    return f'''
from fastapi import FastAPI, HTTPException, Response
from pydantic import BaseModel, Field

app = FastAPI()

PRODUCTS = {{
    1: {{"id": 1, "name": "Wireless Mouse", "price": 800, "stock": 10}},
    2: {{"id": 2, "name": "Keyboard", "price": 1500, "stock": 3}},
    3: {{"id": 3, "name": "USB Cable", "price": 200, "stock": 0}},
}}
ORDERS: dict[int, dict] = {{}}
next_order_id = 1


class OrderIn(BaseModel):
    product_id: int
    qty: int = Field(default=1, ge=1, le=20)
{extra}

@app.get("/products/{{product_id}}")
def get_product(product_id: int):
    if product_id not in PRODUCTS:
        raise HTTPException(status_code=404, detail="Product nahi mila")
    return PRODUCTS[product_id]
'''


ORDER_V1 = '''
@app.post("/orders", status_code=201)
def place_order(data: OrderIn):
    global next_order_id
    product = PRODUCTS.get(data.product_id)
    if product is None:
        raise HTTPException(status_code=404, detail="Product nahi mila")
    order = {
        "id": next_order_id,
        "product_id": product["id"],
        "qty": data.qty,
        "total": product["price"] * data.qty,
    }
    ORDERS[next_order_id] = order
    next_order_id += 1
    return order
'''

ORDER_V2 = '''
@app.post("/orders", status_code=201)
def place_order(data: OrderIn):
    global next_order_id
    product = PRODUCTS.get(data.product_id)
    if product is None:
        raise HTTPException(status_code=404, detail="Product nahi mila")
    if data.qty > product["stock"]:
        raise HTTPException(status_code=409, detail="Itna stock nahi hai")
    product["stock"] -= data.qty
    order = {
        "id": next_order_id,
        "product_id": product["id"],
        "qty": data.qty,
        "total": product["price"] * data.qty,
    }
    ORDERS[next_order_id] = order
    next_order_id += 1
    return order
'''

ORDER_V5 = '''
@app.post("/orders", status_code=201)
def place_order(data: OrderIn):
    global next_order_id
    product = PRODUCTS.get(data.product_id)
    if product is None:
        raise HTTPException(status_code=404, detail="Product nahi mila")
    if data.qty > product["stock"]:
        raise HTTPException(status_code=409, detail="Itna stock nahi hai")
    total = product["price"] * data.qty
    if data.coupon is not None:
        if data.coupon.upper() != "SAVE10":
            raise HTTPException(status_code=400, detail="Coupon galat hai")
        total = total * 0.9
    product["stock"] -= data.qty
    order = {
        "id": next_order_id,
        "product_id": product["id"],
        "qty": data.qty,
        "total": total,
    }
    ORDERS[next_order_id] = order
    next_order_id += 1
    return order
'''

READ = '''
@app.get("/orders")
def list_orders(product_id: int | None = None):
    orders = list(ORDERS.values())
    if product_id is not None:
        orders = [o for o in orders if o["product_id"] == product_id]
    return orders


@app.get("/orders/{order_id}")
def get_order(order_id: int):
    if order_id not in ORDERS:
        raise HTTPException(status_code=404, detail="Order nahi mila")
    return ORDERS[order_id]
'''

CANCEL = '''
@app.delete("/orders/{order_id}", status_code=204)
def cancel_order(order_id: int):
    order = ORDERS.pop(order_id, None)
    if order is None:
        raise HTTPException(status_code=404, detail="Order nahi mila")
    PRODUCTS[order["product_id"]]["stock"] += order["qty"]
    return Response(status_code=204)
'''


def buy(pid, qty=None, **expect):
    body = {"product_id": pid} if qty is None else {"product_id": pid, "qty": qty}
    return S("POST", "/orders", body, **expect)


def stock_is(pid, n):
    return S("GET", f"/products/{pid}", json_subset={"stock": n})


EX = [
    {
        "id": "place",
        "title": "Level 1 · Order place karo",
        "story": "🛒 **Checkout!** Customer ne \"Wireless Mouse × 3\" chuna. `POST /orders` banao: product dhundo, total (price × qty) nikalo, order save karo aur bill wapas do.",
        "task": [
            "`POST /orders` body `{\"product_id\", \"qty\"}` (qty na ho to 1)",
            "Product na mile to **404**",
            "Success par **201** aur `{\"id\", \"product_id\", \"qty\", \"total\"}`; order `ORDERS` mein save ho, id 1 se badhe",
            "Total = product ki `price` × `qty`",
        ],
        "hints": [
            "`product = PRODUCTS.get(data.product_id)`: nahi mile to `None` aata hai. Tab 404 raise karo.",
            "`global next_order_id` bhoolna mat.",
            "Order dict banao, `ORDERS[next_order_id] = order`, `next_order_id += 1`, `return order`.",
        ],
        "try_default": 'POST /orders {"product_id": 1, "qty": 3}\nPOST /orders {"product_id": 99}',
        "starter": code(head(), '''
# 🎯 TODO: POST /orders banao: product dhundo (404 agar na mile), total = price × qty, order save karo, 201 do
@app.post("/orders", status_code=201)
def place_order(data: OrderIn):
    pass
'''),
        "solution": code(head(), ORDER_V1),
        "tests": [
            T("Mouse × 3 → bill", buy(1, 3, status=201, json_equals={"id": 1, "product_id": 1, "qty": 3, "total": 2400})),
            T("qty na bheji → 1", buy(2, status=201, json_subset={"qty": 1, "total": 1500})),
            T("Doosra order → id 2", buy(1, 1, status=201), buy(2, 1, status=201, json_subset={"id": 2})),
            T("Product 99 → 404", buy(99, 1, status=404)),
            T("qty 0 → 422", buy(1, 0, status=422)),
        ],
    },
    {
        "id": "stock",
        "title": "Level 2 · Stock ka dhyan rakho",
        "story": "📉 Keyboard ka stock sirf 3 hai, par customer ne 4 mangwa liye! Stock check karo, aur order hone par stock **ghatao**.",
        "task": [
            "`qty` > stock ho to **409** aur order na bane, stock na ghate",
            "Order success hone par product ka `stock` `qty` jitna kam ho (`GET /products/{id}` se dikhe)",
            "Stock 0 wala product (USB Cable) kabhi order na ho",
            "Level 1 ka sab kuch chalta rahe",
        ],
        "hints": [
            "Product milne ke baad: `if data.qty > product[\"stock\"]: raise HTTPException(status_code=409, ...)`.",
            "Stock ghatana: `product[\"stock\"] -= data.qty`. Ye **check ke baad** aur order banane se pehle/saath karo.",
            "`PRODUCTS` ek dict hai, `product` uska hi hissa hai, to `product[\"stock\"] -= ...` seedha asli data badalta hai.",
        ],
        "try_default": 'POST /orders {"product_id": 2, "qty": 4}\nGET /products/2\nPOST /orders {"product_id": 2, "qty": 3}\nGET /products/2',
        "starter": code(head(), ORDER_V1, "# 🎯 TODO: upar wale POST /orders mein stock check lagao (409) aur order hone par stock ghatao"),
        "solution": code(head(), ORDER_V2),
        "tests": [
            T("qty > stock → 409", buy(2, 4, status=409)),
            T("409 par stock nahi ghata", buy(2, 4, status=409), stock_is(2, 3)),
            T("Order ke baad stock ghata", buy(1, 4, status=201), stock_is(1, 6)),
            T("Poora stock le liya, phir 409", buy(2, 3, status=201), stock_is(2, 0), buy(2, 1, status=409)),
            T("Stock 0 wala product → 409", buy(3, 1, status=409)),
            T("Level 1: product 99 → 404", buy(99, 1, status=404)),
        ],
    },
    {
        "id": "read",
        "title": "Level 3 · Orders dekho aur filter karo",
        "story": "📋 Seller ko dashboard chahiye: saare orders, ek order ki detail, aur \"sirf Mouse ke orders\" (`?product_id=1`).",
        "task": [
            "`GET /orders` → saare orders ki list",
            "`GET /orders?product_id=1` → sirf us product ke orders",
            "`GET /orders/{order_id}` → ek order, na mile to **404**",
        ],
        "hints": [
            "List: `list(ORDERS.values())`.",
            "Filter: `product_id: int | None = None` aur `[o for o in orders if o[\"product_id\"] == product_id]`.",
            "Ek order ke liye: `if order_id not in ORDERS:` to 404.",
        ],
        "try_default": 'POST /orders {"product_id": 1}\nPOST /orders {"product_id": 2}\nGET /orders\nGET /orders?product_id=1\nGET /orders/2',
        "starter": code(head(), ORDER_V2, "# 🎯 TODO: GET /orders (+ ?product_id= filter) aur GET /orders/{order_id} (404 ke saath) banao"),
        "solution": code(head(), ORDER_V2, READ),
        "tests": [
            T("Khaali → []", S("GET", "/orders", json_equals=[])),
            T("Saare 3 orders", buy(1, 1, status=201), buy(2, 1, status=201), buy(1, 2, status=201), S("GET", "/orders", ids=[1, 2, 3])),
            T("?product_id=1", buy(1, 1, status=201), buy(2, 1, status=201), buy(1, 2, status=201), S("GET", "/orders?product_id=1", ids=[1, 3])),
            T("?product_id=3 → []", buy(1, 1, status=201), S("GET", "/orders?product_id=3", ids=[])),
            T("GET /orders/2", buy(1, 1, status=201), buy(2, 1, status=201), S("GET", "/orders/2", json_subset={"id": 2, "product_id": 2})),
            T("GET /orders/99 → 404", S("GET", "/orders/99", status=404)),
        ],
    },
    {
        "id": "cancel",
        "title": "Level 4 · Order cancel karo",
        "story": "↩️ Customer ne order cancel kiya. Order hatao, aur jo stock ghata tha wo **wapas** jodo, warna dukaan ka maal gayab ho jayega!",
        "task": [
            "`DELETE /orders/{order_id}` → **204**, order list se hat jaye",
            "Product ka stock wapas badhe (jitni `qty` thi)",
            "Order na mile to **404**",
        ],
        "hints": [
            "`ORDERS.pop(order_id, None)`: hata bhi deta hai aur order wapas bhi deta hai (na mile to `None`).",
            "Stock wapas: `PRODUCTS[order[\"product_id\"]][\"stock\"] += order[\"qty\"]`.",
            "204 ke liye `Response` upar import hai: `return Response(status_code=204)`.",
        ],
        "try_default": 'POST /orders {"product_id": 2, "qty": 3}\nGET /products/2\nDELETE /orders/1\nGET /products/2\nGET /orders/1',
        "starter": code(head(), ORDER_V2, READ, "# 🎯 TODO: DELETE /orders/{order_id}: 204, order hatao aur stock wapas jodo (404 agar na mile)"),
        "solution": code(head(), ORDER_V2, READ, CANCEL),
        "tests": [
            T("DELETE → 204", buy(1, 1, status=201), S("DELETE", "/orders/1", status=204, empty_body=True)),
            T("Stock wapas aaya", buy(2, 3, status=201), stock_is(2, 0), S("DELETE", "/orders/1", status=204), stock_is(2, 3)),
            T("Cancel ke baad GET → 404", buy(1, 1, status=201), S("DELETE", "/orders/1", status=204), S("GET", "/orders/1", status=404)),
            T("Cancel ke baad dobara order ho sakta hai", buy(2, 3, status=201), S("DELETE", "/orders/1", status=204), buy(2, 3, status=201)),
            T("DELETE /orders/99 → 404", S("DELETE", "/orders/99", status=404)),
        ],
    },
    {
        "id": "coupon",
        "title": "Level 5 · Coupon code 👑 (Boss)",
        "story": "🎟️ **Festival offer!** Coupon `SAVE10` lagao to 10% chhoot. Galat coupon par order **nahi** banna chahiye, aur stock bhi nahi ghatna chahiye.",
        "task": [
            "`OrderIn` mein optional `coupon: str | None = None` jodo (upar class mein)",
            "Coupon `SAVE10` (chhota/bada akshar farak nahi) → `total` par **10% chhoot**",
            "Koi aur coupon → **400**, order nahi banega, stock nahi ghatega",
            "Bina coupon ke pehle jaisa hi chale",
        ],
        "hints": [
            "Class mein ek line: `coupon: str | None = None`.",
            "`total = product[\"price\"] * data.qty` pehle nikalo. Coupon sahi ho to `total = total * 0.9`.",
            "`data.coupon.upper() != \"SAVE10\"` par `HTTPException(status_code=400, ...)`.",
            "Coupon check **stock ghatane se pehle** karo, tabhi galat coupon par stock safe rahega.",
        ],
        "try_default": 'POST /orders {"product_id": 1, "qty": 2, "coupon": "SAVE10"}\nPOST /orders {"product_id": 1, "qty": 2, "coupon": "FREE100"}\nGET /products/1',
        "starter": code(head(), ORDER_V2, READ, CANCEL,
                        "# 🎯 TODO: OrderIn (upar) mein coupon jodo, aur POST /orders mein SAVE10 = 10% off, galat coupon = 400"),
        "solution": code(head(coupon=True), ORDER_V5, READ, CANCEL),
        "tests": [
            T("SAVE10 → 10% off", S("POST", "/orders", {"product_id": 1, "qty": 2, "coupon": "SAVE10"}, status=201, json_subset={"total": 1440})),
            T("save10 (chhota akshar) bhi chale", S("POST", "/orders", {"product_id": 1, "qty": 2, "coupon": "save10"}, status=201, json_subset={"total": 1440})),
            T("Bina coupon → poora total", buy(1, 2, status=201, json_subset={"total": 1600})),
            T("Galat coupon → 400", S("POST", "/orders", {"product_id": 1, "qty": 2, "coupon": "FREE100"}, status=400)),
            T("Galat coupon par stock nahi ghata", S("POST", "/orders", {"product_id": 1, "qty": 2, "coupon": "FREE100"}, status=400), stock_is(1, 10)),
            T("Coupon ke saath stock ghata", S("POST", "/orders", {"product_id": 1, "qty": 2, "coupon": "SAVE10"}, status=201), stock_is(1, 8)),
            T("Purana: stock se zyada → 409", S("POST", "/orders", {"product_id": 2, "qty": 5, "coupon": "SAVE10"}, status=409)),
        ],
    },
]

GROUP = {"exercises": EX, "data": None, "inject": None}
