"""Module 06 · Dependencies & errors: pagination, admin key, out-of-stock error, current user."""
from .common import S, T, code

HEAD = '''
from fastapi import Depends, FastAPI, Header, HTTPException, Query, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

app = FastAPI()

PRODUCTS = {
    1: {"id": 1, "name": "Wireless Mouse", "price": 799, "stock": 10},
    2: {"id": 2, "name": "Keyboard", "price": 1499, "stock": 25},
    3: {"id": 3, "name": "USB Cable", "price": 199, "stock": 100},
    4: {"id": 4, "name": "Laptop Stand", "price": 1299, "stock": 2},
    5: {"id": 5, "name": "Webcam", "price": 2499, "stock": 7},
    6: {"id": 6, "name": "Headphones", "price": 1999, "stock": 12},
    7: {"id": 7, "name": "Phone Case", "price": 349, "stock": 0},
    8: {"id": 8, "name": "Power Bank", "price": 1599, "stock": 15},
}

CARTS = {"ravi": ["Wireless Mouse", "USB Cable"]}
'''

PAGINATION = '''
def pagination(skip: int = Query(0, ge=0), limit: int = Query(5, ge=1, le=20)):
    return {"skip": skip, "limit": limit}


@app.get("/products")
def list_products(page: dict = Depends(pagination)):
    items = list(PRODUCTS.values())
    return items[page["skip"] : page["skip"] + page["limit"]]
'''

STUB_PAGINATION = '''
# 🎯 TODO: pagination dependency banao: skip >= 0 (default 0), limit 1 se 20 (default 5)
#         aur neeche route mein Depends se lagao: sirf utne products return ho
@app.get("/products")
def list_products():
    return list(PRODUCTS.values())
'''

ADMIN = '''
def require_admin(x_admin_key: str | None = Header(default=None)):
    if x_admin_key != "shop123":
        raise HTTPException(status_code=401, detail="Admin only!")


@app.delete("/products/{product_id}", status_code=204, dependencies=[Depends(require_admin)])
def delete_product(product_id: int):
    if product_id not in PRODUCTS:
        raise HTTPException(status_code=404, detail="Product nahi mila")
    del PRODUCTS[product_id]
'''

CART_MODEL = '''
class CartItem(BaseModel):
    product_id: int
    qty: int = Field(ge=1)
'''

CART_SOLUTION = '''
class OutOfStockError(Exception):
    def __init__(self, product: str):
        self.product = product


@app.exception_handler(OutOfStockError)
def out_of_stock_handler(request: Request, exc: OutOfStockError):
    return JSONResponse(status_code=409, content={"error": "out_of_stock", "product": exc.product})

''' + CART_MODEL + '''

@app.post("/cart/add")
def add_to_cart(item: CartItem):
    product = PRODUCTS.get(item.product_id)
    if product is None:
        raise HTTPException(status_code=404, detail="Product nahi mila")
    if item.qty > product["stock"]:
        raise OutOfStockError(product["name"])
    return {"added": product["name"], "qty": item.qty}
'''

CART_STARTER = '''
# 🎯 TODO 1: OutOfStockError exception class banao (product ka naam rakhe)
# 🎯 TODO 2: uska @app.exception_handler banao: status 409 aur {"error": "out_of_stock", "product": <naam>}
# 🎯 TODO 3: neeche route mein, qty stock se zyada ho to OutOfStockError raise karo
''' + CART_MODEL + '''

@app.post("/cart/add")
def add_to_cart(item: CartItem):
    product = PRODUCTS.get(item.product_id)
    if product is None:
        raise HTTPException(status_code=404, detail="Product nahi mila")
    return {"added": product["name"], "qty": item.qty}
'''

USER = '''
def get_current_user(x_user: str | None = Header(default=None)):
    if not x_user:
        raise HTTPException(status_code=401, detail="Pehle login karo (x-user header)")
    return x_user


@app.get("/me")
def me(user: str = Depends(get_current_user)):
    return {"user": user}


@app.get("/cart")
def my_cart(user: str = Depends(get_current_user)):
    return {"user": user, "items": CARTS.get(user, [])}
'''

ADMIN_H = {"x-admin-key": "shop123"}


def g(path, **kw):
    return S("GET", path, **kw)


