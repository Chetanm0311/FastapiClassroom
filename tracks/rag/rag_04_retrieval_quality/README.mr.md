# 04 · Retrieval ची गुणवत्ता: अंदाज नको, मोजा 📊

## 🎯 तुम्ही काय शिकाल
- keyword, semantic आणि hybrid search मधील फरक.
- `normalize` आणि `alpha` वजनाने scores कसे एकत्र करायचे.
- **hit@k** आणि **MRR** ने retrieval कसे मोजायचे.
- test set ला RAG चा unit test का म्हणतात.

## 📖 गोष्ट
Chotu: *"माझा search मस्त चालतोय!"* Meena: *"कसे कळले?"* Chotu: *"दोन-तीन प्रश्न करून पाहिले, नीट आले."*

Meena ने 8 प्रश्नांची यादी केली आणि प्रत्येकाचा **बरोबर doc** लिहिला. निकाल: **फक्त 25%** प्रश्नांत बरोबर doc सर्वात वर आला. 😳

धडा: RAG मधला सर्वात मोठा bug बहुतेक वेळा **चुकीचा chunk मिळणे** हा असतो, LLM नाही. आणि तो भरवशाने सुधारण्याचा मार्ग म्हणजे त्याला **मोजणे**.

### 😄 गमतीशीर दृश्य
![Keyword विरुद्ध semantic](story-scene.svg)

### 🎯 Quality चा flow
![Retrieval quality flow](animation.svg)

## 🧠 संकल्पना
### तीन प्रकारचे search
| | Keyword | Semantic (embedding) | Hybrid |
|---|---|---|---|
| पद्धत | शब्द जुळतात का? | अर्थ जुळतो का? | दोन्हींचे scores एकत्र करणे |
| केव्हा चांगले | अचूक नाव, code, `SAVE10`, model number | वेगळे शब्द, तोच अर्थ | खरा data (बहुतेक वेळा सर्वात सुरक्षित) |
| कमजोरी | `refund` ≠ `refunds` ≠ `return` | अचूक नाव चुकू शकते | दोन गोष्टी सांभाळाव्या लागतात |

**Hybrid चे सूत्र:** `score = alpha × keyword + (1 − alpha) × semantic`. आधी `normalize` ने दोन्ही 0 ते 1 च्या मर्यादेत आणा.

### मोजण्याचे दोन metrics
| Metric | प्रश्न | पद्धत |
|---|---|---|
| **hit@k** | बरोबर doc top-k मध्ये आहे का? | `True`/`False`, मग सरासरी |
| **MRR** | बरोबर doc कोणत्या rank वर आहे? | `1 / rank`, मग सरासरी (rank 1 = 1.0, rank 2 = 0.5, rank 3 = 0.33) |

> 20 ते 50 खऱ्या प्रश्नांचा आणि त्यांच्या बरोबर docs चा **test set** बनवा. प्रत्येक बदलानंतर (chunk size, model, alpha) score पुन्हा पाहा. हीच RAG ची **unit testing** आहे.

## 👨‍🏫 evaluation टप्प्याटप्प्याने बनवणे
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
**समजावून सांगा:** प्रत्येक case मध्ये एक खरा प्रश्न आणि तो doc असतो जो सापडायला हवा. ही यादी म्हणजे तुमची ground truth.

### Stage 2 · keyword आणि semantic scores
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
**समजावून सांगा:** keyword search doc सोबत समान असलेले unique शब्द मोजते. semantic search embeddings मधील cosine वापरते.

### Stage 3 · Hybrid scores
```python
def normalize(scores):
    top = max(scores.values()) or 1
    return {k: v / top for k, v in scores.items()}


def hybrid_scores(q, alpha=0.5):
    kw, sem = normalize(keyword_scores(q)), normalize(semantic_scores(q))
    return {k: alpha * kw[k] + (1 - alpha) * sem[k] for k in kw}
```
**समजावून सांगा:** keyword ची मोजणी आणि cosine ची मूल्ये वेगवेगळ्या मापावर असतात, म्हणून मिसळण्यापूर्वी प्रत्येकाला त्याच्या कमाल मूल्याने भागले जाते.

