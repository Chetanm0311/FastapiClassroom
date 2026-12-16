"""Module 02 · GET requests: filter phones by brand, price, location (query params)."""
import json

from .common import S, T, code

PHONES = [
    {"id": 1, "name": "Galaxy M14", "brand": "Samsung", "price": 13999, "location": "Mumbai", "in_stock": True},
    {"id": 2, "name": "Galaxy S23", "brand": "Samsung", "price": 64999, "location": "Delhi", "in_stock": True},
    {"id": 3, "name": "iPhone 13", "brand": "Apple", "price": 52999, "location": "Mumbai", "in_stock": False},
    {"id": 4, "name": "iPhone 15", "brand": "Apple", "price": 79999, "location": "Bengaluru", "in_stock": True},
    {"id": 5, "name": "Redmi Note 13", "brand": "Xiaomi", "price": 15999, "location": "Pune", "in_stock": True},
    {"id": 6, "name": "Redmi 12", "brand": "Xiaomi", "price": 9999, "location": "Delhi", "in_stock": True},
    {"id": 7, "name": "Nord CE 3", "brand": "OnePlus", "price": 24999, "location": "Pune", "in_stock": False},
    {"id": 8, "name": "OnePlus 12", "brand": "OnePlus", "price": 64999, "location": "Bengaluru", "in_stock": True},
    {"id": 9, "name": "Pixel 8", "brand": "Google", "price": 75999, "location": "Mumbai", "in_stock": True},
    {"id": 10, "name": "Galaxy A15", "brand": "Samsung", "price": 16999, "location": "Pune", "in_stock": True},
    {"id": 11, "name": "Poco X6", "brand": "Xiaomi", "price": 19999, "location": "Bengaluru", "in_stock": False},
    {"id": 12, "name": "Moto G34", "brand": "Motorola", "price": 10999, "location": "Delhi", "in_stock": True},
]


def _py(p: dict) -> str:
    return json.dumps(p, ensure_ascii=False).replace(": true", ": True").replace(": false", ": False")


def _header(imports: str = "from fastapi import FastAPI") -> str:
    rows = "\n".join(f"    {_py(p)}," for p in PHONES)
    return f"{imports}\n\napp = FastAPI()\n\n# Data: isko mat badlo 🙂\nPHONES = [\n{rows}\n]"


def _ids(pred=lambda p: True, limit: int | None = None) -> list[int]:
    ids = [p["id"] for p in PHONES if pred(p)]
    return ids[:limit] if limit is not None else ids


def G(path: str, **expect) -> dict:
    return S("GET", path, **expect)


R1 = '''
@app.get("/phones")
def list_phones(brand: str | None = None):
    result = PHONES
    if brand is not None:
        result = [p for p in result if p["brand"].lower() == brand.lower()]
    return result
'''

R2 = '''
@app.get("/phones")
def list_phones(
    brand: str | None = None,
    min_price: float | None = None,
    max_price: float | None = None,
):
    result = PHONES
    if brand is not None:
        result = [p for p in result if p["brand"].lower() == brand.lower()]
    if min_price is not None:
        result = [p for p in result if p["price"] >= min_price]
    if max_price is not None:
        result = [p for p in result if p["price"] <= max_price]
    return result
'''

R3 = '''
@app.get("/phones")
def list_phones(
    brand: str | None = None,
    location: str | None = None,
    min_price: float | None = None,
    max_price: float | None = None,
):
    result = PHONES
    if brand is not None:
        result = [p for p in result if p["brand"].lower() == brand.lower()]
    if location is not None:
        result = [p for p in result if p["location"].lower() == location.lower()]
    if min_price is not None:
        result = [p for p in result if p["price"] >= min_price]
    if max_price is not None:
        result = [p for p in result if p["price"] <= max_price]
    return result
'''

R4 = '''
@app.get("/phones")
def list_phones(
    brand: str | None = None,
    location: str | None = None,
    min_price: float | None = None,
    max_price: float | None = None,
    in_stock: bool | None = None,
    limit: int = Query(10, ge=1),
):
    result = PHONES
    if brand is not None:
        result = [p for p in result if p["brand"].lower() == brand.lower()]
    if location is not None:
        result = [p for p in result if p["location"].lower() == location.lower()]
    if min_price is not None:
        result = [p for p in result if p["price"] >= min_price]
    if max_price is not None:
        result = [p for p in result if p["price"] <= max_price]
    if in_stock is not None:
        result = [p for p in result if p["in_stock"] == in_stock]
    return result[:limit]
'''