EX = [
    {
        "id": "pagination",
        "title": "Level 1 · Pagination dependency",
        "story": "📄 DesiKart ke paas hazaaron products hain. Ek baar mein sab bhej diye to website atak jayegi. **Page-by-page** dikhao, aur ye logic ek `dependency` mein likho taaki har list route mein dobara na likhna pade.",
        "task": [
            "`pagination` function banao: `skip` (0 ya zyada, default 0) aur `limit` (1 se 20, default **5**)",
            "`GET /products` mein `Depends(pagination)` lagao: sirf `skip` se `limit` tak ke products do",
            "`?limit=50` ya `?skip=-1` ya `?limit=0` → **422**",
        ],
        "hints": [
            "Limits lagane ke liye `Query` use hota hai: `skip: int = Query(0, ge=0)`.",
            "`limit: int = Query(5, ge=1, le=20)`: default 5, kam se kam 1, zyada se zyada 20.",
            "Function dict return kare: `{\"skip\": skip, \"limit\": limit}`. Route mein `page: dict = Depends(pagination)`.",
            "Slice: `items[page[\"skip\"] : page[\"skip\"] + page[\"limit\"]]`.",
        ],
        "try_default": "GET /products\nGET /products?skip=5\nGET /products?limit=50",
        "starter": code(HEAD, STUB_PAGINATION),
        "solution": code(HEAD, PAGINATION),
        "tests": [
            T("Default: pehle 5", g("/products", ids_ordered=[1, 2, 3, 4, 5])),
            T("?skip=5 → baaki 3", g("/products?skip=5", ids_ordered=[6, 7, 8])),
            T("?skip=2&limit=3", g("/products?skip=2&limit=3", ids_ordered=[3, 4, 5])),
            T("?limit=50 → 422", g("/products?limit=50", status=422)),
            T("?skip=-1 → 422", g("/products?skip=-1", status=422)),
            T("?limit=0 → 422", g("/products?limit=0", status=422)),
        ],
    },
    {
        "id": "admin",
        "title": "Level 2 · Admin key ka gate",
        "story": "🔑 Product delete karna sirf **admin** ka kaam hai. Har customer `DELETE` bhejne lage to dukaan khali ho jayegi! Ek dependency banao jo header `x-admin-key` check kare.",
        "task": [
            "`require_admin` dependency: header `x-admin-key` ki value `shop123` na ho to **401**",
            "`DELETE /products/{product_id}` par ye gate lagao (`dependencies=[Depends(require_admin)]`)",
            "Sahi key ke saath: **204**, product hat jaye. Product na mile to **404**",
            "Gate pehle: bina key ke, na milne wale product par bhi **401** aana chahiye (404 nahi)",
        ],
        "hints": [
            "Header padhne ke liye: `x_admin_key: str | None = Header(default=None)`. Python underscore ko URL ke dash se jod deta hai: `x_admin_key` = `x-admin-key`.",
            "`if x_admin_key != \"shop123\": raise HTTPException(status_code=401, ...)`.",
            "Route par: `@app.delete(\"/products/{product_id}\", status_code=204, dependencies=[Depends(require_admin)])`.",
        ],
        "try_default": "DELETE /products/1\nDELETE /products/1 -H x-admin-key:shop123\nGET /products?limit=20",
        "starter": code(HEAD, PAGINATION, "# 🎯 TODO: require_admin dependency (header x-admin-key == \"shop123\", warna 401)\n"
                                           "#         aur DELETE /products/{product_id} par lagao (204; product na mile to 404)"),
        "solution": code(HEAD, PAGINATION, ADMIN),
        "tests": [
            T("Bina key → 401", S("DELETE", "/products/1", status=401)),
            T("Galat key → 401", S("DELETE", "/products/1", headers={"x-admin-key": "galat"}, status=401)),
            T("Sahi key → 204", S("DELETE", "/products/1", headers=ADMIN_H, status=204, empty_body=True)),
            T("Delete ke baad list mein nahi", S("DELETE", "/products/1", headers=ADMIN_H, status=204),
              g("/products?limit=20", ids_ordered=[2, 3, 4, 5, 6, 7, 8])),
            T("Sahi key, product nahi → 404", S("DELETE", "/products/99", headers=ADMIN_H, status=404)),
            T("Bina key, product bhi nahi → pehle 401", S("DELETE", "/products/99", status=401)),
        ],
    },
    {
        "id": "stock",
        "title": "Level 3 · Apna error: out of stock",
        "story": "🛒 Customer cart mein 5 Laptop Stand daalta hai, par stock mein sirf 2 hain. Seedha `HTTPException` ki jagah **apna error** banao jo har jagah ek jaisa JSON jawab de.",
        "task": [
            "`OutOfStockError` exception class banao (product ka naam rakhe)",
            "`@app.exception_handler(OutOfStockError)`: status **409** aur body `{\"error\": \"out_of_stock\", \"product\": \"<naam>\"}`",
            "`POST /cart/add`: `qty` stock se zyada ho to `OutOfStockError` raise karo",
            "Stock mein ho to `{\"added\": <naam>, \"qty\": <qty>}`. Product na mile to 404",
        ],
        "hints": [
            "`class OutOfStockError(Exception):` ke `__init__` mein `self.product = product` rakho.",
            "Handler ka dhancha: `def handler(request: Request, exc: OutOfStockError): return JSONResponse(status_code=409, content={...})`.",
            "Route mein: `if item.qty > product[\"stock\"]: raise OutOfStockError(product[\"name\"])`.",
        ],
        "try_default": 'POST /cart/add {"product_id": 1, "qty": 2}\nPOST /cart/add {"product_id": 4, "qty": 5}\nPOST /cart/add {"product_id": 7, "qty": 1}',
        "starter": code(HEAD, PAGINATION, ADMIN, CART_STARTER),
        "solution": code(HEAD, PAGINATION, ADMIN, CART_SOLUTION),
        "tests": [
            T("Stock hai → added", S("POST", "/cart/add", {"product_id": 1, "qty": 2}, json_equals={"added": "Wireless Mouse", "qty": 2})),
            T("qty > stock → 409 + custom body", S("POST", "/cart/add", {"product_id": 4, "qty": 5}, status=409,
                                                   json_equals={"error": "out_of_stock", "product": "Laptop Stand"})),
            T("stock 0 wala product → 409", S("POST", "/cart/add", {"product_id": 7, "qty": 1}, status=409,
                                               json_equals={"error": "out_of_stock", "product": "Phone Case"})),
            T("Exactly stock jitni qty ok", S("POST", "/cart/add", {"product_id": 4, "qty": 2}, json_subset={"added": "Laptop Stand"})),
            T("Product nahi → 404", S("POST", "/cart/add", {"product_id": 99, "qty": 1}, status=404)),
            T("qty 0 → 422", S("POST", "/cart/add", {"product_id": 1, "qty": 0}, status=422)),
        ],
    },
    {
        "id": "user",
        "title": "Level 4 · Current user dependency 👑",
        "story": "🙋 Har customer ka apna cart hai. Har route mein \"tum kaun ho?\" likhna thaka dega, to ek `get_current_user` dependency banao aur `/me` aur `/cart` dono mein **wahi** lagao.",
        "task": [
            "`get_current_user`: header `x-user` se naam do. Header na ho to **401**",
            "`GET /me` → `{\"user\": <naam>}`",
            "`GET /cart` → `{\"user\": <naam>, \"items\": <us user ke items>}` (`CARTS` dict mein hain, jisko na mile uske liye `[]`)",
            "Dono routes mein **ek hi** dependency use karo",
        ],
        "hints": [
            "`x_user: str | None = Header(default=None)` aur `if not x_user: raise HTTPException(status_code=401, ...)`, `return x_user`.",
            "Route mein: `user: str = Depends(get_current_user)`. `user` mein seedha naam milega.",
            "Cart: `CARTS.get(user, [])`: jo user dict mein nahi hai uske liye khaali list.",
        ],
        "try_default": "GET /me\nGET /me -H x-user:ravi\nGET /cart -H x-user:ravi\nGET /cart -H x-user:meena",
        "starter": code(HEAD, PAGINATION, ADMIN, CART_SOLUTION,
                        "# 🎯 TODO: get_current_user dependency (header x-user, na ho to 401)\n"
                        "#         aur GET /me, GET /cart banao, dono mein wahi dependency lagao"),
        "solution": code(HEAD, PAGINATION, ADMIN, CART_SOLUTION, USER),
        "tests": [
            T("/me bina header → 401", g("/me", status=401)),
            T("/me with user", g("/me", headers={"x-user": "ravi"}, json_equals={"user": "ravi"})),
            T("/cart ravi ka", g("/cart", headers={"x-user": "ravi"}, json_equals={"user": "ravi", "items": ["Wireless Mouse", "USB Cable"]})),
            T("/cart naye user ka khaali", g("/cart", headers={"x-user": "meena"}, json_equals={"user": "meena", "items": []})),
            T("/cart bina header → 401", g("/cart", status=401)),
        ],
    },
]

GROUP = {"exercises": EX, "data": None, "inject": None}
