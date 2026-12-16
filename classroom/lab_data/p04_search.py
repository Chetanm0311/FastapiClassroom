"""Project 4 · Product catalogue with search, category, max price and sort (query params)."""
from .common import API_HELPER, MOUNT, S, T, check, page

MAIN = '''from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

app = FastAPI()

PRODUCTS = [
    {"id": 1, "name": "Wireless Mouse", "category": "electronics", "price": 799},
    {"id": 2, "name": "Mechanical Keyboard", "category": "electronics", "price": 2499},
    {"id": 3, "name": "Cotton T-Shirt", "category": "fashion", "price": 499},
    {"id": 4, "name": "Running Shoes", "category": "fashion", "price": 1999},
    {"id": 5, "name": "Basmati Rice 5kg", "category": "grocery", "price": 650},
    {"id": 6, "name": "Olive Oil 1L", "category": "grocery", "price": 899},
    {"id": 7, "name": "USB-C Cable", "category": "electronics", "price": 199},
    {"id": 8, "name": "Denim Jacket", "category": "fashion", "price": 2799},
    {"id": 9, "name": "Green Tea Box", "category": "grocery", "price": 350},
    {"id": 10, "name": "Bluetooth Speaker", "category": "electronics", "price": 1499},
]


@app.get("/api/products")
def list_products(q: str | None = None, category: str | None = None, max_price: float | None = None, sort: str | None = None):
    items = PRODUCTS
    #<<TODO Filters lagao: q (naam mein dhundo, chhota/bada farak nahi), category (barabar), max_price (price <= max_price)
    if q:
        items = [p for p in items if q.lower() in p["name"].lower()]
    if category:
        items = [p for p in items if p["category"] == category.lower()]
    if max_price is not None:
        items = [p for p in items if p["price"] <= max_price]
    #--stub
    #>>
    #<<TODO Sort: sort == "price_asc" ho to sasta pehle, "price_desc" ho to mehenga pehle
    if sort == "price_asc":
        items = sorted(items, key=lambda p: p["price"])
    elif sort == "price_desc":
        items = sorted(items, key=lambda p: p["price"], reverse=True)
    #--stub
    #>>
    return items


''' + MOUNT + "\n"

HTML = page("Catalogue", '''  <main class="card" style="max-width:760px">
    <h1>🛒 DesiKart Catalogue</h1>
    <div class="row">
      <input id="q" placeholder="Search (mouse, shirt...)" autocomplete="off">
      <select id="category">
        <option value="">Saari categories</option>
        <option value="electronics">Electronics</option>
        <option value="fashion">Fashion</option>
        <option value="grocery">Grocery</option>
      </select>
      <input id="max" type="number" placeholder="Max price ₹">
      <!--<<TODO Sort ke liye <select id="sort"> banao: "" (sort nahi), "price_asc" (sasta pehle), "price_desc" (mehenga pehle)-->
      <select id="sort">
        <option value="">Sort nahi</option>
        <option value="price_asc">Sasta pehle</option>
        <option value="price_desc">Mehenga pehle</option>
      </select>
      <!-- --stub -->
      <!-- >> -->
    </div>
    <p id="count" class="muted"></p>
    <div id="grid" class="grid"></div>
  </main>''')

JS = API_HELPER + '''
const qEl = document.getElementById("q");
const catEl = document.getElementById("category");
const maxEl = document.getElementById("max");
const sortEl = document.getElementById("sort");
const grid = document.getElementById("grid");
const countEl = document.getElementById("count");

function render(products) {
  countEl.textContent = products.length + " products mile";
  grid.innerHTML = "";
  for (const p of products) {
    const div = document.createElement("div");
    div.className = "item";
    div.innerHTML = `<b></b><br><span class="badge"></span><div class="big" style="font-size:1.3em">₹${p.price}</div>`;
    div.querySelector("b").textContent = p.name;
    div.querySelector(".badge").textContent = p.category;
    grid.appendChild(div);
  }
}

async function search() {
  const params = new URLSearchParams();
  //<<TODO Jo filter bhara hai wahi params mein daalo: q, category, max_price, sort (khaali ho to mat daalo)
  if (qEl.value) params.set("q", qEl.value);
  if (catEl.value) params.set("category", catEl.value);
  if (maxEl.value) params.set("max_price", maxEl.value);
  if (sortEl.value) params.set("sort", sortEl.value);
  //--stub
  //>>
  render(await api("/api/products?" + params));
}

//<<TODO Har filter badalne par (input/change event) search() chalao
for (const el of [qEl, catEl, maxEl, sortEl]) {
  el.addEventListener("input", search);
}
//--stub
//>>

search();
'''

