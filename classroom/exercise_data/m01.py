"""Module 01 · Hello FastAPI: first routes for an online store (DesiKart)."""
from .common import S, T, code

HEAD = "from fastapi import FastAPI\n\napp = FastAPI()"

HOME = '''
@app.get("/")
def home():
    return {"message": "Welcome to DesiKart"}
'''

ABOUT = '''
@app.get("/about")
def about():
    return {
        "name": "DesiKart",
        "free_delivery_above": 499,
        "categories": ["electronics", "fashion", "grocery"],
    }
'''

DEALS = '''
@app.get("/deals")
def deals():
    return [
        {"title": "Wireless Mouse", "discount": 20},
        {"title": "Keyboard", "discount": 15},
        {"title": "USB Cable", "discount": 30},
    ]


@app.get("/health")
def health():
    return {"status": "ok"}
'''

STUB_HOME = '''
# 🎯 TODO: GET / par {"message": "Welcome to DesiKart"} return karo
@app.get("/")
def home():
    pass
'''

STUB_ABOUT = '''
# 🎯 TODO: /about route banao. Dict mein "name": "DesiKart" aur "free_delivery_above": 499 hona chahiye.
@app.get("/about")
def about():
    pass
'''

STUB_DEALS = '''
# 🎯 TODO 1: GET /deals: list of dicts, har ek mein "title" aur "discount" (kam se kam 3 deals)
# 🎯 TODO 2: GET /health: {"status": "ok"}
@app.get("/deals")
def deals():
    pass
'''

EX = [
    {
        "id": "home",
        "title": "Level 1 · Dukaan ka darwaza",
        "story": "🛒 **DesiKart** khul rahi hai! Pehla customer aaya aur bola \"Namaste\". Home page (`/`) par swagat ka message dikhao.",
        "task": [
            "`GET /` → `{\"message\": \"Welcome to DesiKart\"}` return karo",
            "Jo route nahi bana (jaise `/nahi-hai`), uspar FastAPI khud 404 dega",
        ],
        "hints": [
            "`@app.get(\"/\")` board hai. Uske neeche wala function jawab deta hai.",
            "`pass` ki jagah `return {...}` likho. Dict ko FastAPI khud JSON bana deta hai.",
            "Spelling bilkul same rakho: `Welcome to DesiKart`.",
        ],
        "try_default": "GET /",
        "starter": code(HEAD, STUB_HOME),
        "solution": code(HEAD, HOME),
        "tests": [
            T("GET / → welcome message", S("GET", "/", json_equals={"message": "Welcome to DesiKart"})),
            T("GET /nahi-hai → 404 (free)", S("GET", "/nahi-hai", status=404)),
        ],
    },
    {
        "id": "about",
        "title": "Level 2 · About page",
        "story": "ℹ️ Customer ne pucha \"Aap kaun ho aur free delivery kab milti hai?\" Ek `/about` route banao jo dukaan ki jaankari de.",
        "task": [
            "`GET /about` → dict jisme `name` = `DesiKart` aur `free_delivery_above` = `499` ho",
            "Chaho to `categories` ki list bhi daalo",
            "Home route (`/`) bhi chalta rehna chahiye",
        ],
        "hints": [
            "Naya decorator + function: `@app.get(\"/about\")` aur `def about():`.",
            "Number ko quotes mein mat likho: `499`, `\"499\"` nahi.",
        ],
        "try_default": "GET /about",
        "starter": code(HEAD, HOME, STUB_ABOUT),
        "solution": code(HEAD, HOME, ABOUT),
        "tests": [
            T("GET /about → name aur free delivery", S("GET", "/about", json_subset={"name": "DesiKart", "free_delivery_above": 499})),
            T("GET / abhi bhi chalta hai", S("GET", "/", json_equals={"message": "Welcome to DesiKart"})),
        ],
    },
    {
        "id": "deals",
        "title": "Level 3 · Deals aur health check",
        "story": "🔥 **Sale shuru!** Customer \"aaj ki deals dikhao\" bolta hai. Aur dukaan ka malik jaanna chahta hai ki website zinda hai ya nahi (`/health`).",
        "task": [
            "`GET /deals` → list jisme kam se kam **3** deals ho, har deal dict ho jisme `title` aur `discount` ho",
            "`GET /health` → `{\"status\": \"ok\"}`",
            "Purane routes (`/`, `/about`) chalte rahne chahiye",
        ],
        "hints": [
            "Function se list bhi return kar sakte ho: `return [ {...}, {...}, {...} ]`.",
            "Har deal: `{\"title\": \"Wireless Mouse\", \"discount\": 20}`.",
            "Do alag routes chahiye: ek `/deals` ka, ek `/health` ka.",
        ],
        "try_default": "GET /deals\nGET /health",
        "starter": code(HEAD, HOME, ABOUT, STUB_DEALS),
        "solution": code(HEAD, HOME, ABOUT, DEALS),
        "tests": [
            T("GET /deals → 3+ deals, title + discount", S("GET", "/deals", list_min_len=3, item_keys=["title", "discount"])),
            T("GET /health → ok", S("GET", "/health", json_equals={"status": "ok"})),
            T("Purane routes safe hain", S("GET", "/", json_equals={"message": "Welcome to DesiKart"}),
              S("GET", "/about", json_subset={"name": "DesiKart"})),
        ],
    },
]

GROUP = {"exercises": EX, "data": None, "inject": None}
