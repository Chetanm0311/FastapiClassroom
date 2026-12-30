# 04 · Retrieval Quality: Measure, Don't Guess 📊

## 🎯 What you will learn
- The difference between keyword, semantic and hybrid search.
- How to combine scores with `normalize` and an `alpha` weight.
- How to measure retrieval with **hit@k** and **MRR**.
- Why a test set is the unit test of a RAG system.

## 📖 Story
Chotu: *"My search works great!"* Meena: *"How do you know?"* Chotu: *"I tried two or three questions and they looked fine."*

Meena wrote a list of 8 questions and recorded the **correct doc** for each. The result: **only 25%** of the questions returned the right doc at the top. 😳

Lesson: the biggest bug in a RAG system is usually **retrieving the wrong chunk**, not the LLM. You can only fix it reliably if you **measure** it.

### 😄 Funny scene
![Keyword vs semantic](story-scene.svg)

### 🎯 Quality flow
![Retrieval quality flow](animation.svg)

## 🧠 Concept
### Three kinds of search
| | Keyword | Semantic (embedding) | Hybrid |
|---|---|---|---|
| How | Do the words match? | Does the meaning match? | Combine both scores |
| Best for | Exact names, codes, `SAVE10`, model numbers | Different words, same meaning | Real data (often the safest) |
| Weakness | `refund` ≠ `refunds` ≠ `return` | May miss an exact name | Two things to maintain |

**Hybrid formula:** `score = alpha × keyword + (1 − alpha) × semantic`. First bring both scores to the range 0 to 1 with `normalize`.

### Two metrics
| Metric | Question | How |
|---|---|---|
| **hit@k** | Is the correct doc in the top-k? | `True`/`False`, then average |
| **MRR** | At which rank is the correct doc? | `1 / rank`, then average (rank 1 = 1.0, rank 2 = 0.5, rank 3 = 0.33) |

> Build a **test set** of 20 to 50 real questions with their correct docs. Re-check the score after every change (chunk size, model, alpha). This is the **unit testing** of RAG.

## 👨‍🏫 Building the evaluation in stages
### Stage 1 · The test set
```python
# (question, id of the correct doc)
CASES = [
    ("how do I get a refund", "returns"),
    ("what does shipping cost", "shipping_fee"),
    ("can I pay with a card", "payments"),
    # ...
]
```
**Explain:** each case pairs a real question with the doc that should be found. This list is your ground truth.

### Stage 2 · Keyword and semantic scores
```python
def words(text):
    return set(re.findall(r"[a-z0-9]+", text.lower()))


def keyword_scores(q):
    qw = words(q)
    return {d["id"]: len(qw & words(d["title"] + " " + d["text"])) for d in KB}


def semantic_scores(q):
    qv = embed(q)
    return {d["id"]: cosine(qv, embed(d["title"] + ". " + d["text"])) for d in KB}
```
**Explain:** keyword search counts unique words shared with the doc. Semantic search uses the cosine between embeddings.

### Stage 3 · Hybrid scores
```python
def normalize(scores):
    top = max(scores.values()) or 1
    return {k: v / top for k, v in scores.items()}


def hybrid_scores(q, alpha=0.5):
    kw, sem = normalize(keyword_scores(q)), normalize(semantic_scores(q))
    return {k: alpha * kw[k] + (1 - alpha) * sem[k] for k in kw}
```
**Explain:** keyword counts and cosine values live on different scales, so each is divided by its maximum before mixing.

### Stage 4 · The metrics
```python
def hit_at_k(ranked, relevant, k):
    return relevant in ranked[:k]


def reciprocal_rank(ranked, relevant):
    return 1 / (ranked.index(relevant) + 1) if relevant in ranked else 0.0
```
**Explain:** `hit_at_k` asks whether the correct doc is in the top k. `reciprocal_rank` rewards a higher rank. Averaging over all cases gives hit@k and MRR.

**Try it:** run the demo and compare the three methods on the score card.

> The complete, runnable version is in `demo.py`.

## 🧠 Key takeaways
| Concept | How to remember it |
|---|---|
| Keyword | Matches spelling 🔤 |
| Semantic | Matches meaning 🧠 |
| Hybrid | Both, weighted by `alpha` ⚖️ |
| hit@k | Did we find it at all? |
| MRR | How near the top did we find it? |
| Test set | The unit tests of RAG 📝 |

## 🔁 Evaluation loop
```mermaid
flowchart LR
    TS[📝 Test questions + correct docs] --> R[🔎 Run retrieval]
    R --> M[📊 hit@k, MRR]
    M --> C{Score improved?}
    C -->|yes| K[✅ Keep the change]
    C -->|no| U[↩ Roll back]
```

## 🧑‍🍳 Code line by line
![Code walkthrough](code-walkthrough.svg)

## ▶️ Run it
```bash
cd tracks/rag/rag_04_retrieval_quality
python demo.py
```
In the Classroom, open the **▶ Demo** tab. It prints a **score card** (hit@1, hit@3, MRR) for keyword, semantic and hybrid on 8 questions. If **Ollama is running**, an extra **`ollama` column** compares against real embeddings.

> **An honest note:** semantic scores 1.00 in the demo because the toy embedding already contains synonyms. On real data, measure for yourself. Hybrid often turns out to be the safest.

## ✍️ Practice (✍ Exercise tab)
| Level | Task | Concept |
|---|---|---|
| 1 | `keyword_score(query, text)` | Overlap of unique words |
| 2 | `hit_at_k` and `reciprocal_rank` | Quality metrics |
| 3 | `normalize` and `hybrid_scores` | Combining scores |

## 🧪 Try it yourself
1. Change `alpha` to 0.2 and 0.8. How do hit@1 and MRR change?
2. Add two more questions to `CASES`. Does any method break?
3. Find a case where keyword fails and explain why.

## 🧩 Micro Project
**📊 Eval Dashboard:** compute hit@3 and MRR on the test questions and show a ✅/❌ for every question.

## 🎯 Quiz
1. What does an MRR of 1.0 mean? *(the correct doc is at rank 1 for every question)*
2. Why `normalize` before hybrid? *(keyword and cosine scores are on different scales)*
3. Why are 3 test questions not enough? *(good results may be a coincidence; you need a larger test set)*
