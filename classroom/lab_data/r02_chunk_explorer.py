"""RAG Lab 2 · Chunk Explorer: see how size and overlap cut a document."""
from .common import API_HELPER, MOUNT, S, T, check, page
from .rag_common import MINIRAG_TEXT

MAIN = '''from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

app = FastAPI()


class ChunkIn(BaseModel):
    text: str
    size: int = Field(default=20, ge=1, le=500)
    overlap: int = Field(default=0, ge=0)


#<<TODO chunk_words(text, size, overlap): text ko shabdon mein todo. Har chunk size shabd ka, agla chunk size - overlap aage se. Chunk text ke aakhir tak pahunchte hi ruk jao (extra chhota tukda mat banao)
def chunk_words(text, size, overlap=0):
    words = text.split()
    step = size - overlap
    chunks, start = [], 0
    while start < len(words):
        chunks.append(" ".join(words[start:start + size]))
        if start + size >= len(words):
            break
        start += step
    return chunks
#--stub
def chunk_words(text, size, overlap=0):
    return [text] if text.strip() else []
#>>


@app.post("/api/chunk")
def chunk(data: ChunkIn):
    #<<TODO overlap >= size ho to 400 (HTTPException) "overlap size se chhota hona chahiye". Warna chunks banao aur {"chunks": [...], "count": kitne, "words": text ke kul shabd} return karo
    if data.overlap >= data.size:
        raise HTTPException(status_code=400, detail="overlap size se chhota hona chahiye")
    chunks = chunk_words(data.text, data.size, data.overlap)
    return {"chunks": chunks, "count": len(chunks), "words": len(data.text.split())}
    #--stub
    return {"chunks": [], "count": 0, "words": 0}
    #>>


''' + MOUNT + "\n"

SAMPLE = ("You can return most products within 7 days of delivery. The product must be unused and in its original packaging. "
          "Refunds are sent to your original payment method in 5 to 7 working days. Standard delivery takes 3 to 5 working days. "
          "Metro cities get express delivery in 1 to 2 days.")

HTML = page("Chunk Explorer", f'''  <main class="card" style="max-width:760px">
    <h1>✂️ Chunk Explorer</h1>
    <textarea id="text" rows="5">{SAMPLE}</textarea>
    <div class="row">
      <label>Chunk size: <b id="size-label">15</b> shabd<input id="size" type="range" min="2" max="40" value="15"></label>
      <label>Overlap: <b id="overlap-label">3</b> shabd<input id="overlap" type="range" min="0" max="20" value="3"></label>
    </div>
    <h3 id="summary"></h3>
    <p id="error" class="error"></p>
    <div id="boxes"></div>
  </main>''')

JS = API_HELPER + '''
const textEl = document.getElementById("text");
const sizeEl = document.getElementById("size");
const overlapEl = document.getElementById("overlap");
const summaryEl = document.getElementById("summary");
const boxesEl = document.getElementById("boxes");
const errorEl = document.getElementById("error");
const COLORS = ["#dbeafe", "#dcfce7", "#fef9c3", "#fce7f3", "#ede9fe"];

function render(data) {
  //<<TODO Upar summary: "N chunks · M shabd". Har chunk ke liye ek box (class "item"), background COLORS[i % COLORS.length], andar "[n] text (k shabd)"
  summaryEl.textContent = `${data.count} chunks · ${data.words} shabd`;
  boxesEl.innerHTML = "";
  data.chunks.forEach((c, i) => {
    const div = document.createElement("div");
    div.className = "item";
    div.style.background = COLORS[i % COLORS.length];
    div.style.marginBottom = "8px";
    const words = c.split(/\\s+/).filter(Boolean).length;
    div.textContent = `[${i + 1}] ${c}  (${words} shabd)`;
    boxesEl.appendChild(div);
  });
  //--stub
  //>>
}

async function update() {
  document.getElementById("size-label").textContent = sizeEl.value;
  document.getElementById("overlap-label").textContent = overlapEl.value;
  errorEl.textContent = "";
  try {
    //<<TODO POST /api/chunk par {text, size, overlap} bhejo (size aur overlap ko Number() karo) aur jawab render() ko do
    render(await api("/api/chunk", "POST", { text: textEl.value, size: Number(sizeEl.value), overlap: Number(overlapEl.value) }));
    //--stub
    //>>
  } catch (err) {
    errorEl.textContent = err.message;
    boxesEl.innerHTML = "";
    summaryEl.textContent = "";
  }
}

for (const el of [textEl, sizeEl, overlapEl]) el.addEventListener("input", update);
update();
'''

