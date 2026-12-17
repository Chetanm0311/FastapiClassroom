"""MCP Lab 4 · Resources: store policies (fixed URIs) and a product card (URI template)."""
from .mcp_common import T, read, resources_list, templates_list

SERVER = '''from mcp.server import MCPServer

mcp = MCPServer("shop-resources")

CATALOG = {
    1: {"name": "Wireless Mouse", "category": "electronics", "price": 799, "stock": 10},
    2: {"name": "Mechanical Keyboard", "category": "electronics", "price": 2499, "stock": 4},
    3: {"name": "Cotton T-Shirt", "category": "fashion", "price": 499, "stock": 25},
}


#<<TODO Resource "shop://policy/returns": text return karo jisme "7 din" likha ho (return policy)
@mcp.resource("shop://policy/returns")
def returns_policy() -> str:
    """DesiKart ki return policy."""
    return "Delivery ke 7 din ke andar return ho sakta hai (unused aur original packaging mein). Refund 5 se 7 working days mein aata hai."
#--stub
#>>


#<<TODO Resource "shop://policy/delivery": text mein "499" likha ho (499 rupaye se upar delivery free, chhote orders par 49 rupaye)
@mcp.resource("shop://policy/delivery")
def delivery_policy() -> str:
    """DesiKart ki delivery policy."""
    return "499 rupaye se upar ke orders par delivery free hai. Chhote orders par 49 rupaye lagte hain."
#--stub
#>>


#<<TODO Resource TEMPLATE "shop://product/{product_id}": product_id (int) se CATALOG mein dhundo. Mile to f"{naam} ({category}): Rs {price}, stock {stock}" return karo. Na mile to ValueError(f"Product {product_id} nahi mila")
@mcp.resource("shop://product/{product_id}")
def product_card(product_id: int) -> str:
    """Ek product ka chhota card."""
    product = CATALOG.get(product_id)
    if product is None:
        raise ValueError(f"Product {product_id} nahi mila")
    return f"{product['name']} ({product['category']}): Rs {product['price']}, stock {product['stock']}"
#--stub
#>>


if __name__ == "__main__":
    mcp.run()
'''

LAB = {
    "id": "mcp-resources", "number": "04", "emoji": "📄", "short": "Store Policies", "title": "Resources: Policies aur Product Cards", "level": "Medium", "type": "mcp",
    "story": "📚 Policy koi **kaam** nahi, **padhne ki cheez** hai, to tool nahi, **resource**. Har resource ka ek **URI** (address). Aur 1000 products ke 1000 resources likhne ki jagah ek **template**: `shop://product/{product_id}`.",
    "tasks": [
        "Do fixed resources: `shop://policy/returns` (\"7 din\") aur `shop://policy/delivery` (\"499\")",
        "Ek **template** resource `shop://product/{product_id}`: product ka card (na mile to `ValueError`)",
        "Inspector mein 📖 Read dabake dekho: URI ke `{product_id}` ki jagah apni value daalo",
    ],
    "manual": ["Resources mein 2 fixed + Templates mein 1 dikhe", "`shop://policy/returns` ko 📖 Read karo", "Template mein `shop://product/2` Read karo: Mechanical Keyboard ka card", "`shop://product/99` Read karo: **JSON-RPC error** dikhe (tool ke `isError` se alag!)"],
    "hints": [
        "Decorator mein URI do: `@mcp.resource(\"shop://policy/returns\")`. Function sirf **text** return karta hai.",
        "Template mein `{product_id}` ka naam function ke argument ke naam jaisa hi hona chahiye.",
        "Type hint `product_id: int` hai to SDK URI ke text ko khud int bana deta hai.",
        "Na mile par `ValueError` phenko: SDK use protocol error bana deta hai.",
    ],
    "files": {"server.py": SERVER},
    "backend_tests": [
        T("Fixed resources list mein", resources_list(uris_include=["shop://policy/returns", "shop://policy/delivery"])),
        T("Template list mein", templates_list(templates_include=["shop://product/{product_id}"])),
        T("returns policy: '7 din'", read("shop://policy/returns", text_contains=["7 din"])),
        T("delivery policy: '499'", read("shop://policy/delivery", text_contains=["499", "49 rupaye"])),
        T("product/2 ka card", read("shop://product/2", text="Mechanical Keyboard (electronics): Rs 2499, stock 4")),
        T("product/1 ka card", read("shop://product/1", text="Wireless Mouse (electronics): Rs 799, stock 10")),
        T("product/99 → error", read("shop://product/99", rpc_error=True)),
        T("Anjaana URI → error", read("shop://nahi/hai", rpc_error=True)),
    ],
}
