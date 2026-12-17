"""Demo 00: bina kitaab (closed book) vs kitaab ke saath (RAG, open book)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))   # tracks/rag/ -> minirag.py
from minirag import KB, cosine, embed, fake_llm


def retrieve(question, k=2):
    """Sabse milte-julte k FAQ paragraph dhundo."""
    qv = embed(question)
    scored = [(cosine(qv, embed(d["title"] + ". " + d["text"])), d) for d in KB]
    scored.sort(key=lambda pair: pair[0], reverse=True)
    return [d for score, d in scored[:k] if score > 0]


def build_prompt(question, chunks):
    lines = [f"[{i}] {c['text']}" for i, c in enumerate(chunks, 1)]
    return "Context:\n" + "\n".join(lines) + f"\n\nQuestion: {question}\nAnswer:"


questions = ["How many days do I have to return a product?", "When is delivery free?", "What is the capital of France?"]

print("=" * 64)
print("1) BINA RAG (closed book): model ke paas DesiKart ka koi context nahi")
print("=" * 64)
for q in questions[:2]:
    print(f"Q: {q}\nA: {fake_llm(f'Question: {q}' + chr(10) + 'Answer:')}")
    print("   (asli LLM yahan 'shayad 30 din' jaisa confident GALAT guess kar deta: isse hallucination kehte hain)\n")

print("=" * 64)
print("2) RAG (open book): pehle sahi paragraph dhundo, phir model ko do")
print("=" * 64)
for q in questions:
    chunks = retrieve(q)
    prompt = build_prompt(q, chunks)
    print(f"Q: {q}")
    print("   Mile paragraph:", [c["title"] for c in chunks] or "koi nahi")
    print("A:", fake_llm(prompt), "\n")

print("Ye tha poora RAG: Retrieve (dhundo) -> Augment (prompt mein jodo) -> Generate (jawab banao).")
