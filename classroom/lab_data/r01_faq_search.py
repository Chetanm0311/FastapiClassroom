"""RAG Lab 1 · FAQ keyword search (the first step of any RAG: finding the right paragraph)."""
from pathlib import Path

from .common import API_HELPER, MOUNT, S, T, check, page

MINIRAG = (Path(__file__).resolve().parents[2] / "tracks" / "rag" / "minirag.py").read_text(encoding="utf-8")

MAIN = '''import re

from fastapi import FastAPI, Query
from fastapi.staticfiles import StaticFiles

from minirag import KB   # DesiKart ke FAQ: [{"id", "title", "text"}, ...]

app = FastAPI()

STOPWORDS = {"the", "is", "a", "an", "of", "to", "how", "do", "i", "my", "can", "what", "for", "in", "on", "and"}


def words(text: str) -> list[str]:
    return re.findall(r"[a-z0-9]+", text.lower())


#<<TODO keyword_score(query, text): query ke kitne alag-alag words (STOPWORDS chhodke) text ke words mein milte hain? Ginti (int) return karo
def keyword_score(query: str, text: str) -> int:
    query_words = {w for w in words(query) if w not in STOPWORDS}
    text_words = set(words(text))
    return len(query_words & text_words)
#--stub
def keyword_score(query: str, text: str) -> int:
    return 0
#>>


@app.get("/api/search")
def search(q: str = Query(min_length=1)):
    #<<TODO KB ke har doc ka score nikalo (title + text par). Sirf score > 0 wale rakho, bade score se chhote ki taraf sort karo, aur top 3 return karo. Har item: {"id", "title", "text", "score"}
    scored = []
    for doc in KB:
        score = keyword_score(q, doc["title"] + " " + doc["text"])
        if score > 0:
            scored.append({"id": doc["id"], "title": doc["title"], "text": doc["text"], "score": score})
    scored.sort(key=lambda d: d["score"], reverse=True)   # sort stable hai: barabar score par KB ka order
    return scored[:3]
    #--stub
    return []
    #>>


''' + MOUNT + "\n"

HTML = page("FAQ Search", '''  <main class="card" style="max-width:720px">
    <h1>🔎 DesiKart FAQ Search</h1>
    <p class="muted">Keyword search: jo shabd tum likhoge, sirf wahi dhundega.</p>
    <input id="q" placeholder="Jaise: return policy, delivery charges..." autocomplete="off">
    <p id="status" class="muted"></p>
    <div id="results"></div>
  </main>''')

JS = API_HELPER + '''
const qEl = document.getElementById("q");
const statusEl = document.getElementById("status");
const resultsEl = document.getElementById("results");

function esc(s) {
  return s.replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
}

function highlight(text, query) {
  //<<TODO text ko esc() se safe karo, phir query ke words ko <mark>word</mark> se ghero (chhota/bada akshar farak nahi). Hint: ek regex mein sab words "|" se jodo
  const words = query.toLowerCase().split(/\\W+/).filter((w) => w.length > 1);
  const safe = esc(text);
  if (!words.length) return safe;
  return safe.replace(new RegExp("\\\\b(" + words.join("|") + ")\\\\b", "gi"), "<mark>$1</mark>");
  //--stub
  return esc(text);
  //>>
}

function render(results, query) {
  statusEl.textContent = results.length ? results.length + " jawab mile" : "Kuch nahi mila 😕. Doosre shabd try karo";
  resultsEl.innerHTML = results.map((r) => `<div class="item" style="margin-bottom:10px">
      <b>${esc(r.title)}</b> <span class="badge">score ${r.score}</span>
      <p class="muted">${highlight(r.text, query)}</p></div>`).join("");
}

async function search() {
  const q = qEl.value.trim();
  if (!q) { resultsEl.innerHTML = ""; statusEl.textContent = ""; return; }
  //<<TODO GET /api/search?q=<q> bulao (q ko encodeURIComponent() karo) aur jawab render(results, q) ko do
  const results = await api("/api/search?q=" + encodeURIComponent(q));
  render(results, q);
  //--stub
  //>>
}

qEl.addEventListener("input", search);
'''