W8 = "1 2 3 4 5 6 7 8"


def chunk(text, size=None, overlap=None, **expect):
    body = {"text": text}
    if size is not None:
        body["size"] = size
    if overlap is not None:
        body["overlap"] = overlap
    return S("POST", "/api/chunk", body, **expect)


LAB = {
    "id": "rag-chunks", "track": "rag", "number": "02", "emoji": "✂️", "short": "Chunk Explorer", "title": "Chunk Explorer", "level": "Easy",
    "story": "✂️ **Chunking** ko seekhne ka sabse accha tareeka: use **dekhna**. Ek paragraph, do slider (size aur overlap), aur chunks rang-birange boxes mein. Slider hilao aur dekho ki baat kahan katti hai.",
    "tasks": [
        "Backend: `chunk_words(text, size, overlap)`: overlap ke saath chunks, aakhir mein ruk jao",
        "Backend: `overlap >= size` par 400, warna `{chunks, count, words}`",
        "Frontend: slider badalte hi `POST /api/chunk` bhejo (`Number()` ke saath)",
        "Frontend: har chunk ek rangeen box mein, upar `N chunks · M shabd`",
    ],
    "manual": ["Overlap 0 karo: chunks ke beech shabd dohrate nahi", "Overlap 3 karo: har chunk ke shuru ke 3 shabd pichle chunk ke aakhir ke hain", "Size 2 aur overlap 5 karo: laal error aaye (overlap size se chhota hona chahiye)", "Size bada karoge to chunks kam ho jayenge"],
    "hints": [
        "`step = size - overlap`: har baar itne shabd aage badho.",
        "Loop: `while start < len(words):` chunk lo, aur `if start + size >= len(words): break`.",
        "Frontend: slider ki value text hoti hai, `Number(sizeEl.value)` se number banao warna backend 422 dega.",
        "Rang: `COLORS[i % COLORS.length]` baari-baari se rang deta hai.",
    ],
    "files": {"main.py": MAIN, "index.html": HTML, "app.js": JS},
    "hidden_files": {"minirag.py": MINIRAG_TEXT},
    "backend_tests": [
        T("8 shabd, size 4, overlap 1", chunk(W8, 4, 1, json_equals={"chunks": ["1 2 3 4", "4 5 6 7", "7 8"], "count": 3, "words": 8})),
        T("overlap 0", chunk("a b c d e", 3, 0, json_equals={"chunks": ["a b c", "d e"], "count": 2, "words": 5})),
        T("overlap default 0", chunk("a b c d", 2, json_subset={"chunks": ["a b", "c d"], "count": 2})),
        T("Chhota text: ek hi chunk (extra nahi)", chunk("a b c", 10, 4, json_equals={"chunks": ["a b c"], "count": 1, "words": 3})),
        T("Aakhri chunk poora", chunk("1 2 3 4 5 6", 4, 2, json_subset={"chunks": ["1 2 3 4", "3 4 5 6"]})),
        T("Khaali text", chunk("", 5, 1, json_equals={"chunks": [], "count": 0, "words": 0})),
        T("overlap == size → 400", chunk("a b c d", 3, 3, status=400)),
        T("overlap > size → 400", chunk("a b c d", 2, 5, status=400)),
        T("size 0 → 422", chunk("a b", 0, 0, status=422)),
        T("size bahut bada → 422", chunk("a b", 501, 0, status=422)),
    ],
    "frontend_checks": [
        check("POST /api/chunk bheja", "app.js", r"api\(\s*[\"']/api/chunk[\"']\s*,\s*[\"']POST[\"']"),
        check("size Number() mein", "app.js", r"size:\s*Number\("),
        check("overlap Number() mein", "app.js", r"overlap:\s*Number\("),
        check("Chunks ko rang diye (COLORS[...])", "app.js", r"COLORS\[\s*i\s*%"),
        check("Summary: chunks aur shabd", "app.js", r"data\.count[\s\S]*data\.words|data\.words[\s\S]*data\.count"),
    ],
}
