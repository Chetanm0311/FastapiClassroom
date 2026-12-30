# 07 · असली local AI: Ollama 🦙

## 🎯 आप क्या सीखेंगे
- **Ollama** से अपने लैपटॉप पर असली chat model और असली embedding model चलाना।
- सादे HTTP से Ollama से बात करना (`/api/generate`, `/api/embed`, `/api/chat`, `/api/tags`)।
- देखना कि दूसरे शब्दों में पूछे गए प्रश्नों पर असली embeddings toy embedding से बेहतर क्यों हैं।
- छोटे local models की ईमानदार सीमाएँ समझना और retrieval threshold को नापकर चुनना।

यह मॉड्यूल **वैकल्पिक** है। Ollama के बिना बाक़ी सभी मॉड्यूल और labs toy mode में चलते रहते हैं।

## 📖 कहानी
अब तक कोर्स में "toy" साधन थे: एक छोटी synonym सूची और एक नक़ली LLM। सीखने के लिए ठीक थे, पर वे असली AI नहीं थे।

अब DesiKart का डेवलपर **Ollama** से **लैपटॉप पर असली AI** चलाता है: न API key, न इंटरनेट, न बिल, और **डेटा मशीन से बाहर नहीं जाता**। वही RAG pipeline है, बस अब उसके पास असली दिमाग़ है।

### 😄 मज़ेदार दृश्य
![Local AI](story-scene.svg)

### 🦙 Local RAG का प्रवाह
![Ollama RAG flow](animation.svg)

## 🛠️ Setup (एक बार)
| चरण | Command |
|---|---|
| 1. Ollama install करें | https://ollama.com से डाउनलोड करें और ऐप खोलें |
| 2. Chat model (~2 GB) | `ollama pull llama3.2` |
| 3. Embedding model (~274 MB) | `ollama pull nomic-embed-text` |
| 4. जाँच | `ollama list` |

> **ध्यान दें:** chat model और embedding model **अलग** होते हैं। `llama3.2` embeddings नहीं बनाता (Ollama error 501 देता है)। इसके लिए `nomic-embed-text` जैसा embedding model चाहिए।

Classroom ऊपर **🦙 pill** में दिखाता है कि Ollama तैयार है या नहीं।

## 👨‍🏫 Local RAG को चरणों में बनाएँ
हर चरण विद्यार्थियों के साथ चलाएँ। इन चरणों के लिए Ollama का तैयार होना ज़रूरी है।

### चरण 1 · जाँचें कि Ollama तैयार है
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
**समझाइए:** बुलाने से पहले हमेशा जाँच लें। Ollama बंद हो तो helper functions साफ़ संदेश देते हैं और कोर्स crash होने के बजाय toy mode पर लौट आता है।

**करके देखें:** terminal में `ollama list` चलाएँ और उसकी तुलना `status["models"]` से करें।

### चरण 2 · असली embeddings से index बनाएँ
```python
import time
from minirag import KB, ollama_embed

docs = [d["title"] + ". " + d["text"] for d in KB]
started = time.time()
vectors = ollama_embed(docs)
print(f"{len(docs)} docs embedded in {time.time() - started:.1f}s; each vector has {len(vectors[0])} numbers")
```
**समझाइए:** शीर्षक को पाठ के साथ जोड़ा गया है, ताकि हर chunk का संदर्भ बना रहे। असली vector में 768 संख्याएँ होती हैं जो डेटा से **सीखी गई** हैं। toy vector में 2048 संख्याएँ हैं जो हाथ से बनाई गई हैं।

### चरण 3 · Threshold के साथ retrieve करें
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
**समझाइए:** `MIN_SCORE` वह रेखा है जिसके नीचे माना जाता है कि "documents में इस बारे में कुछ नहीं है"। `0.50` इन embeddings के लिए ठीक है। **अपना मान अपने डेटा पर नापकर चुनें।**

### चरण 4 · Prompt बनाकर generate करें, या मना करें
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
**समझाइए:** retrieval कमज़ोर हो तो LLM को बुलाया ही नहीं जाता, इसलिए वह उत्तर गढ़ नहीं सकता। prompt के नियम model को कहते हैं कि सिर्फ़ context से उत्तर दे और source संख्या लिखे।

**करके देखें:** `"How do I get my money back?"` पूछें, फिर `"Who won the cricket world cup?"`। पहले का उत्तर मिलेगा, दूसरे से मना कर दिया जाएगा।

> पूरा चलने योग्य कोड `demo.py` में है।

## 🧠 Ollama से बात: सिर्फ़ HTTP
Ollama `http://127.0.0.1:11434` पर चलने वाला एक छोटा server है।

