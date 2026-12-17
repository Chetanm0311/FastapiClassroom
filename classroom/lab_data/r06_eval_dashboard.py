"""RAG Lab 6 · Eval dashboard: measure retrieval quality (hit@1, hit@3, MRR) instead of guessing."""
import re

from .common import API_HELPER, MOUNT, S, T, check, page
from .rag_common import MINIRAG_TEXT, ref

CASES = [
    ("how do I get a refund", "returns"), ("what does shipping cost", "shipping_fee"), ("can I pay with a card", "payments"),
    ("my item arrived broken", "damaged"), ("how to contact customer care", "support"), ("is there a discount for new users", "coupons"),
    ("do you give reward points", "loyalty"), ("is my data safe with you", "privacy"),
]

MAIN = '''import re
from typing import Literal

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from minirag import KB, cosine, embed

app = FastAPI()

# (sawaal, sahi doc ka id): hamara chhota test set
CASES = [
    ("how do I get a refund", "returns"), ("what does shipping cost", "shipping_fee"), ("can I pay with a card", "payments"),
    ("my item arrived broken", "damaged"), ("how to contact customer care", "support"), ("is there a discount for new users", "coupons"),
    ("do you give reward points", "loyalty"), ("is my data safe with you", "privacy"),
]
DOC_VECTORS = {doc["id"]: embed(doc["title"] + ". " + doc["text"]) for doc in KB}


def words(text):
    return set(re.findall(r"[a-z0-9]+", text.lower()))


def keyword_ranking(question):
    """Doc ids, sabse zyada common shabd wale pehle (barabar score par KB ka order)."""
    q = words(question)
    scores = {d["id"]: len(q & words(d["title"] + " " + d["text"])) for d in KB}
    return sorted(scores, key=scores.get, reverse=True)


#<<TODO semantic_ranking(question): embed(question) ka har doc vector (DOC_VECTORS[id]) se cosine nikalo aur doc ids ki list do, sabse zyada score pehle
def semantic_ranking(question):
    qv = embed(question)
    scores = {doc_id: cosine(qv, vec) for doc_id, vec in DOC_VECTORS.items()}
    return sorted(scores, key=scores.get, reverse=True)
#--stub
def semantic_ranking(question):
    return list(DOC_VECTORS)
#>>


@app.get("/api/eval")
def evaluate(method: Literal["keyword", "semantic"] = "semantic"):
    rank_fn = keyword_ranking if method == "keyword" else semantic_ranking
    cases, hits1, hits3, rr_total = [], 0, 0, 0.0
    for question, relevant in CASES:
        ranked = rank_fn(question)
        #<<TODO rank = sahi doc ki position (1 se shuru: ranked.index(relevant) + 1). hits1 mein +1 agar rank == 1, hits3 mein +1 agar rank <= 3, rr_total mein 1 / rank jodo. cases mein {"question", "relevant", "top3": ranked[:3], "rank", "hit": rank <= 3} append karo
        rank = ranked.index(relevant) + 1
        hits1 += rank == 1
        hits3 += rank <= 3
        rr_total += 1 / rank
        cases.append({"question": question, "relevant": relevant, "top3": ranked[:3], "rank": rank, "hit": rank <= 3})
        #--stub
        #>>
    n = len(CASES)
    return {"method": method, "hit_at_1": round(hits1 / n, 3), "hit_at_3": round(hits3 / n, 3), "mrr": round(rr_total / n, 3), "cases": cases}


''' + MOUNT + "\n"

HTML = page("Eval Dashboard", '''  <main class="card" style="max-width:820px">
    <h1>📊 Retrieval Eval Dashboard</h1>
    <div class="row">
      <select id="method"><option value="semantic">🧠 semantic</option><option value="keyword">🔑 keyword</option></select>
      <button id="run" style="flex:0">▶ Eval chalao</button>
    </div>
    <p id="error" class="error"></p>
    <div id="metrics" class="kpis"></div>
    <table id="cases"></table>
  </main>''')

JS = API_HELPER + '''
const methodEl = document.getElementById("method");
const metricsEl = document.getElementById("metrics");
const casesEl = document.getElementById("cases");
const errorEl = document.getElementById("error");

function esc(s) {
  return s.replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
}

function render(data) {
  //<<TODO 3 kpi cards (class "kpi"): hit@1, hit@3, MRR (har ek <b> mein value, data.hit_at_1 wagairah). Neeche table: har case ek row: ✅/❌ (case.hit), sawaal, sahi doc, rank
  metricsEl.innerHTML = `<div class="kpi">hit@1<b>${data.hit_at_1}</b></div>
    <div class="kpi">hit@3<b>${data.hit_at_3}</b></div>
    <div class="kpi">MRR<b>${data.mrr}</b></div>`;
  casesEl.innerHTML = "<tr><th></th><th>Sawaal</th><th>Sahi doc</th><th>Rank</th></tr>" + data.cases.map((c) =>
    `<tr><td>${c.hit ? "✅" : "❌"}</td><td>${esc(c.question)}</td><td><code>${esc(c.relevant)}</code></td><td>${c.rank}</td></tr>`).join("");
  //--stub
  //>>
}

async function run() {
  errorEl.textContent = "";
  try {
    //<<TODO GET /api/eval?method=<method> bulao (methodEl.value) aur jawab render() ko do
    render(await api("/api/eval?method=" + methodEl.value));
    //--stub
    //>>
  } catch (err) {
    errorEl.textContent = err.message;
  }
}

document.getElementById("run").addEventListener("click", run);
methodEl.addEventListener("input", run);
run();
'''


