"""Module 03 · POST / PUT / PATCH / DELETE: product catalogue CRUD (in memory)."""
from .common import S, T, code

HEAD = '''
from fastapi import FastAPI, HTTPException, Response
from pydantic import BaseModel

app = FastAPI()


class ProductIn(BaseModel):
    name: str
    price: float
    stock: int = 0


PRODUCTS: dict[int, dict] = {}   # id -> product
next_id = 1
'''

POST = '''
@app.post("/products", status_code=201)
def create_product(product: ProductIn):
    global next_id
    new_product = {"id": next_id, **product.model_dump()}
    PRODUCTS[next_id] = new_product
    next_id += 1
    return new_product
'''

GET = '''
@app.get("/products")
def list_products():
    return list(PRODUCTS.values())


@app.get("/products/{product_id}")
def get_product(product_id: int):
    if product_id not in PRODUCTS:
        raise HTTPException(status_code=404, detail="Product nahi mila")
    return PRODUCTS[product_id]
'''

PUT = '''
@app.put("/products/{product_id}")
def replace_product(product_id: int, product: ProductIn):
    if product_id not in PRODUCTS:
        raise HTTPException(status_code=404, detail="Product nahi mila")
    PRODUCTS[product_id] = {"id": product_id, **product.model_dump()}
    return PRODUCTS[product_id]
'''

PATCH = '''
class ProductPatch(BaseModel):
    name: str | None = None
    price: float | None = None
    stock: int | None = None


@app.patch("/products/{product_id}")
def update_product(product_id: int, changes: ProductPatch):
    if product_id not in PRODUCTS:
        raise HTTPException(status_code=404, detail="Product nahi mila")
    PRODUCTS[product_id].update(changes.model_dump(exclude_unset=True))
    return PRODUCTS[product_id]
'''

DELETE = '''
@app.delete("/products/{product_id}", status_code=204)
def delete_product(product_id: int):
    if product_id not in PRODUCTS:
        raise HTTPException(status_code=404, detail="Product nahi mila")
    del PRODUCTS[product_id]
    return Response(status_code=204)
'''

STUB_POST = '''
# 🎯 TODO: POST /products: product ko PRODUCTS mein save karo (id = next_id) aur 201 ke saath wapas do
@app.post("/products", status_code=201)
def create_product(product: ProductIn):
    pass
'''

MOUSE = {"name": "Wireless Mouse", "price": 799, "stock": 10}
KEYB = {"name": "Keyboard", "price": 1499, "stock": 5}


def post(body, **expect):
    return S("POST", "/products", body, **expect)


