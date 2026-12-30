# 07 · Real Local AI with Ollama 🦙

## 🎯 What you will learn
- Run a real chat model and a real embedding model on your own laptop with **Ollama**.
- Talk to Ollama over plain HTTP (`/api/generate`, `/api/embed`, `/api/chat`, `/api/tags`).
- See how real embeddings beat the toy embedding on paraphrased questions.
- Know the honest limits of small local models, and choose a retrieval threshold by measuring.

This module is **optional**. Without Ollama, every other module and lab keeps working in toy mode.

## 📖 Story
Until now the course used "toy" tools: a short synonym list and a fake LLM. They were good for learning, but they were not real AI.

Now the DesiKart developer runs **real AI on a laptop** with **Ollama**: no API key, no internet, no bill, and **the data never leaves the machine**. It is the same RAG pipeline, now with a real brain.

### 😄 Funny scene
![Local AI](story-scene.svg)

### 🦙 The local RAG flow
![Ollama RAG flow](animation.svg)

## 🛠️ Setup (one time)
| Step | Command |
|---|---|
| 1. Install Ollama | Download it from https://ollama.com and open the app |
| 2. Chat model (~2 GB) | `ollama pull llama3.2` |
| 3. Embedding model (~274 MB) | `ollama pull nomic-embed-text` |
| 4. Check | `ollama list` |

> **Note:** the chat model and the embedding model are **different**. `llama3.2` does not produce embeddings (Ollama returns error 501). You need an embedding model such as `nomic-embed-text`.

The Classroom shows a **🦙 pill** at the top that tells you whether Ollama is ready.

## 👨‍🏫 Building local RAG in stages
Run each stage with the learners. These stages need Ollama to be ready.

### Stage 1 · Check that Ollama is ready
```python
from minirag import ollama_ready, ollama_status

status = ollama_status()
print("running    :", status["running"])
print("chat model :", status["chat_model"])
print("embed model:", status["embed_model"])
print("all models :", status["models"])

if not ollama_ready():
    raise SystemExit("Ollama is not ready. Run the setup commands first.")
```
**Explain:** always check before you call. If Ollama is down, the helper functions give a clear message and the course falls back to toy mode instead of crashing.

**Try it:** run `ollama list` in a terminal and compare it with `status["models"]`.

### Stage 2 · Build the index with real embeddings
```python
import time
from minirag import KB, ollama_embed

docs = [d["title"] + ". " + d["text"] for d in KB]
started = time.time()
vectors = ollama_embed(docs)
print(f"{len(docs)} docs embedded in {time.time() - started:.1f}s; each vector has {len(vectors[0])} numbers")
```
**Explain:** the title is joined to the text, so each chunk keeps its context. A real vector has 768 numbers that were **learned** from data. The toy vector has 2048 numbers that were hand-made.

### Stage 3 · Retrieve, with a threshold
```python
from minirag import cosine, ollama_embed

MIN_SCORE = 0.50


def retrieve(question, k=2):
    qv = ollama_embed(question)
    scored = sorted(
        ((cosine(qv, v), d) for v, d in zip(vectors, KB)),
        key=lambda p: p[0],
        reverse=True,
    )
    return scored[:k]
```
**Explain:** `MIN_SCORE` is a "the documents say nothing about this" line. The value `0.50` suits these embeddings. **Choose your own by measuring on your own data.**

### Stage 4 · Prompt and generate, or refuse
```python
from minirag import NO_ANSWER, ollama_generate

RULES = (
    "Answer ONLY from the Context below, in one short, simple English sentence. "
    "End with the source number like [1]. If the Context does not contain the answer, "
    "say exactly: I do not have information about this."
)


def rag_answer(question):
    top = retrieve(question)
    if top[0][0] < MIN_SCORE:
        return NO_ANSWER, top, "low retrieval score: the LLM was not called"
    context = "\n".join(f"[{i}] {d['text']}" for i, (s, d) in enumerate(top, 1))
    prompt = f"{RULES}\n\nContext:\n{context}\n\nQuestion: {question}\nAnswer:"
    return ollama_generate(prompt), top, "the real LLM wrote the answer"
```
**Explain:** when retrieval is weak, the LLM is not called at all, so it cannot invent an answer. The rules in the prompt tell the model to use only the context and to cite the source number.

