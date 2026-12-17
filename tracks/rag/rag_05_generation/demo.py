"""Demo 05: generation: prompt banana, citations, aur 'nahi pata' bolna."""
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
print("--- Model ko jo PROMPT gaya ---")
print(prompt)

answer = fake_llm(prompt)
print("\n--- Model ka jawab ---")
print(answer)
print("Citations:", citations(answer), "->", [chunks[n - 1]["title"] for n in citations(answer)])

print("\n--- Alag-alag sawaal ---")
for q in ["When is delivery free?", "Can I pay with UPI?", "What is the capital of France?"]:
    chunks = retrieve(q)
    if not chunks:                                   # retrieval ne kuch nahi diya: model ko bulao hi mat
        print(f"Q: {q}\nA: {NO_ANSWER}   (retrieval khaali: guess nahi)\n")
        continue
    print(f"Q: {q}\nA: {fake_llm(build_prompt(q, chunks))}\n")

print("--- BONUS: wahi prompt ASLI LLM (local Ollama) ko ---")
if not ollama_ready():
    print("Ollama chal nahi raha, isliye skip. Module 7 mein setup likha hai.")
else:
    for q in ["How many days to return a product?", "Is there a discount for new users?"]:
        chunks = retrieve(q)
        prompt = build_prompt(q, chunks)
        print(f"Q: {q}\n   toy LLM  : {fake_llm(prompt)}\n   asli LLM : {ollama_generate(prompt)}\n")
    print("Asli LLM poora vaakya banata hai, par RULES na maane to context ke bahar bhi bol deta hai: isiliye prompt aur eval zaroori hain.")
