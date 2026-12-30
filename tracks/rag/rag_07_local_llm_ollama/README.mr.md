# 07 · खरा local AI: Ollama 🦙

## 🎯 तुम्ही काय शिकाल
- **Ollama** वापरून तुमच्या लॅपटॉपवर खरा chat model आणि खरा embedding model चालवणे.
- साध्या HTTP ने Ollama शी बोलणे (`/api/generate`, `/api/embed`, `/api/chat`, `/api/tags`).
- वेगळ्या शब्दांत विचारलेल्या प्रश्नांवर खरे embeddings toy embedding पेक्षा कसे सरस ठरतात ते पाहणे.
- लहान local models च्या प्रामाणिक मर्यादा समजणे आणि retrieval threshold मोजून निवडणे.

हे मॉड्यूल **ऐच्छिक** आहे. Ollama शिवाय बाकीचे सर्व मॉड्यूल आणि labs toy mode मध्ये चालतात.

## 📖 गोष्ट
आतापर्यंत कोर्समध्ये "toy" साधने होती: एक लहान synonym यादी आणि एक खोटा LLM. शिकण्यासाठी ती उपयोगी होती, पण तो खरा AI नव्हता.

आता DesiKart चा डेव्हलपर **Ollama** वापरून **लॅपटॉपवर खरा AI** चालवतो: API key नाही, इंटरनेट नाही, बिल नाही, आणि **डेटा मशीनबाहेर जात नाही**. तोच RAG pipeline आहे, फक्त आता त्याच्याकडे खरा मेंदू आहे.

### 😄 गमतीशीर दृश्य
![Local AI](story-scene.svg)

### 🦙 Local RAG चा प्रवाह
![Ollama RAG flow](animation.svg)

## 🛠️ Setup (एकदाच)
| टप्पा | Command |
|---|---|
| 1. Ollama install करा | https://ollama.com वरून डाउनलोड करा आणि ॲप उघडा |
| 2. Chat model (~2 GB) | `ollama pull llama3.2` |
| 3. Embedding model (~274 MB) | `ollama pull nomic-embed-text` |
| 4. तपासणी | `ollama list` |

> **लक्षात ठेवा:** chat model आणि embedding model **वेगळे** असतात. `llama3.2` embeddings बनवत नाही (Ollama error 501 देतो). त्यासाठी `nomic-embed-text` सारखा embedding model लागतो.

Classroom वरच्या **🦙 pill** मध्ये Ollama तयार आहे की नाही ते दाखवतो.

## 👨‍🏫 Local RAG टप्प्याटप्प्याने बनवा
प्रत्येक टप्पा विद्यार्थ्यांसोबत चालवा. या टप्प्यांसाठी Ollama तयार असणे आवश्यक आहे.

### टप्पा 1 · Ollama तयार आहे का ते तपासा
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
**समजावून सांगा:** हाक मारण्यापूर्वी नेहमी तपासा. Ollama बंद असेल तर helper functions स्पष्ट संदेश देतात आणि कोर्स crash होण्याऐवजी toy mode वर परततो.

**करून पाहा:** terminal मध्ये `ollama list` चालवा आणि त्याची `status["models"]` शी तुलना करा.

### टप्पा 2 · खऱ्या embeddings ने index बनवा
```python
import time
from minirag import KB, ollama_embed

docs = [d["title"] + ". " + d["text"] for d in KB]
started = time.time()
vectors = ollama_embed(docs)
print(f"{len(docs)} docs embedded in {time.time() - started:.1f}s; each vector has {len(vectors[0])} numbers")
```
**समजावून सांगा:** शीर्षक मजकुराला जोडले आहे, म्हणजे प्रत्येक chunk चा संदर्भ टिकतो. खऱ्या vector मध्ये 768 संख्या असतात, ज्या डेटावरून **शिकलेल्या** आहेत. toy vector मध्ये 2048 संख्या असतात, ज्या हाताने बनवलेल्या आहेत.

### टप्पा 3 · Threshold सह retrieve करा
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
**समजावून सांगा:** `MIN_SCORE` ही अशी रेषा आहे जिच्या खाली "documents मध्ये याबद्दल काही नाही" असे मानले जाते. `0.50` या embeddings साठी योग्य आहे. **तुमचे स्वतःचे मूल्य तुमच्या डेटावर मोजून निवडा.**

### टप्पा 4 · Prompt बनवून generate करा, किंवा नकार द्या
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
**समजावून सांगा:** retrieval कमकुवत असेल तर LLM ला बोलावलेच जात नाही, म्हणून तो उत्तर रचू शकत नाही. prompt मधील नियम model ला सांगतात की फक्त context वरून उत्तर द्या आणि source क्रमांक लिहा.

**करून पाहा:** `"How do I get my money back?"` विचारा, मग `"Who won the cricket world cup?"`. पहिल्याचे उत्तर मिळेल, दुसऱ्याला नकार दिला जाईल.

> संपूर्ण चालणारा कोड `demo.py` मध्ये आहे.

