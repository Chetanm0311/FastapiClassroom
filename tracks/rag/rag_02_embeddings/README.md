# 02 · Embeddings: shabdon ka naksha 🗺️

## 📖 Story
Customer ne likha: *"Mera **refund** kab aayega?"* Chotu ke FAQ mein likha hai: *"**Return** policy: ..."*
Computer ke liye `refund` aur `return` **do alag string** hain, koi common akshar-shabd nahi. Keyword search fail! 😤
Hamein chahiye ki computer **matlab** samjhe. Iska tareeka: har text ko **numbers ki ek list (vector)** bana do, aise ki **milte-julte matlab = paas-paas numbers**.

### 😄 Funny scene
![Shabdon ka naksha](story-scene.svg)

### 🧮 Embedding ka flow
![Embedding flow](animation.svg)

## 🧠 Concept
**Embedding** = text ko vector (numbers ki list) mein badalna. Soch lo ek **naksha** (map) hai jahan har text ek **point** hai: milte-julte matlab wale points paas baithte hain.

| Cheez | Matlab |
|---|---|
| **Vector** | numbers ki list, jaise `[0.12, -0.5, 0.9, ...]` |
| **Dimensions** | list ki lambai (asli models: 384 se 3072 numbers) |
| **Cosine similarity** | do vectors kitne "ek disha" mein hain: `1` ek jaise, `0` koi lena-dena nahi |

**Cosine** ka formula: `dot(a, b) / (norm(a) * norm(b))`

| Cosine | Matlab |
|---|---|
| ~1.0 | bilkul milte-julte |
| ~0.5 | kuch kuch milte |
| ~0.0 | koi sambandh nahi |

### Toy vs asli embedding (imaandaari se)
| | Toy (`minirag.embed`) | Asli (Ollama `nomic-embed-text`) |
|---|---|---|
| Kaise banta hai | shabdon ko gino + chhoti synonym list | neural network ne lakhon text se seekha |
| `refund` ≈ `return`? | haan (kyunki list mein daala) | haan (khud seekha) |
| `money back` ≈ `return`? | **nahi** (list mein nahi) | **haan** |
| Setup | kuch nahi | `ollama pull nomic-embed-text` |

```mermaid
flowchart LR
    T1[refund policy] --> V1[0.1, 0.8, ...]
    T2[return rules] --> V2[0.2, 0.7, ...]
    T3[pizza recipe] --> V3[0.9, 0.0, ...]
    V1 -. paas .- V2
    V1 -. door .- V3
```

## 🧑‍🍳 Code line by line
![Code walkthrough](code-walkthrough.svg)

```python
va = embed("refund policy")
vb = embed("return rules")
vc = embed("pizza recipe")
print(cosine(va, vb))   # bada: milte-julte
print(cosine(va, vc))   # chhota: alag
```

## ▶ Demo chalao
**▶ Demo** tab: tokens, ek vector ke andar ke numbers, aur similarity bars. Aakhir mein agar tumhara **Ollama chal raha hai** to ek **BONUS** dikhega: wahi sawaal toy aur asli embedding ke saath, side by side (*money back* par toy `0.00`, asli kaafi upar).

## ✍️ Practice (✍️ Exercise tab)
| Level | Kaam | Concept |
|---|---|---|
| 1 | `dot(a, b)` aur `norm(a)` | vector ka gunaa-jod aur lambai |
| 2 | `cosine_similarity(a, b)` | formula, zero vector par 0.0 |
| 3 | `bow_vector(text, vocab)` | sabse seedha embedding: shabdon ki ginti |

## 🎯 Quiz
1. Cosine `1` ka matlab? *(vectors ek hi disha mein: milte-julte)*
2. Zero vector par cosine kya hona chahiye? *(0.0, zero se divide nahi hota)*
3. Toy embedding `money back` kyun nahi samajhta? *(usme matlab seekha hua nahi, sirf chhoti synonym list hai)*
