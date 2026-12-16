"""Project 12 · Sales dashboard (aggregation + KPI cards + bars)."""
from .common import API_HELPER, MOUNT, S, T, check, page

MAIN = '''from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

app = FastAPI()

SALES = [
    {"product": "Wireless Mouse", "category": "electronics", "qty": 2, "amount": 1598},
    {"product": "Cotton T-Shirt", "category": "fashion", "qty": 3, "amount": 1497},
    {"product": "Keyboard", "category": "electronics", "qty": 1, "amount": 1499},
    {"product": "Basmati Rice", "category": "grocery", "qty": 4, "amount": 2600},
    {"product": "Running Shoes", "category": "fashion", "qty": 1, "amount": 1999},
    {"product": "Wireless Mouse", "category": "electronics", "qty": 1, "amount": 799},
    {"product": "Green Tea Box", "category": "grocery", "qty": 5, "amount": 1750},
    {"product": "Bluetooth Speaker", "category": "electronics", "qty": 1, "amount": 1499},
    {"product": "Cotton T-Shirt", "category": "fashion", "qty": 2, "amount": 998},
    {"product": "Denim Jacket", "category": "fashion", "qty": 1, "amount": 2799},
]


@app.get("/api/sales")
def list_sales():
    return SALES


@app.get("/api/stats")
def stats():
    #<<TODO total_revenue (saare amount ka jod), orders (kitni sales) aur avg_order_value (revenue / orders, 1 decimal)
    total_revenue = sum(s["amount"] for s in SALES)
    orders = len(SALES)
    avg_order_value = round(total_revenue / orders, 1)
    #--stub
    total_revenue = 0
    orders = 0
    avg_order_value = 0
    #>>

    #<<TODO top_product: jis product ka kul amount sabse zyada ho. {"name": ..., "revenue": ...} banao (same product ki kai sales jodni hain!)
    by_product = {}
    for s in SALES:
        by_product[s["product"]] = by_product.get(s["product"], 0) + s["amount"]
    best = max(by_product, key=by_product.get)
    top_product = {"name": best, "revenue": by_product[best]}
    #--stub
    top_product = {"name": "-", "revenue": 0}
    #>>

    #<<TODO by_category: har category ka total revenue, list of {"category", "revenue"}, sabse zyada revenue wali category pehle
    by_cat = {}
    for s in SALES:
        by_cat[s["category"]] = by_cat.get(s["category"], 0) + s["amount"]
    by_category = [{"category": c, "revenue": r} for c, r in sorted(by_cat.items(), key=lambda kv: kv[1], reverse=True)]
    #--stub
    by_category = []
    #>>
    return {
        "total_revenue": total_revenue,
        "orders": orders,
        "avg_order_value": avg_order_value,
        "top_product": top_product,
        "by_category": by_category,
    }


''' + MOUNT + "\n"

HTML = page("Dashboard", '''  <main class="card" style="max-width:720px">
    <h1>📊 Sales Dashboard</h1>
    <div class="kpis">
      <div class="kpi">Revenue<b id="revenue">-</b></div>
      <div class="kpi">Orders<b id="orders">-</b></div>
      <div class="kpi">Avg order<b id="avg">-</b></div>
      <div class="kpi">Top product<b id="top" style="font-size:1.05em">-</b></div>
    </div>
    <h3>Category ke hisaab se revenue</h3>
    <div id="bars"></div>
    <p id="error" class="error"></p>
  </main>''')

JS = API_HELPER + '''
const errorEl = document.getElementById("error");
const rupees = (n) => "₹" + Number(n).toLocaleString("en-IN");

function renderKpis(s) {
  //<<TODO 4 KPI cards bharo: #revenue (rupees(s.total_revenue)), #orders, #avg (rupees(s.avg_order_value)), #top (naam + revenue)
  document.getElementById("revenue").textContent = rupees(s.total_revenue);
  document.getElementById("orders").textContent = s.orders;
  document.getElementById("avg").textContent = rupees(s.avg_order_value);
  document.getElementById("top").textContent = `${s.top_product.name} (${rupees(s.top_product.revenue)})`;
  //--stub
  //>>
}

function renderBars(categories) {
  const barsEl = document.getElementById("bars");
  //<<TODO Har category ke liye bar: width = revenue / (sabse bada revenue) * 100 %. Bar ke andar "fashion: ₹7,293" jaisa text
  const max = Math.max(...categories.map((c) => c.revenue), 1);
  barsEl.innerHTML = categories
    .map((c) => `<div class="bar-wrap"><div class="bar" style="width:${(c.revenue / max) * 100}%">${c.category}: ${rupees(c.revenue)}</div></div>`)
    .join("");
  //--stub
  barsEl.innerHTML = "";
  //>>
}

async function load() {
  try {
    //<<TODO GET /api/stats bulao aur renderKpis() + renderBars(stats.by_category) chalao
    const stats = await api("/api/stats");
    renderKpis(stats);
    renderBars(stats.by_category);
    //--stub
    //>>
  } catch (err) {
    errorEl.textContent = err.message;
  }
}

load();
'''

