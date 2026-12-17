"""RAG Lab 5 · Upload your own documents and ask questions (ingest + ask)."""
from .common import API_HELPER, MOUNT, S, T, check, page
from .rag_common import MINIRAG_TEXT

MAIN = '''from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from minirag import NO_ANSWER, cosine, embed, fake_llm, sentences

app = FastAPI()

DOCS: dict[int, dict] = {}     # id -> {"id", "title", "chunks": [{"text", "vector"}]}
next_id = 1
MIN_SCORE = 0.12


class DocIn(BaseModel):
    title: str = Field(min_length=1, max_length=80)
    text: str = Field(min_length=10)


class AskIn(BaseModel):
    question: str = Field(min_length=2)


#<<TODO POST /api/docs: text ko vaakyon mein todo (sentences(text)), har vaakya ek chunk: {"text": vaakya, "vector": embed(vaakya)}. DOCS mein save karo (id = next_id) aur 201 ke saath {"id", "title", "chunks": kitne chunks} return karo
@app.post("/api/docs", status_code=201)
def add_doc(data: DocIn):
    global next_id
    chunks = [{"text": s, "vector": embed(s)} for s in sentences(data.text)]
    DOCS[next_id] = {"id": next_id, "title": data.title, "chunks": chunks}
    doc_id = next_id
    next_id += 1
    return {"id": doc_id, "title": data.title, "chunks": len(chunks)}
#--stub
@app.post("/api/docs", status_code=201)
def add_doc(data: DocIn):
    return {"id": 0, "title": data.title, "chunks": 0}
#>>


@app.get("/api/docs")
def list_docs():
    return [{"id": d["id"], "title": d["title"], "chunks": len(d["chunks"])} for d in DOCS.values()]


#<<TODO DELETE /api/docs/{doc_id}: DOCS se hatao aur 204 do. Na mile to 404
@app.delete("/api/docs/{doc_id}", status_code=204)
def delete_doc(doc_id: int):
    if DOCS.pop(doc_id, None) is None:
        raise HTTPException(status_code=404, detail="Document nahi mila")
#--stub
@app.delete("/api/docs/{doc_id}", status_code=204)
def delete_doc(doc_id: int):
    pass
#>>


@app.post("/api/ask")
def ask(data: AskIn):
    #<<TODO Saare docs ke saare chunks mein se sawaal ke sabse paas wale 2 chunks lo (cosine, score >= MIN_SCORE). Koi na mile to {"answer": NO_ANSWER, "sources": [], "refused": True}. Warna prompt "Context:\\n[1] ...\\n\\nQuestion: ...\\nAnswer:" banao, fake_llm se jawab lo, aur {"answer", "sources": [{"doc_id", "title", "text"}], "refused": False} do
    qv = embed(data.question)
    scored = []
    for doc in DOCS.values():
        for chunk in doc["chunks"]:
            scored.append((cosine(qv, chunk["vector"]), doc, chunk))
    scored.sort(key=lambda t: t[0], reverse=True)
    top = [t for t in scored[:2] if t[0] >= MIN_SCORE]
    if not top:
        return {"answer": NO_ANSWER, "sources": [], "refused": True}
    context = "\\n".join(f"[{i}] {chunk['text']}" for i, (_, doc, chunk) in enumerate(top, 1))
    prompt = f"Context:\\n{context}\\n\\nQuestion: {data.question}\\nAnswer:"
    sources = [{"doc_id": doc["id"], "title": doc["title"], "text": chunk["text"]} for _, doc, chunk in top]
    return {"answer": fake_llm(prompt), "sources": sources, "refused": False}
    #--stub
    return {"answer": NO_ANSWER, "sources": [], "refused": True}
    #>>


''' + MOUNT + "\n"