### Stage 4 · Metrics
```python
def hit_at_k(ranked, relevant, k):
    return relevant in ranked[:k]


def reciprocal_rank(ranked, relevant):
    return 1 / (ranked.index(relevant) + 1) if relevant in ranked else 0.0
```
**समजावून सांगा:** `hit_at_k` बरोबर doc top k मध्ये आहे का ते विचारतो. `reciprocal_rank` वरच्या rank ला जास्त गुण देतो. सर्व cases ची सरासरी घेतल्यावर hit@k आणि MRR मिळतात.

**करून पाहा:** demo चालवा आणि score card वर तिन्ही पद्धतींची तुलना करा.

> संपूर्ण चालवता येणारी आवृत्ती `demo.py` मध्ये आहे.

## 🧠 मुख्य मुद्दे
| संकल्पना | लक्षात कसे ठेवाल |
|---|---|
| Keyword | स्पेलिंग जुळवतो 🔤 |
| Semantic | अर्थ जुळवतो 🧠 |
| Hybrid | दोन्ही, `alpha` च्या वजनाने ⚖️ |
| hit@k | सापडले तरी का? |
| MRR | किती वर सापडले? |
| Test set | RAG चे unit tests 📝 |

## 🔁 Evaluation loop
```mermaid
flowchart LR
    TS[📝 Test प्रश्न + बरोबर doc] --> R[🔎 Retrieval चालवा]
    R --> M[📊 hit@k, MRR]
    M --> C{Score वाढला?}
    C -->|होय| K[✅ बदल ठेवा]
    C -->|नाही| U[↩ मागे घ्या]
```

## 🧑‍🍳 Code ओळी-ओळीने
![Code walkthrough](code-walkthrough.svg)

## ▶️ चालवा
```bash
cd tracks/rag/rag_04_retrieval_quality
python demo.py
```
Classroom मध्ये **▶ Demo** tab उघडा. तो 8 प्रश्नांवर keyword, semantic आणि hybrid चा **score card** (hit@1, hit@3, MRR) दाखवतो. **Ollama सुरू असेल** तर खऱ्या embeddings शी तुलनेसाठी एक अतिरिक्त **`ollama` column** जोडला जातो.

> **प्रामाणिक नोंद:** demo मध्ये semantic चा score 1.00 येतो कारण toy embedding मध्ये synonyms आधीच घातलेले आहेत. खऱ्या data वर स्वतः मोजा. बहुतेक वेळा hybrid सर्वात सुरक्षित ठरतो.

## ✍️ सराव (✍ Exercise tab)
| पातळी | काम | संकल्पना |
|---|---|---|
| 1 | `keyword_score(query, text)` | unique शब्दांचा overlap |
| 2 | `hit_at_k` आणि `reciprocal_rank` | quality चे metrics |
| 3 | `normalize` आणि `hybrid_scores` | scores एकत्र करणे |

## 🧪 स्वतः करून पाहा
1. `alpha` 0.2 आणि 0.8 करा. hit@1 आणि MRR कसे बदलतात?
2. `CASES` मध्ये आणखी दोन प्रश्न जोडा. एखादी पद्धत बिघडते का?
3. keyword अयशस्वी होतो असा case शोधा आणि कारण समजावून सांगा.

## 🧩 Micro Project
**📊 Eval Dashboard:** test प्रश्नांवर hit@3 आणि MRR काढा आणि प्रत्येक प्रश्नासाठी ✅/❌ दाखवा.

## 🎯 Quiz
1. MRR 1.0 म्हणजे काय? *(प्रत्येक प्रश्नाचा बरोबर doc rank 1 वर आहे)*
2. hybrid आधी `normalize` का? *(keyword आणि cosine चे scores वेगवेगळ्या मापावर असतात)*
3. फक्त 3 प्रश्नांची चाचणी पुरेशी का नाही? *(चांगला निकाल योगायोगाने येऊ शकतो; मोठा test set हवा)*
