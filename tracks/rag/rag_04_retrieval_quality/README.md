# 04 · Retrieval ki quality: andaaza nahi, naapo 📊

## 📖 Story
Chotu: *"Mera search mast chal raha hai!"* Meena: *"Kaise pata?"* Chotu: *"Do-teen sawaal try kiye, theek aaye."*
Meena ne 8 sawaalon ki list banayi aur har ek ka **sahi doc** likha. Score aaya: **sirf 25%** sawaal sahi doc top mein laaye. 😳
Seekh: RAG ka sabse bada bug aksar **galat chunk milna** hota hai, LLM nahi. Aur use **naap** ke hi sudhaar sakte ho.

### 😄 Funny scene
![Keyword vs semantic](story-scene.svg)

### 🎯 Quality ka flow
![Retrieval quality flow](animation.svg)

## 🧠 Concept
### Teen tarah ka search
| | Keyword | Semantic (embedding) | Hybrid |
|---|---|---|---|
| Kaise | shabd milte hain? | matlab milta hai? | dono ke score milao |
| Accha kab | exact naam, code, `SAVE10`, model number | alag shabd, same matlab | asli data (aksar sabse safe) |
| Kamzori | `refund` ≠ `refunds` ≠ `return` | exact naam kabhi chook sakta hai | do cheezein sambhalni |

**Hybrid ka formula:** `score = alpha × keyword + (1 − alpha) × semantic` (pehle dono ko 0 se 1 par laao, `normalize`).

### Naapne ke do metrics
| Metric | Sawaal | Kaise |
|---|---|---|
| **hit@k** | Sahi doc top-k mein hai? | `True`/`False`, phir average |
| **MRR** | Sahi doc kitne number par? | `1 / rank`, phir average (rank 1 = 1.0, rank 2 = 0.5, rank 3 = 0.33) |

```python
def hit_at_k(ranked_ids, relevant_id, k):
    return relevant_id in ranked_ids[:k]
```

> **Test set** banao: 20–50 asli sawaal + unka sahi doc. Har badlaav (chunk size, model, alpha) ke baad score dekho. Yahi RAG ki **unit testing** hai.

```mermaid
flowchart LR
    TS[📝 Test sawaal + sahi doc] --> R[🔎 Retrieval chalao]
    R --> M[📊 hit@k, MRR]
    M --> C{Score badha?}
    C -->|haan| K[✅ Badlaav rakho]
    C -->|nahi| U[↩️ Wapas lo]
```

## 🧑‍🍳 Code line by line
![Code walkthrough](code-walkthrough.svg)

## ▶ Demo chalao
**▶ Demo** tab: 8 sawaalon par keyword, semantic aur hybrid ka **score card** (hit@1, hit@3, MRR). Agar tumhara **Ollama chal raha hai** to ek **`ollama` column** bhi judta hai: asli embeddings ka mukabla.

> **Imaandaari ki baat:** demo mein semantic isliye 1.00 aata hai kyunki toy embedding mein synonyms pehle se daale hain. Asli data par apna naap lo, aksar hybrid sabse safe nikalta hai.

## ✍️ Practice (✍️ Exercise tab)
| Level | Kaam | Concept |
|---|---|---|
| 1 | `keyword_score(query, text)` | unique shabdon ka overlap |
| 2 | `hit_at_k` aur `reciprocal_rank` | quality ke metrics |
| 3 | `normalize` aur `hybrid_scores` | scores ko milana |

## 🧩 Micro Project
**📊 Eval Dashboard**: test sawaalon par hit@3 aur MRR nikalo aur har sawaal ke ✅/❌ dekho.

## 🎯 Quiz
1. MRR 1.0 ka matlab? *(har sawaal ka sahi doc rank 1 par)*
2. Hybrid mein pehle `normalize` kyun? *(keyword aur cosine ke scores alag paimane par hote hain)*
3. Sirf 3 sawaal test karna kyun kaafi nahi? *(sanyog se accha dikh sakta hai: bada test set chahiye)*
