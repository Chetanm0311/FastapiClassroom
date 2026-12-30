# 01 · Chunking: समोसा कसा कापायचा? ✂🥟

## 🎯 तुम्ही काय शिकाल
- **chunk** म्हणजे काय आणि retrieval संपूर्ण document वर नाही, तर chunks वर का चालते.
- chunking च्या चार पद्धती: ठरावीक आकार, overlap, वाक्यांवर आधारित, आणि परिच्छेद किंवा शीर्षकांवर आधारित.
- लहान आणि मोठे chunks यांतील तडजोड.
- overlap सह `chunk_words` लिहिणे.

## 📖 गोष्ट
DesiKart चा FAQ document 50 पानांचा आहे. Chotu ने संपूर्ण document prompt मध्ये टाकला. model चा context **भरून गेला**, आणि बिलही मोठे आले 💸.

दुसऱ्या प्रयत्नात त्याने document **दर 5 शब्दांनी** कापला. आता *"7 दिवसांच्या आत..."* एका chunk मध्ये आणि *"...प्रॉडक्ट return करता येईल"* दुसऱ्यात गेले. वाक्य **मध्येच तुटले**! 😵

शिकवण: document ला **योग्य आकाराच्या** तुकड्यांत (**chunks**) विभागणे ही एक कला आहे.

### 😄 गमतीशीर प्रसंग
![समोसा](story-scene.svg)

## 🎬 ॲनिमेशन: Chunking चा प्रवाह
![Chunking चा प्रवाह](animation.svg)

## 🧠 संकल्पना
**Chunk** म्हणजे document चा लहान, केंद्रित तुकडा, जो एकट्याने वाचला तरी समजतो. chunk हेच retrieval चे **एकक** आहे: शोध संपूर्ण document वर नाही, तर chunks वर चालतो.

| पद्धत | कशी | फायदा | तोटा |
|---|---|---|---|
| **ठरावीक आकार** | दर N शब्दांनी | सोपी आणि जलद | वाक्य मध्येच तुटू शकते |
| **Overlap सह** | पुढचा chunk मागच्याचे काही शब्द पुन्हा घेतो | मजकूर अर्धवट तुटत नाही | थोडा डेटा पुन्हा येतो |
| **वाक्यांवर आधारित** | पूर्ण वाक्ये एका chunk मध्ये | अर्थ पूर्ण राहतो | chunk चा आकार सारखा नसतो |
| **परिच्छेद किंवा शीर्षकांवर आधारित** | document च्या रचनेनुसार | सर्वात नैसर्गिक | document नीटनेटका हवा |

**आकाराची तडजोड:**
| लहान chunk | मोठा chunk |
|---|---|
| शोध अचूक, पण context कमी | context जास्त, पण शोध अस्पष्ट |
| prompt मध्ये जास्त chunks बसतात | थोड्या chunks मध्येच prompt भरतो |

> ढोबळ नियम: 100 ते 300 शब्द आणि 10 ते 20% overlap ने सुरुवात करा. मग **मोजून** बदल करा (मॉड्यूल 4).

## 🔁 Chunking च्या पद्धती
```mermaid
flowchart TD
    D[📄 संपूर्ण document] --> S{कसे कापायचे?}
    S -->|ठरावीक आकार| F[दर N शब्दांनी]
    S -->|overlap| O[N शब्द + मागील chunk चे M शब्द]
    S -->|वाक्ये| T[पूर्ण वाक्ये]
    F --> C[🧩 Chunks]
    O --> C
    T --> C
```

## 👨‍🏫 कोड, ओळी ओळीने
![कोडचे स्पष्टीकरण](code-walkthrough.svg)

### टप्पा 1 · ठरावीक आकाराचे chunks
```python
def chunk_words(text, size, overlap=0):
    """Fixed-size chunks measured in words. overlap = how many words repeat from the previous chunk."""
    words = text.split()
    step = size - overlap                    # प्रत्येक वेळी इतके पुढे जायचे
    chunks, start = [], 0
    while start < len(words):
        chunks.append(" ".join(words[start:start + size]))
        if start + size >= len(words):       # शेवटपर्यंत पोहोचलो
            break
        start += step
    return chunks
```
**समजावून सांगा:** `step = size - overlap` हे ठरवते की window किती पुढे सरकेल. `overlap=0` असल्यास chunks एकमेकांना स्पर्श करत नाहीत. `overlap=5` असल्यास प्रत्येक chunk मागील chunk च्या शेवटच्या 5 शब्दांपासून सुरू होतो. शेवटचे शब्द कव्हर झाले की `break` loop थांबवतो, म्हणून जादा शेपटीचा chunk तयार होत नाही.

**करून पाहा:** `overlap` ला `size` इतके करून `step` काय होईल याचा विचार करा. loop कधीच पुढे सरकणार नाही. म्हणूनच exercise मध्ये `ValueError` जोडला आहे.

### टप्पा 2 · वाक्यांवर आधारित chunks
```python
def chunk_sentences(text, per_chunk=2):
    """Whole sentences in every chunk, so no idea is cut in the middle."""
    sents = sentences(text)
    return [" ".join(sents[i:i + per_chunk]) for i in range(0, len(sents), per_chunk)]
```
**समजावून सांगा:** `minirag` मधील `sentences()` मजकूर वाक्याच्या शेवटी तोडतो. प्रत्येक chunk मध्ये `per_chunk` वाक्ये एकत्र येतात, त्यामुळे कोणतेही वाक्य कधीही तुटत नाही.

## ▶️ डेमो चालवा
**▶ Demo** tab उघडा, किंवा terminal मध्ये:
```bash
cd tracks/rag/rag_01_chunking
python demo.py
```
तोच FAQ तीन प्रकारे कापला जातो: overlap शिवाय, overlap सह आणि वाक्यांनुसार. overlap नसलेल्या chunks मध्ये वाक्ये कुठे तुटली ते नीट पाहा.

## ✍️ सराव (✍️ Exercise tab)
| पातळी | काम | संकल्पना |
|---|---|---|
| 1 | `chunk_words(text, size)` | `range(0, n, step)` आणि slicing |
| 2 | `chunk_with_overlap(text, size, overlap)` | `while` loop, थांबण्याची अट ⭐ बोनस: `ValueError` |
| 3 | `chunk_sentences(text, per_chunk)` | regex वापरून वाक्ये तोडणे |

## 🧩 मायक्रो प्रोजेक्ट
**✂ Chunk Explorer**: slider ने size आणि overlap बदला आणि chunks वेगवेगळ्या रंगांत पाहा.

## 🎯 प्रश्नमंजुषा
1. Overlap का वापरतात? *(मजकूर मध्येच तुटू नये म्हणून)*
2. `overlap >= size` असल्यास काय होईल? *(step 0 किंवा ऋण होतो, त्यामुळे loop कधीच पुढे सरकत नाही)*
3. खूप मोठा chunk का वाईट? *(शोध अस्पष्ट होतो आणि prompt लवकर भरतो)*