EX = [
    {
        "id": "post",
        "title": "Level 1 · POST: naya product jodo",
        "story": "📦 **Seller dashboard!** Ek seller apna naya product (mouse, keyboard...) catalogue mein daalna chahta hai. Pehle `POST /products` banao.",
        "task": [
            "`POST /products` body: `{\"name\", \"price\", \"stock\"}` → product ko `PRODUCTS` mein save karo",
            "Response **201** hona chahiye, aur usme `id` (1 se shuru, har baar +1) ke saath saari fields",
            "`stock` na bheje to `0` (model mein pehle se default hai)",
            "`price: \"free\"` jaisi galat value par 422 FastAPI khud dega",
        ],
        "hints": [
            "`global next_id` likho, warna Python bolega ki `next_id` local hai.",
            "`new_product = {\"id\": next_id, **product.model_dump()}`: `model_dump()` model ko dict banata hai.",
            "`PRODUCTS[next_id] = new_product`, phir `next_id += 1`, aakhir mein `return new_product`.",
        ],
        "try_default": 'POST /products {"name": "Wireless Mouse", "price": 799, "stock": 10}\nPOST /products {"name": "Keyboard", "price": 1499}',
        "starter": code(HEAD, STUB_POST),
        "solution": code(HEAD, POST),
        "tests": [
            T("POST → 201 + id 1", post(MOUSE, status=201, json_subset={"id": 1, **MOUSE})),
            T("Doosra POST → id 2", post(MOUSE, status=201), post(KEYB, status=201, json_subset={"id": 2, "name": "Keyboard"})),
            T("stock na bheja → default 0", post({"name": "USB Cable", "price": 199}, status=201, json_subset={"stock": 0})),
            T("price 'free' → 422", post({"name": "Mouse", "price": "free"}, status=422)),
        ],
    },
    {
        "id": "get",
        "title": "Level 2 · GET: list aur ek product",
        "story": "🔎 Customer catalogue dekhna chahta hai, aur ek product ka page bhi. Ab `GET` routes jodo (404 ke saath).",
        "task": [
            "`GET /products` → saare products ki list (khaali ho to `[]`)",
            "`GET /products/{product_id}` → ek product",
            "Product na mile to **404**",
        ],
        "hints": [
            "List ke liye: `list(PRODUCTS.values())`.",
            "Ek product ke liye pehle check karo `if product_id not in PRODUCTS:` phir `raise HTTPException(status_code=404, ...)`.",
            "`HTTPException` upar import ho chuka hai.",
        ],
        "try_default": 'POST /products {"name": "Wireless Mouse", "price": 799}\nGET /products\nGET /products/1\nGET /products/99',
        "starter": code(HEAD, POST, "# 🎯 TODO: GET /products (list) aur GET /products/{product_id} (404 ke saath) banao"),
        "solution": code(HEAD, POST, GET),
        "tests": [
            T("Khaali catalogue → []", S("GET", "/products", json_equals=[])),
            T("2 products ke baad list", post(MOUSE, status=201), post(KEYB, status=201), S("GET", "/products", ids=[1, 2])),
            T("GET /products/1", post(MOUSE, status=201), S("GET", "/products/1", json_subset={"id": 1, "name": "Wireless Mouse"})),
            T("GET /products/99 → 404", S("GET", "/products/99", status=404)),
        ],
    },
    {
        "id": "put",
        "title": "Level 3 · PUT: poora product badlo",
        "story": "✏️ Seller ne Wireless Mouse ko Gaming Mouse bana diya: naam, price aur stock sab naya. Poora product replace karne ke liye `PUT` lagta hai.",
        "task": [
            "`PUT /products/{product_id}` body `ProductIn` jaisi → poora product replace karo, `id` wahi rahe",
            "Response mein naya product aaye (200)",
            "Product na mile to **404**",
        ],
        "hints": [
            "Pehle 404 check, phir `PRODUCTS[product_id] = {\"id\": product_id, **product.model_dump()}`.",
            "Function mein do cheezein aati hain: `product_id: int` (path se) aur `product: ProductIn` (body se).",
        ],
        "try_default": 'POST /products {"name": "Wireless Mouse", "price": 799, "stock": 10}\nPUT /products/1 {"name": "Gaming Mouse", "price": 1299, "stock": 5}\nGET /products/1',
        "starter": code(HEAD, POST, GET, "# 🎯 TODO: PUT /products/{product_id}: poora product replace karo (404 agar na mile)"),
        "solution": code(HEAD, POST, GET, PUT),
        "tests": [
            T("PUT → naya product", post(MOUSE, status=201),
              S("PUT", "/products/1", {"name": "Gaming Mouse", "price": 1299, "stock": 5},
                json_subset={"id": 1, "name": "Gaming Mouse", "price": 1299, "stock": 5})),
            T("PUT ke baad GET mein bhi naya dikhe", post(MOUSE, status=201),
              S("PUT", "/products/1", {"name": "Gaming Mouse", "price": 1299, "stock": 5}),
              S("GET", "/products/1", json_subset={"name": "Gaming Mouse", "price": 1299})),
            T("PUT /products/99 → 404", S("PUT", "/products/99", {"name": "X", "price": 1}, status=404)),
            T("PUT mein price nahi → 422", post(MOUSE, status=201), S("PUT", "/products/1", {"name": "Only name"}, status=422)),
        ],
    },
    {
        "id": "patch",
        "title": "Level 4 · PATCH: sirf price badlo",
        "story": "🏷️ **Diwali sale!** Seller ko sirf price kam karna hai, naam aur stock waise hi rehne chahiye. Isiliye `PATCH`: sirf wahi badlo jo bheja.",
        "task": [
            "`ProductPatch` model banao: `name`, `price`, `stock` teeno **optional** (`None` default)",
            "`PATCH /products/{product_id}`: sirf bheji hui fields update ho",
            "Product na mile to **404**",
        ],
        "hints": [
            "`class ProductPatch(BaseModel):` mein `name: str | None = None`, aur aise hi baaki.",
            "Magic line: `changes.model_dump(exclude_unset=True)`: sirf wahi fields deta hai jo client ne bheji.",
            "`PRODUCTS[product_id].update(...)` se dict mein sirf wo keys badlengi.",
        ],
        "try_default": 'POST /products {"name": "Wireless Mouse", "price": 799, "stock": 10}\nPATCH /products/1 {"price": 699}\nGET /products/1',
        "starter": code(HEAD, POST, GET, PUT,
                        "# 🎯 TODO 1: ProductPatch model banao (name, price, stock: teeno optional)\n"
                        "# 🎯 TODO 2: PATCH /products/{product_id}: sirf bheji hui fields badlo (404 agar na mile)"),
        "solution": code(HEAD, POST, GET, PUT, PATCH),
        "tests": [
            T("Sirf price badla", post(MOUSE, status=201),
              S("PATCH", "/products/1", {"price": 699}, json_equals={"id": 1, "name": "Wireless Mouse", "price": 699, "stock": 10})),
            T("Sirf stock badla", post(MOUSE, status=201),
              S("PATCH", "/products/1", {"stock": 0}, json_equals={"id": 1, "name": "Wireless Mouse", "price": 799, "stock": 0})),
            T("PATCH ke baad GET mein dikhe", post(MOUSE, status=201), S("PATCH", "/products/1", {"name": "Mouse Pro"}),
              S("GET", "/products/1", json_subset={"name": "Mouse Pro", "price": 799})),
            T("PATCH /products/99 → 404", S("PATCH", "/products/99", {"price": 1}, status=404)),
            T("Khaali body {} → kuch nahi badla", post(MOUSE, status=201), S("PATCH", "/products/1", {}, json_subset=MOUSE)),
        ],
    },
    {
        "id": "delete",
        "title": "Level 5 · DELETE: product hatao",
        "story": "🗑️ Product discontinue ho gaya. Seller usse catalogue se hatana chahta hai. `DELETE` ka kaam: hatao aur chup raho (204).",
        "task": [
            "`DELETE /products/{product_id}` → product hatao, status **204** (body khaali)",
            "Hatane ke baad `GET /products/{id}` **404** de",
            "Jo product hai hi nahi, uspar **404**",
        ],
        "hints": [
            "Decorator mein `status_code=204` do.",
            "`del PRODUCTS[product_id]` se dict se entry hat jati hai.",
            "204 mein body nahi hoti: `return Response(status_code=204)`.",
        ],
        "try_default": 'POST /products {"name": "Wireless Mouse", "price": 799}\nDELETE /products/1\nGET /products/1',
        "starter": code(HEAD, POST, GET, PUT, PATCH, "# 🎯 TODO: DELETE /products/{product_id}: 204 do, product hatao (404 agar na mile)"),
        "solution": code(HEAD, POST, GET, PUT, PATCH, DELETE),
        "tests": [
            T("DELETE → 204 aur body khaali", post(MOUSE, status=201), S("DELETE", "/products/1", status=204, empty_body=True)),
            T("Delete ke baad GET → 404", post(MOUSE, status=201), S("DELETE", "/products/1", status=204), S("GET", "/products/1", status=404)),
            T("Delete ke baad list khaali", post(MOUSE, status=201), S("DELETE", "/products/1", status=204), S("GET", "/products", json_equals=[])),
            T("DELETE /products/99 → 404", S("DELETE", "/products/99", status=404)),
            T("Ek hata, doosra bacha", post(MOUSE, status=201), post(KEYB, status=201),
              S("DELETE", "/products/1", status=204), S("GET", "/products", ids=[2])),
        ],
    },
]

GROUP = {"exercises": EX, "data": None, "inject": None}
