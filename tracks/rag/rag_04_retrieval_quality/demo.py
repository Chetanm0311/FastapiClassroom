"""Demo 04: keyword vs semantic vs hybrid, aur quality ko NAAPNA (hit@k, MRR)."""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from minirag import KB, cosine, embed, ollama_embed, ollama_ready

# (sawaal, sahi doc ka id): ye hamara chhota "test set" hai
CASES = [
    ("how do I get a refund", "returns"),
    ("what does shipping cost", "shipping_fee"),
    ("can I pay with a card", "payments"),
    ("my item arrived broken", "damaged"),
    ("how to contact customer care", "support"),
    ("is there a discount for new users", "coupons"),
    ("do you give reward points", "loyalty"),
    ("is my data safe with you", "privacy"),
]


def words(text):
    return set(re.findall(r"[a-z0-9]+", text.lower()))


def keyword_scores(q):
    qw = words(q)
    return {d["id"]: len(qw & words(d["title"] + " " + d["text"])) for d in KB}


def semantic_scores(q):
    qv = embed(q)
    return {d["id"]: cosine(qv, embed(d["title"] + ". " + d["text"])) for d in KB}


def normalize(scores):
    top = max(scores.values()) or 1
    return {k: v / top for k, v in scores.items()}


def hybrid_scores(q, alpha=0.5):
    kw, sem = normalize(keyword_scores(q)), normalize(semantic_scores(q))
    return {k: alpha * kw[k] + (1 - alpha) * sem[k] for k in kw}


def ranking(scores):
    return [doc_id for doc_id, _ in sorted(scores.items(), key=lambda kv: kv[1], reverse=True)]


def hit_at_k(ranked, relevant, k):
    return relevant in ranked[:k]


def reciprocal_rank(ranked, relevant):
    return 1 / (ranked.index(relevant) + 1) if relevant in ranked else 0.0


def ollama_scores(q):
    """ASLI embeddings (Ollama). Docs ek baar embed hote hain (cache), isliye baar-baar call sasta hai."""
    qv = ollama_embed(q)
    dvs = ollama_embed([d["title"] + ". " + d["text"] for d in KB])
    return {d["id"]: cosine(qv, dv) for d, dv in zip(KB, dvs)}


methods = {"keyword": keyword_scores, "semantic": semantic_scores, "hybrid": hybrid_scores}
if ollama_ready():
    methods["ollama"] = ollama_scores          # asli embedding model bhi mukabale mein
else:
    print("(Ollama chal nahi raha: 'ollama' wala column skip. Module 7 mein setup hai.)\n")
print(f"{'sawaal':38} " + " ".join(f"{name:>9}" for name in methods) + "   (sahi doc ki rank)")
rank_table = {m: [] for m in methods}
for q, relevant in CASES:
    row = []
    for name, fn in methods.items():
        ranked = ranking(fn(q))
        rank_table[name].append(ranked)
        row.append(ranked.index(relevant) + 1)
    print(f"{q:38} " + " ".join(f"{r:>9}" for r in row) + f"   -> {relevant}")

print("\n--- Score card ---")
print(f"{'method':10} {'hit@1':>7} {'hit@3':>7} {'MRR':>7}")
for name in methods:
    ranks = rank_table[name]
    h1 = sum(hit_at_k(r, rel, 1) for r, (_, rel) in zip(ranks, CASES)) / len(CASES)
    h3 = sum(hit_at_k(r, rel, 3) for r, (_, rel) in zip(ranks, CASES)) / len(CASES)
    mrr = sum(reciprocal_rank(r, rel) for r, (_, rel) in zip(ranks, CASES)) / len(CASES)
    print(f"{name:10} {h1:7.2f} {h3:7.2f} {mrr:7.2f}")

print("\nSeekh 1: andaaze se nahi, NAAPKE faisla karo. Test set bada banao, aur har badlaav ke baad score dekho.")
print("Seekh 2 (imaandaari): yahan semantic isliye 1.00 hai kyunki hamare toy embedding mein 'refund = return' jaise synonyms")
print("pehle se daale hain. Asli embeddings ye khud seekhte hain, par kabhi-kabhi galti bhi karte hain. Hybrid aksar asli data par")
print("sabse safe nikalta hai (exact naam/codes keyword pakadta hai, matlab semantic). Isliye apne data par naapo.")