| काम | Endpoint | Body (मुख्य fields) |
|---|---|---|
| उत्तर बनाना | `POST /api/generate` | `{"model", "prompt", "stream": false, "options": {"temperature": 0}}` |
| Embeddings | `POST /api/embed` | `{"model", "input": ["text1", "text2"]}` |
| Chat + tools | `POST /api/chat` | `{"model", "messages", "tools"}` (MCP track में) |
| Models की सूची | `GET /api/tags` | |

`minirag.py` के helpers यह सब करते हैं: `ollama_embed(...)`, `ollama_generate(...)` और `ollama_ready()`। Ollama बंद हो तो साफ़ संदेश मिलता है और toy mode चलता रहता है।

### Toy बनाम असली (वास्तविक नतीजे)
| प्रश्न | Toy embedding | असली embedding |
|---|---|---|
| `How do I get a refund` | ✅ | ✅ |
| `How do I get my money back` | ❌ (अर्थ नहीं जानता) | ✅ |
| `When will my parcel arrive` | ❌ | ✅ |

### छोटे local model की सच्चाई
| फ़ायदा | ध्यान रखें |
|---|---|
| मुफ़्त, निजी, offline | छोटा model (3B) कभी-कभी ग़लती करता है और हिंदी में कमज़ोर है (**नियम अंग्रेज़ी में देना बेहतर है**) |
| तेज़ (कुछ सेकंड) | पहली request में model के load होने से देर लगती है |
| पूरा नियंत्रण | threshold (`MIN_SCORE`) **अपने डेटा पर नापकर** चुनें |

## 🔁 Local RAG का प्रवाह
```mermaid
flowchart LR
    Q[प्रश्न] --> E["ollama_embed (nomic-embed-text)"]
    E --> R[शीर्ष k retrieve करें]
    R --> T{स्कोर MIN_SCORE से ऊपर?}
    T -->|नहीं| N[उत्तर-नहीं संदेश, LLM नहीं बुलाया]
    T -->|हाँ| P[नियम और context के साथ prompt बनाएँ]
    P --> G["ollama_generate (llama3.2)"]
    G --> A[source संख्या के साथ उत्तर]
```

## 🧑‍🍳 कोड, लाइन दर लाइन
![कोड की व्याख्या](code-walkthrough.svg)

## ▶ Demo चलाएँ
**▶ Demo** tab खोलें, या इस फ़ोल्डर से चलाएँ:
```bash
python demo.py
```
Ollama तैयार न हो तो demo setup के चरण दिखाता है। तैयार हो तो वह दिखाता है:
1. Models की सूची।
2. documents के **असली embeddings** (768 संख्याओं के vectors)।
3. प्रश्न: retrieve → prompt → **असली LLM**, साथ में toy का top-1, ताकि फ़र्क़ दिखे।
4. दायरे से बाहर का प्रश्न, जिसका उत्तर **LLM को बुलाए बिना** "पता नहीं" आता है (retrieval score कम)।

## ✍️ अभ्यास (✍️ Exercise tab)
ये अभ्यास Ollama के बिना भी चलते हैं, क्योंकि ये सिर्फ़ requests का ढाँचा बनाते हैं:
| स्तर | काम | अवधारणा |
|---|---|---|
| 1 | `generate_payload(model, prompt, temperature)` | `/api/generate` की body |
| 2 | `embed_payload` और `parse_embeddings` | `/api/embed` और error संभालना |
| 3 | `pick_model(available, preference)` | `ollama list` से model चुनना |

## 🧪 खुद करके देखें
1. ऐसा प्रश्न पूछें जिसके शब्द documents से नहीं मिलते, जैसे `"How do I get my money back?"`, और toy तथा असली top नतीजों की तुलना करें।
2. `MIN_SCORE` को `0.3` और फिर `0.7` करें। कौन-से प्रश्न उत्तर और इनकार के बीच बदलते हैं?
3. Ollama ऐप बंद करके demo दोबारा चलाएँ। क्या वह साफ़ संदेश देता है या crash होता है?

## 🧩 Micro Project
**💬 RAG Chatbot with Sources** में **Ollama** का switch चालू करें और toy तथा असली उत्तरों का फ़र्क़ ख़ुद देखें।

## 🎯 प्रश्नोत्तरी
1. chat model और embedding model अलग क्यों हैं? *(दोनों के काम अलग हैं: एक पाठ लिखता है, दूसरा पाठ को vector बनाता है)*
2. local model का सबसे बड़ा फ़ायदा क्या है? *(डेटा मशीन से बाहर नहीं जाता, यह मुफ़्त है और offline चलता है)*
3. Ollama बंद हो तो ऐप को क्या करना चाहिए? *(साफ़ error दिखाना या toy mode पर लौटना, crash नहीं होना)*
