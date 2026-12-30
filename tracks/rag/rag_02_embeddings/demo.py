"""Demo 02: an embedding turns text into numbers (a vector); cosine similarity compares them."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from minirag import cosine, embed, ollama_embed, ollama_ready, tokenize

print("--- 1) Tokens: useful words (synonyms folded together) ---")
for text in ["Can I get a refund?", "What is your return policy?", "Pizza recipe for dinner"]:
    print(f"{text!r:36} -> {tokenize(text)}")
print("Note: 'refund' and 'return' both became 'return'. This is our small map of meaning.\n")

print("--- 2) What does a vector look like? (2048 numbers; only non-zero ones shown) ---")
vec = embed("refund policy")
nonzero = {i: round(x, 2) for i, x in enumerate(vec) if x}
print("embed('refund policy') =", nonzero, f"  | length = {math.sqrt(sum(x * x for x in vec)):.1f}\n")

print("--- 3) Cosine similarity: 1 = identical direction, 0 = unrelated ---")
pairs = [("refund policy", "refund policy"), ("refund policy", "policy for returned items"), ("refund policy", "return rules"), ("refund policy", "delivery charges"), ("refund policy", "pizza recipe")]
for a, b in pairs:
    score = cosine(embed(a), embed(b))
    print(f"{a!r:18} vs {b!r:28} {score:5.2f} {'█' * int(score * 30)}")

print("\nReal embeddings (OpenAI, sentence-transformers) have hundreds or thousands of numbers and are learned,")
print("but the idea is the same: similar meaning = nearby vectors.")

print("\n--- 4) BONUS: REAL embeddings (local Ollama + nomic-embed-text) ---")
if not ollama_ready():
    print("Ollama is not running (or the models are not pulled), so this part is skipped. Module 7 explains the setup.")
else:
    question = "How do I get my money back?"
    docs = ["Return policy: you can return products within 7 days", "Delivery charges for small orders", "Pizza recipe for dinner"]
    qv, dvs = ollama_embed(question), ollama_embed(docs)
    print(f"Question: {question!r}   (the real vector has {len(qv)} numbers)")
    for doc, dv in zip(docs, dvs):
        print(f"   toy {cosine(embed(question), embed(doc)):4.2f} | real {cosine(qv, dv):4.2f} | {doc}")
    print("The toy embedding does not know what 'money back' means (score 0.00). The real model knows it is about returns and refunds.")
