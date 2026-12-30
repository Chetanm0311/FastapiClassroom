# 03 · Vector Search: सबसे पास वाले chunks खोजना 🏆

## 🎯 आप क्या सीखेंगे
- **vector store** में क्या रखा जाता है और वह कौन-से ऑपरेशन देता है।
- cosine similarity से chunks को रैंक करके **top-k** कैसे लौटाएँ।
- **metadata filter** से खोज को कैसे सीमित करें।
- सीखने के लिए brute force क्यों काफ़ी है और **ANN** पर कब जाना चाहिए।
- **score** क्यों ज़रूरी है, ताकि bot "मुझे नहीं पता" कह सके।

## 📖 कहानी
DesiKart के पास अब अपने 500 chunks के vectors हैं। एक ग्राहक ने सवाल पूछा। prompt में कौन-से तीन chunks जाने चाहिए?

**सीधा तरीक़ा:** सवाल का embedding बनाइए, उसे **हर chunk से compare** कीजिए, और सबसे ऊँचे cosine score वाले **top-k** chunks चुन लीजिए। **vector store** ठीक यही काम एक जगह समेट देता है। 🗄

### 😄 मज़ेदार दृश्य
![क्लास का टॉपर](story-scene.svg)

### 🗄 Vector search का flow
![Vector search flow](animation.svg)

## 🧠 अवधारणा
**vector store** में chunks, उनके vectors, वैकल्पिक **metadata** (जैसे `{"group": "orders"}`) और एक `search` function होता है।

| ऑपरेशन | काम |
|---|---|
| **add(id, vector, meta)** | store में chunk जोड़ना |
| **search(query_vector, k)** | सबसे मिलते-जुलते k chunks लौटाना |
| **filter (metadata)** | पहले शर्त से छाँटना (जैसे सिर्फ़ orders), फिर top-k लेना |
| **delete(id)** | पुराना chunk हटाना |

### Brute force बनाम ANN
| | Brute force (जो हम बना रहे हैं) | ANN (Approximate Nearest Neighbour) |
|---|---|---|
| तरीक़ा | हर vector से compare | स्मार्ट index (HNSW, IVF) से बहुत कम comparisons |
| Chunks | हज़ारों तक ठीक | लाखों-करोड़ों |
| नतीजा | बिल्कुल सही | लगभग सही, बहुत तेज़ |
| Tools | आपका अपना code | FAISS, Chroma, Qdrant, pgvector |

> पहले brute force से सीखिए। **विचार वही रहता है**; डेटा बड़ा होने पर ही tools की ज़रूरत पड़ती है।

**score का उपयोग:** top-k हमेशा कुछ न कुछ लौटाता है, चाहे सवाल बेकार हो (*फ़्रांस की राजधानी क्या है?*)। इसलिए **score देखिए**। बहुत कम हो तो bot को *"मुझे नहीं पता"* कहना चाहिए (module 5)।

## 👨‍🏫 vector search को चरणों में बनाना
हर चरण को सामने टाइप कीजिए और आगे बढ़ने से पहले चलाकर देखिए।

### Stage 1 · हर chunk को सवाल के सामने रैंक करें
```python
qv = embed(question)
scored = [(cosine(qv, v), text) for text, v in store]
scored.sort(reverse=True)  # सबसे ऊँचा score पहले
top = scored[:3]
```
**समझाइए:** सवाल का embedding एक बार बनाइए, हर stored vector से cosine निकालिए, घटते क्रम में sort कीजिए और पहले तीन ले लीजिए। पूरा algorithm यही है।

### Stage 2 · उसे store में लपेटें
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
**समझाइए:** `add` जोड़ते समय text का embedding एक बार बनाता है और vector को text और metadata के साथ रखता है। इसलिए हर सवाल पर documents का embedding दोबारा नहीं बनता।

**करके देखिए:** knowledge base के 12 documents जोड़ें और `len(store.items)` print करें।

### Stage 3 · वैकल्पिक metadata filter के साथ search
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
**समझाइए:** filter पहले चलता है और छोटा `pool` बनाता है। उसके बाद ही scores निकलते हैं और top-k चुना जाता है। `where=None` हो तो पूरे store में खोज होती है।

**करके देखिए:** `"how much does shipping cost"` को `where={"group": "account"}` के साथ और उसके बिना खोजिए, और नतीजों की तुलना कीजिए।

### Stage 4 · score से out-of-scope सवाल पहचानें
```python
for score, item in store.search("what is the capital of France", k=2):
    print(f"{score:4.2f} {item['id']}")  # scores 0 के आसपास हैं
```
**समझाइए:** नतीजे हमेशा आते हैं, पर 0 के पास का score बताता है कि कुछ भी प्रासंगिक नहीं है। इस score पर threshold लगाना RAG bot की पहली सुरक्षा परत है।

> पूरा चलने योग्य संस्करण `demo.py` में है।

## 🧠 मुख्य बातें
| अवधारणा | कैसे याद रखें |
|---|---|
| Vector store | बहुत अच्छे search डेस्क वाली लाइब्रेरी 🗄 |
| top-k | सबसे अच्छे k नतीजे, उससे ज़्यादा नहीं 🏆 |
| `k` | बड़ा k शोर बढ़ाता है, छोटा k context छोड़ सकता है |
| Metadata filter | पहले shelf छोटी करें, फिर खोजें |
| Score | भरोसे का संकेत; कम score यानी "मुझे नहीं पता" |
| ANN | करोड़ों vectors के लिए shortcut, विचार वही |

## 🔁 Search flow
```mermaid
flowchart LR
    Q[❓ सवाल] --> QV[🧮 Query vector]
    QV --> S{📏 हर chunk से cosine}
    S --> T[🏆 Top-k]
    ST[(🗄 Vector store)] --> S
    T --> P[📎 Prompt में]
```

## 🧑‍🍳 Code लाइन-दर-लाइन
![Code walkthrough](code-walkthrough.svg)

## ▶️ चलाइए
```bash
cd tracks/rag/rag_03_vector_search
python demo.py
```
Classroom में **▶ Demo** tab खोलिए। उसमें `MiniStore` class, तीन सवालों के top-3 (score bars के साथ), metadata filter, और एक out-of-scope सवाल दिखता है जिसका score 0 के पास आता है।

## ✍️ अभ्यास (✍ Exercise tab)
| स्तर | काम | अवधारणा |
|---|---|---|
| 1 | `top_k(query_vec, items, k)` | scores निकालना, sort, slice |
| 2 | `search_with_filter(...)` | metadata से छाँटना, फिर top-k |
| 3 | `MiniStore` class | add / search / delete / len |

## 🧪 ख़ुद करके देखिए
1. `k` को 3 से 1 और फिर 5 कीजिए। कौन-से नतीजे शोर बन जाते हैं?
2. `where={"group": "orders"}` के साथ खोजिए और बिना filter के नतीजे से तुलना कीजिए।
3. `MiniStore` में `delete(item_id)` method जोड़िए और जाँचिए कि वह item अब नहीं आता।

## 🧩 Micro Project
**🧠 Semantic Search:** अपने `/api/semantic` endpoint में cosine search लिखिए और frontend में score bars देखिए।

## 🎯 Quiz
1. top-k में `k` का क्या असर होता है? *(बड़ा k ज़्यादा context देता है पर शोर भी; छोटा k कम context देता है)*
2. metadata filter कब काम आता है? *(जब सिर्फ़ एक category, user या भाषा के chunks में खोजना हो)*
3. ANN क्यों? *(करोड़ों vectors पर हर बार सबसे compare करना बहुत धीमा है)*