HTML = page("Upload & Ask", '''  <main class="card" style="max-width:760px">
    <h1>📤 Apne documents, apne sawaal</h1>
    <h3>1. Document daalo</h3>
    <form id="doc-form">
      <input id="title" placeholder="Title (jaise: Return Rules)" autocomplete="off">
      <textarea id="text" rows="4" placeholder="Document ka text (kam se kam 10 akshar)..."></textarea>
      <button type="submit">📥 Ingest karo</button>
    </form>
    <p id="doc-error" class="error"></p>
    <ul id="docs" class="clean"></ul>
    <h3>2. Sawaal poocho</h3>
    <form id="ask-form" class="row">
      <input id="question" placeholder="Apne documents se kuch poocho..." autocomplete="off">
      <button type="submit" style="flex:0">Pucho</button>
    </form>
    <div id="answer"></div>
  </main>''')

JS = API_HELPER + '''
const docForm = document.getElementById("doc-form");
const docsEl = document.getElementById("docs");
const docErrorEl = document.getElementById("doc-error");
const askForm = document.getElementById("ask-form");
const answerEl = document.getElementById("answer");

function esc(s) {
  return s.replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
}

async function loadDocs() {
  const docs = await api("/api/docs");
  docsEl.innerHTML = docs.length ? "" : '<li class="muted">Abhi koi document nahi</li>';
  for (const d of docs) {
    const li = document.createElement("li");
    li.innerHTML = `<span>📄 <b>${esc(d.title)}</b> <span class="badge">${d.chunks} chunks</span></span><button class="small danger" data-delete="${d.id}">🗑️</button>`;
    docsEl.appendChild(li);
  }
}

docForm.addEventListener("submit", async (e) => {
  e.preventDefault();
  docErrorEl.textContent = "";
  try {
    //<<TODO POST /api/docs par {title, text} bhejo, form saaf karo (docForm.reset()) aur loadDocs() chalao
    await api("/api/docs", "POST", { title: document.getElementById("title").value, text: document.getElementById("text").value });
    docForm.reset();
    await loadDocs();
    //--stub
    //>>
  } catch (err) {
    docErrorEl.textContent = err.message;
  }
});

docsEl.addEventListener("click", async (e) => {
  const id = e.target.dataset.delete;
  if (!id) return;
  //<<TODO DELETE /api/docs/<id> bhejo aur loadDocs() chalao
  await api(`/api/docs/${id}`, "DELETE");
  await loadDocs();
  //--stub
  //>>
});

askForm.addEventListener("submit", async (e) => {
  e.preventDefault();
  const question = document.getElementById("question").value.trim();
  if (!question) return;
  answerEl.innerHTML = "⏳ ...";
  try {
    //<<TODO POST /api/ask par {question} bhejo. Jawab ek card mein dikhao (class "item"). Refused ho to laal badge "🛡️ documents mein nahi mila"; warna har source ka "title: text" chhote muted text mein
    const data = await api("/api/ask", "POST", { question });
    const sources = data.sources.map((s) => `<p class="muted">📄 <b>${esc(s.title)}</b>: ${esc(s.text)}</p>`).join("");
    answerEl.innerHTML = `<div class="item" style="margin-top:10px"><b>${esc(data.answer)}</b>
      ${data.refused ? '<br><span class="badge red">🛡️ documents mein nahi mila</span>' : sources}</div>`;
    //--stub
    answerEl.innerHTML = "";
    //>>
  } catch (err) {
    answerEl.innerHTML = `<span class="error">${esc(err.message)}</span>`;
  }
});

loadDocs();
'''

RETURN = {"title": "Return Rules", "text": "Our return window is 10 days. Refunds are credited within 3 days. Gift cards cannot be returned."}
DELIVERY = {"title": "Delivery Rules", "text": "Delivery is free above 999 rupees. Standard shipping takes 4 days."}


def ask(q, **e):
    return S("POST", "/api/ask", {"question": q}, **e)


UP = lambda d, **e: S("POST", "/api/docs", d, **e)  # noqa: E731

