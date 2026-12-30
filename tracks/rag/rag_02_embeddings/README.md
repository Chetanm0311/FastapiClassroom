# 02 · Embeddings: A Map of Words 🗺

## 🎯 What you will learn
- Why keyword search fails when two texts use different words for the same idea.
- What an **embedding** and a **vector** are.
- How **cosine similarity** measures how close two vectors are.
- How a toy embedding differs from a real one.

## 📖 Story
A customer wrote: *"When will my **refund** arrive?"* Chotu's FAQ says: *"**Return** policy: ..."*

To a computer, `refund` and `return` are **two different strings** with no letters or words in common. Keyword search fails! 😤

We need the computer to understand **meaning**. The way to do it: turn every text into a **list of numbers (a vector)** so that **similar meaning = nearby numbers**.

### 😄 Funny scene
![A map of words](story-scene.svg)

## 🎬 Animation: The embedding flow
![Embedding flow](animation.svg)

## 🧠 Concept
An **embedding** turns text into a vector (a list of numbers). Think of a **map** where every text is a **point**: texts with similar meaning sit close together.

| Term | Meaning |
|---|---|
| **Vector** | A list of numbers, such as `[0.12, -0.5, 0.9, ...]` |
| **Dimensions** | The length of the list (real models: 384 to 3072 numbers) |
| **Cosine similarity** | How much two vectors point in the same direction: `1` identical, `0` unrelated |

The **cosine** formula: `dot(a, b) / (norm(a) * norm(b))`

| Cosine | Meaning |
|---|---|
| ~1.0 | Almost identical |
| ~0.5 | Somewhat similar |
| ~0.0 | No relationship |

### Toy vs real embeddings (an honest comparison)
| | Toy (`minirag.embed`) | Real (Ollama `nomic-embed-text`) |
|---|---|---|
| How it is built | Counts words, plus a small synonym list | A neural network learned it from huge amounts of text |
| `refund` ≈ `return`? | Yes (because we listed it) | Yes (it learned it) |
| `money back` ≈ `return`? | **No** (not in the list) | **Yes** |
| Setup | None | `ollama pull nomic-embed-text` |

## 🔁 Similar texts sit close together
```mermaid
flowchart LR
    T1[refund policy] --> V1[0.1, 0.8, ...]
    T2[return rules] --> V2[0.2, 0.7, ...]
    T3[pizza recipe] --> V3[0.9, 0.0, ...]
    V1 -. near .- V2
    V1 -. far .- V3
```

## 👨‍🏫 Code, line by line
![Code walkthrough](code-walkthrough.svg)

### Stage 1 · Tokens: the useful words
```python
from minirag import tokenize

print(tokenize("Can I get a refund?"))         # ['return']
print(tokenize("What is your return policy?")) # ['return', 'policy']
```
**Explain:** `tokenize` drops common words and folds synonyms together, so `refund` and `return` become the same token. This small synonym list is the toy's only knowledge of meaning.

### Stage 2 · Turn text into vectors and compare them
```python
va = embed("refund policy")
vb = embed("return rules")
vc = embed("pizza recipe")
print(cosine(va, vb))   # high: similar meaning
print(cosine(va, vc))   # low: unrelated
```
**Explain:** `embed` builds a vector of 2048 numbers by hashing each token into one slot, then scales it to length 1. `cosine` compares two such vectors.

**Try it:** compute `cosine(embed("refund policy"), embed("delivery charges"))`. It is `0.00` because the two texts share no token.

## ▶️ Run the demo
Open the **▶ Demo** tab, or in a terminal:
```bash
cd tracks/rag/rag_02_embeddings
python demo.py
```
You will see the tokens, the numbers inside one vector, and similarity bars. At the end, if your **Ollama is running**, a **BONUS** appears: the same question scored by the toy and the real embedding side by side (for *money back* the toy gives `0.00` and the real model scores much higher).

## ✍️ Practice (✍️ Exercise tab)
| Level | Task | Concept |
|---|---|---|
| 1 | `dot(a, b)` and `norm(a)` | Dot product and length of a vector |
| 2 | `cosine_similarity(a, b)` | The formula, returning 0.0 for a zero vector |
| 3 | `bow_vector(text, vocab)` | The simplest embedding: counting words |

## 🎯 Quiz
1. What does a cosine of `1` mean? *(the vectors point in the same direction: very similar)*
2. What should cosine return for a zero vector? *(0.0, because you cannot divide by zero)*
3. Why does the toy embedding not understand `money back`? *(it has no learned meaning, only a small synonym list)*