STUB1 = '''
# 🎯 TODO: brand query param lo aur sirf us brand ke phones return karo
@app.get("/phones")
def list_phones():
    return PHONES
'''

HEAD = _header()
HEAD4 = _header("from fastapi import FastAPI, Query")


def _todo(solution: str, todo: str) -> str:
    return f"# 🎯 TODO: {todo}\n" + solution.strip("\n")


EX = [
    {
        "id": "brand",
        "title": "Level 1 · Brand se filter",
        "story": "📱 **Mobile Mela!** Customer bolta hai \"Samsung dikhao\", aur dukaan wala poori list thama deta hai. Isko theek karo!",
        "task": [
            "`GET /phones` → saare phones (jaisa abhi hai)",
            "`GET /phones?brand=samsung` → sirf Samsung ke phones",
            "Chhota/bada akshar farak nahi padna chahiye (`Samsung` = `samsung`)",
            "Jis brand ka phone nahi hai, uske liye khaali list `[]`",
        ],
        "hints": [
            "Function ka argument banao: `brand: str | None = None`. URL mein jo path mein nahi hai, wo apne aap query param ban jata hai.",
            "`if brand is not None:` ke andar list ko filter karo: `[p for p in result if ...]`.",
            "Compare karte waqt dono ko `.lower()` karo: `p[\"brand\"].lower() == brand.lower()`.",
        ],
        "try_default": "GET /phones?brand=samsung",
        "starter": code(HEAD, STUB1),
        "solution": code(HEAD, R1),
        "tests": [
            T("Bina filter: saare 12 phones", G("/phones", ids=_ids())),
            T("?brand=Samsung", G("/phones?brand=Samsung", ids=_ids(lambda p: p["brand"] == "Samsung"))),
            T("?brand=samsung (chhota akshar)", G("/phones?brand=samsung", ids=_ids(lambda p: p["brand"] == "Samsung"))),
            T("?brand=xiaomi", G("/phones?brand=xiaomi", ids=_ids(lambda p: p["brand"] == "Xiaomi"))),
            T("?brand=nokia (koi nahi → [])", G("/phones?brand=nokia", ids=[])),
        ],
    },
    {
        "id": "price",
        "title": "Level 2 · Price range",
        "story": "💸 **Budget wala customer:** \"Bhaiya 20,000 se kam mein dikhao!\" Ab price ke filters lagao. Brand wala filter chalta rehna chahiye.",
        "task": [
            "`?max_price=20000` → 20000 ya usse sasta",
            "`?min_price=60000` → 60000 ya usse mehenga",
            "Dono saath: `?min_price=15000&max_price=25000`",
            "`?max_price=abc` → FastAPI khud **422** dega (agar type `float` rakha)",
            "Level 1 ka `brand` filter bhi saath mein chalna chahiye",
        ],
        "hints": [
            "Do naye arguments jodo: `min_price: float | None = None` aur `max_price: float | None = None`.",
            "Har filter alag `if ... is not None:` mein likho. Ek ke baad ek `result` ko chhota karte jao.",
            "`p[\"price\"] >= min_price` aur `p[\"price\"] <= max_price`.",
        ],
        "try_default": "GET /phones?min_price=15000&max_price=25000",
        "starter": code(HEAD, _todo(R1, "min_price aur max_price bhi lagao (float)")),
        "solution": code(HEAD, R2),
        "tests": [
            T("?max_price=20000", G("/phones?max_price=20000", ids=_ids(lambda p: p["price"] <= 20000))),
            T("?min_price=60000", G("/phones?min_price=60000", ids=_ids(lambda p: p["price"] >= 60000))),
            T("?min_price=15000&max_price=25000",
              G("/phones?min_price=15000&max_price=25000", ids=_ids(lambda p: 15000 <= p["price"] <= 25000))),
            T("?max_price=1000 (kuch nahi → [])", G("/phones?max_price=1000", ids=[])),
            T("?max_price=abc → 422", G("/phones?max_price=abc", status=422)),
            T("brand + price saath", G("/phones?brand=samsung&max_price=20000",
                                       ids=_ids(lambda p: p["brand"] == "Samsung" and p["price"] <= 20000))),
        ],
    },
    {
        "id": "location",
        "title": "Level 3 · Shehar (location) se filter",
        "story": "🏙️ **Shehar ka chakkar:** \"Mujhe Pune mein hi chahiye, delivery ka jhanjhat nahi!\" Location filter jodo.",
        "task": [
            "`?location=pune` → sirf Pune ke phones (case-insensitive)",
            "`?location=goa` → `[]`",
            "Brand + location + price teeno saath chalne chahiye",
        ],
        "hints": [
            "Naya argument: `location: str | None = None`.",
            "Bilkul brand filter jaisa: `p[\"location\"].lower() == location.lower()`.",
            "Purane filters mat hatana. Ek hi function mein sab saath rahenge.",
        ],
        "try_default": "GET /phones?brand=samsung&location=pune",
        "starter": code(HEAD, _todo(R2, "location filter jodo")),
        "solution": code(HEAD, R3),
        "tests": [
            T("?location=pune", G("/phones?location=pune", ids=_ids(lambda p: p["location"] == "Pune"))),
            T("?location=MUMBAI (bada akshar)", G("/phones?location=MUMBAI", ids=_ids(lambda p: p["location"] == "Mumbai"))),
            T("?location=goa (kuch nahi → [])", G("/phones?location=goa", ids=[])),
            T("brand + location", G("/phones?brand=apple&location=mumbai",
                                    ids=_ids(lambda p: p["brand"] == "Apple" and p["location"] == "Mumbai"))),
            T("brand + location + max_price", G("/phones?brand=samsung&location=pune&max_price=17000",
                                                ids=_ids(lambda p: p["brand"] == "Samsung" and p["location"] == "Pune" and p["price"] <= 17000))),
        ],
    },
    {
        "id": "boss",
        "title": "Level 4 · Boss level 👑",
        "story": "👑 **Boss level:** Customer bolta hai \"Samsung, 17000 tak, stock mein ho, aur sirf 3 dikhao!\" Ab stock aur limit bhi jodo.",
        "task": [
            "`?in_stock=true` / `?in_stock=false` → stock ke hisaab se (`bool`)",
            "`?limit=3` → sirf pehle 3 phones",
            "Bina `limit` ke default **10** phones aane chahiye (12 mein se pehle 10)",
            "Sab filters saath: brand, location, min/max price, in_stock, limit",
            "⭐ Bonus: `?limit=0` par **422** aana chahiye (`Query(10, ge=1)`)",
        ],
        "hints": [
            "Naye arguments: `in_stock: bool | None = None` aur `limit: int = 10`.",
            "`in_stock` filter: `p[\"in_stock\"] == in_stock`. Dhyan rakho: `False` bhi valid filter hai, to `if in_stock:` nahi, `if in_stock is not None:` likho!",
            "Aakhir mein `return result[:limit]`.",
            "Bonus ke liye: `from fastapi import FastAPI, Query` aur `limit: int = Query(10, ge=1)`.",
        ],
        "try_default": "GET /phones?brand=samsung&max_price=17000&in_stock=true&limit=3",
        "starter": code(HEAD, _todo(R3, "in_stock aur limit jodo (bonus: limit=0 par 422)")),
        "solution": code(HEAD4, R4),
        "tests": [
            T("Default limit: pehle 10 phones", G("/phones", ids=_ids(limit=10))),
            T("?in_stock=true", G("/phones?in_stock=true", ids=_ids(lambda p: p["in_stock"], 10))),
            T("?in_stock=false", G("/phones?in_stock=false", ids=_ids(lambda p: not p["in_stock"]))),
            T("?limit=3", G("/phones?limit=3", ids=_ids(limit=3))),
            T("brand + price + in_stock", G("/phones?brand=samsung&max_price=17000&in_stock=true",
                                            ids=_ids(lambda p: p["brand"] == "Samsung" and p["price"] <= 17000 and p["in_stock"]))),
            T("location + in_stock=false", G("/phones?location=pune&in_stock=false",
                                             ids=_ids(lambda p: p["location"] == "Pune" and not p["in_stock"]))),
            T("⭐ Bonus: ?limit=0 → 422", G("/phones?limit=0", status=422), bonus=True),
        ],
    },
]

GROUP = {"exercises": EX, "data": {"title": "PHONES", "rows": PHONES}, "inject": {"PHONES": PHONES}}
