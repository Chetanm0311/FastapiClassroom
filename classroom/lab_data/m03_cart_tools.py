"""MCP Lab 3 · Cart tools (a server that REMEMBERS state between calls)."""
from .mcp_common import T, call, tools_list

SERVER = '''from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError

mcp = MCPServer("cart-server")

CATALOG = {
    1: {"name": "Wireless Mouse", "price": 799, "stock": 10},
    2: {"name": "Mechanical Keyboard", "price": 2499, "stock": 4},
    3: {"name": "USB-C Cable", "price": 199, "stock": 100},
}
CART: dict[int, int] = {}   # product_id -> qty (server ki yaaddasht: chalte rehne tak yaad rehta hai)


#<<TODO Tool "add_to_cart(product_id: int, qty: int = 1) -> str": product na mile to ToolError. qty < 1 ho to ToolError("qty 1 ya zyada honi chahiye"). Cart ki qty + nayi qty stock se zyada ho to ToolError(f"Stock mein sirf {stock} bache hain"). Warna CART mein jodo aur f"{naam} × {qty} cart mein (cart mein total {new_qty})" return karo
@mcp.tool()
def add_to_cart(product_id: int, qty: int = 1) -> str:
    """Product ko cart mein daalo. Stock se zyada nahi daal sakte."""
    product = CATALOG.get(product_id)
    if product is None:
        raise ToolError(f"Product {product_id} nahi mila")
    if qty < 1:
        raise ToolError("qty 1 ya zyada honi chahiye")
    new_qty = CART.get(product_id, 0) + qty
    if new_qty > product["stock"]:
        raise ToolError(f"Stock mein sirf {product['stock']} bache hain")
    CART[product_id] = new_qty
    return f"{product['name']} × {qty} cart mein (cart mein total {new_qty})"
#--stub
#>>


#<<TODO Tool "view_cart() -> dict": {"items": [{"product_id", "name", "qty", "line_total"}, ...], "total": kul rakam}. line_total = price × qty
@mcp.tool()
def view_cart() -> dict:
    """Cart ke saare items aur kul rakam dikhata hai."""
    items = [
        {"product_id": pid, "name": CATALOG[pid]["name"], "qty": qty, "line_total": CATALOG[pid]["price"] * qty}
        for pid, qty in CART.items()
    ]
    return {"items": items, "total": sum(i["line_total"] for i in items)}
#--stub
#>>


@mcp.tool()
def remove_from_cart(product_id: int) -> str:
    """Product ko cart se poora hata deta hai."""
    if CART.pop(product_id, None) is None:
        raise ToolError("Ye product cart mein nahi hai")
    return "Cart se hata diya"


#<<TODO Tool "checkout() -> str": cart khaali ho to ToolError("Cart khaali hai"). Warna har item ka stock ghatao, CART.clear() karo, aur f"Order ho gaya: total Rs {total}" return karo
@mcp.tool()
def checkout() -> str:
    """Cart ka order lagata hai: stock ghatta hai aur cart khaali ho jata hai."""
    if not CART:
        raise ToolError("Cart khaali hai")
    total = sum(CATALOG[pid]["price"] * qty for pid, qty in CART.items())
    for pid, qty in CART.items():
        CATALOG[pid]["stock"] -= qty
    CART.clear()
    return f"Order ho gaya: total Rs {total}"
#--stub
#>>


if __name__ == "__main__":
    mcp.run()
'''


def add(pid, qty=None, **e):
    args = {"product_id": pid} if qty is None else {"product_id": pid, "qty": qty}
    return call("add_to_cart", args, **e)


