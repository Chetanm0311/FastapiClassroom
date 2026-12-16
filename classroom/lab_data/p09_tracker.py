"""Project 9 · Order tracker (status workflow: placed → packed → shipped → delivered)."""
from .common import API_HELPER, MOUNT, S, T, check, page

MAIN = '''from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

app = FastAPI()

STATUSES = ["placed", "packed", "shipped", "delivered"]

ORDERS: dict[int, dict] = {
    1: {"id": 1, "item": "Wireless Mouse", "status": "placed"},
    2: {"id": 2, "item": "Keyboard", "status": "shipped"},
}
next_id = 3


class OrderIn(BaseModel):
    item: str = Field(min_length=2, max_length=60)


def get_order_or_404(order_id: int) -> dict:
    order = ORDERS.get(order_id)
    if order is None:
        raise HTTPException(status_code=404, detail="Order nahi mila")
    return order


@app.get("/api/orders")
def list_orders():
    return list(ORDERS.values())


@app.post("/api/orders", status_code=201)
def create_order(data: OrderIn):
    global next_id
    order = {"id": next_id, "item": data.item, "status": "placed"}
    ORDERS[next_id] = order
    next_id += 1
    return order


#<<TODO PATCH /api/orders/{order_id}/advance: order lo (get_order_or_404). "cancelled" ya "delivered" ho to 409. Warna status STATUSES mein agla kar do
@app.patch("/api/orders/{order_id}/advance")
def advance(order_id: int):
    order = get_order_or_404(order_id)
    if order["status"] == "cancelled":
        raise HTTPException(status_code=409, detail="Cancelled order aage nahi badhta")
    index = STATUSES.index(order["status"])
    if index == len(STATUSES) - 1:
        raise HTTPException(status_code=409, detail="Order pehle hi deliver ho chuka hai")
    order["status"] = STATUSES[index + 1]
    return order
#--stub
@app.patch("/api/orders/{order_id}/advance")
def advance(order_id: int):
    return get_order_or_404(order_id)
#>>


#<<TODO POST /api/orders/{order_id}/cancel: sirf "placed" ya "packed" order cancel ho sakta hai (warna 409). Status "cancelled" kar do
@app.post("/api/orders/{order_id}/cancel")
def cancel(order_id: int):
    order = get_order_or_404(order_id)
    if order["status"] not in ("placed", "packed"):
        raise HTTPException(status_code=409, detail="Ab ye order cancel nahi ho sakta")
    order["status"] = "cancelled"
    return order
#--stub
@app.post("/api/orders/{order_id}/cancel")
def cancel(order_id: int):
    return get_order_or_404(order_id)
#>>


''' + MOUNT + "\n"

HTML = page("Order Tracker", '''  <main class="card" style="max-width:720px">
    <h1>📦 Order Tracker</h1>
    <form id="order-form" class="row">
      <input id="item" placeholder="Naya order: item ka naam" autocomplete="off">
      <button type="submit" style="flex:0">Order</button>
    </form>
    <p id="error" class="error"></p>
    <div id="orders"></div>
  </main>''')

JS = API_HELPER + '''
const STATUSES = ["placed", "packed", "shipped", "delivered"];
const ordersEl = document.getElementById("orders");
const errorEl = document.getElementById("error");
const form = document.getElementById("order-form");

function render(orders) {
  ordersEl.innerHTML = "";
  for (const o of orders) {
    const div = document.createElement("div");
    div.className = "item";
    div.style.marginBottom = "10px";
    //<<TODO 4 steps dikhao (STATUSES se): jo step order ke status tak pahunch chuka ho use class "step on" do, baaki "step". Cancelled order mein sab "step cancelled"
    const reached = STATUSES.indexOf(o.status);
    const steps = STATUSES.map((s, i) => {
      const cls = o.status === "cancelled" ? "step cancelled" : i <= reached ? "step on" : "step";
      return `<div class="${cls}">${s}</div>`;
    }).join("");
    //--stub
    const steps = "";
    //>>
    div.innerHTML = `<b></b> <span class="badge">${o.status}</span>
      <div class="steps">${steps}</div>
      <button class="small" data-advance="${o.id}">Next ▶</button>
      <button class="small danger" data-cancel="${o.id}">Cancel</button>`;
    div.querySelector("b").textContent = "#" + o.id + " " + o.item;
    ordersEl.appendChild(div);
  }
}

async function load() {
  render(await api("/api/orders"));
}

form.addEventListener("submit", async (e) => {
  e.preventDefault();
  errorEl.textContent = "";
  try {
    await api("/api/orders", "POST", { item: document.getElementById("item").value });
    form.reset();
    await load();
  } catch (err) {
    errorEl.textContent = err.message;
  }
});

ordersEl.addEventListener("click", async (e) => {
  const advanceId = e.target.dataset.advance;
  const cancelId = e.target.dataset.cancel;
  if (!advanceId && !cancelId) return;
  errorEl.textContent = "";
  try {
    //<<TODO advanceId ho to PATCH /api/orders/<id>/advance, cancelId ho to POST /api/orders/<id>/cancel; phir load()
    if (advanceId) await api(`/api/orders/${advanceId}/advance`, "PATCH");
    if (cancelId) await api(`/api/orders/${cancelId}/cancel`, "POST");
    //--stub
    //>>
    await load();
  } catch (err) {
    errorEl.textContent = err.message;
    await load();
  }
});

load();
'''

