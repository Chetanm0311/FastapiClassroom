"""MCP Lab 7 · Capstone: the DesiKart Assistant (tools + typed output + resource + prompt)."""
from .mcp_common import T, call, get_prompt, prompts_list, read, resources_list, tools_list

SERVER = '''from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from pydantic import BaseModel

mcp = MCPServer("desikart-assistant")

CATALOG = {
    1: {"id": 1, "name": "Wireless Mouse", "category": "electronics", "price": 799, "stock": 10},
    2: {"id": 2, "name": "Mechanical Keyboard", "category": "electronics", "price": 2499, "stock": 4},
    3: {"id": 3, "name": "Cotton T-Shirt", "category": "fashion", "price": 499, "stock": 25},
    4: {"id": 4, "name": "Running Shoes", "category": "fashion", "price": 1999, "stock": 0},
}
ORDERS: list[dict] = []


class OrderResult(BaseModel):
    """Typed return: SDK iska 'outputSchema' banata hai aur jawab mein 'structuredContent' deta hai."""
    order_id: int
    product: str
    qty: int
    total: int
    stock_left: int


def find_product(name: str):
    """Naam ka koi hissa (chhota/bada farak nahi) jo match kare, wo pehla product; warna None."""
    return next((p for p in CATALOG.values() if name.lower() in p["name"].lower()), None)


@mcp.tool()
def search_products(query: str = "", max_price: int | None = None) -> list[dict]:
    """DesiKart ke products dhundo. query naam ya category mein dhundhta hai (khaali = saare), max_price rupaye mein upar ki seema."""
    found = [p for p in CATALOG.values() if query.lower() in (p["name"] + " " + p["category"]).lower()]
    return [p for p in found if max_price is None or p["price"] <= max_price]


@mcp.tool()
def check_stock(product_name: str) -> str:
    """Product ke NAAM se batata hai ki stock mein hai ya nahi aur kitne piece bache hain."""
    product = find_product(product_name)
    if product is None:
        raise ToolError(f"'{product_name}' naam ka koi product nahi mila. search_products se dekho.")
    return f"{product['name']}: {product['stock']} piece bache hain" if product["stock"] else f"{product['name']}: abhi stock mein nahi hai"


#<<TODO Tool "create_order(product_name: str, qty: int = 1) -> OrderResult": find_product se product lo (na mile to ToolError). qty < 1 ho to ToolError("qty 1 ya zyada honi chahiye"). qty stock se zyada ho to ToolError(f"Stock mein sirf {stock} bache hain"). Warna stock ghatao, order_id = ORDERS ki ginti + 1, ORDERS mein jodo aur OrderResult(order_id, product (naam), qty, total = price × qty, stock_left) return karo
@mcp.tool()
def create_order(product_name: str, qty: int = 1) -> OrderResult:
    """Ek product ka order lagata hai (stock ghatata hai). product_name ka sirf ek hissa bhi chalega."""
    product = find_product(product_name)
    if product is None:
        raise ToolError(f"'{product_name}' naam ka koi product nahi mila. search_products se dekho.")
    if qty < 1:
        raise ToolError("qty 1 ya zyada honi chahiye")
    if qty > product["stock"]:
        raise ToolError(f"Stock mein sirf {product['stock']} bache hain")
    product["stock"] -= qty
    order_id = len(ORDERS) + 1
    ORDERS.append({"order_id": order_id, "product": product["name"], "qty": qty})
    return OrderResult(order_id=order_id, product=product["name"], qty=qty, total=product["price"] * qty, stock_left=product["stock"])
#--stub
#>>


#<<TODO Resource "shop://policy/returns": text mein "7 din" likha ho
@mcp.resource("shop://policy/returns")
def returns_policy() -> str:
    """DesiKart ki return policy."""
    return "Delivery ke 7 din ke andar return ho sakta hai (unused, original packaging). Refund 5 se 7 working days mein."
#--stub
#>>


#<<TODO Prompt "daily_report(date: str) -> str": f"{date} ki sales ka report likho: kitne orders, kul kamai aur sabse zyada bikne wala product. Pehle zaroori tools se data lao." return karo
@mcp.prompt()
def daily_report(date: str) -> str:
    """Kisi din ki sales ka report likhwane ka prompt."""
    return f"{date} ki sales ka report likho: kitne orders, kul kamai aur sabse zyada bikne wala product. Pehle zaroori tools se data lao."
#--stub
#>>


if __name__ == "__main__":
    mcp.run()
'''

