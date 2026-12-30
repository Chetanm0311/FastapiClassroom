# 02 · Embeddings: शब्दांचा नकाशा 🗺

## 🎯 तुम्ही काय शिकाल
- एकाच गोष्टीसाठी वेगळे शब्द असल्यास keyword search का अपयशी ठरतो.
- **embedding** आणि **vector** म्हणजे काय.
- **cosine similarity** दोन vectors मधील जवळीक कशी मोजते.
- toy embedding खऱ्या embedding पेक्षा कसे वेगळे आहे.

## 📖 गोष्ट
एका ग्राहकाने लिहिले: *"माझा **refund** कधी येईल?"* Chotu च्या FAQ मध्ये लिहिले आहे: *"**Return** धोरण: ..."*

संगणकासाठी `refund` आणि `return` या **दोन वेगवेगळ्या string** आहेत, ज्यांत एकही समान अक्षर किंवा शब्द नाही. Keyword search अपयशी! 😤

संगणकाला **अर्थ** समजायला हवा. त्याचा मार्ग: प्रत्येक text ला **संख्यांच्या यादीत (vector)** बदला, म्हणजे **जुळणारा अर्थ = जवळच्या संख्या** असे होईल.

### 😄 गमतीशीर प्रसंग
![शब्दांचा नकाशा](story-scene.svg)

## 🎬 ॲनिमेशन: Embedding चा प्रवाह
![Embedding चा प्रवाह](animation.svg)

## 🧠 संकल्पना
**Embedding** म्हणजे text ला vector (संख्यांची यादी) मध्ये बदलणे. एका **नकाशाची** कल्पना करा, जिथे प्रत्येक text एक **बिंदू** आहे: जुळणाऱ्या अर्थाचे बिंदू जवळजवळ बसतात.

| संज्ञा | अर्थ |
|---|---|
| **Vector** | संख्यांची यादी, उदा. `[0.12, -0.5, 0.9, ...]` |
| **Dimensions** | यादीची लांबी (खरे models: 384 ते 3072 संख्या) |
| **Cosine similarity** | दोन vectors किती एकाच दिशेला आहेत: `1` म्हणजे सारखे, `0` म्हणजे काही संबंध नाही |

**Cosine** चे सूत्र: `dot(a, b) / (norm(a) * norm(b))`

| Cosine | अर्थ |
|---|---|
| ~1.0 | जवळजवळ सारखे |
| ~0.5 | काही प्रमाणात जुळणारे |
| ~0.0 | काहीही संबंध नाही |

### Toy विरुद्ध खरे embedding (प्रामाणिक तुलना)
| | Toy (`minirag.embed`) | खरे (Ollama `nomic-embed-text`) |
|---|---|---|
| कसे बनते | शब्द मोजते, सोबत लहान समानार्थी यादी | neural network ने प्रचंड text वरून शिकले |
| `refund` ≈ `return`? | हो (कारण आपण यादीत घातले) | हो (ते स्वतः शिकले) |
| `money back` ≈ `return`? | **नाही** (यादीत नाही) | **हो** |
| सेटअप | काही नाही | `ollama pull nomic-embed-text` |

## 🔁 जुळणारे text जवळजवळ बसतात
```mermaid
flowchart LR
    T1[refund policy] --> V1[0.1, 0.8, ...]
    T2[return rules] --> V2[0.2, 0.7, ...]
    T3[pizza recipe] --> V3[0.9, 0.0, ...]
    V1 -. जवळ .- V2
    V1 -. दूर .- V3
```

## 👨‍🏫 कोड, ओळी ओळीने
![कोडचे स्पष्टीकरण](code-walkthrough.svg)

### टप्पा 1 · Tokens: कामाचे शब्द
```python
from minirag import tokenize

print(tokenize("Can I get a refund?"))         # ['return']
print(tokenize("What is your return policy?")) # ['return', 'policy']
```
**समजावून सांगा:** `tokenize` सामान्य शब्द काढून टाकतो आणि समानार्थी शब्द एक करतो, म्हणून `refund` आणि `return` एकच token बनतात. ही छोटी समानार्थी यादीच toy कडे असलेले अर्थाचे एकमेव ज्ञान आहे.

### टप्पा 2 · Text चे vectors बनवा आणि तुलना करा
```python
va = embed("refund policy")
vb = embed("return rules")
vc = embed("pizza recipe")
print(cosine(va, vb))   # जास्त: जुळणारा अर्थ
print(cosine(va, vc))   # कमी: असंबंधित
```
**समजावून सांगा:** `embed` प्रत्येक token चा hash करून 2048 संख्यांच्या vector मधील एका जागेत ठेवतो, मग त्याची लांबी 1 करतो. `cosine` अशा दोन vectors ची तुलना करतो.

**करून पाहा:** `cosine(embed("refund policy"), embed("delivery charges"))` काढा. उत्तर `0.00` येते, कारण दोन्ही text मध्ये एकही token समान नाही.

## ▶️ डेमो चालवा
**▶ Demo** tab उघडा, किंवा terminal मध्ये:
```bash
cd tracks/rag/rag_02_embeddings
python demo.py
```
तुम्हाला tokens, एका vector मधील संख्या आणि similarity चे बार दिसतील. शेवटी तुमचा **Ollama चालू असेल** तर एक **BONUS** दिसेल: तोच प्रश्न toy आणि खऱ्या embedding सोबत शेजारी शेजारी (*money back* वर toy `0.00` देतो आणि खरे model बरेच वर).

## ✍️ सराव (✍️ Exercise tab)
| पातळी | काम | संकल्पना |
|---|---|---|
| 1 | `dot(a, b)` आणि `norm(a)` | vector चा गुणाकार-बेरीज आणि लांबी |
| 2 | `cosine_similarity(a, b)` | सूत्र, zero vector वर 0.0 |
| 3 | `bow_vector(text, vocab)` | सर्वात सोपे embedding: शब्दांची मोजणी |

## 🎯 प्रश्नमंजुषा
1. Cosine `1` म्हणजे काय? *(vectors एकाच दिशेला आहेत: खूप जुळणारे)*
2. Zero vector वर cosine काय परत करावा? *(0.0, कारण शून्याने भागता येत नाही)*
3. Toy embedding ला `money back` का समजत नाही? *(त्यात शिकलेला अर्थ नाही, फक्त लहान समानार्थी यादी आहे)*