**Try it:** ask `"How do I get my money back?"`, then `"Who won the cricket world cup?"`. The first is answered, the second is refused.

> The complete, runnable version is in `demo.py`.

## 🧠 Talking to Ollama: just HTTP
Ollama is a small server at `http://127.0.0.1:11434`.

| Job | Endpoint | Body (main fields) |
|---|---|---|
| Generate an answer | `POST /api/generate` | `{"model", "prompt", "stream": false, "options": {"temperature": 0}}` |
| Embeddings | `POST /api/embed` | `{"model", "input": ["text1", "text2"]}` |
| Chat + tools | `POST /api/chat` | `{"model", "messages", "tools"}` (used in the MCP track) |
| List models | `GET /api/tags` | |

The helpers in `minirag.py` do all of this: `ollama_embed(...)`, `ollama_generate(...)` and `ollama_ready()`. When Ollama is down you get a clear message and toy mode keeps working.

### Toy vs real (actual results)
| Question | Toy embedding | Real embedding |
|---|---|---|
| `How do I get a refund` | ✅ | ✅ |
| `How do I get my money back` | ❌ (does not know the meaning) | ✅ |
| `When will my parcel arrive` | ❌ | ✅ |

### The honest truth about small local models
| Benefit | Keep in mind |
|---|---|
| Free, private, offline | A small model (3B) sometimes makes mistakes, and it is weaker in Hindi (**giving the rules in English is better**) |
| Fast (seconds) | The first request is slow because the model has to load |
| Full control | Choose the threshold (`MIN_SCORE`) by **measuring on your own data** |

## 🔁 Local RAG flow
```mermaid
flowchart LR
    Q[Question] --> E["ollama_embed (nomic-embed-text)"]
    E --> R[Retrieve top-k]
    R --> T{Score above MIN_SCORE?}
    T -->|no| N[No-answer message, LLM not called]
    T -->|yes| P[Build prompt with rules and context]
    P --> G["ollama_generate (llama3.2)"]
    G --> A[Answer with source number]
```

## 🧑‍🍳 Code, line by line
![Code walkthrough](code-walkthrough.svg)

## ▶ Run the demo
Open the **▶ Demo** tab, or run it from this folder:
```bash
python demo.py
```
If Ollama is not ready, the demo prints the setup steps. If it is ready, it shows:
1. The list of models.
2. **Real embeddings** of the documents (vectors of 768 numbers).
3. Questions: retrieve → prompt → **real LLM**, with the toy top-1 alongside so you can see the difference.
4. An out-of-scope question that gets "I do not know" **without calling the LLM** (low retrieval score).

## ✍️ Practice (✍️ Exercise tab)
These exercises run even without Ollama, because they only build the request structures:
| Level | Task | Concept |
|---|---|---|
| 1 | `generate_payload(model, prompt, temperature)` | The body of `/api/generate` |
| 2 | `embed_payload` and `parse_embeddings` | `/api/embed` and error handling |
| 3 | `pick_model(available, preference)` | Choosing a model from `ollama list` |

## 🧪 Try it yourself
1. Ask a question that shares no words with the documents, such as `"How do I get my money back?"`, and compare the toy and real top results.
2. Change `MIN_SCORE` to `0.3`, then to `0.7`. Which questions flip between answered and refused?
3. Stop the Ollama app and run the demo again. Does it fail clearly or crash?

## 🧩 Micro Project
Turn on the **Ollama** switch in **💬 RAG Chatbot with Sources** and compare the toy and real answers yourself.

## 🎯 Quiz
1. Why are the chat model and the embedding model different? *(they do different jobs: one writes text, the other turns text into a vector)*
2. What is the biggest benefit of a local model? *(the data stays on your machine, and it is free and works offline)*
3. What should the app do when Ollama is down? *(show a clear error or fall back to toy mode, and never crash)*
