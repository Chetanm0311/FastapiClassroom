"""Module 05 · Database: products table with SQLAlchemy + SQLite."""
from .common import S, T, code

HEAD = '''
from fastapi import Depends, FastAPI, HTTPException
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import String, create_engine, select
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column, sessionmaker

engine = create_engine("sqlite:///./shop.db", connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine, autoflush=False)


class Base(DeclarativeBase):
    pass


class ProductCreate(BaseModel):
    name: str = Field(min_length=2, max_length=60)
    price: float = Field(gt=0)
    category: str = "general"


class ProductOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    price: float
    category: str


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


app = FastAPI()
'''

MODEL = '''
class ProductDB(Base):
    __tablename__ = "products"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(60), unique=True)
    price: Mapped[float]
    category: Mapped[str] = mapped_column(String(30), default="general")


Base.metadata.create_all(engine)
'''

POST = '''
@app.post("/products", response_model=ProductOut, status_code=201)
def create_product(data: ProductCreate, db: Session = Depends(get_db)):
    if db.scalar(select(ProductDB).where(ProductDB.name == data.name)):
        raise HTTPException(status_code=409, detail="Product pehle se hai")
    product = ProductDB(**data.model_dump())
    db.add(product)
    db.commit()
    db.refresh(product)
    return product
'''

LIST_PLAIN = '''
@app.get("/products", response_model=list[ProductOut])
def list_products(db: Session = Depends(get_db)):
    return db.scalars(select(ProductDB)).all()
'''

GET_ONE = '''
@app.get("/products/{product_id}", response_model=ProductOut)
def get_product(product_id: int, db: Session = Depends(get_db)):
    product = db.get(ProductDB, product_id)
    if product is None:
        raise HTTPException(status_code=404, detail="Product nahi mila")
    return product
'''

PUT = '''
@app.put("/products/{product_id}", response_model=ProductOut)
def update_product(product_id: int, data: ProductCreate, db: Session = Depends(get_db)):
    product = db.get(ProductDB, product_id)
    if product is None:
        raise HTTPException(status_code=404, detail="Product nahi mila")
    product.name = data.name
    product.price = data.price
    product.category = data.category
    db.commit()
    db.refresh(product)
    return product
'''

DELETE = '''
@app.delete("/products/{product_id}", status_code=204)
def delete_product(product_id: int, db: Session = Depends(get_db)):
    product = db.get(ProductDB, product_id)
    if product is None:
        raise HTTPException(status_code=404, detail="Product nahi mila")
    db.delete(product)
    db.commit()
'''

LIST_FILTER = '''
@app.get("/products", response_model=list[ProductOut])
def list_products(
    category: str | None = None,
    max_price: float | None = None,
    db: Session = Depends(get_db),
):
    query = select(ProductDB)
    if category is not None:
        query = query.where(ProductDB.category == category)
    if max_price is not None:
        query = query.where(ProductDB.price <= max_price)
    return db.scalars(query).all()
'''

TODO_L1 = '''
# 🎯 TODO 1: ProductDB table banao (id primary key, name unique, price, category)
# 🎯 TODO 2: Base.metadata.create_all(engine) chalao (table bana do)
# 🎯 TODO 3: POST /products: db mein save karo (add → commit → refresh) aur 201 do
#            Bonus ⭐: same name dobara aaye to 409
@app.post("/products", response_model=ProductOut, status_code=201)
def create_product(data: ProductCreate, db: Session = Depends(get_db)):
    pass
'''

MOUSE = {"name": "Wireless Mouse", "price": 799, "category": "electronics"}
KEYB = {"name": "Keyboard", "price": 1499, "category": "electronics"}
TSHIRT = {"name": "Cotton T-Shirt", "price": 499, "category": "fashion"}
RICE = {"name": "Basmati Rice 1kg", "price": 120, "category": "grocery"}


def post(body, **expect):
    return S("POST", "/products", body, **expect)


SEED = [post(MOUSE, status=201), post(KEYB, status=201), post(TSHIRT, status=201), post(RICE, status=201)]