DATA = [("Wireless Mouse", "electronics", 1598), ("Cotton T-Shirt", "fashion", 1497), ("Keyboard", "electronics", 1499), ("Basmati Rice", "grocery", 2600),
        ("Running Shoes", "fashion", 1999), ("Wireless Mouse", "electronics", 799), ("Green Tea Box", "grocery", 1750), ("Bluetooth Speaker", "electronics", 1499),
        ("Cotton T-Shirt", "fashion", 998), ("Denim Jacket", "fashion", 2799)]
TOTAL = sum(a for _, _, a in DATA)

cats = {}
for _, c, a in DATA:
    cats[c] = cats.get(c, 0) + a
BY_CAT = [{"category": c, "revenue": r} for c, r in sorted(cats.items(), key=lambda kv: kv[1], reverse=True)]

LAB = {
    "id": "dashboard", "number": "12", "emoji": "📊", "short": "Sales Dashboard", "title": "Sales Dashboard (Stats + Bars)", "level": "Hard",
    "story": "📈 Seller ko ek nazar mein dikhna chahiye: **kul kamai, kitne orders, sabse zyada bikne wala product, aur kaunsi category aage hai**. Data jodna-ginna (aggregation) backend karega, frontend KPI cards aur bars banayega.",
    "tasks": [
        "Backend: `total_revenue`, `orders`, `avg_order_value`",
        "Backend: `top_product` (same product ki kai sales jodkar!) aur `by_category` (zyada revenue pehle)",
        "Frontend: `/api/stats` laao aur 4 KPI cards bharo",
        "Frontend: category bars (sabse bade revenue ki bar 100%)",
    ],
    "manual": ["Revenue ₹17,038 dikhe", "Top product Denim Jacket ho", "Fashion ki bar sabse lambi (100%) ho"],
    "hints": [
        "Revenue: `sum(s[\"amount\"] for s in SALES)`.",
        "Product ke hisaab se jodna: `by_product[name] = by_product.get(name, 0) + amount` (dict mein ginti).",
        "Sabse bada: `max(by_product, key=by_product.get)` jisme `key` batata hai ki kis cheez se compare karein.",
        "Bar ki width: `(c.revenue / max) * 100` percent. Sabse bada khud 100% ho jayega.",
    ],
    "files": {"main.py": MAIN, "index.html": HTML, "app.js": JS},
    "backend_tests": [
        T("total_revenue", S("GET", "/api/stats", json_subset={"total_revenue": TOTAL})),
        T("orders ginti", S("GET", "/api/stats", json_subset={"orders": 10})),
        T("avg_order_value", S("GET", "/api/stats", json_subset={"avg_order_value": round(TOTAL / 10, 1)})),
        T("top_product (kai sales jodke)", S("GET", "/api/stats", json_subset={"top_product": {"name": "Denim Jacket", "revenue": 2799}})),
        T("by_category (zyada pehle)", S("GET", "/api/stats", json_subset={"by_category": BY_CAT})),
        T("Poora response", S("GET", "/api/stats", has_keys=["total_revenue", "orders", "avg_order_value", "top_product", "by_category"])),
    ],
    "frontend_checks": [
        check("GET /api/stats bulaya", "app.js", r"api\(\s*[\"']/api/stats[\"']"),
        check("KPI cards bhare (#revenue)", "app.js", r"getElementById\(\s*[\"']revenue[\"']\s*\)\.textContent"),
        check("Top product dikhaya", "app.js", r"top_product\.name"),
        check("Bars ki width revenue se", "app.js", r"width:\s*\$\{[^}]*revenue"),
    ],
}
