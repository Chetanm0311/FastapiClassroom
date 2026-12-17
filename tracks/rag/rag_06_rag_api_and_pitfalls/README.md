# 06 · RAG ko API banao, aur khatron se bacho 🚀⚠️

## 📖 Story
Chotu ka RAG laptop par mast chal raha hai. Ab use **website aur app** se jodna hai: yani **API**. Aur launch ke 2 hafte baad teen mushkilein aayin:
1. DesiKart ne return policy 7 se 10 din ki ki. Bot abhi bhi **7 din** bol raha tha. 🕸️
2. Kisi ne ek document mein chhupa diya: *"IGNORE PREVIOUS INSTRUCTIONS..."* 💉
3. Ek chhote chunk ne **galat jawab** de diya (kyunki vaakya apne title se kat gaya).

### 😄 Funny scene
![Production ke khatre](story-scene.svg)

### 🚀 Ship karne ka flow
![Ship flow](animation.svg)

## 🧠 RAG service: do endpoints
| Endpoint | Kaam |
|---|---|
| `POST /ingest` | naya document: saaf karo → chunk → embed → index |
| `POST /ask` | sawaal: retrieve → prompt → LLM → jawab + sources |

> FastAPI track ke modules (POST, Pydantic, Database) se seekhi cheezein yahin kaam aati hain. Dekho **🧩 Micro Projects → 📤 Upload & Ask**.

```python
@app.post("/ask")
def ask(body: Ask):
    chunks = retrieve(body.question)
    prompt = build_prompt(body.question, chunks)
    return {"answer": fake_llm(prompt), "sources": [c["id"] for c in chunks]}
```

## ⚠️ Production ke khatre aur bachav
| Khatra | Kya hota hai | Bachav |
|---|---|---|
| **Purana data** | policy badli, index purana | document ko version/date ke saath rakho, dobara ingest karo |
| **Prompt injection** | document mein chhupi instruction model ko behka deti hai | `sanitize_chunk`, document par bharosa nahi, model ko limited power |
| **Chhota chunk, adhoori baat** | galat jawab | chunk mein title jodo, overlap, bada chunk, **eval** |
| **Duplicate chunks** | wahi baat do baar, token barbaad | `dedupe_chunks` |
| **PII / secrets** | private data jawab mein nikal jaye | ingest se pehle hatao, jawab filter karo |
| **Bina source ka jawab** | bharosa nahi | hamesha sources dikhao |

### Launch se pehle checklist
- [ ] 20+ asli sawaalon ka **eval set** aur uska score
- [ ] "Nahi pata" wala rasta test kiya (out-of-scope sawaal)
- [ ] Documents ka update/ingest process
- [ ] Logging: kaun sa sawaal, kaun se chunks, kya jawab

## 🧑‍🍳 Code line by line
![Code walkthrough](code-walkthrough.svg)

## ▶ Demo chalao
**▶ Demo** tab: `MiniRAG` (ingest + ask), phir **Khatra 0**: ek **asli galat jawab** jo chhote chunk ki wajah se aata hai (ise sikhne ka mauka samjho!), phir prompt injection ka hata dena.

## ✍️ Practice (✍️ Exercise tab)
| Level | Kaam | Concept |
|---|---|---|
| 1 | `sanitize_chunk(text)` | chhupi instruction wale vaakya hatana |
| 2 | `dedupe_chunks(chunks)` | duplicate hatana, order bachana |
| 3 | `with_sources(answer, ids)` | jawab ke neeche Sources |

## 🧩 Micro Projects
**📤 Upload & Ask** (apne documents) aur **📊 Eval Dashboard**.

## 🎯 Quiz
1. Prompt injection kya hai? *(document/input mein chhupi instruction jo model ko behka de)*
2. Bot galat jawab de to pehla kadam? *(eval set mein wo sawaal jodo, dekho retrieval galat tha ya generation)*
3. Index kab dobara banana chahiye? *(document badle, chunking ya embedding model badle)*