LAB = {
    "id": "rag-upload", "track": "rag", "number": "05", "emoji": "📤", "short": "Upload & Ask", "title": "Upload Your Documents and Ask", "level": "Hard",
    "story": "📤 Ab **tumhare apne documents**. User ek document daalta hai (**ingest**: vaakyon mein todo, har ek ka vector), phir sawaal poochta hai, aur bot **sirf un documents** se jawab deta hai, ya mana karta hai. Ye ek chhota asli RAG service hai.",
    "tasks": [
        "Backend: `POST /api/docs`: text ko vaakya-chunks mein todo, har chunk ka `embed`, save, 201",
        "Backend: `DELETE /api/docs/{id}` (204, na mile to 404)",
        "Backend: `POST /api/ask`: saare chunks mein top 2 (score >= `MIN_SCORE`), `fake_llm` se jawab, na mile to **refuse**",
        "Frontend: document form, delete button aur ask box ko API se jodo",
    ],
    "manual": ["Pehle bina document ke kuch poocho: \"documents mein nahi mila\"", "`Our return window is 10 days. Refunds are credited within 3 days. Gift cards cannot be returned.` daalo, phir `How many days is the return window?` pucho: 10 days wala jawab", "Document delete karo aur wahi sawaal dobara: ab mana kare", "Do alag documents daalo aur dono ke sawaal pucho"],
    "hints": [
        "`sentences(text)` vaakyon ki list deta hai (`minirag` se import ho chuka hai).",
        "Har chunk: `{\"text\": s, \"vector\": embed(s)}`: vector ab hi bana lo, har sawaal par dobara mat banao.",
        "`DOCS.pop(doc_id, None)` hata bhi deta hai aur na mile to `None`.",
        "Ask mein: saare docs ke saare chunks ek list mein, cosine se sort, `scored[:2]`, aur `>= MIN_SCORE` filter.",
    ],
    "files": {"main.py": MAIN, "index.html": HTML, "app.js": JS},
    "hidden_files": {"minirag.py": MINIRAG_TEXT},
    "backend_tests": [
        T("Document ingest → 201 + chunks ginti", UP(RETURN, status=201, json_equals={"id": 1, "title": "Return Rules", "chunks": 3})),
        T("Do documents: id 2", UP(RETURN, status=201), UP(DELIVERY, status=201, json_equals={"id": 2, "title": "Delivery Rules", "chunks": 2})),
        T("GET /api/docs", UP(RETURN, status=201), S("GET", "/api/docs", json_equals=[{"id": 1, "title": "Return Rules", "chunks": 3}])),
        T("Bina document: refuse", ask("How many days is the return window?", json_equals={"answer": "Mujhe is baare mein jaankari nahi hai.", "sources": [], "refused": True})),
        T("Upload ke baad jawab (10 days)", UP(RETURN, status=201), ask("How many days is the return window?", json_paths={"answer": "Our return window is 10 days. [1]", "refused": False, "sources.0.doc_id": 1, "sources.0.title": "Return Rules"})),
        T("Doosre document se jawab (999)", UP(RETURN, status=201), UP(DELIVERY, status=201), ask("When is delivery free?", json_paths={"answer": "Delivery is free above 999 rupees. [1]", "sources.0.doc_id": 2})),
        T("Unrelated sawaal: refuse", UP(RETURN, status=201), ask("Who won the cricket match?", json_paths={"refused": True})),
        T("Delete → 204 aur phir refuse", UP(RETURN, status=201), S("DELETE", "/api/docs/1", status=204, empty_body=True), ask("How many days is the return window?", json_paths={"refused": True}), S("GET", "/api/docs", json_equals=[])),
        T("Delete /99 → 404", S("DELETE", "/api/docs/99", status=404)),
        T("Chhota text → 422", UP({"title": "X", "text": "short"}, status=422)),
        T("Khaali title → 422", UP({"title": "", "text": "Ye ek theek-thaak lamba text hai."}, status=422)),
    ],
    "frontend_checks": [
        check("POST /api/docs bheja", "app.js", r"api\(\s*[\"']/api/docs[\"']\s*,\s*[\"']POST[\"']"),
        check("DELETE /api/docs/<id>", "app.js", r"/api/docs/\$\{[^}]+\}[`\"']\s*,\s*[\"']DELETE[\"']"),
        check("POST /api/ask bheja", "app.js", r"api\(\s*[\"']/api/ask[\"']\s*,\s*[\"']POST[\"']"),
        check("Refused par alag dikhaya", "app.js", r"data\.refused"),
        check("Ingest ke baad loadDocs()", "app.js", r"docForm\.reset\(\)\s*;\s*\n\s*await loadDocs"),
    ],
}
