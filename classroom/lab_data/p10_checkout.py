"""Project 10 · Checkout calculator (coupon + delivery fee)."""
from .common import API_HELPER, MOUNT, S, T, check, page

MAIN = '''from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

app = FastAPI()

PRODUCTS = {
    1: {"name": "Wireless Mouse", "price": 799},
    2: {"name": "Keyboard", "price": 1499},
    3: {"name": "USB Cable", "price": 199},
}


class ItemIn(BaseModel):
    product_id: int
    qty: int = Field(ge=1, le=20)


class CheckoutIn(BaseModel):
    items: list[ItemIn] = Field(min_length=1)
    coupon: str | None = None


@app.get("/api/products")
def list_products():
    return [{"id": pid, **p} for pid, p in PRODUCTS.items()]


@app.post("/api/checkout")
def checkout(data: CheckoutIn):
    subtotal = 0
    for item in data.items:
        product = PRODUCTS.get(item.product_id)
        if product is None:
            raise HTTPException(status_code=404, detail="Product nahi mila")
        subtotal += product["price"] * item.qty

    discount = 0
    #<<TODO Coupon: "SAVE10" → subtotal ka 10%; "FLAT100" → ₹100 (sirf subtotal 500 ya zyada ho tab); koi aur coupon ya shart poori na ho to 400. Chhota/bada akshar farak nahi
    if data.coupon:
        code = data.coupon.upper()
        if code == "SAVE10":
            discount = subtotal * 0.1
        elif code == "FLAT100" and subtotal >= 500:
            discount = 100
        else:
            raise HTTPException(status_code=400, detail="Ye coupon valid nahi hai")
    #--stub
    #>>

    after_discount = subtotal - discount
    #<<TODO Delivery fee: discount ke baad ₹499 ya zyada ho to 0 (free), warna ₹49
    delivery_fee = 0 if after_discount >= 499 else 49
    #--stub
    delivery_fee = 0
    #>>
    return {
        "subtotal": subtotal,
        "discount": discount,
        "delivery_fee": delivery_fee,
        "total": after_discount + delivery_fee,
    }


''' + MOUNT + "\n"

HTML = page("Checkout", '''  <main class="card">
    <h1>🧾 Checkout</h1>
    <div id="products"></div>
    <input id="coupon" placeholder="Coupon code (SAVE10, FLAT100)" autocomplete="off">
    <button id="calc-btn">Bill nikalo</button>
    <p id="error" class="error"></p>
    <div id="bill"></div>
  </main>''')

JS = API_HELPER + '''
const productsEl = document.getElementById("products");
const billEl = document.getElementById("bill");
const errorEl = document.getElementById("error");
let products = [];

async function init() {
  products = await api("/api/products");
  productsEl.innerHTML = products.map((p) => `<div class="row" style="margin-bottom:6px">
      <span>${p.name} <span class="muted">₹${p.price}</span></span>
      <input type="number" min="0" value="0" data-pid="${p.id}" style="max-width:90px;margin:0">
    </div>`).join("");
}

function renderBill(bill) {
  //<<TODO Bill table dikhao: Subtotal, Discount, Delivery, aur bold Total (₹ ke saath), sab billEl.innerHTML mein
  billEl.innerHTML = `<table>
    <tr><td>Subtotal</td><td>₹${bill.subtotal}</td></tr>
    <tr><td>Discount</td><td>− ₹${bill.discount}</td></tr>
    <tr><td>Delivery</td><td>${bill.delivery_fee ? "₹" + bill.delivery_fee : "FREE 🎉"}</td></tr>
    <tr><th>Total</th><th id="total">₹${bill.total}</th></tr>
  </table>`;
  //--stub
  //>>
}

document.getElementById("calc-btn").addEventListener("click", async () => {
  errorEl.textContent = "";
  billEl.innerHTML = "";
  //<<TODO Jin inputs ki qty 0 se zyada hai unse items banao: [{product_id, qty}, ...] (Number() karke)
  const items = [...productsEl.querySelectorAll("input")]
    .filter((i) => Number(i.value) > 0)
    .map((i) => ({ product_id: Number(i.dataset.pid), qty: Number(i.value) }));
  //--stub
  const items = [];
  //>>
  const coupon = document.getElementById("coupon").value.trim();
  try {
    //<<TODO POST /api/checkout par {items, coupon} bhejo (coupon khaali ho to null) aur jawab renderBill() ko do
    renderBill(await api("/api/checkout", "POST", { items, coupon: coupon || null }));
    //--stub
    //>>
  } catch (err) {
    errorEl.textContent = err.message;
  }
});

init();
'''


