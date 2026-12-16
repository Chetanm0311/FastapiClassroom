"""Project 8 · Poll with live percentage bars."""
from .common import API_HELPER, MOUNT, S, T, check, page

MAIN = '''from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

app = FastAPI()

POLL = {
    "question": "Agli sale kis category par ho?",
    "options": {"Electronics": 0, "Fashion": 0, "Grocery": 0},
}


class VoteIn(BaseModel):
    option: str


def poll_view():
    total = sum(POLL["options"].values())
    options = []
    for name, votes in POLL["options"].items():
        #<<TODO percent nikalo: votes * 100 / total, 1 decimal tak (round). total 0 ho to 0
        percent = round(votes * 100 / total, 1) if total else 0
        #--stub
        percent = 0
        #>>
        options.append({"name": name, "votes": votes, "percent": percent})
    return {"question": POLL["question"], "options": options, "total": total}


@app.get("/api/poll")
def get_poll():
    return poll_view()


#<<TODO POST /api/poll/vote: option POLL["options"] mein na ho to 400; warna us option ke votes +1 karo aur poll_view() return karo
@app.post("/api/poll/vote")
def vote(data: VoteIn):
    if data.option not in POLL["options"]:
        raise HTTPException(status_code=400, detail="Ye option poll mein nahi hai")
    POLL["options"][data.option] += 1
    return poll_view()
#--stub
@app.post("/api/poll/vote")
def vote(data: VoteIn):
    return poll_view()
#>>


''' + MOUNT + "\n"

HTML = page("Poll", '''  <main class="card">
    <h1>🗳️ Customer Poll</h1>
    <h3 id="question"></h3>
    <div id="options"></div>
    <p class="muted">Total votes: <b id="total">0</b></p>
    <p id="error" class="error"></p>
  </main>''')

JS = API_HELPER + '''
const questionEl = document.getElementById("question");
const optionsEl = document.getElementById("options");
const totalEl = document.getElementById("total");
const errorEl = document.getElementById("error");

function render(poll) {
  questionEl.textContent = poll.question;
  totalEl.textContent = poll.total;
  optionsEl.innerHTML = "";
  for (const o of poll.options) {
    const row = document.createElement("div");
    //<<TODO Har option ke liye: button (data-option = o.name) aur ek bar jiski width `${o.percent}%` ho. Bar ke andar "50% (3 votes)" jaisa text
    row.innerHTML = `<button class="ghost" data-option="${o.name}" style="width:100%;text-align:left">${o.name}</button>
      <div class="bar-wrap"><div class="bar" style="width:${o.percent}%">${o.percent}% (${o.votes})</div></div>`;
    //--stub
    row.innerHTML = `<button class="ghost" data-option="${o.name}" style="width:100%;text-align:left">${o.name}</button>`;
    //>>
    optionsEl.appendChild(row);
  }
}

optionsEl.addEventListener("click", async (e) => {
  const option = e.target.dataset.option;
  if (!option) return;
  errorEl.textContent = "";
  try {
    //<<TODO POST /api/poll/vote par {option} bhejo aur jawab render() ko do
    render(await api("/api/poll/vote", "POST", { option }));
    //--stub
    //>>
  } catch (err) {
    errorEl.textContent = err.message;
  }
});

async function load() {
  render(await api("/api/poll"));
}

load();
'''


def option(name, votes, percent):
    return {"name": name, "votes": votes, "percent": percent}


LAB = {
    "id": "poll", "number": "08", "emoji": "🗳️", "short": "Live Poll", "title": "Customer Poll with Bars", "level": "Medium",
    "story": "📣 DesiKart customers se poochti hai: \"Agli sale kis category par ho?\" Har vote ke baad **percentage bars** badalne chahiye. Percent ka hisaab backend karega, bars frontend banayega.",
    "tasks": [
        "Backend: `percent` (votes ÷ total × 100, 1 decimal) aur vote route (galat option par 400)",
        "Frontend: har option ke neeche bar jiski width percent ke barabar ho",
        "Frontend: option dabane par vote bhejo aur bars update karo",
    ],
    "manual": ["Pehle vote par us option ki bar 100% ho jaye", "Doosre option par vote karne se bars 50-50 ho jayein", "Total votes badhte rahein"],
    "hints": [
        "Zero se divide na ho: `if total else 0`.",
        "`round(x, 1)` ek decimal tak.",
        "Bar ki width style se aati hai: `style=\"width:${o.percent}%\"`.",
        "Event delegation: `e.target.dataset.option` se pata chalta hai kaun sa button dabaya.",
    ],
    "files": {"main.py": MAIN, "index.html": HTML, "app.js": JS},
    "backend_tests": [
        T("Shuru mein sab 0", S("GET", "/api/poll", json_equals={"question": "Agli sale kis category par ho?", "total": 0,
                                                                  "options": [option("Electronics", 0, 0), option("Fashion", 0, 0), option("Grocery", 0, 0)]})),
        T("Ek vote → 100%", S("POST", "/api/poll/vote", {"option": "Fashion"}, json_subset={"total": 1, "options": [option("Electronics", 0, 0), option("Fashion", 1, 100), option("Grocery", 0, 0)]})),
        T("Do option → 50-50", S("POST", "/api/poll/vote", {"option": "Fashion"}), S("POST", "/api/poll/vote", {"option": "Grocery"},
          json_subset={"total": 2, "options": [option("Electronics", 0, 0), option("Fashion", 1, 50), option("Grocery", 1, 50)]})),
        T("3 votes: 66.7 aur 33.3", S("POST", "/api/poll/vote", {"option": "Fashion"}), S("POST", "/api/poll/vote", {"option": "Fashion"}), S("POST", "/api/poll/vote", {"option": "Grocery"},
          json_subset={"total": 3, "options": [option("Electronics", 0, 0), option("Fashion", 2, 66.7), option("Grocery", 1, 33.3)]})),
        T("Galat option → 400", S("POST", "/api/poll/vote", {"option": "Toys"}, status=400)),
        T("Galat vote ginti mein nahi", S("POST", "/api/poll/vote", {"option": "Toys"}, status=400), S("GET", "/api/poll", json_subset={"total": 0})),
    ],
    "frontend_checks": [
        check("Vote → POST /api/poll/vote", "app.js", r"api\(\s*[\"']/api/poll/vote[\"']\s*,\s*[\"']POST[\"']"),
        check("Bar ki width percent se", "app.js", r"width:\s*\$\{\s*o\.percent\s*\}%"),
        check("Bar element (class=\"bar\") banaya", "app.js", r"class=[\"']bar[\"']"),
    ],
}
