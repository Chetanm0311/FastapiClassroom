"""Project 5 · Shopping cart (add, change quantity, remove, total)."""
from .common import API_HELPER, MOUNT, S, T, check, page

MAIN = '''from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

app = FastAPI()

PRODUCTS = {
    1: {"name": "Wireless Mouse", "price": 799},
    2: {"name": "Keyboard", "price": 1499},
    3: {"name": "USB Cable", "price": 199},
    4: {"name": "Webcam", "price": 2499},
}
CART: dict[int, int] = {}   # product_id -> qty


class AddIn(BaseModel):
    product_id: int
    qty: int = Field(default=1, ge=1, le=10)


class QtyIn(BaseModel):
    qty: int = Field(ge=0, le=10)


def cart_view():
    items = []
    total = 0
    #<<TODO CART ke har (pid, qty) ke liye {"product_id", "name", "price", "qty", "line_total"} banao aur total mein jodo
    for pid, qty in CART.items():
        product = PRODUCTS[pid]
        line_total = product["price"] * qty
        items.append({"product_id": pid, "name": product["name"], "price": product["price"], "qty": qty, "line_total": line_total})
        total += line_total
    #--stub
    #>>
    return {"items": items, "total": total}


@app.get("/api/products")
def list_products():
    return [{"id": pid, **p} for pid, p in PRODUCTS.items()]


@app.get("/api/cart")
def get_cart():
    return cart_view()


#<<TODO POST /api/cart: product na mile to 404; warna qty jodo (cart mein pehle se ho to badhao) aur cart_view() return karo
@app.post("/api/cart")
def add_to_cart(data: AddIn):
    if data.product_id not in PRODUCTS:
        raise HTTPException(status_code=404, detail="Product nahi mila")
    CART[data.product_id] = CART.get(data.product_id, 0) + data.qty
    return cart_view()
#--stub
@app.post("/api/cart")
def add_to_cart(data: AddIn):
    return cart_view()
#>>


#<<TODO PATCH /api/cart/{product_id}: cart mein na ho to 404; qty 0 ho to item hata do; warna qty set karo; cart_view() do
@app.patch("/api/cart/{product_id}")
def set_qty(product_id: int, data: QtyIn):
    if product_id not in CART:
        raise HTTPException(status_code=404, detail="Cart mein ye product nahi hai")
    if data.qty == 0:
        del CART[product_id]
    else:
        CART[product_id] = data.qty
    return cart_view()
#--stub
@app.patch("/api/cart/{product_id}")
def set_qty(product_id: int, data: QtyIn):
    return cart_view()
#>>


@app.delete("/api/cart/{product_id}")
def remove_item(product_id: int):
    if CART.pop(product_id, None) is None:
        raise HTTPException(status_code=404, detail="Cart mein ye product nahi hai")
    return cart_view()


''' + MOUNT + "\n"

HTML = page("Cart", '''  <main class="card" style="max-width:780px">
    <h1>🛒 Shopping Cart</h1>
    <div class="row" style="align-items:flex-start">
      <div>
        <h3>Products</h3>
        <div id="shop"></div>
      </div>
      <div style="flex:2">
        <h3>Mera cart</h3>
        <div id="cart"></div>
        <p id="error" class="error"></p>
      </div>
    </div>
  </main>''')

JS = API_HELPER + '''
const shopEl = document.getElementById("shop");
const cartEl = document.getElementById("cart");
const errorEl = document.getElementById("error");

function renderCart(cart) {
  if (!cart.items.length) {
    cartEl.innerHTML = '<p class="muted">Cart khaali hai 🛒</p>';
    return;
  }
  const rows = cart.items.map((i) => `<tr>
      <td>${i.name}</td>
      <td><button class="small ghost" data-minus="${i.product_id}" data-qty="${i.qty}">−</button>
          <b>${i.qty}</b>
          <button class="small ghost" data-plus="${i.product_id}" data-qty="${i.qty}">+</button></td>
      <td>₹${i.line_total}</td>
      <td><button class="small danger" data-remove="${i.product_id}">✕</button></td></tr>`).join("");
  cartEl.innerHTML = `<table>${rows}</table><h3>Total: ₹<span id="total">${cart.total}</span></h3>`;
}

async function init() {
  const products = await api("/api/products");
  shopEl.innerHTML = products.map((p) => `<div class="item" style="margin-bottom:8px"><b>${p.name}</b><br>₹${p.price}
      <button class="small" data-add="${p.id}">Add</button></div>`).join("");
  renderCart(await api("/api/cart"));
}

shopEl.addEventListener("click", async (e) => {
  const id = e.target.dataset.add;
  if (!id) return;
  errorEl.textContent = "";
  try {
    //<<TODO POST /api/cart par {product_id: Number(id), qty: 1} bhejo aur jawab renderCart() ko do
    renderCart(await api("/api/cart", "POST", { product_id: Number(id), qty: 1 }));
    //--stub
    //>>
  } catch (err) {
    errorEl.textContent = err.message;
  }
});

cartEl.addEventListener("click", async (e) => {
  const { plus, minus, remove, qty } = e.target.dataset;
  errorEl.textContent = "";
  try {
    //<<TODO plus → PATCH /api/cart/<id> {qty: qty+1}; minus → PATCH {qty: qty-1}; remove → DELETE /api/cart/<id>. Jawab renderCart() ko do
    if (plus) renderCart(await api(`/api/cart/${plus}`, "PATCH", { qty: Number(qty) + 1 }));
    if (minus) renderCart(await api(`/api/cart/${minus}`, "PATCH", { qty: Number(qty) - 1 }));
    if (remove) renderCart(await api(`/api/cart/${remove}`, "DELETE"));
    //--stub
    //>>
  } catch (err) {
    errorEl.textContent = err.message;
  }
});

init();
'''

