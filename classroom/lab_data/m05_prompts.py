"""MCP Lab 5 · Prompts: reusable templates that the USER picks."""
from .mcp_common import T, get_prompt, prompts_list

SERVER = '''from mcp.server import MCPServer

mcp = MCPServer("shop-prompts")


#<<TODO Prompt "order_summary(order_id: int) -> str": f"Order {order_id} ka summary likho: items, total aur status. Pehle zaroori tools se data lao." return karo (docstring bhi likho: menu mein wahi dikhta hai)
@mcp.prompt()
def order_summary(order_id: int) -> str:
    """Kisi order ka summary likhwane ka prompt."""
    return f"Order {order_id} ka summary likho: items, total aur status. Pehle zaroori tools se data lao."
#--stub
#>>


#<<TODO Prompt "review_reply(customer: str, rating: int) -> str": rating 2 ya kam ho to prompt mein "maafi" (vinamra maafi mangke madad ka waada), 3 ya zyada ho to "shukriya" kehte hue chhota jawab likhwao. Dono mein customer ka naam aur rating ho
@mcp.prompt()
def review_reply(customer: str, rating: int) -> str:
    """Customer ki review ka jawab likhwane ka prompt."""
    if rating <= 2:
        return f"{customer} ne {rating} star diye. Unhe vinamra tareeke se maafi maangte hue jawab likho aur madad ka waada karo."
    return f"{customer} ne {rating} star diye. Unhe shukriya kehte hue chhota sa jawab likho."
#--stub
#>>


if __name__ == "__main__":
    mcp.run()
'''

LAB = {
    "id": "mcp-prompts", "number": "05", "emoji": "💬", "short": "Prompt Library", "title": "Prompts: Ready-made Templates", "level": "Medium", "type": "mcp",
    "story": "💬 Seller roz wahi sawaal type karta hai. Server use **prompt template** de sakta hai: user ek command ki tarah chunta hai, arguments bharta hai, aur poora sahi-likha sawaal model ko jata hai. Dhyan do: prompt khud **kuch nahi karta**, bas template hai.",
    "tasks": [
        "`order_summary(order_id)`: summary maangne wala prompt",
        "`review_reply(customer, rating)`: rating **2 ya kam** par maafi wala, **3 ya zyada** par shukriya wala prompt",
        "Docstrings likho (host ke menu mein wahi dikhte hain)",
    ],
    "manual": ["Prompts mein 2 prompt dikhein, arguments ke naam ke saath", "`order_summary` ko `{\"order_id\": \"1042\"}` se ▶ Get karo", "`review_reply` ko rating `\"1\"` aur `\"5\"` se Get karo: alag tone", "Trace mein `prompts/get` ka jawab dekho: `messages` ki list"],
    "hints": [
        "Decorator `@mcp.prompt()`. Function ek **string** return kare to SDK use `user` message bana deta hai.",
        "Arguments user se **text** ki tarah aate hain, magar `rating: int` likhoge to SDK khud int bana dega.",
        "`if rating <= 2:` ek tone, warna doosra.",
        "Prompt mein wahi shabd rakho jo test mein maange gaye hain: `maafi` aur `shukriya`.",
    ],
    "files": {"server.py": SERVER},
    "backend_tests": [
        T("Dono prompts list mein", prompts_list(names_include=["order_summary", "review_reply"])),
        T("Arguments ke naam", prompts_list(args={"order_summary": ["order_id"], "review_reply": ["customer", "rating"]})),
        T("order_summary: id aur 'summary'", get_prompt("order_summary", {"order_id": "1042"}, text_contains=["1042", "summary"], first_role="user")),
        T("Alag id", get_prompt("order_summary", {"order_id": "7"}, text_contains=["Order 7"])),
        T("review_reply rating 1: maafi", get_prompt("review_reply", {"customer": "Ravi", "rating": "1"}, text_contains=["Ravi", "maafi"])),
        T("review_reply rating 2: maafi (seema)", get_prompt("review_reply", {"customer": "Ravi", "rating": "2"}, text_contains=["maafi"])),
        T("review_reply rating 3: shukriya (seema)", get_prompt("review_reply", {"customer": "Meena", "rating": "3"}, text_contains=["Meena", "shukriya"])),
        T("review_reply rating 5: shukriya", get_prompt("review_reply", {"customer": "Meena", "rating": "5"}, text_contains=["shukriya"])),
    ],
}
