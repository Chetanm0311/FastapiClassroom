# 05 · Generation: प्रामाणिक उत्तरे 🛡

## 🎯 तुम्ही काय शिकाल
- rules आणि numbered context सह RAG prompt कसा बनवायचा.
- उत्तरातून `[1]` सारखे citations कसे काढायचे.
- मनाने रचलेल्या उत्तरांपासून वाचवणारे तीन सुरक्षा थर.
- retrieval ला काही संबंधित मिळाले नाही तर LLM ला का बोलवायचे नाही.

## 📖 गोष्ट
Retrieval ने बरोबर paragraph दिला. पण model ने उत्तरात स्वतःहून भर घातली: *"COD वर 20 रुपये जास्त लागतात."* FAQ मध्ये असे काही नव्हतेच! 😬

आता काम आहे model ला शिस्त लावण्याचे: **फक्त दिलेल्या context मधूनच उत्तर द्या, source सांगा, आणि उत्तर नसेल तर "मला माहीत नाही" म्हणा.**

### 😄 गमतीशीर दृश्य
![प्रामाणिक bot](story-scene.svg)

### 🤖 Generation चा flow
![Generation flow](animation.svg)

## 🧠 संकल्पना: चांगला RAG prompt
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
| भाग | का |
|---|---|
| **Rules** | model ला बांधणे: फक्त context, लहान उत्तर, source |
| **Numbered context** | [1] सारखे citation शक्य होते |
| **"माहीत नाही" चा मार्ग** | अंदाज लावण्यापासून वाचवतो |
| **temperature 0** | प्रत्येक वेळी सारखे उत्तर, कमी कल्पनाविलास |

### तीन सुरक्षा थर
| थर | पद्धत |
|---|---|
| 1. Retrieval score | score खूप कमी असेल तर LLM ला बोलवूच नका; थेट "मला माहीत नाही" म्हणा |
| 2. Prompt rules | "फक्त context मधून" |
| 3. उत्तराची तपासणी | citations आहेत का? उत्तरातील शब्द context मध्ये आहेत का? (`is_grounded`) |

## 👨‍🏫 generation टप्प्याटप्प्याने बनवणे
### Stage 1 · किमान score सह retrieve करा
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
**समजावून सांगा:** `min_score` पेक्षा कमी असलेले chunks वगळले जातात. त्यामुळे out-of-scope प्रश्नावर रिकामी यादी मिळते, आणि हाच पहिला सुरक्षा थर आहे.

### Stage 2 · prompt बनवा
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
**समजावून सांगा:** `enumerate(chunks, 1)` chunks ना 1 पासून क्रमांक देतो, म्हणजे model त्यांचा संदर्भ देऊ शकतो.

**करून पाहा:** `"How many days to return a product?"` चा prompt print करा आणि model सारखा वाचा.

### Stage 3 · citations काढा
```python
def citations(answer):
    return [int(n) for n in re.findall(r"\[(\d+)\]", answer)]
```
**समजावून सांगा:** regular expression प्रत्येक `[n]` शोधते. `n` ला `chunks[n - 1]` शी जोडल्यावर कोणता source वापरला गेला ते कळते.

### Stage 4 · retrieval रिकामे असेल तर नकार द्या
```python
chunks = retrieve(q)
if not chunks:  # retrieval returned nothing: do not call the model
    print(NO_ANSWER)
else:
    print(fake_llm(build_prompt(q, chunks)))
```
**समजावून सांगा:** chunks नसतील तर उत्तराला आधारच नाही. LLM ला टाळल्याने खर्च वाचतो आणि अंदाजाची शक्यता संपते.

> संपूर्ण चालवता येणारी आवृत्ती `demo.py` मध्ये आहे. `NO_ANSWER` हे `minirag.py` मधून येते.

## 🧠 मुख्य मुद्दे
| संकल्पना | लक्षात कसे ठेवाल |
|---|---|
| Rules | model ची आचारसंहिता 📜 |
| Numbered context | तळटीपा, ज्यामुळे citation शक्य होते 🔢 |
| `min_score` | LLM च्या आधीचा द्वारपाल 🚪 |
| temperature 0 | स्थिर, कल्पक नाही 🧊 |
| `is_grounded` | उत्तरानंतरची fact-check ✅ |

## 🔁 Generation flow
```mermaid
flowchart TD
    C[📦 Retrieved chunks] --> S{Score पुरेसा आहे?}
    S -->|नाही| IDK[🛡 मला माहीत नाही]
    S -->|होय| P[🧾 Rules + numbered context + प्रश्न]
    P --> L[🤖 LLM]
    L --> G{उत्तर context वर आधारित आहे?}
    G -->|होय| OK[✅ उत्तर + citations]
    G -->|नाही| IDK
```

## 🧑‍🍳 Code ओळी-ओळीने
![Code walkthrough](code-walkthrough.svg)

## ▶️ चालवा
```bash
cd tracks/rag/rag_05_generation
python demo.py
```
Classroom मध्ये **▶ Demo** tab उघडा. त्यात model ला पाठवलेला संपूर्ण prompt, citations सह उत्तर आणि out-of-scope प्रश्नावर "मला माहीत नाही" हा मार्ग दिसतो. **Ollama सुरू असेल** तर शेवटी **BONUS** येतो: तोच prompt **toy LLM** आणि **खऱ्या llama3.2** ला, शेजारी-शेजारी.

> toy LLM (`fake_llm`) context मधील सर्वात जुळणारे वाक्य उचलतो. खरा LLM पूर्ण वाक्य बनवतो आणि कधीकधी rules मोडतोही. म्हणूनच prompt आणि तपासण्या आवश्यक आहेत.

## ✍️ सराव (✍ Exercise tab)
| पातळी | काम | संकल्पना |
|---|---|---|
| 1 | `format_context(chunks)` | numbered context |
| 2 | `extract_citations(answer)` | `[n]` काढणे (regex) |
| 3 | `is_grounded(answer, chunks)` | उत्तर context वर आधारित आहे का? |

## 🧪 स्वतः करून पाहा
1. `min_score` 0.3 करा. आता कोणते प्रश्न नाकारले जातात?
2. `RULES` मधून "I don't know" चा नियम काढा. खऱ्या LLM सह फ्रान्सच्या प्रश्नाचे उत्तर कसे बदलते?
3. तीन प्रश्नांसाठी `citations(answer)` ला chunk titles शी जोडून print करा.

## 🧩 Micro Project
**💬 RAG Chatbot with Sources:** citations सह संपूर्ण bot. frontend मध्ये **Toy / Ollama** चा switch देखील आहे.

## 🎯 Quiz
1. citation का आवश्यक आहे? *(user ला पडताळता येते, विश्वास वाढतो)*
2. temperature 0 का? *(उत्तरे स्थिर आणि कमी "कल्पक" राहतात)*
3. retrieval चा score कमी असेल तर LLM ला बोलवावे का? *(नाही: थेट "मला माहीत नाही" म्हणा; खर्च आणि चूक दोन्ही वाचतात)*
