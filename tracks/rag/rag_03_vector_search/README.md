# 03 · Vector Search: Finding the Closest Chunks 🏆

## 🎯 What you will learn
- What a **vector store** holds and which operations it offers.
- How to rank chunks by cosine similarity and return the **top-k**.
- How to narrow a search with a **metadata filter**.
- Why brute force is enough for learning and when to switch to **ANN**.
- Why the **score** matters, so the bot can say "I don't know".

## 📖 Story
DesiKart now has vectors for its 500 chunks. A customer asks a question. Which three chunks should go into the prompt?

**The direct approach:** embed the question, **compare it with every chunk**, and keep the **top-k** chunks with the highest cosine score. A **vector store** packages exactly this behaviour. 🗄

### 😄 Funny scene
![Class topper](story-scene.svg)

### 🗄 Vector search flow
![Vector search flow](animation.svg)

## 🧠 Concept
A **vector store** holds chunks, their vectors, optional **metadata** (for example `{"group": "orders"}`), and a `search` function.

| Operation | Purpose |
|---|---|
| **add(id, vector, meta)** | Put a chunk into the store |
| **search(query_vector, k)** | Return the k most similar chunks |
| **filter (metadata)** | Narrow by a condition first (for example orders only), then take the top-k |
| **delete(id)** | Remove an outdated chunk |

### Brute force vs ANN
| | Brute force (what we build) | ANN (Approximate Nearest Neighbour) |
|---|---|---|
| How | Compare with every vector | A smart index (HNSW, IVF) needs far fewer comparisons |
| Chunks | Fine up to thousands | Millions and beyond |
| Result | Exactly correct | Nearly correct, much faster |
| Tools | Your own code | FAISS, Chroma, Qdrant, pgvector |

> Learn with brute force first. **The idea is identical**; tools only become necessary when the data grows.

**Using the score:** top-k always returns something, even for an irrelevant question such as *"What is the capital of France?"*. So **inspect the score**. If it is very low, the bot should answer *"I don't know"* (module 5).

## 👨‍🏫 Building vector search in stages
Type each stage live and run it before moving on.

### Stage 1 · Rank every chunk against the question
```python
qv = embed(question)
scored = [(cosine(qv, v), text) for text, v in store]
scored.sort(reverse=True)  # highest score first
top = scored[:3]
```
**Explain:** embed the question once, compute the cosine against each stored vector, sort in descending order, and slice the first three. This is the whole algorithm.

### Stage 2 · Wrap it in a store
```python
class MiniStore:
    """Smallest possible vector store: a list of (id, vector, metadata)."""

    def __init__(self):
        self.items = []

    def add(self, item_id, text, **metadata):
        self.items.append(
            {"id": item_id, "vector": embed(text), "text": text, "meta": metadata}
        )
```
**Explain:** `add` embeds the text once, at insertion time, and keeps the vector next to the text and its metadata. Questions then never re-embed the documents.

**Try it:** add the 12 knowledge-base documents and print `len(store.items)`.

### Stage 3 · Search with an optional metadata filter
```python
def search(self, query, k=3, where=None):
    qv = embed(query)
    pool = [
        it for it in self.items
        if not where or all(it["meta"].get(key) == val for key, val in where.items())
    ]
    scored = [(cosine(qv, it["vector"]), it) for it in pool]
    scored.sort(key=lambda pair: pair[0], reverse=True)
    return scored[:k]
```
**Explain:** the filter runs first and builds a smaller `pool`. Only then are scores computed and the top-k selected. With `where=None` the whole store is searched.

**Try it:** search `"how much does shipping cost"` with and without `where={"group": "account"}` and compare the results.

### Stage 4 · Use the score to detect out-of-scope questions
```python
for score, item in store.search("what is the capital of France", k=2):
    print(f"{score:4.2f} {item['id']}")  # scores are close to 0
```
**Explain:** results always come back, but a score near 0 means nothing relevant exists. A threshold on this score is the first safety layer of a RAG bot.

> The complete, runnable version is in `demo.py`.

## 🧠 Key takeaways
| Concept | How to remember it |
|---|---|
| Vector store | A library with a very good search desk 🗄 |
| top-k | The k best matches, nothing more 🏆 |
| `k` | Large k adds noise, small k may miss context |
| Metadata filter | Narrow the shelf, then search |
| Score | The confidence signal; low score means "I don't know" |
| ANN | A shortcut for millions of vectors, same idea |

## 🔁 Search flow
```mermaid
flowchart LR
    Q[❓ Question] --> QV[🧮 Query vector]
    QV --> S{📏 Cosine with every chunk}
    S --> T[🏆 Top-k]
    ST[(🗄 Vector store)] --> S
    T --> P[📎 Into the prompt]
```

## 🧑‍🍳 Code line by line
![Code walkthrough](code-walkthrough.svg)

## ▶️ Run it
```bash
cd tracks/rag/rag_03_vector_search
python demo.py
```
In the Classroom, open the **▶ Demo** tab. It shows the `MiniStore` class, the top-3 for three questions (with score bars), a metadata filter, and an out-of-scope question whose score is close to 0.

## ✍️ Practice (✍ Exercise tab)
| Level | Task | Concept |
|---|---|---|
| 1 | `top_k(query_vec, items, k)` | Compute scores, sort, slice |
| 2 | `search_with_filter(...)` | Filter by metadata, then top-k |
| 3 | `MiniStore` class | add / search / delete / len |

## 🧪 Try it yourself
1. Change `k` from 3 to 1 and to 5. Which results become noise?
2. Search with `where={"group": "orders"}` and compare with the unfiltered result.
3. Add a `delete(item_id)` method to `MiniStore` and verify the item no longer appears.

## 🧩 Micro Project
**🧠 Semantic Search:** write cosine search inside your `/api/semantic` endpoint and watch the score bars in the frontend.

## 🎯 Quiz
1. What is the effect of `k` in top-k? *(large k adds more context but more noise; small k gives less context)*
2. When is a metadata filter useful? *(when you must search only one category, user, or language)*
3. Why use ANN? *(comparing against every vector is too slow at millions of vectors)*
