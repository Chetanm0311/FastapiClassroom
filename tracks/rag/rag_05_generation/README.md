# 05 · Generation: imaandaar jawab 🛡️

## 📖 Story
Retrieval ne sahi paragraph de diya. Par model ne jawab mein apni taraf se likh diya: *"Aur COD par 20 rupaye extra lagte hain"*. FAQ mein aisa kuch tha hi nahi! 😬
Ab kaam hai model ko **tameez** sikhana: **sirf diye hue context se bolo, source batao, aur pata na ho to "nahi pata" kaho.**

### 😄 Funny scene
![Imaandaar bot](story-scene.svg)

### 🤖 Generation ka flow
![Generation flow](animation.svg)

## 🧠 Concept: achha RAG prompt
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
| Hissa | Kyun |
|---|---|
| **Rules** | model ko bandhna: sirf context, short, source |
| **Numbered context** | citation [1] mumkin hota hai |
| **"Nahi pata" ka rasta** | guess karne se bachata hai |
| **temperature 0** | har baar ek jaisa, kam kalpana |

### Teen suraksha parat
| Parat | Kaise |
|---|---|
| 1. Retrieval score | score bahut kam ho to LLM ko bulao hi mat: seedha "nahi pata" |
| 2. Prompt rules | "sirf context se" |
| 3. Jawab ka check | citations hain? jawab ke shabd context mein hain? (`is_grounded`) |

```mermaid
flowchart TD
    C[📦 Retrieved chunks] --> S{Score kaafi?}
    S -->|nahi| IDK[🛡️ Nahi pata]
    S -->|haan| P[🧾 Rules + numbered context + sawaal]
    P --> L[🤖 LLM]
    L --> G{Jawab context par tika?}
    G -->|haan| OK[✅ Jawab + citations]
    G -->|nahi| IDK
```

## 🧑‍🍳 Code line by line
![Code walkthrough](code-walkthrough.svg)

## ▶ Demo chalao
**▶ Demo** tab: poora prompt (jo model ko gaya), jawab aur citations, aur out-of-scope sawaal par "nahi pata". Agar **Ollama chal raha hai** to aakhir mein **BONUS**: wahi prompt **toy LLM** aur **asli llama3.2** ko, side by side.

> Toy LLM (`fake_llm`) sirf context ka sabse milta vaakya utha deta hai. Asli LLM poora vaakya banata hai, aur kabhi-kabhi rules tod bhi deta hai: isiliye prompt aur checks zaroori hain.

## ✍️ Practice (✍️ Exercise tab)
| Level | Kaam | Concept |
|---|---|---|
| 1 | `format_context(chunks)` | numbered context |
| 2 | `extract_citations(answer)` | `[n]` nikalna (regex) |
| 3 | `is_grounded(answer, chunks)` | jawab context par tika hai? |

## 🧩 Micro Project
**💬 RAG Chatbot with Sources**: poora bot, citations ke saath. Frontend mein **Toy / Ollama** ka switch bhi hai.

## 🎯 Quiz
1. Citation kyun zaroori? *(user verify kar sake, bharosa badhe)*
2. Temperature 0 kyun? *(jawab stable aur kam "creative")*
3. Retrieval ka score kam ho to LLM ko bulana chahiye? *(nahi: seedha "nahi pata", paisa aur galti dono bachti)*