ALL = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
LAB = {
    "id": "search", "number": "04", "emoji": "🔍", "short": "Catalogue Search", "title": "Catalogue: Search + Filter + Sort", "level": "Medium",
    "story": "🛍️ Customer naam se dhundta hai, category chunta hai, budget batata hai, aur sasta pehle dekhna chahta hai. Frontend **query params** banata hai, backend unhe padh kar filter karta hai.",
    "tasks": [
        "Backend: `q`, `category`, `max_price` filters aur `sort` (`price_asc` / `price_desc`)",
        "Frontend: sort ka `<select id=\"sort\">` banao",
        "Frontend: filters se `URLSearchParams` banao aur `/api/products?...` bulao",
        "Frontend: har input badalne par dobara search karo",
    ],
    "manual": ["Search box mein `mouse` likhte hi sirf mouse dikhe", "Category aur max price saath mein kaam karein", "Sort 'Mehenga pehle' par sabse mehenga upar aaye"],
    "hints": [
        "Backend filter: `[p for p in items if q.lower() in p[\"name\"].lower()]`.",
        "`sorted(items, key=lambda p: p[\"price\"], reverse=True)` mehenga pehle deta hai.",
        "Frontend: `params.set(\"q\", qEl.value)`: sirf tab jab value khaali na ho (`if (qEl.value)`).",
        "`input` event text box mein har akshar par aur `<select>` mein bhi chalta hai, to ek hi listener kaafi hai.",
    ],
    "files": {"main.py": MAIN, "index.html": HTML, "app.js": JS},
    "backend_tests": [
        T("Bina filter: saare 10", S("GET", "/api/products", ids=ALL)),
        T("?q=mouse", S("GET", "/api/products?q=mouse", ids=[1])),
        T("?q=SHIRT (bada akshar)", S("GET", "/api/products?q=SHIRT", ids=[3])),
        T("?category=fashion", S("GET", "/api/products?category=fashion", ids=[3, 4, 8])),
        T("?max_price=500", S("GET", "/api/products?max_price=500", ids=[3, 7, 9])),
        T("category + max_price", S("GET", "/api/products?category=electronics&max_price=1500", ids=[1, 7, 10])),
        T("?sort=price_asc", S("GET", "/api/products?sort=price_asc", ids_ordered=[7, 9, 3, 5, 1, 6, 10, 4, 2, 8])),
        T("?sort=price_desc", S("GET", "/api/products?sort=price_desc", ids_ordered=[8, 2, 4, 10, 6, 1, 5, 3, 9, 7])),
        T("Filter + sort saath", S("GET", "/api/products?category=grocery&sort=price_desc", ids_ordered=[6, 5, 9])),
        T("?q=xyz → khaali", S("GET", "/api/products?q=xyz", ids=[])),
    ],
    "frontend_checks": [
        check("Sort ke liye <select id=\"sort\"> hai", "index.html", r"<select[^>]*id=[\"']sort[\"']"),
        check("Sort select mein price_asc / price_desc options", "index.html", r"price_asc[\s\S]*price_desc|price_desc[\s\S]*price_asc"),
        check("q param bheja", "app.js", r"params\.set\(\s*[\"']q[\"']"),
        check("category param bheja", "app.js", r"params\.set\(\s*[\"']category[\"']"),
        check("max_price param bheja", "app.js", r"params\.set\(\s*[\"']max_price[\"']"),
        check("sort param bheja", "app.js", r"params\.set\(\s*[\"']sort[\"']"),
        check("Event listener lagaya (input/change)", "app.js", r"addEventListener\(\s*[\"'](input|change)[\"']"),
    ],
}
