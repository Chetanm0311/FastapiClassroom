# 00 · RAG kya hai? (Open-book exam 📖)

## 📖 Story
Chotu ne DesiKart ke liye ek AI chatbot banaya. Customer ne poocha: *"Return kitne din mein hota hai?"*
Bot ne bade confidence se bola: **"30 din!"** 😱 Asli policy: **7 din**. Customer ne 20 din baad return kiya, jhagda ho gaya.

Galti bot ki nahi, **setup** ki thi. LLM ne internet padha hai, **DesiKart ki policy nahi**. Bina kitaab ke exam mein jo yaad nahi hota, student **guess** karta hai. Fix? Exam mein **kitaab kholne do**. Yehi hai **RAG**.

### 😄 Funny scene
![Open-book exam](story-scene.svg)

### 🔁 RAG ka poora safar
![RAG flow](animation.svg)

## 🧠 LLM ki teen kamzoriyan, RAG ka ilaaj
| Kamzori | Matlab | RAG kaise bachata hai |
|---|---|---|
| **Purana knowledge** | Training ke baad ki baatein nahi pata | Taaza documents mein se dhundta hai |
| **Tumhara private data nahi** | Tumhara FAQ, policy, orders usne dekhe hi nahi | Tumhare documents ko prompt mein deta hai |
| **Hallucination** | Pata na ho to bhi confident guess | "Sirf is context se jawab do" + source dikhao |

**RAG = Retrieval-Augmented Generation.** Teen kadam:

| Kadam | Kaam | Is course mein |
|---|---|---|
| 1. **Retrieve** | Sawaal se milte-julte paragraph dhundo | modules 1 se 4 |
| 2. **Augment** | Paragraph + sawaal ko ek prompt mein jodo | module 5 |
| 3. **Generate** | LLM prompt padhke jawab banaye | modules 5 aur 7 |

```mermaid
flowchart LR
    Q[❓ Sawaal] --> R[🔎 Retrieve: knowledge base se top chunks]
    R --> A[📎 Augment: prompt = chunks + sawaal]
    A --> G[🤖 Generate: LLM jawab]
    G --> ANS[✅ Jawab + sources]
    KB[(📚 DesiKart FAQ)] --> R
```

### RAG ya Fine-tuning?
| | RAG | Fine-tuning |
|---|---|---|
| Naya data | Document badlo, bas | Dobara train karna padta hai |
| Source dikha sakte ho? | **Haan** | Nahi |
| Kharcha | Kam | Zyada |
| Kab? | Facts, policies, documents | Style / bhasha / format sikhana |

## 🧑‍🍳 Code line by line
![Code walkthrough](code-walkthrough.svg)

```python
question = "Return kitne din mein hota hai?"
chunks = retrieve(question, k=2)            # 🔎 sabse milte-julte 2 paragraph
prompt = build_prompt(question, chunks)     # 📎 context + sawaal
answer = fake_llm(prompt)                   # 🤖 jawab
```
> Is course mein pehle **toy** tools (`minirag.py`) use hote hain jo bina internet ke chalte hain. **Module 7** mein wahi sab **asli local AI (Ollama)** se karenge.

## ▶ Demo chalao
Upar **▶ Demo** tab dabao. Ya terminal mein: `cd tracks/rag/rag_00_intro && python demo.py`

Dekhoge: bina RAG ke bot "nahi pata" bolta hai (asli LLM galat guess karta), aur RAG ke saath sahi paragraph milta hai aur jawab **source ke saath** aata hai. Out-of-scope sawaal (*France ki capital?*) par bot **mana** kar deta hai.

## ✍️ Practice (✍️ Exercise tab)
| Level | Kaam | Concept |
|---|---|---|
| 1 | `build_prompt(question, chunks)` | prompt ka fixed format, numbering |
| 2 | `answer_or_idk(question, chunks, llm)` | khaali context par "nahi pata" |

## 🧩 Micro Project
Sidebar ke **🧩 Micro Projects** mein **🔎 FAQ Search**: tumhara pehla retrieval, frontend ke saath.

## 🎯 Quiz
1. Hallucination kya hai? *(pata na ho phir bhi confident galat jawab)*
2. RAG ke teen kadam? *(Retrieve, Augment, Generate)*
3. Policy badalne par RAG mein kya karna padta hai? *(sirf document badlo; model ko dobara train nahi karna)*
