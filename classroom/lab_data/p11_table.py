"""Project 11 · Admin products table with pagination and sorting."""
from .common import API_HELPER, MOUNT, S, T, check, page

MAIN = '''import math

from fastapi import FastAPI, HTTPException, Query
from fastapi.staticfiles import StaticFiles

app = FastAPI()

PRODUCTS = [
    {"id": i, "name": f"Product {i:02d}", "price": 100 + (i * 37) % 900, "stock": (i * 7) % 20}
    for i in range(1, 26)
]
SORT_FIELDS = ("id", "name", "price", "stock")


@app.get("/api/admin/products")
def list_products(
    page: int = Query(1, ge=1),
    page_size: int = Query(5, ge=1, le=20),
    sort: str = "id",
    order: str = "asc",
):
    #<<TODO sort SORT_FIELDS mein na ho to 400. Warna items ko sort karo (order == "desc" ho to reverse=True)
    if sort not in SORT_FIELDS:
        raise HTTPException(status_code=400, detail="Is field par sort nahi ho sakta")
    items = sorted(PRODUCTS, key=lambda p: p[sort], reverse=(order == "desc"))
    #--stub
    items = PRODUCTS
    #>>
    total = len(items)
    #<<TODO pages = kul pages (math.ceil(total / page_size)). Phir sirf is page ke items nikalo: start = (page - 1) * page_size
    pages = math.ceil(total / page_size)
    start = (page - 1) * page_size
    items = items[start : start + page_size]
    #--stub
    pages = 1
    #>>
    return {"items": items, "total": total, "page": page, "pages": pages}


''' + MOUNT + "\n"

HTML = page("Admin Table", '''  <main class="card" style="max-width:760px">
    <h1>📋 Admin: Products</h1>
    <table>
      <thead>
        <tr>
          <th class="sortable" data-sort="id">ID</th>
          <th class="sortable" data-sort="name">Name</th>
          <th class="sortable" data-sort="price">Price</th>
          <th class="sortable" data-sort="stock">Stock</th>
        </tr>
      </thead>
      <tbody id="rows"></tbody>
    </table>
    <div class="row" style="margin-top:12px">
      <button id="prev" class="ghost" style="flex:0">◀ Prev</button>
      <span id="page-info" class="muted" style="text-align:center"></span>
      <button id="next" class="ghost" style="flex:0">Next ▶</button>
    </div>
    <p id="error" class="error"></p>
  </main>''')

JS = API_HELPER + '''
const state = { page: 1, pages: 1, sort: "id", order: "asc" };
const rowsEl = document.getElementById("rows");
const infoEl = document.getElementById("page-info");
const errorEl = document.getElementById("error");

function render(data) {
  state.page = data.page;
  state.pages = data.pages;
  rowsEl.innerHTML = data.items
    .map((p) => `<tr><td>${p.id}</td><td>${p.name}</td><td>₹${p.price}</td><td>${p.stock}</td></tr>`)
    .join("");
  infoEl.textContent = `Page ${data.page} of ${data.pages} (${data.total} products)`;
  document.getElementById("prev").disabled = data.page <= 1;
  document.getElementById("next").disabled = data.page >= data.pages;
}

async function load() {
  errorEl.textContent = "";
  try {
    //<<TODO GET /api/admin/products?page=..&sort=..&order=.. bulao (state.page, state.sort, state.order use karo) aur jawab render() ko do
    render(await api(`/api/admin/products?page=${state.page}&sort=${state.sort}&order=${state.order}`));
    //--stub
    //>>
  } catch (err) {
    errorEl.textContent = err.message;
  }
}

//<<TODO Prev: page 1 kam karke load(); Next: page 1 badha ke load()
document.getElementById("prev").addEventListener("click", () => {
  state.page -= 1;
  load();
});
document.getElementById("next").addEventListener("click", () => {
  state.page += 1;
  load();
});
//--stub
//>>

//<<TODO Header (data-sort) par click: wahi column dobara dabaya to order asc↔desc badlo, naya column ho to asc se shuru. Page 1 par jao aur load()
for (const th of document.querySelectorAll("th[data-sort]")) {
  th.addEventListener("click", () => {
    const field = th.dataset.sort;
    state.order = state.sort === field && state.order === "asc" ? "desc" : "asc";
    state.sort = field;
    state.page = 1;
    load();
  });
}
//--stub
//>>

load();
'''

