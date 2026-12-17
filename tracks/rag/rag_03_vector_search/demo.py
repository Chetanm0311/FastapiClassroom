"""Demo 03: vector store aur top-k search."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from minirag import KB, cosine, embed


class MiniStore:
    """Sabse chhota vector store: (id, vector, metadata) ki list. Search = sabse compare karo (brute force)."""

    def __init__(self):
        self.items = []

    def add(self, item_id, text, **metadata):
        self.items.append({"id": item_id, "vector": embed(text), "text": text, "meta": metadata})

    def search(self, query, k=3, where=None):
        qv = embed(query)
        pool = [it for it in self.items if not where or all(it["meta"].get(key) == val for key, val in where.items())]
        scored = [(cosine(qv, it["vector"]), it) for it in pool]
        scored.sort(key=lambda pair: pair[0], reverse=True)
        return scored[:k]


store = MiniStore()
for doc in KB:
    group = "orders" if doc["id"] in {"returns", "delivery", "shipping_fee", "cancel", "damaged"} else "account"
    store.add(doc["id"], doc["title"] + ". " + doc["text"], group=group)
print(f"Store mein {len(store.items)} chunks hain.\n")

for q in ["how much does shipping cost", "my phone arrived broken", "can I pay with UPI"]:
    print(f"Q: {q}")
    for score, item in store.search(q, k=3):
        print(f"   {score:4.2f} {'█' * int(score * 40):<28} {item['id']}")
    print()

print("--- Metadata filter: sirf group='account' ke chunks mein dhundo ---")
for score, item in store.search("how much does shipping cost", k=3, where={"group": "account"}):
    print(f"   {score:4.2f} {item['id']}")

print("\nDhyan do: out-of-scope sawaal par bhi top-3 aate hain, par score ~0 hota hai:")
for score, item in store.search("what is the capital of France", k=2):
    print(f"   {score:4.2f} {item['id']}   <- isi score se bot 'nahi pata' bol sakta hai")
