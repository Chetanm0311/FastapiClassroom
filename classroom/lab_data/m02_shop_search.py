"""MCP Lab 2 · Shop search tools (structured results + ToolError)."""
from .mcp_common import T, call, tools_list

CATALOG = {
    1: {"id": 1, "name": "Wireless Mouse", "category": "electronics", "price": 799, "stock": 10},
    2: {"id": 2, "name": "Mechanical Keyboard", "category": "electronics", "price": 2499, "stock": 4},
    3: {"id": 3, "name": "Cotton T-Shirt", "category": "fashion", "price": 499, "stock": 25},
    4: {"id": 4, "name": "Running Shoes", "category": "fashion", "price": 1999, "stock": 0},
    5: {"id": 5, "name": "Basmati Rice 5kg", "category": "grocery", "price": 650, "stock": 40},
    6: {"id": 6, "name": "USB-C Cable", "category": "electronics", "price": 199, "stock": 100},
}

SERVER = '''from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError

mcp = MCPServer("shop-search")

CATALOG = {
    1: {"id": 1, "name": "Wireless Mouse", "category": "electronics", "price": 799, "stock": 10},
    2: {"id": 2, "name": "Mechanical Keyboard", "category": "electronics", "price": 2499, "stock": 4},
    3: {"id": 3, "name": "Cotton T-Shirt", "category": "fashion", "price": 499, "stock": 25},
    4: {"id": 4, "name": "Running Shoes", "category": "fashion", "price": 1999, "stock": 0},
    5: {"id": 5, "name": "Basmati Rice 5kg", "category": "grocery", "price": 650, "stock": 40},
    6: {"id": 6, "name": "USB-C Cable", "category": "electronics", "price": 199, "stock": 100},
}


#<<TODO Tool "search_products(query: str = "", max_price: int | None = None) -> list[dict]": query product ke naam ya category mein dhundo (chhota/bada farak nahi, khaali query = saare). max_price ho to price <= max_price wale hi. Docstring zaroor likho (model isi se tool chunta hai)
@mcp.tool()
def search_products(query: str = "", max_price: int | None = None) -> list[dict]:
    """DesiKart ke products dhundo. query naam ya category mein dhundhta hai (khaali = saare products). max_price rupaye mein upar ki seema hai."""
    found = [p for p in CATALOG.values() if query.lower() in (p["name"] + " " + p["category"]).lower()]
    if max_price is not None:
        found = [p for p in found if p["price"] <= max_price]
    return found
#--stub
#>>


#<<TODO Tool "get_product(product_id: int) -> dict": product dict return karo. Na mile to ToolError(f"Product {product_id} nahi mila. search_products se dekho.")
@mcp.tool()
def get_product(product_id: int) -> dict:
    """Ek product ki poori detail (naam, category, price, stock) product_id se."""
    if product_id not in CATALOG:
        raise ToolError(f"Product {product_id} nahi mila. search_products se dekho.")
    return CATALOG[product_id]
#--stub
#>>


if __name__ == "__main__":
    mcp.run()
'''


def found(*ids):
    return {"result": [CATALOG[i] for i in ids]}


LAB = {
    "id": "mcp-search", "number": "02", "emoji": "🔍", "short": "Shop Search", "title": "Shop Search Tools", "level": "Easy", "type": "mcp",
    "story": "🛍️ Ab tools **asli data** par. Model ko DesiKart ke products dhundne ka haath do: `search_products` (naam/category/price se) aur `get_product` (ek ki detail). Galat id par **saaf error** do, taaki model khud sudhaar sake.",
    "tasks": [
        "`search_products(query=\"\", max_price=None)`: naam ya category mein dhundo, price limit lagao, `list[dict]` return karo",
        "`get_product(product_id)`: dict return karo, na mile to `ToolError` (saaf message ke saath)",
        "Dono ke **docstring** likho. Inspector mein dekho ki model ko description kaise dikhta hai",
    ],
    "manual": ["`search_products` ko `{\"query\": \"mouse\"}` se call karo", "`{\"max_price\": 300}` se call karo: sirf USB-C Cable", "`get_product` ko `{\"product_id\": 99}` se call karo: **isError: true** aur saaf message", "Trace mein `inputSchema` dekho: `query` aur `max_price` required nahi hain (default hai)"],
    "hints": [
        "List comprehension: `[p for p in CATALOG.values() if query.lower() in (...).lower()]`.",
        "Naam aur category dono mein dhundne ke liye: `(p[\"name\"] + \" \" + p[\"category\"]).lower()`.",
        "`raise ToolError(\"...\")` upar import hai. Message mein batao ki agla kadam kya ho (`search_products se dekho`).",
        "`list[dict]` return karoge to SDK `structuredContent` bhi bana dega.",
    ],
    "files": {"server.py": SERVER},
    "backend_tests": [
        T("tools/list mein search_products aur get_product", tools_list(names_include=["search_products", "get_product"])),
        T("Dono ka description hai", tools_list(descriptions=["search_products", "get_product"])),
        T("search_products ke arguments required nahi", tools_list(required={"search_products": []}, props={"search_products": {"query": "string"}})),
        T("get_product: product_id integer, required", tools_list(required={"get_product": ["product_id"]}, props={"get_product": {"product_id": "integer"}})),
        T("search 'mouse'", call("search_products", {"query": "mouse"}, structured=found(1))),
        T("Bina arguments: saare 6", call("search_products", {}, structured=found(1, 2, 3, 4, 5, 6))),
        T("max_price=300: sirf USB-C", call("search_products", {"max_price": 300}, structured=found(6))),
        T("category 'fashion'", call("search_products", {"query": "fashion"}, structured=found(3, 4))),
        T("Chhota/bada akshar farak nahi", call("search_products", {"query": "KEYBOARD"}, structured=found(2))),
        T("query + max_price saath", call("search_products", {"query": "electronics", "max_price": 1000}, structured=found(1, 6))),
        T("Kuch nahi mila → khaali list", call("search_products", {"query": "laptop"}, structured={"result": []})),
        T("get_product(2)", call("get_product", {"product_id": 2}, json_text={"id": 2, "name": "Mechanical Keyboard", "price": 2499})),
        T("get_product(99) → isError", call("get_product", {"product_id": 99}, is_error=True, text_contains=["99"])),
        T("get_product galat type → isError", call("get_product", {"product_id": "abc"}, is_error=True)),
    ],
}