PRODUCTS = [{"id": i, "price": 100 + (i * 37) % 900, "stock": (i * 7) % 20, "name": f"Product {i:02d}"} for i in range(1, 26)]


LAB = {
    "id": "table", "number": "11", "emoji": "📋", "short": "Admin Table", "title": "Admin Table: Pagination + Sort", "level": "Hard",
    "story": "🏬 Seller ke paas 25 products hain. Ek saath sab dikhana bekaar hai, to **5-5 ke pages** banao, aur column ke header par click karke **sort** karne do (asc ↔ desc). Ye har admin dashboard ka basic hissa hai.",
    "tasks": [
        "Backend: sort (galat field par 400) aur pagination (`pages`, sahi slice)",
        "Frontend: page, sort, order ke saath `GET` bhejo aur table dikhao",
        "Frontend: Prev / Next buttons aur header click se sort",
    ],
    "manual": ["Next dabane par agle 5 products dikhein", "Pehle page par Prev disabled ho", "Price header par click: sasta pehle, dobara click: mehenga pehle"],
    "hints": [
        "`sorted(PRODUCTS, key=lambda p: p[sort], reverse=(order == \"desc\"))`.",
        "Page ka slice: `items[start : start + page_size]` jahan `start = (page - 1) * page_size`.",
        "`math.ceil(25 / 5) = 5` pages. Ceil isliye ki 26 products par 6th page bhi chahiye.",
        "Frontend ka sab kuch ek `state` object mein hai. Click par `state` badlo aur `load()` chalao.",
    ],
    "files": {"main.py": MAIN, "index.html": HTML, "app.js": JS},
    "backend_tests": [
        T("Default: page 1 of 5, total 25", S("GET", "/api/admin/products", json_subset={"total": 25, "page": 1, "pages": 5})),
        T("Page 1 ke items [1..5]", S("GET", "/api/admin/products?page=1", json_subset={"items": [p for p in PRODUCTS if p["id"] <= 5]})),
        T("Page 2 ke items [6..10]", S("GET", "/api/admin/products?page=2", json_subset={"page": 2, "items": [p for p in PRODUCTS if 6 <= p["id"] <= 10]})),
        T("Aakhri page 5", S("GET", "/api/admin/products?page=5", json_subset={"items": [p for p in PRODUCTS if p["id"] >= 21]})),
        T("page_size=10 → 3 pages", S("GET", "/api/admin/products?page=3&page_size=10", json_subset={"pages": 3, "page": 3, "items": [p for p in PRODUCTS if p["id"] >= 21]})),
        T("Range ke bahar page → khaali items", S("GET", "/api/admin/products?page=9", json_subset={"items": []})),
        T("sort=price asc", S("GET", f"/api/admin/products?sort=price&order=asc", json_subset={"items": sorted(PRODUCTS, key=lambda p: p["price"])[:5]})),
        T("sort=price desc", S("GET", "/api/admin/products?sort=price&order=desc", json_subset={"items": sorted(PRODUCTS, key=lambda p: p["price"], reverse=True)[:5]})),
        T("sort + page 2", S("GET", "/api/admin/products?sort=stock&order=asc&page=2", json_subset={"items": sorted(PRODUCTS, key=lambda p: p["stock"])[5:10]})),
        T("Galat sort field → 400", S("GET", "/api/admin/products?sort=colour", status=400)),
        T("page=0 → 422", S("GET", "/api/admin/products?page=0", status=422)),
    ],
    "frontend_checks": [
        check("page param bheja", "app.js", r"api\(\s*`/api/admin/products\?[^`]*page=\$\{\s*state\.page"),
        check("sort aur order param bheje", "app.js", r"sort=\$\{\s*state\.sort[^`]*order=\$\{\s*state\.order"),
        check("Next/Prev se page badla", "app.js", r"state\.page\s*(\+=|-=|=\s*state\.page\s*[+-])"),
        check("Header click listener", "app.js", r"th\.addEventListener\(\s*[\"']click[\"']"),
        check("Order asc↔desc toggle", "app.js", r"[\"']desc[\"']"),
    ],
}
