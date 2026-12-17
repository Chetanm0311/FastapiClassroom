"""Demo 02: embedding = text ko numbers (vector) mein badalna, aur cosine similarity."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from minirag import cosine, embed, ollama_embed, ollama_ready, tokenize

print("--- 1) Tokens: kaam ke shabd (synonyms ek jaise) ---")
for text in ["Can I get a refund?", "What is your return policy?", "Pizza recipe for dinner"]:
    print(f"{text!r:36} -> {tokenize(text)}")
print("Dhyan do: 'refund' aur 'return' dono 'return' ban gaye: yehi hamara chhota 'meaning ka naksha' hai.\n")

print("--- 2) Vector kaisa dikhta hai? (2048 numbers; sirf non-zero dikhate hain) ---")
vec = embed("refund policy")
nonzero = {i: round(x, 2) for i, x in enumerate(vec) if x}
print("embed('refund policy') =", nonzero, f"  | length = {math.sqrt(sum(x * x for x in vec)):.1f}\n")

print("--- 3) Cosine similarity: 1 = bilkul milta-julta, 0 = koi lena-dena nahi ---")
pairs = [("refund policy", "refund policy"), ("refund policy", "policy for returned items"), ("refund policy", "return rules"), ("refund policy", "delivery charges"), ("refund policy", "pizza recipe")]
for a, b in pairs:
    score = cosine(embed(a), embed(b))
    print(f"{a!r:18} vs {b!r:28} {score:5.2f} {'█' * int(score * 30)}")

print("\nAsli embeddings (OpenAI, sentence-transformers) hazaaron numbers hote hain aur seekhe hue hote hain,")
print("par idea wahi: milta-julta matlab = paas-paas vector.")

print("\n--- 4) BONUS: ASLI embeddings (local Ollama + nomic-embed-text) ---")
if not ollama_ready():
    print("Ollama chal nahi raha (ya models pull nahi hue), isliye ye hissa skip hua. Module 7 mein setup likha hai.")
else:
    question = "How do I get my money back?"
    docs = ["Return policy: you can return products within 7 days", "Delivery charges for small orders", "Pizza recipe for dinner"]
    qv, dvs = ollama_embed(question), ollama_embed(docs)
    print(f"Sawaal: {question!r}   (asli vector mein {len(qv)} numbers)")
    for doc, dv in zip(docs, dvs):
        print(f"   toy {cosine(embed(question), embed(doc)):4.2f} | asli {cosine(qv, dv):4.2f} | {doc}")
    print("Toy ko 'money back' ka matlab pata hi nahi (score 0.00). Asli model ko pata hai ki ye 'return/refund' wali baat hai.")
