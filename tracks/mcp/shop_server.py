"""DesiKart ka sample MCP server: 3 tools + 2 resources + 1 prompt.

Ye wahi cheezein hain jo tum modules mein khud banana seekhoge. Demos isi server se baat karte hain.
Chalane ka tareeka (host ye khud karta hai):  python shop_server.py     (stdio par MCP protocol bolta hai)
IMPORTANT: stdio server stdout par SIRF protocol likhta hai. Isliye yahan kahin print() nahi hai.
"""
from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError

mcp = MCPServer("desikart-shop")

CATALOG = {
    1: {"id": 1, "name": "Wireless Mouse", "category": "electronics", "price": 799, "stock": 10},
    2: {"id": 2, "name": "Mechanical Keyboard", "category": "electronics", "price": 2499, "stock": 4},
    3: {"id": 3, "name": "Cotton T-Shirt", "category": "fashion", "price": 499, "stock": 25},
    4: {"id": 4, "name": "Running Shoes", "category": "fashion", "price": 1999, "stock": 0},
    5: {"id": 5, "name": "Basmati Rice 5kg", "category": "grocery", "price": 650, "stock": 40},
    6: {"id": 6, "name": "USB-C Cable", "category": "electronics", "price": 199, "stock": 100},
}


@mcp.tool()
def search_products(query: str = "", max_price: int | None = None) -> list[dict]:
    """DesiKart ke products dhundo. query product ke naam ya category mein dhundhta hai (khaali = saare products). max_price rupaye mein upar ki seema hai."""
    found = [p for p in CATALOG.values() if query.lower() in (p["name"] + " " + p["category"]).lower()]
    if max_price is not None:
        found = [p for p in found if p["price"] <= max_price]
    return found


@mcp.tool()
def get_product(product_id: int) -> dict:
    """Ek product ki poori detail (naam, category, price, stock) product_id se."""
    if product_id not in CATALOG:
        raise ToolError(f"Product {product_id} nahi mila. search_products se sahi id dhundo.")
    return CATALOG[product_id]


@mcp.tool()
def check_stock(product_name: str) -> str:
    """Product ke NAAM se batata hai ki wo stock mein hai ya nahi aur kitne piece bache hain. Naam ka sirf ek hissa bhi chalega, jaise 'shoes'."""
    matches = [p for p in CATALOG.values() if product_name.lower() in p["name"].lower()]
    if not matches:
        raise ToolError(f"'{product_name}' naam ka koi product nahi mila. search_products se dekho.")
    product = matches[0]
    return f"{product['name']}: {product['stock']} piece bache hain" if product["stock"] else f"{product['name']}: abhi stock mein nahi hai"


@mcp.resource("shop://policy/returns")
def returns_policy() -> str:
    """DesiKart ki return policy."""
    return "Product delivery ke 7 din ke andar return ho sakta hai, agar wo unused aur original packaging mein ho. Refund 5 se 7 working days mein aata hai."


@mcp.resource("shop://product/{product_id}")
def product_card(product_id: int) -> str:
    """Ek product ka chhota card (text)."""
    if product_id not in CATALOG:
        raise ValueError(f"Product {product_id} nahi mila")
    p = CATALOG[product_id]
    return f"{p['name']} ({p['category']}): Rs {p['price']}, stock {p['stock']}"


@mcp.prompt()
def order_summary(order_id: int) -> str:
    """Kisi order ka summary likhwane ka prompt."""
    return f"Order {order_id} ka summary likho: kaun se items, total rakam, aur abhi ka status. Pehle zaroori tools se data lao."


if __name__ == "__main__":
    mcp.run()
