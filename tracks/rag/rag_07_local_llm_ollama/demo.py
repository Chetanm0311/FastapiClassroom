"""Demo 07: poora RAG ASLI local AI ke saath: Ollama (asli embeddings + asli LLM). Internet ya API key nahi chahiye."""
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from minirag import KB, NO_ANSWER, cosine, embed, ollama_embed, ollama_generate, ollama_ready, ollama_status

print("=== Step 0: Ollama theek se chal raha hai? ===")
status = ollama_status()
print("running    :", status["running"])
print("chat model :", status["chat_model"])
print("embed model:", status["embed_model"])
print("saare models:", status["models"])
if not ollama_ready():
    print("""
Ollama abhi ready nahi hai. Ek baar ka setup:
  1. https://ollama.com se Ollama install karo aur app kholo
  2. ollama pull llama3.2            (chat model, ~2 GB)
  3. ollama pull nomic-embed-text    (embedding model, ~274 MB)
  4. Ye demo dobara chalao
(Ollama ke bina bhi baaki saare modules aur labs 'toy' mode mein chalte hain.)""")
    raise SystemExit(0)

print("\n=== Step 1: Index banao (asli embeddings) ===")
docs = [d["title"] + ". " + d["text"] for d in KB]
started = time.time()
vectors = ollama_embed(docs)
print(f"{len(docs)} docs embed hue {time.time() - started:.1f}s mein; har vector {len(vectors[0])} numbers ka (toy: 2048, par ye seekha hua hai)")

MIN_SCORE = 0.50      # asli embeddings ke liye: isse kam = 'is baare mein docs mein kuch nahi' (apne data par naapke chuno)
RULES = "Answer ONLY from the Context below, in one short, simple English sentence. End with the source number like [1]. If the Context does not contain the answer, say exactly: I do not have information about this."


def retrieve(question, k=2):
    qv = ollama_embed(question)
    scored = sorted(((cosine(qv, v), d) for v, d in zip(vectors, KB)), key=lambda p: p[0], reverse=True)
    return [(s, d) for s, d in scored[:k]]


def rag_answer(question):
    top = retrieve(question)
    best_score = top[0][0]
    if best_score < MIN_SCORE:
        return NO_ANSWER, top, "retrieval score kam: LLM ko bulaya hi nahi"
    context = "\n".join(f"[{i}] {d['text']}" for i, (s, d) in enumerate(top, 1))
    prompt = f"{RULES}\n\nContext:\n{context}\n\nQuestion: {question}\nAnswer:"
    return ollama_generate(prompt), top, "asli LLM ne jawab banaya"


print("\n=== Step 2: Sawaal -> retrieve -> prompt -> asli LLM ===")
for q in ["How do I get my money back?", "When will my parcel arrive?", "Is delivery free for small orders?", "Who won the cricket world cup?"]:
    started = time.time()
    answer, top, how = rag_answer(q)
    toy_top = max(KB, key=lambda d: cosine(embed(q), embed(d["title"] + ". " + d["text"])))["id"]
    print(f"\nQ: {q}")
    print("   asli embeddings ne dhunda :", ", ".join(f"{d['id']} ({s:.2f})" for s, d in top))
    print(f"   toy embedding ka top-1    : {toy_top}")
    print(f"A: {answer}   [{how}, {time.time() - started:.1f}s]")

print("\nDhyan do: 'money back' aur 'parcel arrive' mein koi common shabd nahi, phir bhi asli embeddings ne sahi doc pakda.")
print("Aur cricket waale sawaal par score kam tha, isliye bot ne guess nahi kiya. Ye threshold apne data par naap ke chunna.")
