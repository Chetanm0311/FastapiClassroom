# 01 · Chunking: samosa kaise kaatein? ✂️🥟

## 📖 Story
DesiKart ka FAQ document 50 page ka hai. Chotu ne poora document prompt mein daal diya... model ka dimaag **bhar gaya** (aur bill bhi bada aaya 💸).
Doosri koshish: document ko **har 5 shabd** par kaat diya. Ab *"7 din ke andar..."* ek chunk mein aur *"...return ho sakta hai"* doosre mein. Baat **beech mein kat gayi**! 😵

Seekh: document ko **sahi size** ke tukdon (**chunks**) mein todna ek kala hai.

### 😄 Funny scene
![Samosa](story-scene.svg)

### ✂️ Chunking ka flow
![Chunking flow](animation.svg)

## 🧠 Concept
**Chunk** = document ka ek chhota, focused tukda jo akele padhne par bhi samajh aaye. Chunk hi retrieval ki **ikai** hai: search poora document nahi, chunks par chalta hai.

| Tareeka | Kaise | Fayda | Nuksaan |
|---|---|---|---|
| **Fixed size** | har N shabd | Simple, tez | Vaakya beech mein kat sakta hai |
| **Overlap ke saath** | agla chunk pichle ke kuch shabd dohraata hai | Baat adhoori nahi katti | Thoda data dohrata hai |
| **Vaakya-wise** | poore vaakya ek chunk mein | Matlab poora rehta hai | Chunk ka size barabar nahi |
| **Paragraph / heading wise** | document ki banawat ke hisaab se | Sabse natural | Document saaf-suthra hona chahiye |

**Size ka tradeoff:**
| Chhota chunk | Bada chunk |
|---|---|
| Search sateek, par context kam | Context zyada, par search dhundhla |
| Prompt mein zyada chunks aa sakte hain | Kam chunks mein prompt bhar jata hai |

> Thumb rule: shuru 100–300 shabd, 10–20% overlap. Phir **naapke** badlo (module 4).

```mermaid
flowchart TD
    D[📄 Poora document] --> S{Kaise kaatein?}
    S -->|fixed| F[Har N shabd]
    S -->|overlap| O[N shabd + pichle ke M shabd]
    S -->|sentences| T[Poore vaakya]
    F --> C[🧩 Chunks]
    O --> C
    T --> C
```

## 🧑‍🍳 Code line by line
![Code walkthrough](code-walkthrough.svg)

```python
def chunk_words(text, size, overlap=0):
    words = text.split()
    step = size - overlap                    # har baar itna aage
    chunks, start = [], 0
    while start < len(words):
        chunks.append(" ".join(words[start:start + size]))
        if start + size >= len(words):       # aakhir tak pahunch gaye
            break
        start += step
    return chunks
```

## ▶ Demo chalao
**▶ Demo** tab: wahi FAQ teen tarah se kaata gaya (bina overlap, overlap ke saath, vaakya-wise). Dhyan se dekho ki bina overlap wale chunks mein vaakya kahan kat gaye.

## ✍️ Practice (✍️ Exercise tab)
| Level | Kaam | Concept |
|---|---|---|
| 1 | `chunk_words(text, size)` | `range(0, n, step)` aur slicing |
| 2 | `chunk_with_overlap(text, size, overlap)` | `while` loop, ruk-ne ki shart ⭐ bonus: `ValueError` |
| 3 | `chunk_sentences(text, per_chunk)` | regex se vaakya todna |

## 🧩 Micro Project
**✂️ Chunk Explorer**: slider se size aur overlap badlo aur chunks rang-birange dekho.

## 🎯 Quiz
1. Overlap kyun? *(baat beech mein katne se bachane ke liye)*
2. `overlap >= size` ho to kya hoga? *(step 0 ya negative: loop kabhi aage nahi badhega)*
3. Bahut bada chunk kyun bura? *(search dhundhla, prompt jaldi bhar jata hai)*