# ---- reference results (computed with the shared toolkit, independently of the student's code)
def _words(t):
    return set(re.findall(r"[a-z0-9]+", t.lower()))


def _rank(method, question):
    if method == "keyword":
        q = _words(question)
        scores = {d["id"]: len(q & _words(d["title"] + " " + d["text"])) for d in ref.KB}
    else:
        qv = ref.embed(question)
        scores = {d["id"]: ref.cosine(qv, ref.embed(d["title"] + ". " + d["text"])) for d in ref.KB}
    return sorted(scores, key=scores.get, reverse=True)


def _metrics(method):
    ranks = [_rank(method, q).index(rel) + 1 for q, rel in CASES]
    n = len(CASES)
    return {"hit_at_1": round(sum(r == 1 for r in ranks) / n, 3), "hit_at_3": round(sum(r <= 3 for r in ranks) / n, 3), "mrr": round(sum(1 / r for r in ranks) / n, 3), "ranks": ranks}


SEM, KEY = _metrics("semantic"), _metrics("keyword")

LAB = {
    "id": "rag-eval", "track": "rag", "number": "06", "emoji": "📊", "short": "Eval Dashboard", "title": "Retrieval Eval Dashboard", "level": "Hard",
    "story": "📊 \"Mera search accha hai\" bolna kaafi nahi: **naap ke batao**. 8 test sawaal, har ek ka sahi doc. Retrieval chalao aur nikalo **hit@1, hit@3 aur MRR**. Phir keyword aur semantic ka **mukabla** dekho.",
    "tasks": [
        "Backend: `semantic_ranking(question)`: cosine se doc ids, sabse paas wala pehle",
        "Backend: har case ka `rank` (1 se), aur `hits1`, `hits3`, `rr_total` ginna",
        "Frontend: `GET /api/eval?method=...` bulao",
        "Frontend: 3 metric cards aur har sawaal ki ✅/❌ wali table",
    ],
    "manual": ["`semantic` chalao: saare ✅, hit@1 = 1", "`keyword` chalao: kai ❌ aur MRR kam", "Dono ke metrics ka mukabla karo: keyword mein kaun se sawaal fail hue aur kyun?", "Table mein har sawaal ki `Rank` dekho: sahi doc kitne number par aaya"],
    "hints": [
        "Rank = `ranked.index(relevant) + 1` (index 0 se shuru hota hai).",
        "`hits1 += rank == 1`: True ko 1 ginta hai, False ko 0.",
        "MRR = average of `1 / rank`: `rr_total / n`.",
        "Frontend: `data.hit_at_1`, `data.hit_at_3`, `data.mrr` seedhe response mein hain.",
    ],
    "files": {"main.py": MAIN, "index.html": HTML, "app.js": JS},
    "hidden_files": {"minirag.py": MINIRAG_TEXT},
    "backend_tests": [
        T("semantic: hit@1, hit@3, MRR", S("GET", "/api/eval?method=semantic", json_subset={"method": "semantic", "hit_at_1": SEM["hit_at_1"], "hit_at_3": SEM["hit_at_3"], "mrr": SEM["mrr"]})),
        T("keyword: hit@1, hit@3, MRR", S("GET", "/api/eval?method=keyword", json_subset={"method": "keyword", "hit_at_1": KEY["hit_at_1"], "hit_at_3": KEY["hit_at_3"], "mrr": KEY["mrr"]})),
        T("Default method semantic", S("GET", "/api/eval", json_paths={"method": "semantic"})),
        T("8 cases aaye", S("GET", "/api/eval?method=semantic", json_paths={"cases.0.question": CASES[0][0], "cases.7.relevant": CASES[7][1]})),
        T("Case ka rank (semantic)", S("GET", "/api/eval?method=semantic", json_paths={"cases.0.rank": SEM["ranks"][0], "cases.3.rank": SEM["ranks"][3]})),
        T("Case ka rank (keyword): pehla sawaal", S("GET", "/api/eval?method=keyword", json_paths={"cases.0.rank": KEY["ranks"][0], "cases.2.rank": KEY["ranks"][2]})),
        T("hit = rank <= 3 (keyword)", S("GET", "/api/eval?method=keyword", json_paths={"cases.0.hit": KEY["ranks"][0] <= 3, "cases.2.hit": KEY["ranks"][2] <= 3})),
        T("top3 mein 3 ids", S("GET", "/api/eval?method=semantic", json_paths={"cases.0.top3.0": "returns"})),
        T("Galat method → 422", S("GET", "/api/eval?method=magic", status=422)),
    ],
    "frontend_checks": [
        check("GET /api/eval?method=", "app.js", r"api\(\s*[\"']/api/eval\?method=[\"']"),
        check("method methodEl.value se", "app.js", r"methodEl\.value"),
        check("hit@1, hit@3, MRR dikhaye", "app.js", r"data\.hit_at_1[\s\S]*data\.hit_at_3[\s\S]*data\.mrr"),
        check("Har case ✅/❌ (c.hit)", "app.js", r"c\.hit\s*\?"),
        check("Rank dikhaya (c.rank)", "app.js", r"c\.rank"),
    ],
}
