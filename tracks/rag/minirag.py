"""minirag: a tiny, dependency-free toolkit for LEARNING RAG (no API key, no internet, no numpy).

    tokenize(text)          words -> lowercase, stopwords removed, tiny stemmer, synonym folding
    embed(text, dim=2048)   toy embedding: hashed bag of words, length 1 (a list of floats)
    cosine(a, b)            cosine similarity of two vectors
    sentences(text)         split text into sentences
    fake_llm(prompt)        a pretend LLM that answers from the "Context:" in the prompt
    KB                      DesiKart's FAQ: [{"id", "title", "text"}, ...]

    Local AI with Ollama (optional, standard library only, safe to import when Ollama is not running):
    ollama_ready()                              is Ollama running AND do we have a chat + embedding model?
    ollama_embed(text_or_list)                  REAL embeddings (e.g. nomic-embed-text)
    ollama_generate(prompt)                     REAL LLM answer (e.g. llama3.2)
    ollama_chat(messages, tools=None)           chat with optional tool calling (used by the MCP track)
    generate(prompt, engine="toy"|"ollama")     one switch for the labs

HONEST NOTE: real embeddings (OpenAI, sentence-transformers, Ollama) are learned by neural networks and
understand meaning far better. Here "meaning" comes from a small hand-made synonym list, so you can see the
idea (similar meaning = nearby vectors) without any setup. Same shape of code, different brain.
"""
import hashlib
import json
import math
import os
import re
import urllib.error
import urllib.request

STOPWORDS = {
    "a", "an", "the", "is", "are", "was", "were", "be", "to", "of", "and", "or", "in", "on", "at", "for", "with",
    "it", "this", "that", "i", "my", "me", "you", "your", "we", "our", "can", "do", "does", "how", "what", "when",
    "which", "who", "will", "if", "so", "by", "from", "as", "up", "get", "any", "there", "have", "has", "than",
    "kya", "hai", "ka", "ki", "ke", "mein", "se", "ko", "ho", "hota", "kaise", "kab", "kitna",
}

# A toy "knowledge of meaning": different words that mean the same thing share one canonical word.
SYNONYMS = {
    "refund": "return", "wapas": "return", "money": "price",
    "shipping": "delivery", "ship": "delivery", "courier": "delivery", "dispatch": "delivery", "deliver": "delivery",
    "cost": "price", "charge": "price", "fee": "price", "rate": "price",
    "pay": "payment", "upi": "payment", "card": "payment", "paid": "payment",
    "guarantee": "warranty", "broken": "damage", "damaged": "damage", "defective": "damage", "faulty": "damage",
    "help": "support", "contact": "support", "call": "support",
    "discount": "coupon", "offer": "coupon", "promo": "coupon", "voucher": "coupon",
    "reward": "loyalty", "point": "loyalty",
}


def _stem(word: str) -> str:
    for suffix in ("ing", "ed", "es", "s"):
        if len(word) > len(suffix) + 2 and word.endswith(suffix):
            word = word[: -len(suffix)]
            break
    if len(word) > 3 and word[-1] == word[-2] and word[-1] not in "aeiou":   # cancell -> cancel
        word = word[:-1]
    return word


def tokenize(text: str) -> list[str]:
    tokens = []
    for word in re.findall(r"[a-z0-9]+", text.lower()):
        if word in STOPWORDS:
            continue
        tokens.append(SYNONYMS.get(word) or SYNONYMS.get(_stem(word)) or _stem(word))
    return tokens


def embed(text: str, dim: int = 2048) -> list[float]:
    """Toy embedding: every token adds 1 to one slot (chosen by a stable hash); then scale to length 1."""
    vec = [0.0] * dim
    for token in tokenize(text):
        slot = int(hashlib.md5(token.encode()).hexdigest(), 16) % dim
        vec[slot] += 1.0
    length = math.sqrt(sum(x * x for x in vec))
    return [x / length for x in vec] if length else vec


def cosine(a: list[float], b: list[float]) -> float:
    dot = sum(x * y for x, y in zip(a, b))
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(y * y for y in b))
    return dot / (na * nb) if na and nb else 0.0


def sentences(text: str) -> list[str]:
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+", text.strip()) if s.strip()]


NO_ANSWER = "Mujhe is baare mein jaankari nahi hai."


