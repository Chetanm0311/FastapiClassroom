"""Module 04 · Pydantic: validate products, users and orders for an online store."""
from .common import S, T, code

H_BASE = "from fastapi import FastAPI\nfrom pydantic import BaseModel, Field\n\napp = FastAPI()"
H_VALID = "from typing import Literal\n\nfrom fastapi import FastAPI\nfrom pydantic import BaseModel, Field, field_validator\n\napp = FastAPI()"
H_EMAIL = "from fastapi import FastAPI\nfrom pydantic import BaseModel, EmailStr, Field\n\napp = FastAPI()"

ROUTE_PRODUCT = '''
@app.post("/products", status_code=201)
def add_product(product: ProductIn):
    return product
'''

# ---------------- level 1 ----------------
PRODUCT_PLAIN = '''
# 🎯 TODO: Field(...) se rules lagao:
#   name  → kam se kam 2 akshar (max 60)
#   price → 0 se bada (gt=0)
#   stock → 0 ya zyada (ge=0), default 0
class ProductIn(BaseModel):
    name: str
    price: float
    stock: int = 0
'''

PRODUCT_RULES = '''
class ProductIn(BaseModel):
    name: str = Field(min_length=2, max_length=60)
    price: float = Field(gt=0)
    stock: int = Field(default=0, ge=0)
'''

# ---------------- level 2 ----------------
PRODUCT_RULES_NO_CAT = PRODUCT_RULES

PRODUCT_FULL = '''
class ProductIn(BaseModel):
    name: str = Field(min_length=2, max_length=60)
    price: float = Field(gt=0)
    stock: int = Field(default=0, ge=0)
    category: Literal["electronics", "fashion", "grocery"]

    @field_validator("name")
    @classmethod
    def clean_name(cls, v: str) -> str:
        if v.strip().lower() == "free":
            raise ValueError("'free' naam allowed nahi")
        return v.strip().title()
'''

TODO_L2 = '''
# 🎯 TODO 1: category jodo: sirf "electronics", "fashion" ya "grocery" (Literal)
# 🎯 TODO 2: name ke liye @field_validator: "free" naam par ValueError, warna naam .strip().title() karke do
'''

# ---------------- level 3 ----------------
USER_IN = '''
class UserIn(BaseModel):
    name: str = Field(min_length=2)
    email: EmailStr
    password: str = Field(min_length=6)
'''

USER_STARTER = USER_IN + '''

# 🎯 TODO: UserOut model banao (id, name, email: password NAHI) aur route mein response_model=UserOut lagao
@app.post("/users", status_code=201)
def register(user: UserIn):
    return {"id": 1, **user.model_dump()}
'''

USER_SOLUTION = USER_IN + '''

class UserOut(BaseModel):
    id: int
    name: str
    email: EmailStr


@app.post("/users", response_model=UserOut, status_code=201)
def register(user: UserIn):
    return {"id": 1, **user.model_dump()}
'''

# ---------------- level 4 ----------------
ORDER_COMMON = '''
class Address(BaseModel):
    street: str
    city: str


class Item(BaseModel):
    name: str
    price: float = Field(gt=0)
    qty: int = Field(default=1, ge=1, le=10)
'''

ORDER_ROUTE = '''
@app.post("/orders", status_code=201)
def place_order(order: OrderIn):
    return {
        "customer": order.customer,
        "city": order.address.city,
        "total_items": sum(i.qty for i in order.items),
        "total_price": sum(i.price * i.qty for i in order.items),
    }
'''

ORDER_STARTER = ORDER_COMMON + '''

# 🎯 TODO: OrderIn model poora karo:
#   customer → kam se kam 2 akshar
#   address  → Address (model ke andar model)
#   items    → Item ki list, kam se kam 1 item (Field(min_length=1))
class OrderIn(BaseModel):
    customer: str

''' + ORDER_ROUTE

ORDER_SOLUTION = ORDER_COMMON + '''

class OrderIn(BaseModel):
    customer: str = Field(min_length=2)
    address: Address
    items: list[Item] = Field(min_length=1)

''' + ORDER_ROUTE

MOUSE_ITEM = {"name": "Mouse", "price": 799, "qty": 2}
CABLE_ITEM = {"name": "Cable", "price": 199, "qty": 1}
ADDR = {"street": "MG Road", "city": "Pune"}


def order(body, **expect):
    return S("POST", "/orders", body, **expect)


