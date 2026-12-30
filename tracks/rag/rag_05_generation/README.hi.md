# 05 · Generation: ईमानदार जवाब 🛡

## 🎯 आप क्या सीखेंगे
- rules और numbered context के साथ RAG prompt कैसे बनाएँ।
- जवाब से `[1]` जैसे citations कैसे निकालें।
- गढ़े हुए जवाबों से बचाने वाली तीन सुरक्षा परतें।
- retrieval को कुछ प्रासंगिक न मिले तो LLM को क्यों न बुलाएँ।

## 📖 कहानी
Retrieval ने सही paragraph दे दिया। पर model ने जवाब में अपनी तरफ़ से जोड़ दिया: *"COD पर 20 रुपये अतिरिक्त लगते हैं।"* FAQ में ऐसा कुछ था ही नहीं! 😬

अब काम है model को अनुशासन सिखाना: **सिर्फ़ दिए गए context से जवाब दो, source बताओ, और जवाब न हो तो "मुझे नहीं पता" कहो।**

### 😄 मज़ेदार दृश्य
![ईमानदार bot](story-scene.svg)

### 🤖 Generation का flow
![Generation flow](animation.svg)

## 🧠 अवधारणा: एक अच्छा RAG prompt
```text
Answer ONLY from the Context below, in one short sentence.     <- RULES
End with the source number like [1].
If the Context does not contain the answer, say: I do not have information about this.
Context:
[1] You can return most products within 7 days...                <- numbered chunks
[2] ...
Question: How many days to return?
Answer:
```
| भाग | क्यों |
|---|---|
| **Rules** | model को बाँधना: सिर्फ़ context, छोटा जवाब, source |
| **Numbered context** | [1] जैसे citation संभव होता है |
| **"नहीं पता" का रास्ता** | अंदाज़ा लगाने से बचाता है |
| **temperature 0** | हर बार एक जैसा जवाब, कम कल्पना |

### तीन सुरक्षा परतें
| परत | तरीक़ा |
|---|---|
| 1. Retrieval score | score बहुत कम हो तो LLM को बुलाइए ही मत; सीधे "मुझे नहीं पता" कहिए |
| 2. Prompt rules | "सिर्फ़ context से" |
| 3. जवाब की जाँच | citations हैं? जवाब के शब्द context में हैं? (`is_grounded`) |

## 👨‍🏫 generation को चरणों में बनाना
### Stage 1 · न्यूनतम score के साथ retrieve करें
```python
def retrieve(question, k=2, min_score=0.12):
    qv = embed(question)
    scored = sorted(
        ((cosine(qv, embed(d["title"] + ". " + d["text"])), d) for d in KB),
        key=lambda p: p[0],
        reverse=True,
    )
    return [d for score, d in scored[:k] if score >= min_score]
```
**समझाइए:** `min_score` से नीचे के chunks हटा दिए जाते हैं। इसलिए out-of-scope सवाल पर खाली सूची मिलती है, और यही पहली सुरक्षा परत है।

### Stage 2 · prompt बनाएँ
```python
RULES = (
    "Answer ONLY from the Context below, in one short, simple English sentence. "
    "End with the source number like [1]. If the Context does not contain the answer, "
    "say exactly: I do not have information about this."
)


def build_prompt(question, chunks):
    lines = [f"[{i}] {c['text']}" for i, c in enumerate(chunks, 1)]
    return f"{RULES}\n\nContext:\n" + "\n".join(lines) + f"\n\nQuestion: {question}\nAnswer:"
```
**समझाइए:** `enumerate(chunks, 1)` chunks को 1 से क्रमांक देता है, ताकि model उनका हवाला दे सके।

**करके देखिए:** `"How many days to return a product?"` का prompt print कीजिए और उसे model की तरह पढ़िए।

### Stage 3 · citations निकालें
```python
def citations(answer):
    return [int(n) for n in re.findall(r"\[(\d+)\]", answer)]
```
**समझाइए:** regular expression हर `[n]` ढूँढती है। `n` को `chunks[n - 1]` से जोड़ने पर पता चलता है कि कौन-सा source इस्तेमाल हुआ।

