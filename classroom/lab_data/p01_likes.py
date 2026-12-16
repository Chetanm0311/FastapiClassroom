"""Project 1 · Product like button (GET/POST/DELETE + fetch)."""
from .common import API_HELPER, MOUNT, S, T, check, page

MAIN = '''from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

app = FastAPI()

STATE = {"likes": 0}


@app.get("/api/likes")
def get_likes():
    return STATE


#<<TODO POST /api/likes: likes ko 1 badhao aur naya STATE return karo
@app.post("/api/likes")
def like():
    STATE["likes"] += 1
    return STATE
#--stub
@app.post("/api/likes")
def like():
    pass
#>>


#<<TODO DELETE /api/likes: likes 1 ghatao, par 0 se neeche kabhi nahi (max(0, ...))
@app.delete("/api/likes")
def unlike():
    STATE["likes"] = max(0, STATE["likes"] - 1)
    return STATE
#--stub
@app.delete("/api/likes")
def unlike():
    pass
#>>


''' + MOUNT + "\n"

HTML = page("Like Button", '''  <main class="card" style="text-align:center">
    <h1>🎧 Bluetooth Speaker</h1>
    <p class="muted">Kitne logon ko ye product pasand aaya?</p>
    <div class="big">❤️ <span id="count">0</span></div>
    <div class="row" style="margin-top:14px">
      <button id="like-btn">👍 Like</button>
      <button id="unlike-btn" class="ghost">👎 Unlike</button>
    </div>
    <p id="error" class="error"></p>
  </main>''')

JS = API_HELPER + '''
const countEl = document.getElementById("count");
const errorEl = document.getElementById("error");

function show(data) {
  countEl.textContent = data.likes;
}

//<<TODO Page khulte hi GET /api/likes se count lao aur show() se dikhao
api("/api/likes").then(show);
//--stub
//>>

document.getElementById("like-btn").addEventListener("click", async () => {
  //<<TODO POST /api/likes bhejo aur jawab show() karo
  show(await api("/api/likes", "POST"));
  //--stub
  //>>
});

document.getElementById("unlike-btn").addEventListener("click", async () => {
  //<<TODO DELETE /api/likes bhejo aur jawab show() karo
  show(await api("/api/likes", "DELETE"));
  //--stub
  //>>
});
'''

LAB = {
    "id": "likes", "number": "01", "emoji": "❤️", "short": "Like Button", "title": "Product Like Button", "level": "Easy",
    "story": "🎧 Ek product page par **Like** button chahiye. Customer dabaye to count badhe, **Unlike** dabaye to ghate (par 0 se neeche nahi). Backend count yaad rakhega, frontend usse dikhayega.",
    "tasks": [
        "Backend: `POST /api/likes` count +1, `DELETE /api/likes` count −1 (minimum 0)",
        "Frontend: page khulte hi count dikhao (`GET /api/likes`)",
        "Frontend: Like aur Unlike buttons par sahi request bhejo aur count update karo",
    ],
    "manual": ["Page reload karne par bhi count wahi dikhe", "Unlike ko 0 par dabane se count negative na ho"],
    "hints": [
        "Backend: `STATE[\"likes\"] += 1` aur phir `return STATE`.",
        "Unlike: `max(0, STATE[\"likes\"] - 1)` se count 0 se neeche nahi jayega.",
        "Frontend: `api(path, method)` pehle se likha hai. `await api(\"/api/likes\", \"POST\")` ka jawab `show()` ko do.",
    ],
    "files": {"main.py": MAIN, "index.html": HTML, "app.js": JS},
    "backend_tests": [
        T("GET /api/likes → 0 se shuru", S("GET", "/api/likes", json_equals={"likes": 0})),
        T("POST → 1", S("POST", "/api/likes", json_equals={"likes": 1})),
        T("Do baar POST → 2", S("POST", "/api/likes"), S("POST", "/api/likes", json_equals={"likes": 2}), S("GET", "/api/likes", json_equals={"likes": 2})),
        T("DELETE → 1 kam", S("POST", "/api/likes"), S("POST", "/api/likes"), S("DELETE", "/api/likes", json_equals={"likes": 1})),
        T("0 par DELETE → 0 hi rahe", S("DELETE", "/api/likes", json_equals={"likes": 0})),
        T("Frontend page (/) serve ho raha hai", S("GET", "/")),
    ],
    "frontend_checks": [
        check("Page khulte hi GET /api/likes", "app.js", r"api\(\s*[\"']/api/likes[\"']\s*\)"),
        check("Like button → POST", "app.js", r"api\(\s*[\"']/api/likes[\"']\s*,\s*[\"']POST[\"']"),
        check("Unlike button → DELETE", "app.js", r"api\(\s*[\"']/api/likes[\"']\s*,\s*[\"']DELETE[\"']"),
    ],
}