def product(body, **expect):
    return S("POST", "/products", body, **expect)


GOOD = {"name": "Wireless Mouse", "price": 799, "stock": 10}
GOOD_CAT = {**GOOD, "category": "electronics"}

EX = [
    {
        "id": "rules",
        "title": "Level 1 · Product ke rules (Field)",
        "story": "💂 **Guard ki bhartee!** Seller kuch bhi bhej deta hai: price `-5`, naam `\"A\"`, stock `-100`... Pydantic guard ko rules do taaki galat product andar hi na aaye.",
        "task": [
            "`name`: kam se kam 2 aur zyada se zyada 60 akshar",
            "`price`: 0 se **bada** (`gt=0`)",
            "`stock`: 0 ya zyada (`ge=0`), na bheje to `0`",
            "Galat data par FastAPI khud **422** dega",
        ],
        "hints": [
            "Field ka syntax: `name: str = Field(min_length=2, max_length=60)`.",
            "`gt` = greater than, `ge` = greater than or equal. `price: float = Field(gt=0)`.",
            "Default ke saath: `stock: int = Field(default=0, ge=0)`.",
        ],
        "try_default": 'POST /products {"name": "Wireless Mouse", "price": 799}\nPOST /products {"name": "A", "price": -5}',
        "starter": code(H_BASE, PRODUCT_PLAIN, ROUTE_PRODUCT),
        "solution": code(H_BASE, PRODUCT_RULES, ROUTE_PRODUCT),
        "tests": [
            T("Sahi product → 201", product(GOOD, status=201, json_subset=GOOD)),
            T("stock na bheja → default 0", product({"name": "USB Cable", "price": 199}, status=201, json_subset={"stock": 0})),
            T("price 0 → 422", product({"name": "Mouse", "price": 0}, status=422)),
            T("price -5 → 422", product({"name": "Mouse", "price": -5}, status=422)),
            T("naam 1 akshar → 422", product({"name": "A", "price": 10}, status=422)),
            T("stock -1 → 422", product({"name": "Mouse", "price": 10, "stock": -1}, status=422)),
            T("price 'free' → 422", product({"name": "Mouse", "price": "free"}, status=422)),
        ],
    },
    {
        "id": "validator",
        "title": "Level 2 · Category (Literal) + apna validator",
        "story": "🏷️ Seller ne category mein `toys` bhej diya, aur naam `\"free\"` rakh diya. DesiKart sirf 3 categories bechti hai, aur `free` naam allowed nahi. Naam ko sundar bhi banao (Title Case).",
        "task": [
            "`category`: sirf `electronics`, `fashion` ya `grocery` (`Literal`). Bahar ki value par 422",
            "`name` ka `@field_validator`: naam `free` ho to `ValueError`; warna `strip().title()` karke wapas do",
            "Input `\"wireless mouse\"` → response mein `\"Wireless Mouse\"`",
            "Level 1 ke rules chalte rahne chahiye",
        ],
        "hints": [
            "`category: Literal[\"electronics\", \"fashion\", \"grocery\"]` (upar `Literal` import hai).",
            "Validator ka dhancha: `@field_validator(\"name\")` + `@classmethod` + `def clean_name(cls, v): ...`.",
            "Galat naam par `raise ValueError(\"...\")`. Pydantic use 422 bana deta hai.",
            "Sahi naam par `return v.strip().title()`.",
        ],
        "try_default": 'POST /products {"name": "wireless mouse", "price": 799, "category": "electronics"}\nPOST /products {"name": "Toy Car", "price": 99, "category": "toys"}',
        "starter": code(H_VALID, TODO_L2, PRODUCT_RULES_NO_CAT, ROUTE_PRODUCT),
        "solution": code(H_VALID, PRODUCT_FULL, ROUTE_PRODUCT),
        "tests": [
            T("Sahi category → 201", product(GOOD_CAT, status=201, json_subset={"category": "electronics"})),
            T("category 'toys' → 422", product({**GOOD, "category": "toys"}, status=422)),
            T("category nahi bheji → 422", product(GOOD, status=422)),
            T("Naam Title Case ho jaye", product({**GOOD_CAT, "name": "  wireless mouse "}, status=201, json_subset={"name": "Wireless Mouse"})),
            T("naam 'free' → 422", product({**GOOD_CAT, "name": "free"}, status=422)),
            T("naam 'FREE' bhi 422", product({**GOOD_CAT, "name": "FREE"}, status=422)),
            T("Level 1 rule: price -5 → 422", product({**GOOD_CAT, "price": -5}, status=422)),
        ],
    },
    {
        "id": "user",
        "title": "Level 3 · User register: password chhupao",
        "story": "🔐 Customer register hota hai (naam, email, password). Response mein password **wapas nahi** jana chahiye! Input model aur output model alag rakho.",
        "task": [
            "`UserOut` model banao: `id`, `name`, `email` (password **nahi**)",
            "Route mein `response_model=UserOut` lagao",
            "Galat email ya 6 se chhota password → 422 (`UserIn` mein pehle se hai)",
        ],
        "hints": [
            "Naya class: `class UserOut(BaseModel):` mein `id: int`, `name: str`, `email: EmailStr`.",
            "Decorator mein: `@app.post(\"/users\", response_model=UserOut, status_code=201)`.",
            "Route abhi bhi dict return karta hai jisme password hai. `response_model` bahar nikalte waqt use chhaan deta hai.",
        ],
        "try_default": 'POST /users {"name": "Ravi", "email": "ravi@example.com", "password": "secret123"}',
        "starter": code(H_EMAIL, USER_STARTER),
        "solution": code(H_EMAIL, USER_SOLUTION),
        "tests": [
            T("Response mein id, name, email", S("POST", "/users", {"name": "Ravi", "email": "ravi@example.com", "password": "secret123"},
                                                 status=201, json_subset={"id": 1, "name": "Ravi", "email": "ravi@example.com"})),
            T("Password response mein NAHI", S("POST", "/users", {"name": "Ravi", "email": "ravi@example.com", "password": "secret123"},
                                               status=201, absent_keys=["password"])),
            T("Galat email → 422", S("POST", "/users", {"name": "Ravi", "email": "not-an-email", "password": "secret123"}, status=422)),
            T("Chhota password → 422", S("POST", "/users", {"name": "Ravi", "email": "ravi@example.com", "password": "123"}, status=422)),
        ],
    },
    {
        "id": "nested",
        "title": "Level 4 · Order: model ke andar model",
        "story": "🛍️ Customer ek order daalta hai: apna naam, address aur kai items. Ye **nested** data hai: address ek chhota model, items ki list.",
        "task": [
            "`OrderIn`: `customer` (min 2 akshar), `address` (`Address` model), `items` (`Item` ki list, kam se kam **1**)",
            "`Address` aur `Item` model aur route pehle se likhe hain, bas `OrderIn` poora karo",
            "Item ka `qty` 1 se 10 ke beech; na bheje to 1",
            "Items khaali list ho to **422**",
        ],
        "hints": [
            "Model ke andar model: `address: Address`.",
            "List: `items: list[Item]`. Kam se kam 1: `Field(min_length=1)`.",
            "`customer: str = Field(min_length=2)`.",
        ],
        "try_default": 'POST /orders {"customer": "Ravi", "address": {"street": "MG Road", "city": "Pune"}, "items": [{"name": "Mouse", "price": 799, "qty": 2}, {"name": "Cable", "price": 199}]}',
        "starter": code(H_BASE, ORDER_STARTER),
        "solution": code(H_BASE, ORDER_SOLUTION),
        "tests": [
            T("Sahi order → total_items, total_price", order({"customer": "Ravi", "address": ADDR, "items": [MOUSE_ITEM, CABLE_ITEM]},
                                                           status=201, json_equals={"customer": "Ravi", "city": "Pune", "total_items": 3, "total_price": 1797})),
            T("qty na bheja → 1 maana jaye", order({"customer": "Ravi", "address": ADDR, "items": [{"name": "Cable", "price": 199}]},
                                                  status=201, json_subset={"total_items": 1, "total_price": 199})),
            T("items khaali → 422", order({"customer": "Ravi", "address": ADDR, "items": []}, status=422)),
            T("qty 0 → 422", order({"customer": "Ravi", "address": ADDR, "items": [{"name": "Cable", "price": 199, "qty": 0}]}, status=422)),
            T("address mein city nahi → 422", order({"customer": "Ravi", "address": {"street": "MG Road"}, "items": [CABLE_ITEM]}, status=422)),
            T("customer 1 akshar → 422", order({"customer": "R", "address": ADDR, "items": [CABLE_ITEM]}, status=422)),
        ],
    },
]

GROUP = {"exercises": EX, "data": None, "inject": None}
