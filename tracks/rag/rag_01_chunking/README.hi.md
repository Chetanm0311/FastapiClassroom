# 01 · Chunking: समोसा कैसे काटें? ✂🥟

## 🎯 आप क्या सीखेंगे
- **chunk** क्या है और retrieval पूरे document पर नहीं, chunks पर क्यों चलता है।
- chunking की चार रणनीतियाँ: निश्चित आकार, overlap, वाक्य-आधारित, और अनुच्छेद या शीर्षक-आधारित।
- छोटे और बड़े chunks के बीच का समझौता।
- overlap के साथ `chunk_words` लिखना।

## 📖 कहानी
DesiKart का FAQ document 50 पन्नों का है। Chotu ने पूरा document prompt में डाल दिया। model का context **भर गया**, और बिल भी बड़ा आया 💸।

दूसरी कोशिश में उसने document को **हर 5 शब्द** पर काट दिया। अब *"7 दिन के अंदर..."* एक chunk में था और *"...प्रोडक्ट return हो सकता है"* दूसरे में। बात **बीच में कट गई**! 😵

सीख: document को **सही आकार** के टुकड़ों (**chunks**) में बाँटना एक कला है।

### 😄 मज़ेदार दृश्य
![समोसा](story-scene.svg)

## 🎬 ऐनिमेशन: Chunking का प्रवाह
![Chunking का प्रवाह](animation.svg)

## 🧠 अवधारणा
**Chunk** document का एक छोटा, केंद्रित टुकड़ा है, जो अकेले पढ़ने पर भी समझ आता है। chunk ही retrieval की **इकाई** है: खोज पूरे document पर नहीं, chunks पर चलती है।

| तरीक़ा | कैसे | फ़ायदा | नुकसान |
|---|---|---|---|
| **निश्चित आकार** | हर N शब्द पर | सरल और तेज़ | वाक्य बीच में कट सकता है |
| **Overlap के साथ** | अगला chunk पिछले के कुछ शब्द दोहराता है | बात अधूरी नहीं कटती | कुछ डेटा दोहराया जाता है |
| **वाक्य-आधारित** | पूरे वाक्य एक chunk में | अर्थ पूरा रहता है | chunk का आकार बराबर नहीं रहता |
| **अनुच्छेद या शीर्षक-आधारित** | document की बनावट के अनुसार | सबसे स्वाभाविक | document साफ़-सुथरा होना चाहिए |

**आकार का समझौता:**
| छोटा chunk | बड़ा chunk |
|---|---|
| खोज सटीक, पर context कम | context ज़्यादा, पर खोज धुँधली |
| prompt में ज़्यादा chunks आ सकते हैं | कुछ ही chunks से prompt भर जाता है |

> मोटा नियम: 100 से 300 शब्द और 10 से 20% overlap से शुरू करें। फिर **नापकर** बदलें (मॉड्यूल 4)।

## 🔁 Chunking की रणनीतियाँ
```mermaid
flowchart TD
    D[📄 पूरा document] --> S{कैसे काटें?}
    S -->|निश्चित आकार| F[हर N शब्द]
    S -->|overlap| O[N शब्द + पिछले chunk के M शब्द]
    S -->|वाक्य| T[पूरे वाक्य]
    F --> C[🧩 Chunks]
    O --> C
    T --> C
```

## 👨‍🏫 कोड, लाइन दर लाइन
![कोड की व्याख्या](code-walkthrough.svg)

### चरण 1 · निश्चित आकार के chunks
```python
def chunk_words(text, size, overlap=0):
    """Fixed-size chunks measured in words. overlap = how many words repeat from the previous chunk."""
    words = text.split()
    step = size - overlap                    # हर बार इतना आगे बढ़ना है
    chunks, start = [], 0
    while start < len(words):
        chunks.append(" ".join(words[start:start + size]))
        if start + size >= len(words):       # अंत तक पहुँच गए
            break
        start += step
    return chunks
```
**समझाइए:** `step = size - overlap` तय करता है कि window कितना आगे खिसकेगी। `overlap=0` पर chunks एक-दूसरे को छूते नहीं। `overlap=5` पर हर chunk पिछले chunk के आख़िरी 5 शब्दों से शुरू होता है। आख़िरी शब्द कवर हो जाने पर `break` loop रोक देता है, इसलिए अतिरिक्त पूँछ वाला chunk नहीं बनता।

**करके देखें:** `overlap` को `size` के बराबर करके सोचें कि `step` क्या होगा। loop कभी आगे नहीं बढ़ेगा। इसीलिए exercise में `ValueError` जोड़ा गया है।

### चरण 2 · वाक्य-आधारित chunks
```python
def chunk_sentences(text, per_chunk=2):
    """Whole sentences in every chunk, so no idea is cut in the middle."""
    sents = sentences(text)
    return [" ".join(sents[i:i + per_chunk]) for i in range(0, len(sents), per_chunk)]
```
**समझाइए:** `minirag` का `sentences()` text को वाक्य के अंत पर तोड़ता है। हर chunk में `per_chunk` वाक्य जुड़ते हैं, इसलिए कोई वाक्य कभी नहीं कटता।

## ▶️ डेमो चलाएँ
**▶ Demo** tab खोलें, या terminal में:
```bash
cd tracks/rag/rag_01_chunking
python demo.py
```
वही FAQ तीन तरीक़ों से काटा जाता है: बिना overlap, overlap के साथ, और वाक्य के अनुसार। ध्यान से देखें कि बिना overlap वाले chunks में वाक्य कहाँ कट गए।

## ✍️ अभ्यास (✍️ Exercise tab)
| स्तर | काम | अवधारणा |
|---|---|---|
| 1 | `chunk_words(text, size)` | `range(0, n, step)` और slicing |
| 2 | `chunk_with_overlap(text, size, overlap)` | `while` loop, रुकने की शर्त ⭐ बोनस: `ValueError` |
| 3 | `chunk_sentences(text, per_chunk)` | regex से वाक्य तोड़ना |

## 🧩 माइक्रो प्रोजेक्ट
**✂ Chunk Explorer**: slider से size और overlap बदलें और chunks को अलग-अलग रंगों में देखें।

## 🎯 प्रश्नोत्तरी
1. Overlap क्यों? *(बात को बीच में कटने से बचाने के लिए)*
2. `overlap >= size` हो तो क्या होगा? *(step 0 या ऋणात्मक होगा, इसलिए loop कभी आगे नहीं बढ़ेगा)*
3. बहुत बड़ा chunk क्यों बुरा है? *(खोज धुँधली हो जाती है और prompt जल्दी भर जाता है)*