EX = [
    {
        "id": "create",
        "title": "Level 1 · Table banao + POST se save karo",
        "story": "🗄️ **Notebook milne wali hai!** Ab tak products Python list mein the aur server restart par ud jaate the. Ab unhe SQLite database ki `products` table mein save karo.",
        "task": [
            "`ProductDB` table banao: `id` (primary key), `name` (unique), `price`, `category`",
            "`Base.metadata.create_all(engine)` se table banao",
            "`POST /products`: save karo (`add` → `commit` → `refresh`) aur **201** do, response mein `id` aaye",
            "⭐ Bonus: same `name` dobara aaye to **409**",
        ],
        "hints": [
            "Model ka dhancha: `class ProductDB(Base):` + `__tablename__ = \"products\"` + `id: Mapped[int] = mapped_column(primary_key=True)`.",
            "`name: Mapped[str] = mapped_column(String(60), unique=True)`; `price: Mapped[float]`; `category: Mapped[str]`.",
            "Route mein: `product = ProductDB(**data.model_dump())`, `db.add(product)`, `db.commit()`, `db.refresh(product)`, `return product`.",
            "Duplicate check: `db.scalar(select(ProductDB).where(ProductDB.name == data.name))` kuch de to 409 raise karo.",
        ],
        "try_default": 'POST /products {"name": "Wireless Mouse", "price": 799, "category": "electronics"}\nPOST /products {"name": "Keyboard", "price": 1499}',
        "starter": code(HEAD, TODO_L1),
        "solution": code(HEAD, MODEL, POST),
        "tests": [
            T("POST → 201 + id 1", post(MOUSE, status=201, json_equals={"id": 1, **MOUSE})),
            T("Doosra product → id 2", post(MOUSE, status=201), post(KEYB, status=201, json_subset={"id": 2})),
            T("category na bheji → 'general'", post({"name": "USB Cable", "price": 199}, status=201, json_subset={"category": "general"})),
            T("price -1 → 422 (free)", post({"name": "Mouse", "price": -1}, status=422)),
            T("⭐ Bonus: same naam dobara → 409", post(MOUSE, status=201), post(MOUSE, status=409), bonus=True),
        ],
    },
    {
        "id": "read",
        "title": "Level 2 · GET: database se padho",
        "story": "📖 Customer catalogue dekhta hai. Ab data seedha database se aana chahiye: list aur ek product, aur 404 jab na mile.",
        "task": [
            "`GET /products` → saare products (khaali ho to `[]`)",
            "`GET /products/{product_id}` → ek product (`db.get`)",
            "Na mile to **404**",
        ],
        "hints": [
            "List: `db.scalars(select(ProductDB)).all()`.",
            "Ek: `product = db.get(ProductDB, product_id)`; `if product is None:` to 404.",
            "`response_model=list[ProductOut]` list ke liye, `response_model=ProductOut` ek ke liye.",
        ],
        "try_default": 'POST /products {"name": "Wireless Mouse", "price": 799}\nGET /products\nGET /products/1\nGET /products/99',
        "starter": code(HEAD, MODEL, POST, "# 🎯 TODO: GET /products (saari list) aur GET /products/{product_id} (404 ke saath) banao"),
        "solution": code(HEAD, MODEL, POST, LIST_PLAIN, GET_ONE),
        "tests": [
            T("Khaali table → []", S("GET", "/products", json_equals=[])),
            T("2 save kiye → list mein 2", post(MOUSE, status=201), post(KEYB, status=201), S("GET", "/products", ids=[1, 2])),
            T("GET /products/1", post(MOUSE, status=201), S("GET", "/products/1", json_equals={"id": 1, **MOUSE})),
            T("GET /products/99 → 404", S("GET", "/products/99", status=404)),
        ],
    },
    {
        "id": "update",
        "title": "Level 3 · PUT: database mein update",
        "story": "✏️ Seller ne Wireless Mouse ka price badal diya. Ab database ki row update karo (aur `commit` mat bhoolna!).",
        "task": [
            "`PUT /products/{product_id}` body `ProductCreate` → row ke `name`, `price`, `category` badlo",
            "`commit` + `refresh` karke naya product wapas do",
            "Na mile to **404**",
        ],
        "hints": [
            "Pehle `db.get(ProductDB, product_id)`, `None` ho to 404.",
            "Attributes badlo: `product.price = data.price` (aur name, category).",
            "`db.commit()` ke bina badlaav save nahi hota!",
        ],
        "try_default": 'POST /products {"name": "Wireless Mouse", "price": 799}\nPUT /products/1 {"name": "Wireless Mouse", "price": 699, "category": "electronics"}\nGET /products/1',
        "starter": code(HEAD, MODEL, POST, LIST_PLAIN, GET_ONE, "# 🎯 TODO: PUT /products/{product_id}: row update karo (404 agar na mile)"),
        "solution": code(HEAD, MODEL, POST, LIST_PLAIN, GET_ONE, PUT),
        "tests": [
            T("PUT → naya data", post(MOUSE, status=201),
              S("PUT", "/products/1", {"name": "Gaming Mouse", "price": 1299, "category": "electronics"},
                json_equals={"id": 1, "name": "Gaming Mouse", "price": 1299, "category": "electronics"})),
            T("PUT ke baad GET mein bhi naya (commit hua)", post(MOUSE, status=201),
              S("PUT", "/products/1", {"name": "Gaming Mouse", "price": 1299}), S("GET", "/products/1", json_subset={"name": "Gaming Mouse", "price": 1299})),
            T("PUT /products/99 → 404", S("PUT", "/products/99", {"name": "Nothing", "price": 1}, status=404)),
        ],
    },
    {
        "id": "delete",
        "title": "Level 4 · DELETE: row hatao",
        "story": "🗑️ Ek product discontinue ho gaya. Database se uski row hatao.",
        "task": [
            "`DELETE /products/{product_id}` → **204**, row database se hat jaye",
            "Hatane ke baad `GET /products/{id}` → **404**",
            "Jo hai hi nahi uspar **404**",
        ],
        "hints": [
            "`db.get(...)` se row lo, `None` ho to 404.",
            "`db.delete(product)` aur phir `db.commit()`.",
            "204 mein kuch return karne ki zaroorat nahi.",
        ],
        "try_default": 'POST /products {"name": "Wireless Mouse", "price": 799}\nDELETE /products/1\nGET /products/1',
        "starter": code(HEAD, MODEL, POST, LIST_PLAIN, GET_ONE, PUT, "# 🎯 TODO: DELETE /products/{product_id}: 204 do, row hatao (404 agar na mile)"),
        "solution": code(HEAD, MODEL, POST, LIST_PLAIN, GET_ONE, PUT, DELETE),
        "tests": [
            T("DELETE → 204", post(MOUSE, status=201), S("DELETE", "/products/1", status=204, empty_body=True)),
            T("Delete ke baad GET → 404", post(MOUSE, status=201), S("DELETE", "/products/1", status=204), S("GET", "/products/1", status=404)),
            T("Ek hata, doosra bacha", post(MOUSE, status=201), post(KEYB, status=201), S("DELETE", "/products/1", status=204), S("GET", "/products", ids=[2])),
            T("DELETE /products/99 → 404", S("DELETE", "/products/99", status=404)),
        ],
    },
    {
        "id": "search",
        "title": "Level 5 · Search: database mein filter 👑",
        "story": "🔍 Ab module 02 ke query params database ke saath milenge! Customer bolta hai \"electronics dikhao, 1000 se kam\". Filter Python list mein nahi, **SQL `where`** mein lagao.",
        "task": [
            "`GET /products?category=electronics` → sirf us category ke products",
            "`GET /products?max_price=500` → 500 ya usse sasta",
            "Dono saath chal sakein. Koi nahi mile to `[]`",
            "Bina filter ke saare products",
        ],
        "hints": [
            "`query = select(ProductDB)` banao aur phir ek ke baad ek `query = query.where(...)` lagao.",
            "`if category is not None: query = query.where(ProductDB.category == category)`.",
            "`ProductDB.price <= max_price`. Aakhir mein `return db.scalars(query).all()`.",
            "Upar wale `GET /products` ko hi badlo (do routes ek hi path par mat banao).",
        ],
        "try_default": 'POST /products {"name": "Wireless Mouse", "price": 799, "category": "electronics"}\nPOST /products {"name": "Cotton T-Shirt", "price": 499, "category": "fashion"}\nGET /products?category=fashion\nGET /products?max_price=600',
        "starter": code(HEAD, MODEL, POST, LIST_PLAIN, GET_ONE, PUT, DELETE,
                        "# 🎯 TODO: upar wale GET /products ko badlo: category aur max_price query params, filter SQL where se"),
        "solution": code(HEAD, MODEL, POST, LIST_FILTER, GET_ONE, PUT, DELETE),
        "tests": [
            T("Bina filter: saare 4", *SEED, S("GET", "/products", ids=[1, 2, 3, 4])),
            T("?category=electronics", *SEED, S("GET", "/products?category=electronics", ids=[1, 2])),
            T("?max_price=500", *SEED, S("GET", "/products?max_price=500", ids=[3, 4])),
            T("category + max_price", *SEED, S("GET", "/products?category=electronics&max_price=1000", ids=[1])),
            T("?category=toys → []", *SEED, S("GET", "/products?category=toys", ids=[])),
            T("?max_price=abc → 422", S("GET", "/products?max_price=abc", status=422)),
        ],
    },
]

GROUP = {"exercises": EX, "data": None, "inject": None}
