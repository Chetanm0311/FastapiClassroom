"""RAG Lab 4 · RAG chatbot with sources (and a Toy / Ollama switch)."""
from .common import API_HELPER, MOUNT, S, T, check, page
from .rag_common import MINIRAG_TEXT

MAIN = '''from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from minirag import KB, NO_ANSWER, OllamaUnavailable, cosine, embed, generate, ollama_ready

app = FastAPI()

DOC_VECTORS = [(doc, embed(doc["title"] + ". " + doc["text"])) for doc in KB]
MIN_SCORE = 0.12          # isse kam score = "is baare mein docs mein kuch nahi"


class AskIn(BaseModel):
    question: str = Field(min_length=2)
    engine: str = Field(default="toy", pattern="^(toy|ollama)$")


@app.get("/api/engines")
def engines():
    """Frontend isse jaanta hai ki asli local AI (Ollama) available hai ya nahi."""
    return {"toy": True, "ollama": ollama_ready()}


#<<TODO retrieve(question, k=2): embed(question) ka har doc vector se cosine, bade score pehle, top k. Sirf score >= MIN_SCORE wale rakho. Har item {"doc": doc, "score": score}
def retrieve(question, k=2):
    qv = embed(question)
    scored = [{"doc": doc, "score": cosine(qv, vec)} for doc, vec in DOC_VECTORS]
    scored.sort(key=lambda s: s["score"], reverse=True)
    return [s for s in scored[:k] if s["score"] >= MIN_SCORE]
#--stub
def retrieve(question, k=2):
    return []
#>>


#<<TODO build_prompt(question, hits): "Context:\\n" + numbered lines "[1] <doc text>" + "\\n\\nQuestion: <sawaal>\\nAnswer:" (fake_llm isi format ko padhta hai)
def build_prompt(question, hits):
    lines = [f"[{i}] {h['doc']['text']}" for i, h in enumerate(hits, 1)]
    return "Context:\\n" + "\\n".join(lines) + f"\\n\\nQuestion: {question}\\nAnswer:"
#--stub
def build_prompt(question, hits):
    return question
#>>


@app.post("/api/ask")
def ask(data: AskIn):
    hits = retrieve(data.question)
    #<<TODO hits khaali ho to LLM ko bulao mat: {"answer": NO_ANSWER, "sources": [], "refused": True, "engine": data.engine}. Warna prompt banao, generate(prompt, data.engine) se jawab lo (OllamaUnavailable aaye to 503), aur {"answer", "sources": [{"id", "title", "score"}], "refused": False, "engine"} return karo
    if not hits:
        return {"answer": NO_ANSWER, "sources": [], "refused": True, "engine": data.engine}
    prompt = build_prompt(data.question, hits)
    try:
        answer = generate(prompt, data.engine)
    except OllamaUnavailable as exc:
        raise HTTPException(status_code=503, detail=str(exc))
    sources = [{"id": h["doc"]["id"], "title": h["doc"]["title"], "score": round(h["score"], 3)} for h in hits]
    return {"answer": answer, "sources": sources, "refused": False, "engine": data.engine}
    #--stub
    return {"answer": "", "sources": [], "refused": False, "engine": data.engine}
    #>>


''' + MOUNT + "\n"

HTML = page("RAG Chatbot", '''  <main class="card" style="max-width:720px">
    <h1>💬 DesiKart RAG Bot</h1>
    <div class="row" style="margin-bottom:8px">
      <label>Dimaag:
        <select id="engine"><option value="toy">🧸 Toy (hamesha chalta hai)</option><option value="ollama">🦙 Ollama (asli local AI)</option></select>
      </label>
      <span id="engine-note" class="muted"></span>
    </div>
    <div id="chat" style="min-height:160px;max-height:360px;overflow-y:auto"></div>
    <form id="ask-form" class="row">
      <input id="question" placeholder="Jaise: How many days to return a product?" autocomplete="off">
      <button type="submit" style="flex:0">Pucho</button>
    </form>
    <p id="error" class="error"></p>
  </main>''')

JS = API_HELPER + '''
const chatEl = document.getElementById("chat");
const form = document.getElementById("ask-form");
const questionEl = document.getElementById("question");
const engineEl = document.getElementById("engine");
const noteEl = document.getElementById("engine-note");
const errorEl = document.getElementById("error");

function bubble(who, text) {
  const div = document.createElement("div");
  div.className = "item";
  div.style.cssText = "margin:6px 0;" + (who === "user" ? "background:#dbeafe;margin-left:60px" : "background:#f0fdf4;margin-right:60px");
  div.textContent = text;
  chatEl.appendChild(div);
  chatEl.scrollTop = chatEl.scrollHeight;
  return div;
}

function showAnswer(data) {
  const div = bubble("bot", data.answer);
  //<<TODO Jawab ke neeche sources ke chips (class "badge"): "<title> (<score>)". Refused ho to ek laal badge "🛡️ docs mein nahi mila"
  if (data.refused) {
    div.insertAdjacentHTML("beforeend", '<br><span class="badge red">🛡️ docs mein nahi mila</span>');
  }
  for (const s of data.sources) {
    const chip = document.createElement("span");
    chip.className = "badge";
    chip.style.marginRight = "6px";
    chip.textContent = `${s.title} (${s.score})`;
    div.appendChild(document.createElement("br"));
    div.appendChild(chip);
  }
  //--stub
  //>>
}

form.addEventListener("submit", async (e) => {
  e.preventDefault();
  const question = questionEl.value.trim();
  if (!question) return;
  errorEl.textContent = "";
  bubble("user", question);
  questionEl.value = "";
  try {
    //<<TODO POST /api/ask par {question, engine: engineEl.value} bhejo aur jawab showAnswer() ko do
    showAnswer(await api("/api/ask", "POST", { question, engine: engineEl.value }));
    //--stub
    //>>
  } catch (err) {
    errorEl.textContent = err.message;
  }
});

async function init() {
  const info = await api("/api/engines");
  engineEl.querySelector('option[value="ollama"]').disabled = !info.ollama;
  noteEl.textContent = info.ollama ? "🦙 Ollama ready" : "Ollama band hai (module 7 mein setup)";
}
init();
'''

