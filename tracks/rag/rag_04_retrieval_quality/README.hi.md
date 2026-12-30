# 04 · Retrieval की गुणवत्ता: अंदाज़ा नहीं, नापिए 📊

## 🎯 आप क्या सीखेंगे
- keyword, semantic और hybrid search का अंतर।
- `normalize` और `alpha` वज़न से scores कैसे मिलाएँ।
- **hit@k** और **MRR** से retrieval को कैसे नापें।
- test set को RAG का unit test क्यों कहा जाता है।

## 📖 कहानी
Chotu: *"मेरा search बढ़िया चल रहा है!"* Meena: *"कैसे पता?"* Chotu: *"दो-तीन सवाल आज़माए, ठीक आए।"*

Meena ने 8 सवालों की सूची बनाई और हर सवाल का **सही doc** लिखा। नतीजा: **सिर्फ़ 25%** सवालों में सही doc सबसे ऊपर आया। 😳

सीख: RAG में सबसे बड़ा bug अक्सर **ग़लत chunk मिलना** होता है, LLM नहीं। और उसे सुधारने का भरोसेमंद तरीक़ा है उसे **नापना**।

### 😄 मज़ेदार दृश्य
![Keyword बनाम semantic](story-scene.svg)

### 🎯 Quality का flow
![Retrieval quality flow](animation.svg)

## 🧠 अवधारणा
### तीन तरह की search
| | Keyword | Semantic (embedding) | Hybrid |
|---|---|---|---|
| तरीक़ा | शब्द मिलते हैं? | अर्थ मिलता है? | दोनों के scores मिलाना |
| कब अच्छा | सटीक नाम, code, `SAVE10`, model number | अलग शब्द, वही अर्थ | असली डेटा (अक्सर सबसे सुरक्षित) |
| कमज़ोरी | `refund` ≠ `refunds` ≠ `return` | सटीक नाम छूट सकता है | दो चीज़ें सँभालनी पड़ती हैं |

**Hybrid का सूत्र:** `score = alpha × keyword + (1 − alpha) × semantic`। पहले `normalize` से दोनों को 0 से 1 की सीमा में लाइए।

### नापने के दो metrics
| Metric | सवाल | तरीक़ा |
|---|---|---|
| **hit@k** | क्या सही doc top-k में है? | `True`/`False`, फिर औसत |
| **MRR** | सही doc किस rank पर है? | `1 / rank`, फिर औसत (rank 1 = 1.0, rank 2 = 0.5, rank 3 = 0.33) |

> 20 से 50 असली सवालों और उनके सही docs का **test set** बनाइए। हर बदलाव (chunk size, model, alpha) के बाद score दोबारा देखिए। यही RAG की **unit testing** है।

## 👨‍🏫 evaluation को चरणों में बनाना
### Stage 1 · test set
```python
# (question, id of the correct doc)
CASES = [
    ("how do I get a refund", "returns"),
    ("what does shipping cost", "shipping_fee"),
    ("can I pay with a card", "payments"),
    # ...
]
```
**समझाइए:** हर case में एक असली सवाल और वह doc होता है जो मिलना चाहिए। यह सूची आपकी ground truth है।

### Stage 2 · keyword और semantic scores
```python
def words(text):
    return set(re.findall(r"[a-z0-9]+", text.lower()))


def keyword_scores(q):
    qw = words(q)
    return {d["id"]: len(qw & words(d["title"] + " " + d["text"])) for d in KB}


def semantic_scores(q):
    qv = embed(q)
    return {d["id"]: cosine(qv, embed(d["title"] + ". " + d["text"])) for d in KB}
```
**समझाइए:** keyword search doc के साथ साझा unique शब्द गिनती है। semantic search embeddings के बीच cosine इस्तेमाल करती है।

