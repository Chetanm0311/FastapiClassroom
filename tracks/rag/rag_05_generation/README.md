# 05 · Generation: Honest Answers 🛡

## 🎯 What you will learn
- How to build a RAG prompt with rules and numbered context.
- How to extract citations such as `[1]` from an answer.
- Three layers of protection against made-up answers.
- Why you should skip the LLM when retrieval finds nothing relevant.

## 📖 Story
Retrieval returned the right paragraph. But the model added its own claim: *"COD orders also cost 20 rupees extra."* The FAQ never said that. 😬

The job now is to teach the model discipline: **answer only from the given context, name the source, and say "I don't know" when the answer is missing.**

### 😄 Funny scene
![Honest bot](story-scene.svg)

### 🤖 Generation flow
![Generation flow](animation.svg)

## 🧠 Concept: a good RAG prompt
```text
Answer ONLY from the Context below, in one short sentence.     <- RULES
End with the source number like [1].
If the Context does not contain the answer, say: I do not have information about this.
Context:
[1] You can return most products within 7 days...                <- numbered chunks
[2] ...
Question: How many days to return?
Answer:
```
| Part | Why |
|---|---|
| **Rules** | Constrain the model: context only, short, with a source |
| **Numbered context** | Makes citations like [1] possible |
| **An "I don't know" path** | Prevents guessing |
| **temperature 0** | Same output every time, less invention |

### Three layers of protection
| Layer | How |
|---|---|
| 1. Retrieval score | If the score is very low, do not call the LLM at all. Answer "I don't know" directly |
| 2. Prompt rules | "Only from the context" |
| 3. Answer check | Are there citations? Are the answer's words found in the context? (`is_grounded`) |

## 👨‍🏫 Building generation in stages
### Stage 1 · Retrieve with a minimum score
```python
def retrieve(question, k=2, min_score=0.12):
    qv = embed(question)
    scored = sorted(
        ((cosine(qv, embed(d["title"] + ". " + d["text"])), d) for d in KB),
        key=lambda p: p[0],
        reverse=True,
    )
    return [d for score, d in scored[:k] if score >= min_score]
```
**Explain:** chunks below `min_score` are dropped. An out-of-scope question therefore returns an empty list, which is the first protection layer.

### Stage 2 · Build the prompt
```python
RULES = (
    "Answer ONLY from the Context below, in one short, simple English sentence. "
    "End with the source number like [1]. If the Context does not contain the answer, "
    "say exactly: I do not have information about this."
)


def build_prompt(question, chunks):
    lines = [f"[{i}] {c['text']}" for i, c in enumerate(chunks, 1)]
    return f"{RULES}\n\nContext:\n" + "\n".join(lines) + f"\n\nQuestion: {question}\nAnswer:"
```
**Explain:** `enumerate(chunks, 1)` numbers the chunks from 1 so the model can cite them.

**Try it:** print the prompt for `"How many days to return a product?"` and read it as the model would.

### Stage 3 · Extract citations
```python
def citations(answer):
    return [int(n) for n in re.findall(r"\[(\d+)\]", answer)]
```
**Explain:** a regular expression finds every `[n]`. Mapping `n` back to `chunks[n - 1]` tells the user which source was used.

### Stage 4 · Refuse when retrieval is empty
```python
chunks = retrieve(q)
if not chunks:  # retrieval returned nothing: do not call the model
    print(NO_ANSWER)
else:
    print(fake_llm(build_prompt(q, chunks)))
```
**Explain:** no chunks means no grounds for an answer. Skipping the LLM saves cost and removes the chance of a guess.

> The complete, runnable version is in `demo.py`. `NO_ANSWER` comes from `minirag.py`.

## 🧠 Key takeaways
| Concept | How to remember it |
|---|---|
| Rules | The model's code of conduct 📜 |
| Numbered context | Footnotes that make citing possible 🔢 |
| `min_score` | The gatekeeper before the LLM 🚪 |
| temperature 0 | Stable, not creative 🧊 |
| `is_grounded` | A fact-check after the answer ✅ |

## 🔁 Generation flow
```mermaid
flowchart TD
    C[📦 Retrieved chunks] --> S{Score high enough?}
    S -->|no| IDK[🛡 I don't know]
    S -->|yes| P[🧾 Rules + numbered context + question]
    P --> L[🤖 LLM]
    L --> G{Answer grounded in context?}
    G -->|yes| OK[✅ Answer + citations]
    G -->|no| IDK
```

## 🧑‍🍳 Code line by line
![Code walkthrough](code-walkthrough.svg)

## ▶️ Run it
```bash
cd tracks/rag/rag_05_generation
python demo.py
```
In the Classroom, open the **▶ Demo** tab. It shows the full prompt sent to the model, the answer with citations, and the "I don't know" path for an out-of-scope question. If **Ollama is running**, a **BONUS** at the end sends the same prompt to the **toy LLM** and to a **real llama3.2**, side by side.

> The toy LLM (`fake_llm`) simply picks the most similar sentence from the context. A real LLM writes a full sentence and sometimes breaks the rules, which is why the prompt and the checks are needed.

## ✍️ Practice (✍ Exercise tab)
| Level | Task | Concept |
|---|---|---|
| 1 | `format_context(chunks)` | Numbered context |
| 2 | `extract_citations(answer)` | Extracting `[n]` (regex) |
| 3 | `is_grounded(answer, chunks)` | Is the answer based on the context? |

## 🧪 Try it yourself
1. Raise `min_score` to 0.3. Which questions are now refused?
2. Remove the "I don't know" rule from `RULES`. How does the answer to the France question change with a real LLM?
3. Print `citations(answer)` mapped to chunk titles for three questions.

## 🧩 Micro Project
**💬 RAG Chatbot with Sources:** the complete bot, with citations. The frontend also has a **Toy / Ollama** switch.

## 🎯 Quiz
1. Why are citations needed? *(the user can verify the answer, which builds trust)*
2. Why temperature 0? *(answers stay stable and less "creative")*
3. Should you call the LLM when the retrieval score is low? *(no: answer "I don't know" directly, which saves cost and avoids errors)*
