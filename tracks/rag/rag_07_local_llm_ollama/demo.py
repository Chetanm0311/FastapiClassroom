"""Demo 07: a complete RAG with a REAL local AI: Ollama (real embeddings + a real LLM). No internet or API key needed."""
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from minirag import KB, NO_ANSWER, cosine, embed, ollama_embed, ollama_generate, ollama_ready, ollama_status

print("=== Step 0: Is Ollama running correctly? ===")
status = ollama_status()
print("running    :", status["running"])
print("chat model :", status["chat_model"])
print("embed model:", status["embed_model"])
print("all models :", status["models"])
if not ollama_ready():
    print("""
Ollama is not ready yet. One-time setup:
  1. Install Ollama from https://ollama.com and open the app
  2. ollama pull llama3.2            (chat model, ~2 GB)
  3. ollama pull nomic-embed-text    (embedding model, ~274 MB)
  4. Run this demo again
(Without Ollama, all other modules and labs still run in 'toy' mode.)""")
    raise SystemExit(0)

print("\n=== Step 1: Build the index (real embeddings) ===")
docs = [d["title"] + ". " + d["text"] for d in KB]
started = time.time()
vectors = ollama_embed(docs)
print(f"{len(docs)} docs embedded in {time.time() - started:.1f}s; each vector has {len(vectors[0])} numbers (toy: 2048, but these are learned)")

MIN_SCORE = 0.50      # for real embeddings: below this means 'the docs say nothing about this' (choose it by measuring on your own data)
RULES = "Answer ONLY from the Context below, in one short, simple English sentence. End with the source number like [1]. If the Context does not contain the answer, say exactly: I do not have information about this."


def retrieve(question, k=2):
    qv = ollama_embed(question)
    scored = sorted(((cosine(qv, v), d) for v, d in zip(vectors, KB)), key=lambda p: p[0], reverse=True)
    return [(s, d) for s, d in scored[:k]]


def rag_answer(question):
    top = retrieve(question)
    best_score = top[0][0]
    if best_score < MIN_SCORE:
        return NO_ANSWER, top, "low retrieval score: the LLM was not called"
    context = "\n".join(f"[{i}] {d['text']}" for i, (s, d) in enumerate(top, 1))
    prompt = f"{RULES}\n\nContext:\n{context}\n\nQuestion: {question}\nAnswer:"
    return ollama_generate(prompt), top, "the real LLM wrote the answer"


print("\n=== Step 2: Question -> retrieve -> prompt -> real LLM ===")
for q in ["How do I get my money back?", "When will my parcel arrive?", "Is delivery free for small orders?", "Who won the cricket world cup?"]:
    started = time.time()
    answer, top, how = rag_answer(q)
    toy_top = max(KB, key=lambda d: cosine(embed(q), embed(d["title"] + ". " + d["text"])))["id"]
    print(f"\nQ: {q}")
    print("   real embeddings found    :", ", ".join(f"{d['id']} ({s:.2f})" for s, d in top))
    print(f"   toy embedding top-1      : {toy_top}")
    print(f"A: {answer}   [{how}, {time.time() - started:.1f}s]")

print("\nNote: 'money back' and 'parcel arrive' share no words with the docs, yet the real embeddings found the right doc.")
print("The cricket question scored low, so the bot did not guess. Choose this threshold by measuring on your own data.")