ASK = lambda q, engine=None, **e: S("POST", "/api/ask", {"question": q, **({"engine": engine} if engine else {})}, **e)  # noqa: E731

LAB = {
    "id": "rag-chatbot", "track": "rag", "number": "04", "emoji": "💬", "short": "RAG Chatbot", "title": "RAG Chatbot with Sources", "level": "Medium",
    "story": "💬 Ab poora **RAG bot**: sawaal → sahi paragraph dhundo → prompt banao → jawab, **sources ke saath**. Out-of-scope sawaal par bot **mana** kare. Aur ek switch: **Toy** dimaag ya **asli Ollama** (agar tumhare laptop par chal raha ho).",
    "tasks": [
        "Backend: `retrieve(question)`: top 2 chunks, score >= `MIN_SCORE`",
        "Backend: `build_prompt(question, hits)`: `Context:` + numbered chunks + `Question:` + `Answer:`",
        "Backend: `/api/ask`: khaali retrieval par **refuse** (LLM ko bulaye bina), warna jawab + sources",
        "Frontend: `POST /api/ask`, bubble mein jawab, neeche **source chips**, refuse par laal badge",
    ],
    "manual": ["`How many days do I have to return a product?` pucho: 7 days wala jawab + Return Policy chip", "`What is the capital of France?` pucho: \"Mujhe is baare mein jaankari nahi hai\" + laal badge", "Ollama ready ho to dropdown mein 🦙 chuno aur wahi sawaal dobara pucho: farak dekho", "`How do I get my money back?` pucho: toy dimaag mein ye fail hota hai, Ollama mein chalta hai (module 2 ki baat!)"],
    "hints": [
        "`scored[:k]` ke baad filter: `[s for s in scored[:k] if s[\"score\"] >= MIN_SCORE]`.",
        "Prompt ka format wahi jo `fake_llm` samajhta hai: `Context:`, `[1] ...`, `Question: ...`, `Answer:`.",
        "Refuse: `if not hits:` seedha return, `generate(...)` mat bulao.",
        "Frontend: `engineEl.value` se pata chalta hai kaun sa dimaag chuna gaya.",
    ],
    "files": {"main.py": MAIN, "index.html": HTML, "app.js": JS},
    "hidden_files": {"minirag.py": MINIRAG_TEXT},
    "backend_tests": [
        T("/api/engines: toy hamesha, ollama band (tests offline chalte hain)", S("GET", "/api/engines", json_equals={"toy": True, "ollama": False})),
        T("Return: jawab + source #1", ASK("How many days do I have to return a product?", json_paths={"answer": "You can return most products within 7 days of delivery. [1]", "refused": False, "sources.0.id": "returns", "sources.0.title": "Return Policy"})),
        T("Delivery free", ASK("When is delivery free?", json_paths={"answer": "Delivery is free on orders above 499 rupees. [1]", "sources.0.id": "shipping_fee"})),
        T("UPI", ASK("Can I pay with UPI?", json_paths={"answer": "We accept UPI, credit cards, debit cards and net banking. [1]", "sources.0.id": "payments"})),
        T("Response ka poora dhancha", ASK("When is delivery free?", has_keys=["answer", "sources", "refused", "engine"])),
        T("Out-of-scope: refuse + khaali sources", ASK("What is the capital of France?", json_equals={"answer": "Mujhe is baare mein jaankari nahi hai.", "sources": [], "refused": True, "engine": "toy"})),
        T("engine default toy", ASK("When is delivery free?", json_paths={"engine": "toy"})),
        T("engine=ollama par Ollama band → 503", ASK("When is delivery free?", "ollama", status=503)),
        T("Refuse par Ollama bulaya hi nahi (503 nahi, refuse)", ASK("What is the capital of France?", "ollama", json_paths={"refused": True})),
        T("Galat engine → 422", ASK("hello there", "gpt", status=422)),
        T("Bahut chhota sawaal → 422", ASK("a", status=422)),
    ],
    "frontend_checks": [
        check("POST /api/ask bheja", "app.js", r"api\(\s*[\"']/api/ask[\"']\s*,\s*[\"']POST[\"']"),
        check("engine bheja (engineEl.value)", "app.js", r"engine:\s*engineEl\.value"),
        check("Sources ke chips (data.sources)", "app.js", r"data\.sources"),
        check("Chip mein title aur score", "app.js", r"s\.title[\s\S]*s\.score"),
        check("Refuse ka badge (data.refused)", "app.js", r"data\.refused"),
    ],
}
