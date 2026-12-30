# 00 · What Is RAG? (The Open-Book Exam 📖)

## 🎯 What you will learn
- Why an LLM alone gives wrong answers about your own business.
- The three weaknesses of an LLM: outdated knowledge, no access to private data, and hallucination.
- The three steps of RAG: **Retrieve**, **Augment**, **Generate**.
- When to choose RAG and when to choose fine-tuning.

## 📖 Story
Chotu built an AI chatbot for DesiKart. A customer asked: *"How many days do I have to return a product?"*

The bot answered with full confidence: **"30 days!"** 😱 The real policy is **7 days**. The customer returned the item after 20 days, and an argument followed.

The bot was not the problem. The **setup** was. The LLM has read the internet, but it has **not read DesiKart's policy**. A student who walks into an exam without the book and does not remember the answer will **guess**. The fix is to **let the student open the book**. That is **RAG**.

### 😄 Funny scene
![Open-book exam](story-scene.svg)

## 🎬 Animation: The complete RAG journey
![RAG flow](animation.svg)

## 🧠 Three weaknesses of an LLM, and how RAG helps
| Weakness | Meaning | How RAG helps |
|---|---|---|
| **Outdated knowledge** | It knows nothing after its training cut-off | It searches fresh documents |
| **No access to your private data** | It has never seen your FAQ, policies or orders | It places your documents in the prompt |
| **Hallucination** | It gives a confident guess when it does not know | "Answer only from this context" plus visible sources |

**RAG = Retrieval-Augmented Generation.** It has three steps:

| Step | Job | Where in this course |
|---|---|---|
| 1. **Retrieve** | Find the passages most similar to the question | modules 1 to 4 |
| 2. **Augment** | Combine the passages and the question into one prompt | module 5 |
| 3. **Generate** | The LLM reads the prompt and writes the answer | modules 5 and 7 |

## 🔁 The RAG flow
```mermaid
flowchart LR
    Q[❓ Question] --> R[🔎 Retrieve: top chunks from the knowledge base]
    R --> A[📎 Augment: prompt = chunks + question]
    A --> G[🤖 Generate: LLM answer]
    G --> ANS[✅ Answer + sources]
    KB[(📚 DesiKart FAQ)] --> R
```

### RAG or fine-tuning?
| | RAG | Fine-tuning |
|---|---|---|
| New data | Change the document, done | Requires training again |
| Can it show sources? | **Yes** | No |
| Cost | Low | High |
| Best for | Facts, policies, documents | Teaching style, language or format |

## 👨‍🏫 Code, line by line
![Code walkthrough](code-walkthrough.svg)

### Stage 1 · Retrieve the closest passages
```python
def retrieve(question, k=2):
    """Return the k FAQ entries most similar to the question."""
    qv = embed(question)
    scored = [(cosine(qv, embed(d["title"] + ". " + d["text"])), d) for d in KB]
    scored.sort(key=lambda pair: pair[0], reverse=True)
    return [d for score, d in scored[:k] if score > 0]
```
**Explain:** every FAQ entry and the question are turned into vectors. The entries are ranked by cosine similarity, and only the top `k` with a score above zero are kept. An unrelated question therefore returns nothing.

### Stage 2 · Augment: build the prompt
```python
def build_prompt(question, chunks):
    lines = [f"[{i}] {c['text']}" for i, c in enumerate(chunks, 1)]
    return "Context:\n" + "\n".join(lines) + f"\n\nQuestion: {question}\nAnswer:"
```
**Explain:** each chunk gets a number such as `[1]`, so the answer can cite its source.

### Stage 3 · Generate the answer
```python
question = "How many days do I have to return a product?"
chunks = retrieve(question, k=2)            # 🔎 the 2 most similar passages
prompt = build_prompt(question, chunks)     # 📎 context + question
answer = fake_llm(prompt)                   # 🤖 answer
```
**Explain:** `fake_llm` is a stand-in for a real LLM that answers from the `Context:` in the prompt.

> This course first uses **toy** tools (`minirag.py`) that work without internet. In **module 7** you will do the same with a **real local AI (Ollama)**.

## ▶️ Run the demo
Open the **▶ Demo** tab above, or in a terminal:
```bash
cd tracks/rag/rag_00_intro
python demo.py
```
You will see that without RAG the bot has nothing to answer from (a real LLM would guess wrongly). With RAG the right passage is found and the answer comes **with its source**. For an out-of-scope question (*What is the capital of France?*) the bot **refuses** to answer.

## ✍️ Practice (✍️ Exercise tab)
| Level | Task | Concept |
|---|---|---|
| 1 | `build_prompt(question, chunks)` | Fixed prompt format, numbering |
| 2 | `answer_or_idk(question, chunks, llm)` | Say "I don't know" on empty context |

## 🧩 Micro project
In the sidebar under **🧩 Micro Projects**, open **🔎 FAQ Search**: your first retrieval, with a frontend.

## 🎯 Quiz
1. What is hallucination? *(a confident but wrong answer when the model does not know)*
2. What are the three steps of RAG? *(Retrieve, Augment, Generate)*
3. What do you do in RAG when a policy changes? *(only update the document; the model is not retrained)*
