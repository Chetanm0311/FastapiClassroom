# 03 · Vector Search: सर्वात जवळचे chunks शोधणे 🏆

## 🎯 तुम्ही काय शिकाल
- **vector store** मध्ये काय ठेवले जाते आणि तो कोणते ऑपरेशन्स देतो.
- cosine similarity वापरून chunks ची क्रमवारी लावून **top-k** कसे परत करायचे.
- **metadata filter** ने शोध कसा मर्यादित करायचा.
- शिकण्यासाठी brute force पुरेसे का आहे आणि **ANN** कधी वापरायचे.
- **score** का महत्त्वाचा आहे, म्हणजे bot "मला माहीत नाही" म्हणू शकेल.

## 📖 गोष्ट
DesiKart कडे आता त्यांच्या 500 chunks चे vectors आहेत. एका ग्राहकाने प्रश्न विचारला. prompt मध्ये कोणते तीन chunks जावेत?

**सरळ पद्धत:** प्रश्नाचा embedding तयार करा, तो **प्रत्येक chunk शी compare** करा आणि सर्वाधिक cosine score असलेले **top-k** chunks निवडा. **vector store** नेमके हेच काम एका ठिकाणी एकत्र करतो. 🗄

### 😄 गमतीशीर दृश्य
![वर्गातला topper](story-scene.svg)

### 🗄 Vector search चा flow
![Vector search flow](animation.svg)

## 🧠 संकल्पना
**vector store** मध्ये chunks, त्यांचे vectors, ऐच्छिक **metadata** (उदा. `{"group": "orders"}`) आणि एक `search` function असते.

| ऑपरेशन | काम |
|---|---|
| **add(id, vector, meta)** | store मध्ये chunk टाकणे |
| **search(query_vector, k)** | सर्वात जुळणारे k chunks परत करणे |
| **filter (metadata)** | आधी अटीने निवडणे (उदा. फक्त orders), मग top-k घेणे |
| **delete(id)** | जुना chunk काढून टाकणे |

### Brute force विरुद्ध ANN
| | Brute force (आपण जे बनवत आहोत) | ANN (Approximate Nearest Neighbour) |
|---|---|---|
| पद्धत | प्रत्येक vector शी compare | स्मार्ट index (HNSW, IVF) मुळे खूप कमी comparisons |
| Chunks | हजारोंपर्यंत ठीक | लाखो-कोटी |
| निकाल | अगदी अचूक | जवळपास अचूक, खूप वेगवान |
| Tools | तुमचा स्वतःचा code | FAISS, Chroma, Qdrant, pgvector |

> आधी brute force ने शिका. **कल्पना तीच राहते**; data मोठा झाल्यावरच tools लागतात.

**score चा वापर:** प्रश्न निरुपयोगी असला (*फ्रान्सची राजधानी कोणती?*) तरीही top-k नेहमी काहीतरी देतो. म्हणून **score पाहा**. तो खूप कमी असेल तर bot ने *"मला माहीत नाही"* म्हणायला हवे (module 5).

## 👨‍🏫 vector search टप्प्याटप्प्याने बनवणे
प्रत्येक टप्पा समोर टाइप करा आणि पुढे जाण्यापूर्वी चालवून पाहा.

### Stage 1 · प्रत्येक chunk ला प्रश्नाशी रँक करा
```python
qv = embed(question)
scored = [(cosine(qv, v), text) for text, v in store]
scored.sort(reverse=True)  # सर्वाधिक score आधी
top = scored[:3]
```
**समजावून सांगा:** प्रश्नाचा embedding एकदा तयार करा, प्रत्येक stored vector शी cosine काढा, उतरत्या क्रमाने sort करा आणि पहिले तीन घ्या. संपूर्ण algorithm इतकेच आहे.

### Stage 2 · त्याला store मध्ये गुंडाळा
```python
class MiniStore:
    """Smallest possible vector store: a list of (id, vector, metadata)."""

    def __init__(self):
        self.items = []

    def add(self, item_id, text, **metadata):
        self.items.append(
            {"id": item_id, "vector": embed(text), "text": text, "meta": metadata}
        )
```
**समजावून सांगा:** `add` टाकताना text चा embedding एकदाच तयार करतो आणि vector ला text व metadata सोबत ठेवतो. त्यामुळे प्रत्येक प्रश्नावेळी documents चा embedding पुन्हा बनवावा लागत नाही.

**करून पाहा:** knowledge base चे 12 documents टाका आणि `len(store.items)` print करा.

