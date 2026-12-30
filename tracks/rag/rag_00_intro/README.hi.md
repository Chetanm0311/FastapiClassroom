# 00 · RAG क्या है? (ओपन-बुक परीक्षा 📖)

## 🎯 आप क्या सीखेंगे
- सिर्फ़ LLM अपने बिज़नेस के बारे में ग़लत जवाब क्यों देता है।
- LLM की तीन कमज़ोरियाँ: पुरानी जानकारी, निजी डेटा तक पहुँच न होना, और hallucination।
- RAG के तीन चरण: **Retrieve**, **Augment**, **Generate**।
- RAG कब चुनें और fine-tuning कब।

## 📖 कहानी
Chotu ने DesiKart के लिए एक AI chatbot बनाया। एक ग्राहक ने पूछा: *"प्रोडक्ट return करने के लिए कितने दिन मिलते हैं?"*

बॉट ने पूरे आत्मविश्वास से कहा: **"30 दिन!"** 😱 असली नीति **7 दिन** की है। ग्राहक ने 20 दिन बाद return किया और विवाद हो गया।

ग़लती बॉट की नहीं, **सेटअप** की थी। LLM ने इंटरनेट पढ़ा है, लेकिन उसने **DesiKart की नीति नहीं पढ़ी**। जो विद्यार्थी बिना किताब के परीक्षा में बैठे और जवाब याद न हो, वह **अंदाज़ा** लगाता है। इसका हल है कि उसे **किताब खोलने दी जाए**। यही **RAG** है।

### 😄 मज़ेदार दृश्य
![ओपन-बुक परीक्षा](story-scene.svg)

## 🎬 ऐनिमेशन: RAG का पूरा सफ़र
![RAG का प्रवाह](animation.svg)

## 🧠 LLM की तीन कमज़ोरियाँ और RAG का समाधान
| कमज़ोरी | मतलब | RAG कैसे मदद करता है |
|---|---|---|
| **पुरानी जानकारी** | training के बाद की बातें उसे नहीं पता | ताज़ा documents में खोजता है |
| **आपका निजी डेटा नहीं पता** | आपकी FAQ, नीतियाँ और orders उसने देखे ही नहीं | आपके documents को prompt में देता है |
| **Hallucination** | जवाब न पता हो तब भी आत्मविश्वास से अंदाज़ा लगाता है | "सिर्फ़ इस context से जवाब दो" और source दिखाओ |

**RAG = Retrieval-Augmented Generation.** इसके तीन चरण हैं:

| चरण | काम | इस कोर्स में |
|---|---|---|
| 1. **Retrieve** | सवाल से मिलते-जुलते अंश खोजना | मॉड्यूल 1 से 4 |
| 2. **Augment** | अंशों और सवाल को जोड़कर एक prompt बनाना | मॉड्यूल 5 |
| 3. **Generate** | LLM prompt पढ़कर जवाब लिखता है | मॉड्यूल 5 और 7 |

## 🔁 RAG का प्रवाह
```mermaid
flowchart LR
    Q[❓ सवाल] --> R[🔎 Retrieve: knowledge base से शीर्ष chunks]
    R --> A[📎 Augment: prompt = chunks + सवाल]
    A --> G[🤖 Generate: LLM का जवाब]
    G --> ANS[✅ जवाब + sources]
    KB[(📚 DesiKart FAQ)] --> R
```

### RAG या fine-tuning?
| | RAG | Fine-tuning |
|---|---|---|
| नया डेटा | बस document बदलें | दोबारा training करनी पड़ती है |
| क्या source दिखा सकते हैं? | **हाँ** | नहीं |
| ख़र्च | कम | ज़्यादा |
| कब चुनें | तथ्य, नीतियाँ, documents | शैली, भाषा या format सिखाना |

## 👨‍🏫 कोड, लाइन दर लाइन
![कोड की व्याख्या](code-walkthrough.svg)

### चरण 1 · सबसे मिलते-जुलते अंश खोजें
```python
def retrieve(question, k=2):
    """Return the k FAQ entries most similar to the question."""
    qv = embed(question)
    scored = [(cosine(qv, embed(d["title"] + ". " + d["text"])), d) for d in KB]
    scored.sort(key=lambda pair: pair[0], reverse=True)
    return [d for score, d in scored[:k] if score > 0]
```
**समझाइए:** हर FAQ प्रविष्टि और सवाल को vector में बदला जाता है। cosine similarity से प्रविष्टियों को क्रम दिया जाता है और शून्य से ऊपर score वाली शीर्ष `k` प्रविष्टियाँ ही रखी जाती हैं। इसलिए असंबंधित सवाल पर कुछ नहीं लौटता।

### चरण 2 · Augment: prompt बनाना
```python
def build_prompt(question, chunks):
    lines = [f"[{i}] {c['text']}" for i, c in enumerate(chunks, 1)]
    return "Context:\n" + "\n".join(lines) + f"\n\nQuestion: {question}\nAnswer:"
```
**समझाइए:** हर chunk को `[1]` जैसा क्रमांक मिलता है, ताकि जवाब में उसका source बताया जा सके।

### चरण 3 · जवाब बनाना (Generate)
```python
question = "How many days do I have to return a product?"
chunks = retrieve(question, k=2)            # 🔎 सबसे मिलते-जुलते 2 अंश
prompt = build_prompt(question, chunks)     # 📎 context + सवाल
answer = fake_llm(prompt)                   # 🤖 जवाब
```
**समझाइए:** `fake_llm` असली LLM की जगह लेने वाला नकली LLM है, जो prompt के `Context:` से जवाब बनाता है।

> इस कोर्स में पहले **toy** टूल (`minirag.py`) इस्तेमाल होते हैं, जो बिना इंटरनेट के चलते हैं। **मॉड्यूल 7** में यही सब **असली local AI (Ollama)** से करेंगे।

## ▶️ डेमो चलाएँ
ऊपर **▶ Demo** tab दबाएँ, या terminal में:
```bash
cd tracks/rag/rag_00_intro
python demo.py
```
आप देखेंगे कि RAG के बिना बॉट के पास जवाब देने के लिए कुछ नहीं होता (असली LLM ग़लत अंदाज़ा लगाता)। RAG के साथ सही अंश मिलता है और जवाब **source के साथ** आता है। दायरे से बाहर के सवाल (*फ़्रांस की राजधानी क्या है?*) पर बॉट जवाब देने से **मना** कर देता है।

## ✍️ अभ्यास (✍️ Exercise tab)
| स्तर | काम | अवधारणा |
|---|---|---|
| 1 | `build_prompt(question, chunks)` | prompt का तय format, क्रमांक |
| 2 | `answer_or_idk(question, chunks, llm)` | ख़ाली context पर "पता नहीं" कहना |

## 🧩 माइक्रो प्रोजेक्ट
साइडबार के **🧩 Micro Projects** में **🔎 FAQ Search** खोलें: आपका पहला retrieval, frontend के साथ।

## 🎯 प्रश्नोत्तरी
1. Hallucination क्या है? *(जवाब न पता होने पर भी आत्मविश्वास से ग़लत जवाब देना)*
2. RAG के तीन चरण कौन से हैं? *(Retrieve, Augment, Generate)*
3. नीति बदलने पर RAG में क्या करना पड़ता है? *(सिर्फ़ document बदलें; model को दोबारा train नहीं करना पड़ता)*