def fake_llm(prompt: str) -> str:
    """Pretend LLM. Reads `Context:` ([1] ..., [2] ...) and `Question:` from the prompt and answers with the
    best matching context sentence plus its source number, e.g. 'Returns 7 din mein ho sakte hain. [1]'.
    If nothing in the context matches the question it refuses, which is exactly what a good RAG bot should do."""
    q = re.search(r"Question:\s*(.*?)\s*(?:\nAnswer:|$)", prompt, flags=re.S)
    question = q.group(1) if q else ""
    q_tokens = set(tokenize(question))
    best, best_score, best_n = None, 0, None
    for n, body in re.findall(r"^\[(\d+)\]\s*(.+)$", prompt, flags=re.M):
        for sentence in sentences(body):
            score = len(q_tokens & set(tokenize(sentence)))
            if score > best_score:
                best, best_score, best_n = sentence, score, n
    if not best:
        return NO_ANSWER
    return f"{best} [{best_n}]"


KB = [
    {"id": "returns", "title": "Return Policy", "text": "You can return most products within 7 days of delivery. The product must be unused and in its original packaging. Refunds are sent to your original payment method in 5 to 7 working days."},
    {"id": "delivery", "title": "Delivery Time", "text": "Standard delivery takes 3 to 5 working days. Metro cities get express delivery in 1 to 2 days. You will receive a tracking link on SMS as soon as your order is dispatched."},
    {"id": "shipping_fee", "title": "Delivery Charges", "text": "Delivery is free on orders above 499 rupees. For smaller orders a delivery fee of 49 rupees is charged. Express delivery costs an extra 99 rupees."},
    {"id": "payments", "title": "Payment Methods", "text": "We accept UPI, credit cards, debit cards and net banking. Cash on delivery is available for orders up to 5000 rupees. EMI is available on cards for orders above 3000 rupees."},
    {"id": "cancel", "title": "Order Cancellation", "text": "You can cancel an order before it is shipped from the My Orders page. After shipping, cancellation is not possible but you can return the product after delivery. Cancelled prepaid orders are refunded within 3 days."},
    {"id": "warranty", "title": "Warranty", "text": "Electronics carry a 1 year manufacturer warranty. Keep your invoice as proof of purchase. Warranty does not cover physical damage or water damage."},
    {"id": "damaged", "title": "Damaged or Wrong Item", "text": "If you receive a damaged or wrong item, report it within 48 hours with a photo. We will arrange a free pickup and send a replacement or a full refund."},
    {"id": "coupons", "title": "Coupons and Offers", "text": "Use code SAVE10 for 10 percent off on your first order. Only one coupon can be used per order. Coupons cannot be combined with other offers."},
    {"id": "support", "title": "Customer Support", "text": "Our support team is available from 9 AM to 9 PM, Monday to Saturday. You can chat with us in the app or call 1800 123 4567. Email replies take up to 24 hours."},
    {"id": "loyalty", "title": "Loyalty Points", "text": "You earn 1 loyalty point for every 100 rupees spent. 100 points are worth 50 rupees on your next order. Points expire after 12 months."},
    {"id": "bulk", "title": "Bulk and Business Orders", "text": "Orders of 20 or more items qualify as bulk orders. Business customers get GST invoices and up to 15 percent bulk discount. Contact our sales team before placing a bulk order."},
    {"id": "privacy", "title": "Privacy and Data", "text": "We never sell your personal data. Your address and phone number are shared only with the delivery partner. You can delete your account and data anytime from Settings."},
]


# ====================================================================== local AI with Ollama
# Install: https://ollama.com   then:   ollama pull llama3.2   and   ollama pull nomic-embed-text
# Everything below uses ONLY the standard library. If Ollama is not running, the toy functions above still work.
OLLAMA_URL = os.environ.get("OLLAMA_URL", "http://127.0.0.1:11434")
CHAT_PREFERENCE = ("llama3.2", "llama3.1", "qwen2.5", "qwen3", "mistral", "gemma")      # small models that can call tools
EMBED_PREFERENCE = ("nomic-embed-text", "mxbai-embed-large", "all-minilm", "bge", "snowflake-arctic-embed")


class OllamaUnavailable(RuntimeError):
    """Ollama is not running (or the needed model is not pulled). The message tells the student what to do."""


def offline() -> bool:
    """Tests and checks set MINIRAG_OFFLINE=1 so results never depend on a local AI."""
    return os.environ.get("MINIRAG_OFFLINE") == "1"


