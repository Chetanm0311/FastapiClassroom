# 00 · RAG म्हणजे काय? (ओपन-बुक परीक्षा 📖)

## 🎯 तुम्ही काय शिकाल
- फक्त LLM वापरल्यास आपल्या व्यवसायाबद्दल चुकीची उत्तरे का मिळतात.
- LLM च्या तीन कमकुवत बाजू: जुनी माहिती, खासगी डेटा उपलब्ध नसणे आणि hallucination.
- RAG चे तीन टप्पे: **Retrieve**, **Augment**, **Generate**.
- RAG कधी निवडावे आणि fine-tuning कधी.

## 📖 गोष्ट
Chotu ने DesiKart साठी एक AI chatbot बनवला. एका ग्राहकाने विचारले: *"प्रॉडक्ट return करायला किती दिवस मिळतात?"*

बॉटने पूर्ण आत्मविश्वासाने सांगितले: **"30 दिवस!"** 😱 खरे धोरण **7 दिवसांचे** आहे. ग्राहकाने 20 दिवसांनी return केले आणि वाद झाला.

चूक बॉटची नव्हती, **सेटअपची** होती. LLM ने इंटरनेट वाचले आहे, पण त्याने **DesiKart चे धोरण वाचलेले नाही**. पुस्तकाशिवाय परीक्षेला बसलेल्या आणि उत्तर आठवत नसलेल्या विद्यार्थ्याला **अंदाज** लावावा लागतो. यावर उपाय म्हणजे त्याला **पुस्तक उघडू देणे**. हेच **RAG** आहे.

### 😄 गमतीशीर प्रसंग
![ओपन-बुक परीक्षा](story-scene.svg)

## 🎬 ॲनिमेशन: RAG चा संपूर्ण प्रवास
![RAG चा प्रवाह](animation.svg)

## 🧠 LLM च्या तीन कमकुवत बाजू आणि RAG चा उपाय
| कमकुवत बाजू | अर्थ | RAG कशी मदत करते |
|---|---|---|
| **जुनी माहिती** | training नंतरच्या गोष्टी त्याला माहीत नसतात | ताज्या documents मध्ये शोधते |
| **तुमचा खासगी डेटा माहीत नसतो** | तुमची FAQ, धोरणे आणि orders त्याने पाहिलेलीच नाहीत | तुमचे documents prompt मध्ये देते |
| **Hallucination** | उत्तर माहीत नसतानाही आत्मविश्वासाने अंदाज देतो | "फक्त या context वरून उत्तर द्या" आणि source दाखवा |

**RAG = Retrieval-Augmented Generation.** याचे तीन टप्पे आहेत:

| टप्पा | काम | या कोर्समध्ये |
|---|---|---|
| 1. **Retrieve** | प्रश्नाशी जुळणारे उतारे शोधणे | मॉड्यूल 1 ते 4 |
| 2. **Augment** | उतारे आणि प्रश्न एकत्र करून एक prompt बनवणे | मॉड्यूल 5 |
| 3. **Generate** | LLM prompt वाचून उत्तर लिहितो | मॉड्यूल 5 आणि 7 |

## 🔁 RAG चा प्रवाह
```mermaid
flowchart LR
    Q[❓ प्रश्न] --> R[🔎 Retrieve: knowledge base मधून सर्वोत्तम chunks]
    R --> A[📎 Augment: prompt = chunks + प्रश्न]
    A --> G[🤖 Generate: LLM चे उत्तर]
    G --> ANS[✅ उत्तर + sources]
    KB[(📚 DesiKart FAQ)] --> R
```

### RAG की fine-tuning?
| | RAG | Fine-tuning |
|---|---|---|
| नवीन डेटा | फक्त document बदला | पुन्हा training करावी लागते |
| source दाखवता येतो का? | **हो** | नाही |
| खर्च | कमी | जास्त |
| कधी वापरावे | तथ्ये, धोरणे, documents | शैली, भाषा किंवा format शिकवणे |

