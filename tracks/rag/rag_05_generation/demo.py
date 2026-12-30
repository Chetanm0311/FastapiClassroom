"""Demo 05: generation: building the prompt, citations, and answering "I do not know"."""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from minirag import KB, NO_ANSWER, cosine, embed, fake_llm, ollama_generate, ollama_ready

RULES = "Answer ONLY from the Context below, in one short, simple English sentence. End with the source number like [1]. If the Context does not contain the answer, say exactly: I do not have information about this."


def retrieve(question, k=2, min_score=0.12):
    qv = embed(question)
    scored = sorted(((cosine(qv, embed(d["title"] + ". " + d["text"])), d) for d in KB), key=lambda p: p[0], reverse=True)
    return [d for score, d in scored[:k] if score >= min_score]


def build_prompt(question, chunks):
    lines = [f"[{i}] {c['text']}" for i, c in enumerate(chunks, 1)]
    return f"{RULES}\n\nContext:\n" + "\n".join(lines) + f"\n\nQuestion: {question}\nAnswer:"


def citations(answer):
    return [int(n) for n in re.findall(r"\[(\d+)\]", answer)]


q = "How many days to return a product?"
chunks = retrieve(q)
prompt = build_prompt(q, chunks)
print("--- PROMPT sent to the model ---")
print(prompt)

answer = fake_llm(prompt)
print("\n--- Model answer ---")
print(answer)
print("Citations:", citations(answer), "->", [chunks[n - 1]["title"] for n in citations(answer)])

print("\n--- More questions ---")
for q in ["When is delivery free?", "Can I pay with UPI?", "What is the capital of France?"]:
    chunks = retrieve(q)
    if not chunks:                                   # retrieval returned nothing: do not call the model at all
        print(f"Q: {q}\nA: {NO_ANSWER}   (retrieval empty: no guessing)\n")
        continue
    print(f"Q: {q}\nA: {fake_llm(build_prompt(q, chunks))}\n")

print("--- BONUS: the same prompt sent to a REAL LLM (local Ollama) ---")
if not ollama_ready():
    print("Ollama is not running, so this part is skipped. Setup is covered in module 7.")
else:
    for q in ["How many days to return a product?", "Is there a discount for new users?"]:
        chunks = retrieve(q)
        prompt = build_prompt(q, chunks)
        print(f"Q: {q}\n   toy LLM  : {fake_llm(prompt)}\n   real LLM : {ollama_generate(prompt)}\n")
    print("A real LLM writes a full sentence, but it may ignore the RULES and go beyond the context. That is why the prompt and evaluation matter.")
