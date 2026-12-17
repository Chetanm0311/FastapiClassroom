"""RAG Lab 3 · Semantic search with score bars (embeddings + cosine)."""
from .common import API_HELPER, MOUNT, S, T, check, page
from .rag_common import MINIRAG_TEXT, semantic_ids

MAIN = '''from fastapi import FastAPI, Query
from fastapi.staticfiles import StaticFiles

from minirag import KB, cosine, embed   # embed(text) -> vector, cosine(a, b) -> similarity (0 se 1)

app = FastAPI()

# Har doc ka vector ek baar (startup par) banao: har sawaal par dobara nahi
DOC_VECTORS = [(doc, embed(doc["title"] + ". " + doc["text"])) for doc in KB]


@app.get("/api/semantic")
def semantic(q: str = Query(min_length=1), k: int = Query(3, ge=1, le=12)):
    #<<TODO Sawaal ka vector banao (embed(q)). Har doc ke vector se cosine nikalo, sirf score > 0 wale rakho, bade score pehle sort karo, top k return karo. Har item: {"id", "title", "text", "score"} (score 3 decimal tak round)
    qv = embed(q)
    scored = []
    for doc, vec in DOC_VECTORS:
        score = cosine(qv, vec)
        if score > 0:
            scored.append({"id": doc["id"], "title": doc["title"], "text": doc["text"], "score": round(score, 3)})
    scored.sort(key=lambda d: d["score"], reverse=True)
    return scored[:k]
    #--stub
    return []
    #>>


''' + MOUNT + "\n"

HTML = page("Semantic Search", '''  <main class="card" style="max-width:760px">
    <h1>🧠 Semantic Search</h1>
    <p class="muted">Matlab se dhundo, sirf shabd se nahi. <span class="badge">toy embeddings</span></p>
    <div class="row">
      <input id="q" placeholder="Jaise: how do I get a refund? / how much does shipping cost" autocomplete="off">
      <select id="k" style="max-width:110px"><option value="2">Top 2</option><option value="3" selected>Top 3</option><option value="5">Top 5</option></select>
    </div>
    <p id="status" class="muted"></p>
    <div id="results"></div>
  </main>''')

JS = API_HELPER + '''
const qEl = document.getElementById("q");
const kEl = document.getElementById("k");
const statusEl = document.getElementById("status");
const resultsEl = document.getElementById("results");

function esc(s) {
  return s.replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
}

function render(results) {
  statusEl.textContent = results.length ? results.length + " milte-julte jawab" : "Koi milta-julta nahi mila 😕";
  //<<TODO Har result ke liye ek card: title, text, aur ek bar jiski width score ke hisaab se ho: `${Math.round(r.score * 100)}%`, bar ke andar score likho. (class "bar-wrap" ke andar class "bar")
  resultsEl.innerHTML = results.map((r) => `<div class="item" style="margin-bottom:10px">
      <b>${esc(r.title)}</b>
      <div class="bar-wrap"><div class="bar" style="width:${Math.round(r.score * 100)}%">${r.score}</div></div>
      <p class="muted">${esc(r.text)}</p></div>`).join("");
  //--stub
  resultsEl.innerHTML = results.map((r) => `<div class="item"><b>${esc(r.title)}</b></div>`).join("");
  //>>
}

async function search() {
  const q = qEl.value.trim();
  if (!q) { resultsEl.innerHTML = ""; statusEl.textContent = ""; return; }
  //<<TODO GET /api/semantic?q=<q>&k=<k> bulao (q ko encodeURIComponent karo, k kEl.value se) aur jawab render() ko do
  render(await api("/api/semantic?q=" + encodeURIComponent(q) + "&k=" + kEl.value));
  //--stub
  //>>
}

qEl.addEventListener("input", search);
kEl.addEventListener("input", search);
'''

QS = ["how do I get a refund", "what does shipping cost", "can I pay with UPI", "is there a discount for new users", "when is support open"]

LAB = {
    "id": "rag-semantic", "track": "rag", "number": "03", "emoji": "🧠", "short": "Semantic Search", "title": "Semantic Search with Score Bars", "level": "Medium",
    "story": "🧠 Keyword search `refund` aur `return` ko alag maanta tha. Ab **embeddings**: matlab milta ho to paas-paas vector. Tum **vector search** likhoge aur har jawab ke saath ek **score bar** dikhaoge.",
    "tasks": [
        "Backend: sawaal ka `embed`, har doc se `cosine`, score > 0, bade score pehle, top `k`",
        "Backend: har item `{id, title, text, score}` (score 3 decimal)",
        "Frontend: `/api/semantic?q=...&k=...` bulao (`encodeURIComponent`)",
        "Frontend: har result ke neeche **score bar** (width = score × 100 %)",
    ],
    "manual": ["`how do I get a refund` likho: Return Policy sabse upar (keyword search ye nahi kar paata tha!)", "Top 2 / Top 5 badlo: results ki ginti badle", "`what is the capital of France` likho: \"Koi milta-julta nahi mila\"", "Bar jitni lambi, utna milta-julta"],
    "hints": [
        "`score = cosine(qv, vec)`: `qv` sawaal ka vector, `vec` doc ka.",
        "`scored.sort(key=lambda d: d[\"score\"], reverse=True)` aur phir `scored[:k]`.",
        "Bar ki width: `style=\"width:${Math.round(r.score * 100)}%\"`.",
        "Score 0 ka matlab koi common shabd/matlab nahi: use list mein mat rakho.",
    ],
    "files": {"main.py": MAIN, "index.html": HTML, "app.js": JS},
    "hidden_files": {"minirag.py": MINIRAG_TEXT},
    "backend_tests": [
        *[T(f"'{q}' → sahi top-3", S("GET", f"/api/semantic?q={q}", ids_ordered=semantic_ids(q, 3))) for q in QS],
        T("k=1: sirf ek", S("GET", "/api/semantic?q=how do I get a refund&k=1", ids_ordered=semantic_ids("how do I get a refund", 1))),
        T("k=2", S("GET", "/api/semantic?q=what does shipping cost&k=2", ids_ordered=semantic_ids("what does shipping cost", 2))),
        T("Har item mein id, title, text, score", S("GET", "/api/semantic?q=refund", item_keys=["id", "title", "text", "score"])),
        T("Matlab wala match (refund → Return Policy)", S("GET", "/api/semantic?q=refund", ids_ordered=semantic_ids("refund", 3))),
        T("Bekaar sawaal → khaali", S("GET", "/api/semantic?q=what is the capital of France", ids_ordered=[])),
        T("k=0 → 422", S("GET", "/api/semantic?q=refund&k=0", status=422)),
        T("Khaali q → 422", S("GET", "/api/semantic?q=", status=422)),
    ],
    "frontend_checks": [
        check("GET /api/semantic?q=", "app.js", r"api\(\s*[\"']/api/semantic\?q=[\"']"),
        check("q ko encodeURIComponent kiya", "app.js", r"encodeURIComponent\(\s*q\s*\)"),
        check("k bheja (kEl.value)", "app.js", r"kEl\.value"),
        check("Bar ki width score se", "app.js", r"width:\s*\$\{\s*Math\.round\(\s*r\.score"),
        check("Bar element (class=\"bar\")", "app.js", r"class=[\"']bar[\"']"),
    ],
}
