"""Shared bits for the RAG labs: the hidden toolkit file and a REFERENCE implementation used to compute test expectations."""
import importlib.util
from pathlib import Path

RAG_DIR = Path(__file__).resolve().parents[2] / "tracks" / "rag"
MINIRAG_TEXT = (RAG_DIR / "minirag.py").read_text(encoding="utf-8")

_spec = importlib.util.spec_from_file_location("minirag_reference", RAG_DIR / "minirag.py")
ref = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ref)       # same toolkit the student's code imports, loaded here to compute expected answers

DOC_VECTORS = [(d, ref.embed(d["title"] + ". " + d["text"])) for d in ref.KB]


def semantic_ids(question: str, k: int = 3) -> list[str]:
    """Reference for /api/semantic: ids of the top-k docs with score > 0 (scores rounded to 3 places, stable sort)."""
    qv = ref.embed(question)
    scored = []
    for doc, vec in DOC_VECTORS:
        score = round(ref.cosine(qv, vec), 3)
        if ref.cosine(qv, vec) > 0:
            scored.append((doc["id"], score))
    scored.sort(key=lambda t: t[1], reverse=True)
    return [i for i, _ in scored[:k]]