LAB = {
    "id": "mcp-cart", "number": "03", "emoji": "🛒", "short": "Cart Tools", "title": "Cart Tools (state yaad rakhna)", "level": "Medium", "type": "mcp",
    "story": "🛒 Ab server ko **yaaddasht** chahiye: cart! Model ek call mein cheez daalega, doosri mein dekhega, teesri mein checkout karega. Server process chalta rehta hai, to `CART` dict call ke beech yaad rehta hai. Stock aur galat input ke **saaf errors** zaroor do.",
    "tasks": [
        "`add_to_cart(product_id, qty=1)`: stock check, jodna, saaf `ToolError`s",
        "`view_cart()`: items aur `total` ka dict",
        "`checkout()`: cart khaali ho to error, warna stock ghatao aur cart khaali karo",
        "`remove_from_cart` pehle se hai: use bhi Inspector mein try karo",
    ],
    "manual": ["`add_to_cart {\"product_id\": 1, \"qty\": 2}`, phir `view_cart`: total 1598", "Wahi product dobara add karo: qty badhti hai, naya row nahi", "`add_to_cart {\"product_id\": 2, \"qty\": 5}`: **isError** (stock sirf 4)", "`checkout` ke baad `view_cart`: khaali. Phir `checkout`: \"Cart khaali hai\""],
    "hints": [
        "`CART.get(product_id, 0) + qty` se nayi qty nikalo, phir stock se compare.",
        "Error pehle, kaam baad mein: sab validations ke baad hi `CART[...] = ...` likho.",
        "`view_cart` mein list comprehension: `for pid, qty in CART.items()`.",
        "`checkout` mein total pehle nikalo, phir stock ghatao, phir `CART.clear()`.",
    ],
    "files": {"server.py": SERVER},
    "backend_tests": [
        T("Chaaron tools list mein", tools_list(names_include=["add_to_cart", "view_cart", "remove_from_cart", "checkout"])),
        T("Descriptions hain", tools_list(descriptions=["add_to_cart", "view_cart", "checkout"])),
        T("add_to_cart: product_id required, qty default", tools_list(required={"add_to_cart": ["product_id"]}, props={"add_to_cart": {"product_id": "integer", "qty": "integer"}})),
        T("Khaali cart", call("view_cart", {}, json_text={"total": 0, "items": []})),
        T("add mouse × 2", add(1, 2, text="Wireless Mouse × 2 cart mein (cart mein total 2)")),
        T("qty na do: 1", add(3, text="USB-C Cable × 1 cart mein (cart mein total 1)")),
        T("add ke baad view: total 1598", add(1, 2), call("view_cart", {}, json_text={"total": 1598, "items": [{"product_id": 1, "name": "Wireless Mouse", "qty": 2, "line_total": 1598}]})),
        T("Wahi product dobara: qty jud jati hai", add(1, 2), add(1, 3, text="Wireless Mouse × 3 cart mein (cart mein total 5)"), call("view_cart", {}, json_text={"total": 3995})),
        T("Do alag products ka total", add(1, 1), add(3, 2), call("view_cart", {}, json_text={"total": 1197})),
        T("Stock se zyada → isError", add(2, 5, is_error=True, text_contains=["4"])),
        T("Cart + nayi qty stock se zyada → isError", add(2, 3), add(2, 2, is_error=True)),
        T("Anjaana product → isError", add(99, 1, is_error=True, text_contains=["99"])),
        T("qty 0 → isError", add(1, 0, is_error=True)),
        T("remove: cart se hatao", add(1, 2), call("remove_from_cart", {"product_id": 1}), call("view_cart", {}, json_text={"total": 0, "items": []})),
        T("remove: jo cart mein nahi → isError", call("remove_from_cart", {"product_id": 3}, is_error=True)),
        T("Khaali cart ka checkout → isError", call("checkout", {}, is_error=True, text_contains=["khaali"])),
        T("checkout: order + cart khaali", add(1, 2), call("checkout", {}, text="Order ho gaya: total Rs 1598"), call("view_cart", {}, json_text={"total": 0, "items": []})),
        T("checkout ke baad stock ghata", add(2, 4), call("checkout", {}), add(2, 1, is_error=True)),
    ],
}