### Stage 3 · Hybrid scores
```python
def normalize(scores):
    top = max(scores.values()) or 1
    return {k: v / top for k, v in scores.items()}


def hybrid_scores(q, alpha=0.5):
    kw, sem = normalize(keyword_scores(q)), normalize(semantic_scores(q))
    return {k: alpha * kw[k] + (1 - alpha) * sem[k] for k in kw}
```
**समझाइए:** keyword की गिनती और cosine के मान अलग पैमानों पर होते हैं, इसलिए मिलाने से पहले हर एक को उसके अधिकतम मान से भाग दिया जाता है।

### Stage 4 · Metrics
```python
def hit_at_k(ranked, relevant, k):
    return relevant in ranked[:k]


def reciprocal_rank(ranked, relevant):
    return 1 / (ranked.index(relevant) + 1) if relevant in ranked else 0.0
```
**समझाइए:** `hit_at_k` पूछता है कि सही doc top k में है या नहीं। `reciprocal_rank` ऊँचे rank को ज़्यादा अंक देता है। सभी cases का औसत लेने पर hit@k और MRR मिलते हैं।

**करके देखिए:** demo चलाइए और score card पर तीनों तरीक़ों की तुलना कीजिए।

> पूरा चलने योग्य संस्करण `demo.py` में है।

## 🧠 मुख्य बातें
| अवधारणा | कैसे याद रखें |
|---|---|
| Keyword | वर्तनी मिलाता है 🔤 |
| Semantic | अर्थ मिलाता है 🧠 |
| Hybrid | दोनों, `alpha` के वज़न से ⚖️ |
| hit@k | क्या मिला भी या नहीं? |
| MRR | कितना ऊपर मिला? |
| Test set | RAG के unit tests 📝 |

## 🔁 Evaluation loop
```mermaid
flowchart LR
    TS[📝 Test सवाल + सही doc] --> R[🔎 Retrieval चलाएँ]
    R --> M[📊 hit@k, MRR]
    M --> C{Score बढ़ा?}
    C -->|हाँ| K[✅ बदलाव रखें]
    C -->|नहीं| U[↩ वापस लें]
```

## 🧑‍🍳 Code लाइन-दर-लाइन
![Code walkthrough](code-walkthrough.svg)

## ▶️ चलाइए
```bash
cd tracks/rag/rag_04_retrieval_quality
python demo.py
```
Classroom में **▶ Demo** tab खोलिए। वह 8 सवालों पर keyword, semantic और hybrid का **score card** (hit@1, hit@3, MRR) दिखाता है। अगर **Ollama चल रहा है** तो असली embeddings से तुलना के लिए एक अतिरिक्त **`ollama` column** भी जुड़ता है।

> **ईमानदार बात:** demo में semantic का score 1.00 इसलिए आता है कि toy embedding में synonyms पहले से डाले गए हैं। असली डेटा पर ख़ुद नापिए। अक्सर hybrid सबसे सुरक्षित निकलता है।

## ✍️ अभ्यास (✍ Exercise tab)
| स्तर | काम | अवधारणा |
|---|---|---|
| 1 | `keyword_score(query, text)` | unique शब्दों का overlap |
| 2 | `hit_at_k` और `reciprocal_rank` | quality के metrics |
| 3 | `normalize` और `hybrid_scores` | scores को मिलाना |

## 🧪 ख़ुद करके देखिए
1. `alpha` को 0.2 और 0.8 कीजिए। hit@1 और MRR कैसे बदलते हैं?
2. `CASES` में दो और सवाल जोड़िए। क्या कोई तरीक़ा बिगड़ता है?
3. ऐसा case खोजिए जहाँ keyword फ़ेल होता है और कारण समझाइए।

## 🧩 Micro Project
**📊 Eval Dashboard:** test सवालों पर hit@3 और MRR निकालिए और हर सवाल के लिए ✅/❌ दिखाइए।

## 🎯 Quiz
1. MRR 1.0 का क्या मतलब है? *(हर सवाल का सही doc rank 1 पर है)*
2. hybrid से पहले `normalize` क्यों? *(keyword और cosine के scores अलग पैमानों पर होते हैं)*
3. सिर्फ़ 3 सवालों का test काफ़ी क्यों नहीं? *(अच्छा नतीजा संयोग हो सकता है; बड़ा test set चाहिए)*