EMPTY = {"items": [], "total": 0}


def line(pid, name, price, qty):
    return {"product_id": pid, "name": name, "price": price, "qty": qty, "line_total": price * qty}


LAB = {
    "id": "cart", "number": "05", "emoji": "🛒", "short": "Shopping Cart", "title": "Shopping Cart", "level": "Medium",
    "story": "🛍️ E-commerce ka dil: **cart**. Customer product add karta hai, quantity badhata/ghatata hai, hata deta hai, aur har waqt **total** dekhna chahta hai. Total backend nikalega, frontend sirf dikhayega.",
    "tasks": [
        "Backend: `cart_view()` mein har item ka `line_total` aur cart ka `total`",
        "Backend: `POST /api/cart` (404 unknown product, qty jodo) aur `PATCH /api/cart/{id}` (qty set, 0 par hata do)",
        "Frontend: Add button → `POST`, + / − buttons → `PATCH`, ✕ → `DELETE`",
    ],
    "manual": ["Add dabane par product cart mein aaye", "Same product dobara add karne par qty badhe, naya row na bane", "− dabake qty 0 karne par item hat jaye", "Total hamesha sahi dikhe"],
    "hints": [
        "`for pid, qty in CART.items():` se product id aur qty dono milte hain. Product ki detail `PRODUCTS[pid]` mein hai.",
        "Add: `CART.get(pid, 0) + data.qty`: pehle se ho to badhta hai, warna 0 se shuru.",
        "Frontend ke `+` button par `data-qty` mein abhi ki qty hai: `Number(qty) + 1` bhejo.",
        "Teeno actions ka jawab ek hi hai (poora cart), to `renderCart(...)` ko hi do.",
    ],
    "files": {"main.py": MAIN, "index.html": HTML, "app.js": JS},
    "backend_tests": [
        T("Cart shuru mein khaali", S("GET", "/api/cart", json_equals=EMPTY)),
        T("Add mouse × 1", S("POST", "/api/cart", {"product_id": 1}, json_equals={"items": [line(1, "Wireless Mouse", 799, 1)], "total": 799})),
        T("Same product dobara → qty 2", S("POST", "/api/cart", {"product_id": 1}), S("POST", "/api/cart", {"product_id": 1, "qty": 1}, json_subset={"total": 1598}),
          S("GET", "/api/cart", json_equals={"items": [line(1, "Wireless Mouse", 799, 2)], "total": 1598})),
        T("Do alag products ka total", S("POST", "/api/cart", {"product_id": 1, "qty": 2}), S("POST", "/api/cart", {"product_id": 3, "qty": 1}, json_subset={"total": 1797})),
        T("Unknown product → 404", S("POST", "/api/cart", {"product_id": 99}, status=404)),
        T("qty 0 → 422", S("POST", "/api/cart", {"product_id": 1, "qty": 0}, status=422)),
        T("PATCH qty set karo", S("POST", "/api/cart", {"product_id": 1}), S("PATCH", "/api/cart/1", {"qty": 5}, json_subset={"total": 3995})),
        T("PATCH qty 0 → item hata", S("POST", "/api/cart", {"product_id": 1}), S("PATCH", "/api/cart/1", {"qty": 0}, json_equals=EMPTY)),
        T("PATCH jo cart mein nahi → 404", S("PATCH", "/api/cart/2", {"qty": 2}, status=404)),
        T("DELETE item", S("POST", "/api/cart", {"product_id": 1}), S("POST", "/api/cart", {"product_id": 2}), S("DELETE", "/api/cart/1", json_subset={"total": 1499})),
    ],
    "frontend_checks": [
        check("Add → POST /api/cart", "app.js", r"api\(\s*[\"']/api/cart[\"']\s*,\s*[\"']POST[\"']"),
        check("+ / − → PATCH /api/cart/<id>", "app.js", r"/api/cart/\$\{[^}]+\}[`\"']\s*,\s*[\"']PATCH[\"']"),
        check("✕ → DELETE /api/cart/<id>", "app.js", r"/api/cart/\$\{[^}]+\}[`\"']\s*,\s*[\"']DELETE[\"']"),
    ],
}