## 👨‍🏫 कोड, ओळी ओळीने
![कोडचे स्पष्टीकरण](code-walkthrough.svg)

### टप्पा 1 · सर्वात जुळणारे उतारे शोधा
```python
def retrieve(question, k=2):
    """Return the k FAQ entries most similar to the question."""
    qv = embed(question)
    scored = [(cosine(qv, embed(d["title"] + ". " + d["text"])), d) for d in KB]
    scored.sort(key=lambda pair: pair[0], reverse=True)
    return [d for score, d in scored[:k] if score > 0]
```
**समजावून सांगा:** प्रत्येक FAQ नोंद आणि प्रश्न यांचे vector बनवले जातात. cosine similarity नुसार नोंदींचा क्रम लावला जातो आणि शून्यापेक्षा जास्त score असलेल्या पहिल्या `k` नोंदीच ठेवल्या जातात. त्यामुळे असंबंधित प्रश्नावर काहीच परत येत नाही.

### टप्पा 2 · Augment: prompt बनवणे
```python
def build_prompt(question, chunks):
    lines = [f"[{i}] {c['text']}" for i, c in enumerate(chunks, 1)]
    return "Context:\n" + "\n".join(lines) + f"\n\nQuestion: {question}\nAnswer:"
```
**समजावून सांगा:** प्रत्येक chunk ला `[1]` सारखा क्रमांक मिळतो, म्हणजे उत्तरात त्याचा source सांगता येतो.

### टप्पा 3 · उत्तर तयार करणे (Generate)
```python
question = "How many days do I have to return a product?"
chunks = retrieve(question, k=2)            # 🔎 सर्वात जुळणारे 2 उतारे
prompt = build_prompt(question, chunks)     # 📎 context + प्रश्न
answer = fake_llm(prompt)                   # 🤖 उत्तर
```
**समजावून सांगा:** `fake_llm` हा खऱ्या LLM ची जागा घेणारा बनावट LLM आहे. तो prompt मधील `Context:` वरून उत्तर देतो.

> या कोर्समध्ये आधी **toy** टूल्स (`minirag.py`) वापरली जातात, जी इंटरनेटशिवाय चालतात. **मॉड्यूल 7** मध्ये हेच सर्व **खऱ्या local AI (Ollama)** सोबत करू.

## ▶️ डेमो चालवा
वरचा **▶ Demo** tab दाबा, किंवा terminal मध्ये:
```bash
cd tracks/rag/rag_00_intro
python demo.py
```
RAG शिवाय बॉटकडे उत्तर द्यायला काहीच नसते (खरा LLM चुकीचा अंदाज लावला असता), हे तुम्हाला दिसेल. RAG सोबत योग्य उतारा सापडतो आणि उत्तर **source सहित** येते. कार्यक्षेत्राबाहेरच्या प्रश्नावर (*फ्रान्सची राजधानी कोणती?*) बॉट उत्तर द्यायला **नकार** देतो.

## ✍️ सराव (✍️ Exercise tab)
| पातळी | काम | संकल्पना |
|---|---|---|
| 1 | `build_prompt(question, chunks)` | prompt चा ठरलेला format, क्रमांक |
| 2 | `answer_or_idk(question, chunks, llm)` | रिकाम्या context वर "माहीत नाही" म्हणणे |

## 🧩 मायक्रो प्रोजेक्ट
साइडबारमधील **🧩 Micro Projects** मध्ये **🔎 FAQ Search** उघडा: तुमचे पहिले retrieval, frontend सह.

## 🎯 प्रश्नमंजुषा
1. Hallucination म्हणजे काय? *(उत्तर माहीत नसताना आत्मविश्वासाने चुकीचे उत्तर देणे)*
2. RAG चे तीन टप्पे कोणते? *(Retrieve, Augment, Generate)*
3. धोरण बदलल्यावर RAG मध्ये काय करावे लागते? *(फक्त document बदला; model ला पुन्हा train करावे लागत नाही)*
