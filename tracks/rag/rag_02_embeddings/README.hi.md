# 02 · Embeddings: शब्दों का नक़्शा 🗺

## 🎯 आप क्या सीखेंगे
- एक ही बात के लिए अलग शब्द होने पर keyword search क्यों विफल होता है।
- **embedding** और **vector** क्या हैं।
- **cosine similarity** दो vectors की नज़दीकी कैसे नापती है।
- toy embedding असली embedding से कैसे अलग है।

## 📖 कहानी
एक ग्राहक ने लिखा: *"मेरा **refund** कब आएगा?"* Chotu की FAQ में लिखा है: *"**Return** नीति: ..."*

कंप्यूटर के लिए `refund` और `return` **दो अलग string** हैं, जिनमें कोई साझा अक्षर या शब्द नहीं। Keyword search विफल! 😤

हमें चाहिए कि कंप्यूटर **अर्थ** समझे। तरीक़ा यह है: हर text को **संख्याओं की एक सूची (vector)** में बदल दें, ताकि **मिलता-जुलता अर्थ = पास-पास की संख्याएँ** हो।

### 😄 मज़ेदार दृश्य
![शब्दों का नक़्शा](story-scene.svg)

## 🎬 ऐनिमेशन: Embedding का प्रवाह
![Embedding का प्रवाह](animation.svg)

## 🧠 अवधारणा
**Embedding** text को vector (संख्याओं की सूची) में बदलना है। एक **नक़्शे** की कल्पना करें जहाँ हर text एक **बिंदु** है: मिलते-जुलते अर्थ वाले बिंदु पास-पास बैठते हैं।

| शब्द | मतलब |
|---|---|
| **Vector** | संख्याओं की सूची, जैसे `[0.12, -0.5, 0.9, ...]` |
| **Dimensions** | सूची की लंबाई (असली models: 384 से 3072 संख्याएँ) |
| **Cosine similarity** | दो vectors कितने एक दिशा में हैं: `1` यानी एक जैसे, `0` यानी कोई संबंध नहीं |

**Cosine** का सूत्र: `dot(a, b) / (norm(a) * norm(b))`

| Cosine | मतलब |
|---|---|
| ~1.0 | लगभग एक जैसे |
| ~0.5 | कुछ हद तक मिलते-जुलते |
| ~0.0 | कोई संबंध नहीं |

### Toy बनाम असली embedding (ईमानदार तुलना)
| | Toy (`minirag.embed`) | असली (Ollama `nomic-embed-text`) |
|---|---|---|
| कैसे बनता है | शब्द गिनता है, साथ में छोटी समानार्थी सूची | neural network ने बहुत बड़े text से सीखा |
| `refund` ≈ `return`? | हाँ (क्योंकि हमने सूची में डाला) | हाँ (उसने ख़ुद सीखा) |
| `money back` ≈ `return`? | **नहीं** (सूची में नहीं) | **हाँ** |
| सेटअप | कुछ नहीं | `ollama pull nomic-embed-text` |

## 🔁 मिलते-जुलते text पास-पास बैठते हैं
```mermaid
flowchart LR
    T1[refund policy] --> V1[0.1, 0.8, ...]
    T2[return rules] --> V2[0.2, 0.7, ...]
    T3[pizza recipe] --> V3[0.9, 0.0, ...]
    V1 -. पास .- V2
    V1 -. दूर .- V3
```

## 👨‍🏫 कोड, लाइन दर लाइन
![कोड की व्याख्या](code-walkthrough.svg)

### चरण 1 · Tokens: काम के शब्द
```python
from minirag import tokenize

print(tokenize("Can I get a refund?"))         # ['return']
print(tokenize("What is your return policy?")) # ['return', 'policy']
```
**समझाइए:** `tokenize` आम शब्द हटा देता है और समानार्थी शब्दों को एक कर देता है, इसलिए `refund` और `return` एक ही token बन जाते हैं। यही छोटी समानार्थी सूची toy के पास अर्थ की इकलौती जानकारी है।

### चरण 2 · Text को vectors में बदलें और तुलना करें
```python
va = embed("refund policy")
vb = embed("return rules")
vc = embed("pizza recipe")
print(cosine(va, vb))   # ज़्यादा: मिलता-जुलता अर्थ
print(cosine(va, vc))   # कम: असंबंधित
```
**समझाइए:** `embed` हर token को hash करके 2048 संख्याओं वाले vector के एक स्लॉट में रखता है, फिर उसे लंबाई 1 पर लाता है। `cosine` ऐसे दो vectors की तुलना करता है।

**करके देखें:** `cosine(embed("refund policy"), embed("delivery charges"))` निकालें। यह `0.00` आता है क्योंकि दोनों text में कोई token साझा नहीं है।

## ▶️ डेमो चलाएँ
**▶ Demo** tab खोलें, या terminal में:
```bash
cd tracks/rag/rag_02_embeddings
python demo.py
```
आप tokens, एक vector के अंदर की संख्याएँ और similarity के बार देखेंगे। अंत में अगर आपका **Ollama चल रहा है** तो एक **BONUS** दिखेगा: वही सवाल toy और असली embedding से साथ-साथ (*money back* पर toy `0.00` देता है और असली model काफ़ी ऊपर)।

## ✍️ अभ्यास (✍️ Exercise tab)
| स्तर | काम | अवधारणा |
|---|---|---|
| 1 | `dot(a, b)` और `norm(a)` | vector का गुणनफल-योग और लंबाई |
| 2 | `cosine_similarity(a, b)` | सूत्र, zero vector पर 0.0 |
| 3 | `bow_vector(text, vocab)` | सबसे सीधा embedding: शब्दों की गिनती |

## 🎯 प्रश्नोत्तरी
1. Cosine `1` का मतलब क्या है? *(vectors एक ही दिशा में हैं: बहुत मिलते-जुलते)*
2. Zero vector पर cosine क्या लौटाए? *(0.0, क्योंकि शून्य से भाग नहीं हो सकता)*
3. Toy embedding `money back` क्यों नहीं समझता? *(उसमें सीखा हुआ अर्थ नहीं है, सिर्फ़ छोटी समानार्थी सूची है)*