### Stage 3 · ऐच्छिक metadata filter सह search
```python
def search(self, query, k=3, where=None):
    qv = embed(query)
    pool = [
        it for it in self.items
        if not where or all(it["meta"].get(key) == val for key, val in where.items())
    ]
    scored = [(cosine(qv, it["vector"]), it) for it in pool]
    scored.sort(key=lambda pair: pair[0], reverse=True)
    return scored[:k]
```
**समजावून सांगा:** filter आधी चालतो आणि लहान `pool` बनवतो. त्यानंतरच scores काढले जातात आणि top-k निवडला जातो. `where=None` असेल तर संपूर्ण store मध्ये शोध होतो.

**करून पाहा:** `"how much does shipping cost"` ला `where={"group": "account"}` सह आणि त्याशिवाय शोधा, आणि निकालांची तुलना करा.

### Stage 4 · score वरून out-of-scope प्रश्न ओळखा
```python
for score, item in store.search("what is the capital of France", k=2):
    print(f"{score:4.2f} {item['id']}")  # scores 0 च्या जवळ आहेत
```
**समजावून सांगा:** निकाल नेहमी येतात, पण 0 जवळचा score सांगतो की काहीही संबंधित नाही. या score वर threshold ठेवणे हा RAG bot चा पहिला सुरक्षा थर आहे.

> संपूर्ण चालवता येणारी आवृत्ती `demo.py` मध्ये आहे.

## 🧠 मुख्य मुद्दे
| संकल्पना | लक्षात कसे ठेवाल |
|---|---|
| Vector store | उत्तम search डेस्क असलेले ग्रंथालय 🗄 |
| top-k | सर्वोत्तम k निकाल, त्यापेक्षा जास्त नाही 🏆 |
| `k` | मोठा k गोंधळ वाढवतो, लहान k मुळे context सुटू शकतो |
| Metadata filter | आधी कप्पा लहान करा, मग शोधा |
| Score | विश्वासाचा संकेत; कमी score म्हणजे "मला माहीत नाही" |
| ANN | कोट्यवधी vectors साठी शॉर्टकट, कल्पना तीच |

## 🔁 Search flow
```mermaid
flowchart LR
    Q[❓ प्रश्न] --> QV[🧮 Query vector]
    QV --> S{📏 प्रत्येक chunk शी cosine}
    S --> T[🏆 Top-k]
    ST[(🗄 Vector store)] --> S
    T --> P[📎 Prompt मध्ये]
```

## 🧑‍🍳 Code ओळी-ओळीने
![Code walkthrough](code-walkthrough.svg)

## ▶️ चालवा
```bash
cd tracks/rag/rag_03_vector_search
python demo.py
```
Classroom मध्ये **▶ Demo** tab उघडा. त्यात `MiniStore` class, तीन प्रश्नांचे top-3 (score bars सह), metadata filter आणि एक out-of-scope प्रश्न दिसतो ज्याचा score 0 च्या जवळ येतो.

## ✍️ सराव (✍ Exercise tab)
| पातळी | काम | संकल्पना |
|---|---|---|
| 1 | `top_k(query_vec, items, k)` | scores काढणे, sort, slice |
| 2 | `search_with_filter(...)` | metadata ने निवडणे, मग top-k |
| 3 | `MiniStore` class | add / search / delete / len |

## 🧪 स्वतः करून पाहा
1. `k` 3 वरून 1 आणि मग 5 करा. कोणते निकाल गोंधळ ठरतात?
2. `where={"group": "orders"}` सह शोधा आणि filter शिवायच्या निकालाशी तुलना करा.
3. `MiniStore` मध्ये `delete(item_id)` method जोडा आणि तो item आता दिसत नाही याची खात्री करा.

## 🧩 Micro Project
**🧠 Semantic Search:** तुमच्या `/api/semantic` endpoint मध्ये cosine search लिहा आणि frontend मध्ये score bars पाहा.

## 🎯 Quiz
1. top-k मधील `k` चा काय परिणाम होतो? *(मोठा k जास्त context देतो पण गोंधळही; लहान k कमी context देतो)*
2. metadata filter कधी उपयोगी पडतो? *(फक्त एका category, user किंवा भाषेच्या chunks मध्ये शोधायचे असेल तेव्हा)*
3. ANN का? *(कोट्यवधी vectors वर प्रत्येक वेळी सर्वांशी compare करणे खूप संथ असते)*
