"""Demo 00: closed book (no context) vs open book (RAG)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))   # tracks/rag/ -> minirag.py
from minirag import KB, cosine, embed, fake_llm


def retrieve(question, k=2):
    """Return the k FAQ entries most similar to the question."""
    qv = embed(question)
    scored = [(cosine(qv, embed(d["title"] + ". " + d["text"])), d) for d in KB]
    scored.sort(key=lambda pair: pair[0], reverse=True)
    return [d for score, d in scored[:k] if score > 0]


def build_prompt(question, chunks):
    lines = [f"[{i}] {c['text']}" for i, c in enumerate(chunks, 1)]
    return "Context:\n" + "\n".join(lines) + f"\n\nQuestion: {question}\nAnswer:"


questions = ["How many days do I have to return a product?", "When is delivery free?", "What is the capital of France?"]

print("=" * 64)
print("1) WITHOUT RAG (closed book): the model has no DesiKart context")
print("=" * 64)
for q in questions[:2]:
    print(f"Q: {q}\nA: {fake_llm(f'Question: {q}' + chr(10) + 'Answer:')}")
    print("   (a real LLM would confidently guess something wrong like 'probably 30 days': this is called hallucination)\n")

print("=" * 64)
print("2) RAG (open book): first find the right passage, then give it to the model")
print("=" * 64)
for q in questions:
    chunks = retrieve(q)
    prompt = build_prompt(q, chunks)
    print(f"Q: {q}")
    print("   Retrieved passages:", [c["title"] for c in chunks] or "none")
    print("A:", fake_llm(prompt), "\n")

print("That is the whole of RAG: Retrieve -> Augment (add to the prompt) -> Generate (write the answer).")