### Stage 4 · retrieval खाली हो तो मना करें
```python
chunks = retrieve(q)
if not chunks:  # retrieval returned nothing: do not call the model
    print(NO_ANSWER)
else:
    print(fake_llm(build_prompt(q, chunks)))
```
**समझाइए:** chunks नहीं हैं तो जवाब का कोई आधार नहीं है। LLM को छोड़ देने से लागत बचती है और अंदाज़े की संभावना ख़त्म होती है।

> पूरा चलने योग्य संस्करण `demo.py` में है। `NO_ANSWER` `minirag.py` से आता है।

## 🧠 मुख्य बातें
| अवधारणा | कैसे याद रखें |
|---|---|
| Rules | model की आचार-संहिता 📜 |
| Numbered context | footnotes, जिनसे citation संभव होता है 🔢 |
| `min_score` | LLM से पहले का द्वारपाल 🚪 |
| temperature 0 | स्थिर, रचनात्मक नहीं 🧊 |
| `is_grounded` | जवाब के बाद fact-check ✅ |

## 🔁 Generation flow
```mermaid
flowchart TD
    C[📦 Retrieved chunks] --> S{Score काफ़ी है?}
    S -->|नहीं| IDK[🛡 मुझे नहीं पता]
    S -->|हाँ| P[🧾 Rules + numbered context + सवाल]
    P --> L[🤖 LLM]
    L --> G{जवाब context पर टिका है?}
    G -->|हाँ| OK[✅ जवाब + citations]
    G -->|नहीं| IDK
```

## 🧑‍🍳 Code लाइन-दर-लाइन
![Code walkthrough](code-walkthrough.svg)

## ▶️ चलाइए
```bash
cd tracks/rag/rag_05_generation
python demo.py
```
Classroom में **▶ Demo** tab खोलिए। उसमें model को भेजा गया पूरा prompt, citations वाला जवाब, और out-of-scope सवाल पर "मुझे नहीं पता" वाला रास्ता दिखता है। अगर **Ollama चल रहा है** तो अंत में **BONUS** आता है: वही prompt **toy LLM** और **असली llama3.2** को, अगल-बगल।

> toy LLM (`fake_llm`) context का सबसे मिलता-जुलता वाक्य उठा देता है। असली LLM पूरा वाक्य बनाता है और कभी-कभी rules तोड़ भी देता है। इसीलिए prompt और जाँच ज़रूरी हैं।

## ✍️ अभ्यास (✍ Exercise tab)
| स्तर | काम | अवधारणा |
|---|---|---|
| 1 | `format_context(chunks)` | numbered context |
| 2 | `extract_citations(answer)` | `[n]` निकालना (regex) |
| 3 | `is_grounded(answer, chunks)` | क्या जवाब context पर टिका है? |

## 🧪 ख़ुद करके देखिए
1. `min_score` को 0.3 कीजिए। अब कौन-से सवाल मना कर दिए जाते हैं?
2. `RULES` से "I don't know" वाला नियम हटाइए। असली LLM के साथ फ़्रांस वाले सवाल का जवाब कैसे बदलता है?
3. तीन सवालों के लिए `citations(answer)` को chunk titles से जोड़कर print कीजिए।

## 🧩 Micro Project
**💬 RAG Chatbot with Sources:** citations के साथ पूरा bot। frontend में **Toy / Ollama** का switch भी है।

## 🎯 Quiz
1. citation क्यों ज़रूरी है? *(user जाँच सकता है, भरोसा बढ़ता है)*
2. temperature 0 क्यों? *(जवाब स्थिर और कम "रचनात्मक" रहते हैं)*
3. retrieval का score कम हो तो क्या LLM को बुलाना चाहिए? *(नहीं: सीधे "मुझे नहीं पता" कहिए; लागत और ग़लती दोनों बचती हैं)*
