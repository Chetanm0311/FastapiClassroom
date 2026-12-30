"""Demo 03: vector store and top-k search."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from minirag import KB, cosine, embed


class MiniStore:
    """Smallest possible vector store: a list of (id, vector, metadata). Search compares against every item (brute force)."""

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
print(f"The store holds {len(store.items)} chunks.\n")

for q in ["how much does shipping cost", "my phone arrived broken", "can I pay with UPI"]:
    print(f"Q: {q}")
    for score, item in store.search(q, k=3):
        print(f"   {score:4.2f} {'█' * int(score * 40):<28} {item['id']}")
    print()

print("--- Metadata filter: search only chunks with group='account' ---")
for score, item in store.search("how much does shipping cost", k=3, where={"group": "account"}):
    print(f"   {score:4.2f} {item['id']}")

print("\nNote: an out-of-scope question still returns results, but the score is close to 0:")
for score, item in store.search("what is the capital of France", k=2):
    print(f"   {score:4.2f} {item['id']}   <- this score lets the bot answer \"I don't know\"")
