# 01 · Chunking: How Do You Cut a Samosa? ✂🥟

## 🎯 What you will learn
- What a **chunk** is and why retrieval works on chunks, not whole documents.
- Four chunking strategies: fixed size, overlap, sentence-based, and paragraph or heading based.
- The trade-off between small and large chunks.
- How to write `chunk_words` with an overlap.

## 📖 Story
DesiKart's FAQ document is 50 pages long. Chotu put the whole document into the prompt. The model's context **overflowed**, and the bill was large too 💸.

On the second attempt he cut the document **every 5 words**. Now *"within 7 days..."* sat in one chunk and *"...the product can be returned"* in another. The idea was **cut in the middle**! 😵

The lesson: splitting a document into pieces of the **right size** (**chunks**) is a craft.

### 😄 Funny scene
![Samosa](story-scene.svg)

## 🎬 Animation: The chunking flow
![Chunking flow](animation.svg)

## 🧠 Concept
A **chunk** is a small, focused piece of a document that still makes sense when read alone. The chunk is the **unit of retrieval**: search runs over chunks, not over the whole document.

| Strategy | How | Advantage | Drawback |
|---|---|---|---|
| **Fixed size** | every N words | Simple and fast | A sentence may be cut in the middle |
| **With overlap** | the next chunk repeats a few words of the previous one | Ideas are not cut off | Some data is duplicated |
| **Sentence-based** | whole sentences in one chunk | Meaning stays intact | Chunk sizes are uneven |
| **Paragraph or heading based** | follows the structure of the document | Most natural | The document must be clean |

**The size trade-off:**
| Small chunk | Large chunk |
|---|---|
| Precise search, but little context | More context, but blurrier search |
| More chunks fit in the prompt | Few chunks fill the prompt |

> Rule of thumb: start with 100 to 300 words and 10 to 20% overlap. Then **measure** and adjust (module 4).

## 🔁 Chunking strategies
```mermaid
flowchart TD
    D[📄 Whole document] --> S{How to cut?}
    S -->|fixed| F[Every N words]
    S -->|overlap| O[N words + M words from the previous chunk]
    S -->|sentences| T[Whole sentences]
    F --> C[🧩 Chunks]
    O --> C
    T --> C
```

## 👨‍🏫 Code, line by line
![Code walkthrough](code-walkthrough.svg)

### Stage 1 · Fixed-size chunks
```python
def chunk_words(text, size, overlap=0):
    """Fixed-size chunks measured in words. overlap = how many words repeat from the previous chunk."""
    words = text.split()
    step = size - overlap                    # how far to move each time
    chunks, start = [], 0
    while start < len(words):
        chunks.append(" ".join(words[start:start + size]))
        if start + size >= len(words):       # reached the end
            break
        start += step
    return chunks
```
**Explain:** `step = size - overlap` decides how far the window moves. With `overlap=0` the chunks do not touch. With `overlap=5` each chunk starts 5 words before the previous one ended. The `break` stops the loop once the last words are covered, so no extra tail chunk is produced.

**Try it:** change `overlap` to `size` and think about what `step` becomes. The loop would never advance. That is why the exercise adds a `ValueError`.

### Stage 2 · Sentence-based chunks
```python
def chunk_sentences(text, per_chunk=2):
    """Whole sentences in every chunk, so no idea is cut in the middle."""
    sents = sentences(text)
    return [" ".join(sents[i:i + per_chunk]) for i in range(0, len(sents), per_chunk)]
```
**Explain:** `sentences()` from `minirag` splits the text at sentence ends. Each chunk groups `per_chunk` sentences, so a sentence is never cut.

## ▶️ Run the demo
Open the **▶ Demo** tab, or in a terminal:
```bash
cd tracks/rag/rag_01_chunking
python demo.py
```
The same FAQ is chunked three ways: without overlap, with overlap, and by sentence. Look closely at where sentences are cut in the chunks without overlap.

## ✍️ Practice (✍️ Exercise tab)
| Level | Task | Concept |
|---|---|---|
| 1 | `chunk_words(text, size)` | `range(0, n, step)` and slicing |
| 2 | `chunk_with_overlap(text, size, overlap)` | `while` loop, stop condition ⭐ bonus: `ValueError` |
| 3 | `chunk_sentences(text, per_chunk)` | Splitting sentences with a regex |

## 🧩 Micro project
**✂ Chunk Explorer**: change size and overlap with sliders and see the chunks in different colours.

## 🎯 Quiz
1. Why use overlap? *(to avoid cutting an idea in the middle)*
2. What happens if `overlap >= size`? *(the step is 0 or negative, so the loop never advances)*
3. Why is a very large chunk bad? *(the search becomes blurry and the prompt fills up quickly)*
