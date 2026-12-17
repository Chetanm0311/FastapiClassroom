# 07 · Asli local AI: Ollama 🦙

## 📖 Story
Ab tak "toy" tools the: chhoti synonym list aur ek nakli LLM. Maza aaya, par asli AI nahi. 😄
Ab Chotu ne **apne laptop par asli AI** chalaya: **Ollama**. Na API key, na internet, na bill, aur **data laptop se bahar nahi jata**. Wahi RAG, ab asli dimaag ke saath.

### 😄 Funny scene
![Local AI](story-scene.svg)

### 🦙 Local RAG ka flow
![Ollama RAG flow](animation.svg)

## 🛠️ Setup (ek baar)
| Kadam | Command |
|---|---|
| 1. Ollama install | https://ollama.com se download karo, app kholo |
| 2. Chat model (~2 GB) | `ollama pull llama3.2` |
| 3. Embedding model (~274 MB) | `ollama pull nomic-embed-text` |
| 4. Check | `ollama list` |

> **Dhyan:** chat model aur embedding model **alag** hote hain. `llama3.2` embeddings nahi banata (Ollama error 501 deta hai), uske liye `nomic-embed-text` jaisa embedding model chahiye.

Classroom upar **🦙 pill** mein dikhata hai ki Ollama ready hai ya nahi.

## 🧠 Ollama se baat: sirf HTTP
Ollama `http://127.0.0.1:11434` par ek chhota server hai.

| Kaam | Endpoint | Body (mukhya) |
|---|---|---|
| Jawab banana | `POST /api/generate` | `{"model", "prompt", "stream": false, "options": {"temperature": 0}}` |
| Embeddings | `POST /api/embed` | `{"model", "input": ["text1", "text2"]}` |
| Chat + tools | `POST /api/chat` | `{"model", "messages", "tools"}` (MCP track mein) |
| Models ki list | `GET /api/tags` | |

`minirag.py` ke helpers ye sab karte hain: `ollama_embed(...)`, `ollama_generate(...)`, `ollama_ready()`. Ollama band ho to saaf message milta hai aur toy mode chalta rehta hai.

### Toy vs Asli (real result)
| Sawaal | Toy embedding | Asli embedding |
|---|---|---|
| `How do I get a refund` | ✅ | ✅ |
| `How do I get my money back` | ❌ (matlab pata nahi) | ✅ |
| `When will my parcel arrive` | ❌ | ✅ |

### Chhote local model ki haqeeqat
| Fayda | Dhyan rakho |
|---|---|
| Free, private, offline | Chhota model (3B) kabhi galti karta hai, Hindi kamzor (**English rules** dena behtar) |
| Tez (secondon mein) | Pehli request par model load hone mein der lagti hai |
| Apna control | Threshold (`MIN_SCORE`) ko **apne data par naapke** chuno |

## ▶ Demo chalao
**▶ Demo** tab. Agar Ollama ready nahi hai to setup ke steps dikhte hain. Ready hai to:
1. Models ki list
2. Docs ke **asli embeddings** (768 numbers ke vectors)
3. Sawaal: retrieve → prompt → **asli LLM** (aur toy ka top-1 saath mein, taaki farak dikhe)
4. Out-of-scope sawaal par **bina LLM bulaye** "nahi pata" (retrieval score kam)

## ✍️ Practice (✍️ Exercise tab)
Ye exercises Ollama ke bina bhi chalte hain (sirf requests ka dhancha banate hain):
| Level | Kaam | Concept |
|---|---|---|
| 1 | `generate_payload(model, prompt, temperature)` | `/api/generate` ki body |
| 2 | `embed_payload` aur `parse_embeddings` | `/api/embed`, error sambhalna |
| 3 | `pick_model(available, preference)` | `ollama list` se model chunna |

## 🧩 Micro Project
**💬 RAG Chatbot with Sources** mein **Ollama** ka switch lagao aur toy aur asli jawab ka farak khud dekho.

## 🎯 Quiz
1. Chat model aur embedding model alag kyun? *(kaam alag: ek text likhta hai, doosra text ko vector banata hai)*
2. Local model ka sabse bada fayda? *(data bahar nahi jata, free, offline)*
3. Ollama band ho to app ko kya karna chahiye? *(saaf error ya toy mode par fallback, crash nahi)*
