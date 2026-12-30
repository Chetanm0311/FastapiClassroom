"""Demo 01: chunking, splitting a large document into small pieces."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from minirag import KB, sentences

DOC = " ".join(d["text"] for d in KB[:4])   # returns + delivery + shipping_fee + payments


def chunk_words(text, size, overlap=0):
    """Fixed-size chunks measured in words. overlap = how many words repeat from the previous chunk."""
    words = text.split()
    step = size - overlap
    chunks, start = [], 0
    while start < len(words):
        chunks.append(" ".join(words[start:start + size]))
        if start + size >= len(words):
            break
        start += step
    return chunks


def chunk_sentences(text, per_chunk=2):
    """Whole sentences in every chunk, so no idea is cut in the middle."""
    sents = sentences(text)
    return [" ".join(sents[i:i + per_chunk]) for i in range(0, len(sents), per_chunk)]


print(f"Document: {len(DOC.split())} words\n")

print("--- A) chunk_words(size=15, overlap=0): a sentence may be cut in the middle ---")
for i, c in enumerate(chunk_words(DOC, 15), 1):
    print(f"[{i}] ({len(c.split())} words) {c}")

print("\n--- B) chunk_words(size=15, overlap=5): 5 words repeat from the previous chunk ---")
for i, c in enumerate(chunk_words(DOC, 15, overlap=5), 1):
    print(f"[{i}] {c}")

print("\n--- C) chunk_sentences(per_chunk=2): whole sentences ---")
for i, c in enumerate(chunk_sentences(DOC, 2), 1):
    print(f"[{i}] {c}")

print("\nNote: small size = focused but little context. Large size = more context but blurrier search.")
