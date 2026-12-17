# 03 · Vector Search: sabse paas wale chunks 🏆

## 📖 Story
Ab DesiKart ke 500 chunks ke vectors hain. Customer ne sawaal poocha. Kaun se 3 chunks prompt mein jayenge?
**Seedha tareeka:** sawaal ka vector banao, **har chunk se compare** karo, aur sabse zyada cosine wale **top-k** utha lo. Isi cheez ko **vector store** karta hai. 🗄️

### 😄 Funny scene
![Class ka topper](story-scene.svg)

### 🗄️ Vector search ka flow
![Vector search flow](animation.svg)

## 🧠 Concept
**Vector store** = chunks + unke vectors + (optional) **metadata** (jaise `{"group": "orders"}`) jo hum rakhte hain, aur ek `search` function.

| Cheez | Kaam |
|---|---|
| **add(id, vector, meta)** | chunk store mein daalo |
| **search(query_vector, k)** | sabse milte-julte k chunks |
| **filter (metadata)** | pehle shart se chhanto (jaise sirf orders wale), phir top-k |
| **delete(id)** | purana chunk hatao |

### Brute force vs ANN
| | Brute force (hum jo kar rahe hain) | ANN (Approximate Nearest Neighbour) |
|---|---|---|
| Kaise | har vector se compare | smart index (HNSW, IVF) se kam comparisons |
| Chunks | hazaaron tak theek | lakhon-crore |
| Jawab | bilkul sahi | lagbhag sahi, bahut tez |
| Tools | tumhara code | FAISS, Chroma, Qdrant, pgvector |

> Pehle brute force se seekho: **idea wahi hai**, bas data bada hone par tools use karte hain.

**Score ka istemal:** top-k hamesha milte hain, chahe sawaal bekaar ho (*France ki capital?*). Isliye **score dekho**: bahut kam hai to bot ko bolna chahiye *"nahi pata"* (module 5).

```mermaid
flowchart LR
    Q[❓ Sawaal] --> QV[🧮 Query vector]
    QV --> S{📏 Har chunk se cosine}
    S --> T[🏆 Top-k]
    ST[(🗄️ Vector store)] --> S
    T --> P[📎 Prompt mein]
```

## 🧑‍🍳 Code line by line
![Code walkthrough](code-walkthrough.svg)

```python
qv = embed(question)
scored = [(cosine(qv, v), text) for text, v in store]
scored.sort(reverse=True)       # bade score pehle
top = scored[:3]
```

## ▶ Demo chalao
**▶ Demo** tab: `MiniStore` class, teen sawaalon ke top-3 (score bars ke saath), metadata filter, aur out-of-scope sawaal jiska score ~0 aata hai.

## ✍️ Practice (✍️ Exercise tab)
| Level | Kaam | Concept |
|---|---|---|
| 1 | `top_k(query_vec, items, k)` | score nikalo, sort, slice |
| 2 | `search_with_filter(...)` | metadata se chhanto, phir top-k |
| 3 | `MiniStore` class | add / search / delete / len |

## 🧩 Micro Project
**🧠 Semantic Search**: apne `/api/semantic` mein cosine search likho aur frontend mein score bars dekho.

## 🎯 Quiz
1. Top-k ke `k` ka asar? *(bada k = zyada context par zyada shor; chhota k = kam context)*
2. Metadata filter kab kaam aata hai? *(sirf ek category / user / language ke chunks mein dhundna ho)*
3. ANN kyun? *(crore vectors par har baar sab se compare karna dheema hai)*