LAB = {
    "id": "mcp-capstone", "number": "07", "emoji": "🏁", "short": "DesiKart Assistant", "title": "Capstone: DesiKart Assistant", "level": "Hard", "type": "mcp",
    "story": "🏁 **Grand finale!** Ek poora MCP server: **tools** (dhundo, stock dekho, **order lagao**), ek **resource** (return policy) aur ek **prompt** (daily report). `create_order` ka jawab **typed** hai: SDK use `structuredContent` ke roop mein deta hai, jo machine ke liye saaf JSON hai. Aur jab ye ban jaye, Inspector ke **🤖 Model se pucho** se asli local AI se test karo!",
    "tasks": [
        "Tool `create_order(product_name, qty=1) -> OrderResult`: naam se product, saare saaf `ToolError`s, stock ghatao",
        "Resource `shop://policy/returns` (\"7 din\")",
        "Prompt `daily_report(date)`",
        "`search_products` aur `check_stock` pehle se hain: unke descriptions padho, aur dekho model unhe kaise use karta hai",
    ],
    "manual": ["`create_order {\"product_name\": \"mouse\", \"qty\": 2}`: structuredContent mein `order_id`, `total` 1598", "`create_order {\"product_name\": \"shoes\"}`: **isError** (stock nahi)", "Resource aur Prompt Inspector mein Read/Get karo", "🤖 Model se pucho: *\"Mechanical Keyboard stock mein hai kya, aur 2 order kar do\"* (Ollama chalu ho to)"],
    "hints": [
        "`find_product(product_name)` pehle se likha hai: `None` aaye to `ToolError`.",
        "Validation ka order: product, phir `qty < 1`, phir stock. Sab ke baad hi stock ghatao.",
        "`OrderResult(...)` return karne se SDK `structuredContent` khud banata hai.",
        "`order_id = len(ORDERS) + 1`, aur ORDERS mein jodna mat bhoolna.",
    ],
    "files": {"server.py": SERVER},
    "backend_tests": [
        T("Teeno tools list mein", tools_list(names_include=["search_products", "check_stock", "create_order"])),
        T("Descriptions", tools_list(descriptions=["search_products", "check_stock", "create_order"])),
        T("create_order: product_name required, qty default", tools_list(required={"create_order": ["product_name"]}, props={"create_order": {"product_name": "string", "qty": "integer"}})),
        T("Order: structured result", call("create_order", {"product_name": "mouse", "qty": 2}, structured={"order_id": 1, "product": "Wireless Mouse", "qty": 2, "total": 1598, "stock_left": 8})),
        T("qty default 1", call("create_order", {"product_name": "T-Shirt"}, structured={"order_id": 1, "product": "Cotton T-Shirt", "qty": 1, "total": 499, "stock_left": 24})),
        T("Doosra order: id 2", call("create_order", {"product_name": "mouse"}), call("create_order", {"product_name": "keyboard"}, structured={"order_id": 2, "product": "Mechanical Keyboard", "total": 2499})),
        T("Stock ghata (check_stock)", call("create_order", {"product_name": "mouse", "qty": 2}), call("check_stock", {"product_name": "mouse"}, text="Wireless Mouse: 8 piece bache hain")),
        T("Stock se zyada → isError", call("create_order", {"product_name": "keyboard", "qty": 5}, is_error=True, text_contains=["4"])),
        T("Stock 0 → isError", call("create_order", {"product_name": "shoes"}, is_error=True)),
        T("Anjaana product → isError", call("create_order", {"product_name": "laptop"}, is_error=True, text_contains=["laptop"])),
        T("qty 0 → isError", call("create_order", {"product_name": "mouse", "qty": 0}, is_error=True)),
        T("Resource: return policy", resources_list(uris_include=["shop://policy/returns"]), read("shop://policy/returns", text_contains=["7 din"])),
        T("Prompt: daily_report", prompts_list(names_include=["daily_report"], args={"daily_report": ["date"]}), get_prompt("daily_report", {"date": "2025-01-05"}, text_contains=["2025-01-05", "report"], first_role="user")),
    ],
}