def _call(path: str, body: dict | None = None, timeout: float = 120.0) -> dict:
    if offline():
        raise OllamaUnavailable("Offline mode (MINIRAG_OFFLINE=1): Ollama use nahi ho raha.")
    data = json.dumps(body).encode() if body is not None else None
    request = urllib.request.Request(OLLAMA_URL + path, data=data, headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            return json.loads(response.read())
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode(errors="replace")[:200]
        raise OllamaUnavailable(f"Ollama ne error diya ({exc.code}): {detail}")
    except (urllib.error.URLError, ConnectionError, TimeoutError, OSError):
        raise OllamaUnavailable("Ollama chal nahi raha. Ollama app kholo ya terminal mein `ollama serve` chalao.")


def ollama_models() -> list[dict]:
    """[{"name": "llama3.2:latest", "size": bytes}, ...] or [] when Ollama is not reachable."""
    try:
        return [{"name": m["name"], "size": m.get("size", 0)} for m in _call("/api/tags", timeout=2).get("models", [])]
    except OllamaUnavailable:
        return []


def _pick(models: list[dict], preference: tuple[str, ...], embed: bool) -> str | None:
    names = [m["name"] for m in models]
    for want in preference:
        for name in names:
            if name.split("/")[-1].startswith(want):
                return name
    if embed:
        return next((n for n in names if "embed" in n), None)
    candidates = [m for m in models if "embed" not in m["name"]]
    return min(candidates, key=lambda m: m["size"])["name"] if candidates else None   # smallest chat model


def ollama_chat_model() -> str | None:
    return os.environ.get("OLLAMA_CHAT_MODEL") or _pick(ollama_models(), CHAT_PREFERENCE, embed=False)


def ollama_embed_model() -> str | None:
    return os.environ.get("OLLAMA_EMBED_MODEL") or _pick(ollama_models(), EMBED_PREFERENCE, embed=True)


def ollama_status() -> dict:
    """One quick look at Ollama: is it running, which models, and which ones we would use."""
    models = ollama_models()
    running = bool(models) or _reachable()
    chat = (os.environ.get("OLLAMA_CHAT_MODEL") or _pick(models, CHAT_PREFERENCE, embed=False)) if models else None
    embed = (os.environ.get("OLLAMA_EMBED_MODEL") or _pick(models, EMBED_PREFERENCE, embed=True)) if models else None
    return {"running": running, "chat_model": chat, "embed_model": embed, "models": [m["name"] for m in models]}


def _reachable() -> bool:
    try:
        _call("/api/tags", timeout=2)
        return True
    except OllamaUnavailable:
        return False


def ollama_ready() -> bool:
    """True when Ollama runs and has BOTH a chat model and an embedding model."""
    st = ollama_status()
    return bool(st["chat_model"] and st["embed_model"])


_embed_cache: dict = {}


def ollama_embed(text, model: str | None = None):
    """Real embeddings. Pass one string (get one vector) or a list of strings (get a list of vectors)."""
    if offline():
        raise OllamaUnavailable("Offline mode (MINIRAG_OFFLINE=1): Ollama use nahi ho raha.")
    model = model or ollama_embed_model()
    if not model:
        raise OllamaUnavailable("Embedding model nahi mila. Terminal mein chalao: ollama pull nomic-embed-text")
    texts = [text] if isinstance(text, str) else list(text)
    missing = [t for t in texts if (model, t) not in _embed_cache]
    if missing:
        vectors = _call("/api/embed", {"model": model, "input": missing})["embeddings"]
        for t, v in zip(missing, vectors):
            _embed_cache[(model, t)] = v
    out = [_embed_cache[(model, t)] for t in texts]
    return out[0] if isinstance(text, str) else out


def ollama_chat(messages: list[dict], tools: list[dict] | None = None, model: str | None = None, temperature: float = 0.0) -> dict:
    """One chat turn. Returns the assistant message: {"role", "content", "tool_calls"?}."""
    if offline():
        raise OllamaUnavailable("Offline mode (MINIRAG_OFFLINE=1): Ollama use nahi ho raha.")
    model = model or ollama_chat_model()
    if not model:
        raise OllamaUnavailable("Chat model nahi mila. Terminal mein chalao: ollama pull llama3.2")
    body = {"model": model, "messages": messages, "stream": False, "options": {"temperature": temperature}}
    if tools:
        body["tools"] = tools
    return _call("/api/chat", body, timeout=300)["message"]


def ollama_generate(prompt: str, model: str | None = None, temperature: float = 0.0, max_tokens: int = 300) -> str:
    """Real LLM answer for a prompt (no chat history)."""
    if offline():
        raise OllamaUnavailable("Offline mode (MINIRAG_OFFLINE=1): Ollama use nahi ho raha.")
    model = model or ollama_chat_model()
    if not model:
        raise OllamaUnavailable("Chat model nahi mila. Terminal mein chalao: ollama pull llama3.2")
    body = {"model": model, "prompt": prompt, "stream": False, "options": {"temperature": temperature, "num_predict": max_tokens}}
    return _call("/api/generate", body, timeout=300)["response"].strip()


def generate(prompt: str, engine: str = "toy") -> str:
    """The labs call this: engine="toy" -> fake_llm (always works), engine="ollama" -> the real local model."""
    return ollama_generate(prompt) if engine == "ollama" else fake_llm(prompt)