LAB = {
    "id": "rag-faq", "track": "rag", "number": "01", "emoji": "🔎", "short": "FAQ Search", "title": "FAQ Keyword Search", "level": "Easy",
    "story": "📚 RAG ka pehla kadam hai **sahi paragraph dhundna**. Abhi hum sabse seedha tareeka sikhenge: **keyword search**. Customer \"return policy\" likhe to DesiKart ke FAQ mein se wo paragraph aaye jisme sabse zyada milte-julte shabd hain.",
    "tasks": [
        "Backend: `keyword_score(query, text)`: kitne query words text mein milte hain (stopwords chhodke)",
        "Backend: `/api/search` mein score > 0 wale docs, bade score pehle, sirf top 3",
        "Frontend: `/api/search?q=...` bulao (`encodeURIComponent` se)",
        "Frontend: milte hue shabdon ko `<mark>` se highlight karo",
    ],
    "manual": ["`return policy` likho: Return Policy sabse upar aaye, shabd highlight hon", "`UPI` likho: sirf Payment Methods aaye", "`refund` likho: **Return Policy nahi aati!** (Doc mein `Refunds` likha hai, `refund` nahi). Yehi keyword search ki kamzori hai", "`xyzabc` likho: \"Kuch nahi mila\" dikhe"],
    "hints": [
        "`set(...) & set(...)` do sets ke common elements deta hai, aur `len()` unki ginti.",
        "`scored.sort(key=lambda d: d[\"score\"], reverse=True)` bade score ko pehle laata hai.",
        "Top 3 ke liye list ko slice karo: `scored[:3]`.",
        "Frontend: URL mein space/special akshar hote hain, isliye `encodeURIComponent(q)` zaroori hai.",
    ],
    "files": {"main.py": MAIN, "index.html": HTML, "app.js": JS},
    "hidden_files": {"minirag.py": MINIRAG},
    "backend_tests": [
        T("'return policy' → Return Policy pehle", S("GET", "/api/search?q=return policy", ids_ordered=["returns", "cancel"])),
        T("Capital letters se farak nahi", S("GET", "/api/search?q=RETURN POLICY", ids_ordered=["returns", "cancel"])),
        T("Sirf top 3", S("GET", "/api/search?q=delivery", ids_ordered=["returns", "delivery", "shipping_fee"])),
        T("Stopwords ginti mein nahi", S("GET", "/api/search?q=free delivery above 499", ids_ordered=["shipping_fee", "payments", "returns"])),
        T("Ek hi match", S("GET", "/api/search?q=UPI", ids_ordered=["payments"])),
        T("Do shabd, ek doc", S("GET", "/api/search?q=warranty damage", ids_ordered=["warranty"])),
        T("Kuch nahi mila → khaali list", S("GET", "/api/search?q=xyzabc", ids_ordered=[])),
        T("Sirf stopwords → khaali list", S("GET", "/api/search?q=the is a", ids_ordered=[])),
        T("Har item mein id, title, text, score", S("GET", "/api/search?q=return", item_keys=["id", "title", "text", "score"])),
        T("Keyword ki kamzori: 'refund' sirf damaged doc", S("GET", "/api/search?q=refund", ids_ordered=["damaged"])),
        T("Khaali q → 422", S("GET", "/api/search?q=", status=422)),
    ],
    "frontend_checks": [
        check("GET /api/search?q=", "app.js", r"api\(\s*[\"']/api/search\?q=[\"']"),
        check("q ko encodeURIComponent kiya", "app.js", r"encodeURIComponent\(\s*q\s*\)"),
        check("Highlight: <mark> lagaya", "app.js", r"<mark>"),
        check("Highlight se pehle text esc() kiya", "app.js", r"esc\(\s*text\s*\)"),
    ],
}