def bill(subtotal, discount, fee):
    return {"subtotal": subtotal, "discount": discount, "delivery_fee": fee, "total": subtotal - discount + fee}


def co(items, coupon=None):
    return {"items": [{"product_id": p, "qty": q} for p, q in items], "coupon": coupon}


LAB = {
    "id": "checkout", "number": "10", "emoji": "🧾", "short": "Checkout Bill", "title": "Checkout: Coupon + Delivery Fee", "level": "Hard",
    "story": "💳 Customer ne cart bhar liya. Ab final bill: **subtotal − coupon discount + delivery**. Coupon `SAVE10` = 10% off, `FLAT100` = ₹100 off (500 se upar), delivery ₹499 ke upar free. **Paise ka hisaab hamesha backend karta hai**, frontend par bharosa nahi karte!",
    "tasks": [
        "Backend: coupon logic (`SAVE10`, `FLAT100`, galat coupon par 400)",
        "Backend: delivery fee (₹499+ free, warna ₹49)",
        "Frontend: inputs se `items` list banao, `POST /api/checkout` bhejo",
        "Frontend: bill table dikhao (subtotal, discount, delivery, total)",
    ],
    "manual": ["1 Mouse (₹799) → total ₹799, delivery FREE", "1 USB Cable → total ₹248 (delivery ₹49)", "2 Mouse + coupon SAVE10 → discount ₹159.8", "Galat coupon par laal error aaye"],
    "hints": [
        "`code = data.coupon.upper()` se chhota/bada akshar ka farak khatam.",
        "`FLAT100` tabhi chale jab `subtotal >= 500`; warna seedha 400 do (`else` mein).",
        "Delivery fee discount ke **baad** ki rakam dekh kar lagti hai: `after_discount >= 499`.",
        "Frontend: `[...productsEl.querySelectorAll(\"input\")]` saare qty inputs deta hai, `.filter()` se 0 wale hatao.",
    ],
    "files": {"main.py": MAIN, "index.html": HTML, "app.js": JS},
    "backend_tests": [
        T("1 Mouse, coupon nahi", S("POST", "/api/checkout", co([(1, 1)]), json_equals=bill(799, 0, 0))),
        T("1 USB Cable → delivery ₹49", S("POST", "/api/checkout", co([(3, 1)]), json_equals=bill(199, 0, 49))),
        T("Do products ka subtotal", S("POST", "/api/checkout", co([(1, 2), (3, 1)]), json_equals=bill(1797, 0, 0))),
        T("SAVE10 (10%)", S("POST", "/api/checkout", co([(1, 2)], "SAVE10"), json_equals=bill(1598, 159.8, 0))),
        T("save10 chhota akshar", S("POST", "/api/checkout", co([(1, 2)], "save10"), json_equals=bill(1598, 159.8, 0))),
        T("FLAT100 (subtotal 799)", S("POST", "/api/checkout", co([(1, 1)], "FLAT100"), json_equals=bill(799, 100, 0))),
        T("FLAT100 chhote cart par → 400", S("POST", "/api/checkout", co([(3, 1)], "FLAT100"), status=400)),
        T("Galat coupon → 400", S("POST", "/api/checkout", co([(1, 1)], "FREE"), status=400)),
        T("SAVE10 ke baad bhi 499 se upar → delivery free", S("POST", "/api/checkout", co([(3, 3)], "SAVE10"), json_equals=bill(597, 59.7, 0))),
        T("Discount ke baad 499 se kam (597−100=497) → delivery ₹49", S("POST", "/api/checkout", co([(3, 3)], "FLAT100"), json_equals=bill(597, 100, 49))),
        T("Unknown product → 404", S("POST", "/api/checkout", co([(99, 1)]), status=404)),
        T("Khaali items → 422", S("POST", "/api/checkout", co([]), status=422)),
    ],
    "frontend_checks": [
        check("Checkout → POST /api/checkout", "app.js", r"api\(\s*[\"']/api/checkout[\"']\s*,\s*[\"']POST[\"']"),
        check("Items list product_id aur qty se bani", "app.js", r"product_id:\s*Number\("),
        check("Qty 0 wale inputs hataye (filter)", "app.js", r"\.filter\("),
        check("Bill mein subtotal dikhaya", "app.js", r"bill\.subtotal"),
        check("Bill mein total dikhaya", "app.js", r"bill\.total"),
    ],
}