LAB = {
    "id": "tracker", "number": "09", "emoji": "📦", "short": "Order Tracker", "title": "Order Status Tracker", "level": "Medium",
    "story": "🚚 Order ek raste se guzarta hai: **placed → packed → shipped → delivered**. Peeche nahi ja sakta, delivered ke baad aage nahi, aur shipped hone ke baad cancel nahi. Ye **rules (state machine)** backend sambhalega, frontend progress bar dikhayega.",
    "tasks": [
        "Backend: `advance` (agla status, `cancelled`/`delivered` par 409) aur `cancel` (sirf placed/packed)",
        "Frontend: 4 steps ka progress dikhao (pahunche hue steps neele)",
        "Frontend: Next ▶ aur Cancel buttons ko backend se jodo",
    ],
    "manual": ["Order #1 par Next dabane se progress aage badhe", "Delivered ke baad Next dabane par laal error aaye", "Shipped order (#2) par Cancel dabane par error aaye", "Cancelled order ke steps laal ho jayein"],
    "hints": [
        "`STATUSES.index(order[\"status\"])` se current position milti hai; agla `STATUSES[index + 1]`.",
        "Pehle edge cases rokho (cancelled, delivered), phir status badlo.",
        "Frontend progress: `i <= reached` wale steps `on` honge, jahan `reached = STATUSES.indexOf(o.status)`.",
        "Cancelled ka status `STATUSES` mein nahi hota, uska alag check lagao.",
    ],
    "files": {"main.py": MAIN, "index.html": HTML, "app.js": JS},
    "backend_tests": [
        T("Shuru ke 2 orders", S("GET", "/api/orders", json_equals=[{"id": 1, "item": "Wireless Mouse", "status": "placed"}, {"id": 2, "item": "Keyboard", "status": "shipped"}])),
        T("Naya order → placed", S("POST", "/api/orders", {"item": "Webcam"}, status=201, json_equals={"id": 3, "item": "Webcam", "status": "placed"})),
        T("advance: placed → packed", S("PATCH", "/api/orders/1/advance", json_subset={"status": "packed"})),
        T("advance 3 baar → delivered", S("PATCH", "/api/orders/1/advance"), S("PATCH", "/api/orders/1/advance", json_subset={"status": "shipped"}),
          S("PATCH", "/api/orders/1/advance", json_subset={"status": "delivered"})),
        T("delivered ke baad advance → 409", S("PATCH", "/api/orders/2/advance", json_subset={"status": "delivered"}), S("PATCH", "/api/orders/2/advance", status=409)),
        T("advance /99 → 404", S("PATCH", "/api/orders/99/advance", status=404)),
        T("cancel placed order", S("POST", "/api/orders/1/cancel", json_subset={"status": "cancelled"})),
        T("shipped order cancel → 409", S("POST", "/api/orders/2/cancel", status=409)),
        T("cancelled order advance → 409", S("POST", "/api/orders/1/cancel"), S("PATCH", "/api/orders/1/advance", status=409)),
        T("cancel /99 → 404", S("POST", "/api/orders/99/cancel", status=404)),
    ],
    "frontend_checks": [
        check("Next → PATCH .../advance", "app.js", r"/api/orders/\$\{[^}]+\}/advance[`\"']\s*,\s*[\"']PATCH[\"']"),
        check("Cancel → POST .../cancel", "app.js", r"/api/orders/\$\{[^}]+\}/cancel[`\"']\s*,\s*[\"']POST[\"']"),
        check("Progress steps (class step on)", "app.js", r"step on"),
        check("Cancelled ke liye alag class", "app.js", r"step cancelled"),
    ],
}