## 🧠 Ollama शी संवाद: फक्त HTTP
Ollama हा `http://127.0.0.1:11434` वर चालणारा एक छोटा server आहे.

| काम | Endpoint | Body (मुख्य fields) |
|---|---|---|
| उत्तर बनवणे | `POST /api/generate` | `{"model", "prompt", "stream": false, "options": {"temperature": 0}}` |
| Embeddings | `POST /api/embed` | `{"model", "input": ["text1", "text2"]}` |
| Chat + tools | `POST /api/chat` | `{"model", "messages", "tools"}` (MCP track मध्ये) |
| Models ची यादी | `GET /api/tags` | |

`minirag.py` मधील helpers हे सर्व करतात: `ollama_embed(...)`, `ollama_generate(...)` आणि `ollama_ready()`. Ollama बंद असेल तर स्पष्ट संदेश मिळतो आणि toy mode चालू राहतो.

### Toy विरुद्ध खरा (प्रत्यक्ष निकाल)
| प्रश्न | Toy embedding | खरा embedding |
|---|---|---|
| `How do I get a refund` | ✅ | ✅ |
| `How do I get my money back` | ❌ (अर्थ कळत नाही) | ✅ |
| `When will my parcel arrive` | ❌ | ✅ |

### लहान local model ची वस्तुस्थिती
| फायदा | लक्षात ठेवा |
|---|---|
| मोफत, खासगी, offline | लहान model (3B) कधी कधी चुका करतो आणि हिंदी/मराठीत कमकुवत आहे (**नियम इंग्रजीत देणे चांगले**) |
| जलद (काही सेकंद) | पहिल्या request ला model load होण्यासाठी वेळ लागतो |
| पूर्ण नियंत्रण | threshold (`MIN_SCORE`) **तुमच्या डेटावर मोजून** निवडा |

## 🔁 Local RAG चा प्रवाह
```mermaid
flowchart LR
    Q[प्रश्न] --> E["ollama_embed (nomic-embed-text)"]
    E --> R[सर्वोत्तम k retrieve करा]
    R --> T{स्कोअर MIN_SCORE पेक्षा जास्त?}
    T -->|नाही| N[उत्तर-नाही संदेश, LLM बोलावला नाही]
    T -->|होय| P[नियम आणि context सह prompt बनवा]
    P --> G["ollama_generate (llama3.2)"]
    G --> A[source क्रमांकासह उत्तर]
```

## 🧑‍🍳 कोड, ओळी ओळीने
![कोडचे स्पष्टीकरण](code-walkthrough.svg)

## ▶ Demo चालवा
**▶ Demo** tab उघडा, किंवा या फोल्डरमधून चालवा:
```bash
python demo.py
```
Ollama तयार नसेल तर demo setup चे टप्पे दाखवतो. तयार असेल तर तो दाखवतो:
1. Models ची यादी.
2. documents चे **खरे embeddings** (768 संख्यांचे vectors).
3. प्रश्न: retrieve → prompt → **खरा LLM**, सोबत toy चा top-1, म्हणजे फरक दिसतो.
4. कक्षेबाहेरचा प्रश्न, ज्याचे उत्तर **LLM ला न बोलावता** "माहीत नाही" येते (retrieval score कमी).

## ✍️ सराव (✍️ Exercise tab)
हे सराव Ollama शिवायही चालतात, कारण ते फक्त requests ची रचना बनवतात:
| पातळी | काम | संकल्पना |
|---|---|---|
| 1 | `generate_payload(model, prompt, temperature)` | `/api/generate` ची body |
| 2 | `embed_payload` आणि `parse_embeddings` | `/api/embed` आणि error हाताळणे |
| 3 | `pick_model(available, preference)` | `ollama list` मधून model निवडणे |

## 🧪 स्वतः करून पाहा
1. documents मधील शब्दांशी न जुळणारा प्रश्न विचारा, उदा. `"How do I get my money back?"`, आणि toy व खऱ्या top निकालांची तुलना करा.
2. `MIN_SCORE` `0.3` आणि मग `0.7` करा. कोणते प्रश्न उत्तर आणि नकार यांच्यात बदलतात?
3. Ollama ॲप बंद करून demo पुन्हा चालवा. तो स्पष्ट संदेश देतो की crash होतो?

## 🧩 Micro Project
**💬 RAG Chatbot with Sources** मध्ये **Ollama** चा switch चालू करा आणि toy व खऱ्या उत्तरांतील फरक स्वतः पाहा.

## 🎯 प्रश्नमंजुषा
1. chat model आणि embedding model वेगळे का? *(दोघांची कामे वेगळी आहेत: एक मजकूर लिहितो, दुसरा मजकुराचा vector बनवतो)*
2. local model चा सर्वात मोठा फायदा कोणता? *(डेटा मशीनबाहेर जात नाही, तो मोफत आहे आणि offline चालतो)*
3. Ollama बंद असेल तर ॲपने काय करावे? *(स्पष्ट error दाखवावा किंवा toy mode वर परतावे, crash होऊ नये)*
