"""Project 6 · Signup + Login with a token (simple auth)."""
from .common import API_HELPER, MOUNT, S, T, check, page

MAIN = '''import hashlib
import secrets

from fastapi import Depends, FastAPI, Header, HTTPException
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, EmailStr, Field

app = FastAPI()

USERS: dict[str, dict] = {}    # email -> {"name", "password_hash"}
TOKENS: dict[str, str] = {}    # token -> email


def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()


class SignupIn(BaseModel):
    name: str = Field(min_length=2)
    email: EmailStr
    password: str = Field(min_length=6)


class LoginIn(BaseModel):
    email: EmailStr
    password: str


#<<TODO POST /api/signup: email pehle se ho to 409; warna USERS mein save karo (password hash_password() se!) aur 201 {"name", "email"} do (password NAHI)
@app.post("/api/signup", status_code=201)
def signup(data: SignupIn):
    if data.email in USERS:
        raise HTTPException(status_code=409, detail="Ye email pehle se registered hai")
    USERS[data.email] = {"name": data.name, "password_hash": hash_password(data.password)}
    return {"name": data.name, "email": data.email}
#--stub
@app.post("/api/signup", status_code=201)
def signup(data: SignupIn):
    pass
#>>


#<<TODO POST /api/login: user na mile ya password galat ho to 401; sahi ho to token = secrets.token_hex(16), TOKENS mein rakho, {"token": token} do
@app.post("/api/login")
def login(data: LoginIn):
    user = USERS.get(data.email)
    if user is None or user["password_hash"] != hash_password(data.password):
        raise HTTPException(status_code=401, detail="Email ya password galat hai")
    token = secrets.token_hex(16)
    TOKENS[token] = data.email
    return {"token": token}
#--stub
@app.post("/api/login")
def login(data: LoginIn):
    pass
#>>


def current_user(authorization: str | None = Header(default=None)):
    #<<TODO Header "Authorization: Bearer <token>" se token nikalo (authorization[7:]). Header/token galat ho to 401. Sahi ho to {"name", "email"} return karo
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Pehle login karo")
    email = TOKENS.get(authorization[7:])
    if email is None:
        raise HTTPException(status_code=401, detail="Token galat hai")
    return {"name": USERS[email]["name"], "email": email}
    #--stub
    raise HTTPException(status_code=401, detail="Pehle login karo")
    #>>


@app.get("/api/me")
def me(user: dict = Depends(current_user)):
    return user


''' + MOUNT + "\n"

HTML = page("Login", '''  <main class="card">
    <h1>🔐 DesiKart Account</h1>
    <div id="guest">
      <h3>Signup</h3>
      <form id="signup-form">
        <input id="su-name" placeholder="Naam" autocomplete="off">
        <input id="su-email" placeholder="Email" autocomplete="off">
        <input id="su-password" type="password" placeholder="Password (6+ akshar)">
        <button type="submit">Signup</button>
      </form>
      <h3>Login</h3>
      <form id="login-form">
        <input id="li-email" placeholder="Email" autocomplete="off">
        <input id="li-password" type="password" placeholder="Password">
        <button type="submit">Login</button>
      </form>
    </div>
    <div id="member" style="display:none">
      <h2 id="welcome"></h2>
      <p class="muted" id="member-email"></p>
      <button id="logout-btn" class="ghost">Logout</button>
    </div>
    <p id="message" class="error"></p>
  </main>''')

JS = API_HELPER + '''
const guestEl = document.getElementById("guest");
const memberEl = document.getElementById("member");
const msgEl = document.getElementById("message");
const val = (id) => document.getElementById(id).value;

function showMember(user) {
  guestEl.style.display = "none";
  memberEl.style.display = "block";
  document.getElementById("welcome").textContent = "Namaste, " + user.name + " 👋";
  document.getElementById("member-email").textContent = user.email;
}

function showGuest() {
  guestEl.style.display = "block";
  memberEl.style.display = "none";
}

async function loadMe() {
  try {
    //<<TODO GET /api/me se user lao aur showMember(user) chalao. Token galat ho to error aayega, tab showGuest()
    showMember(await api("/api/me"));
    //--stub
    //>>
  } catch (err) {
    showGuest();
  }
}

document.getElementById("signup-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  msgEl.className = "error";
  msgEl.textContent = "";
  try {
    //<<TODO POST /api/signup par {name, email, password} bhejo (su-name, su-email, su-password ki values). Phir msgEl mein "Signup ho gaya, ab login karo" dikhao
    await api("/api/signup", "POST", { name: val("su-name"), email: val("su-email"), password: val("su-password") });
    msgEl.className = "ok";
    msgEl.textContent = "Signup ho gaya, ab login karo ✅";
    //--stub
    //>>
  } catch (err) {
    msgEl.textContent = err.message;
  }
});

document.getElementById("login-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  msgEl.className = "error";
  msgEl.textContent = "";
  try {
    //<<TODO POST /api/login par {email, password} bhejo. Jo token mile use localStorage.setItem("token", ...) se save karo, phir loadMe()
    const data = await api("/api/login", "POST", { email: val("li-email"), password: val("li-password") });
    localStorage.setItem("token", data.token);
    await loadMe();
    //--stub
    //>>
  } catch (err) {
    msgEl.textContent = err.message;
  }
});

document.getElementById("logout-btn").addEventListener("click", () => {
  //<<TODO Token hatao: localStorage.removeItem("token"), phir showGuest()
  localStorage.removeItem("token");
  showGuest();
  //--stub
  //>>
});

loadMe();
'''

SIGNUP = {"name": "Ravi", "email": "ravi@example.com", "password": "secret123"}
LOGIN = {"email": "ravi@example.com", "password": "secret123"}
BEARER = {"Authorization": "Bearer {{token}}"}

LAB = {
    "id": "auth", "number": "06", "emoji": "🔐", "short": "Signup & Login", "title": "Signup + Login (Token)", "level": "Hard",
    "story": "🔑 Customer apna account banata hai, login karta hai aur uske baad site use pehchanti hai: **\"Namaste, Ravi\"**. Backend ek **token** deta hai, frontend use `localStorage` mein rakhta hai aur har request ke saath bhejta hai.",
    "tasks": [
        "Backend: `POST /api/signup` (409 duplicate, password hash, response mein password nahi)",
        "Backend: `POST /api/login` (401 galat, sahi par token) aur `current_user` (Bearer token padho)",
        "Frontend: signup aur login forms ko backend se jodo, token `localStorage` mein save karo",
        "Frontend: `GET /api/me` se naam dikhao, logout par token hatao",
    ],
    "manual": ["Signup karo, phir login karo: \"Namaste, <naam>\" dikhe", "Galat password par laal error dikhe", "Logout dabane par forms wapas aa jayein"],
    "hints": [
        "Password kabhi seedha save nahi karte: `hash_password(data.password)` use karo.",
        "Token banane ke liye `secrets.token_hex(16)`. Use `TOKENS[token] = email` mein rakho.",
        "Header ki value hoti hai `Bearer abc123`. `authorization[7:]` se `abc123` mil jata hai.",
        "Frontend ka `api()` helper token ko khud header mein laga deta hai (`localStorage` se padhke). Tumhe bas `setItem` karna hai.",
    ],
    "files": {"main.py": MAIN, "index.html": HTML, "app.js": JS},
    "backend_tests": [
        T("Signup → 201, password nahi", S("POST", "/api/signup", SIGNUP, status=201, json_equals={"name": "Ravi", "email": "ravi@example.com"})),
        T("Same email dobara → 409", S("POST", "/api/signup", SIGNUP, status=201), S("POST", "/api/signup", SIGNUP, status=409)),
        T("Chhota password → 422", S("POST", "/api/signup", {**SIGNUP, "password": "123"}, status=422)),
        T("Galat email → 422", S("POST", "/api/signup", {**SIGNUP, "email": "nope"}, status=422)),
        T("Login → token", S("POST", "/api/signup", SIGNUP, status=201), S("POST", "/api/login", LOGIN, has_keys=["token"])),
        T("Galat password → 401", S("POST", "/api/signup", SIGNUP, status=201), S("POST", "/api/login", {**LOGIN, "password": "galat123"}, status=401)),
        T("Unknown email → 401", S("POST", "/api/login", LOGIN, status=401)),
        T("Token se /api/me", S("POST", "/api/signup", SIGNUP, status=201), S("POST", "/api/login", LOGIN, save={"token": "token"}),
          S("GET", "/api/me", headers=BEARER, json_equals={"name": "Ravi", "email": "ravi@example.com"})),
        T("/api/me bina token → 401", S("GET", "/api/me", status=401)),
        T("/api/me galat token → 401", S("GET", "/api/me", headers={"Authorization": "Bearer galat"}, status=401)),
    ],
    "frontend_checks": [
        check("Signup → POST /api/signup", "app.js", r"api\(\s*[\"']/api/signup[\"']\s*,\s*[\"']POST[\"']"),
        check("Login → POST /api/login", "app.js", r"api\(\s*[\"']/api/login[\"']\s*,\s*[\"']POST[\"']"),
        check("Token localStorage mein save", "app.js", r"localStorage\.setItem\(\s*[\"']token[\"']"),
        check("GET /api/me se user", "app.js", r"api\(\s*[\"']/api/me[\"']"),
        check("Logout par token hata", "app.js", r"localStorage\.removeItem\(\s*[\"']token[\"']\s*\)\s*;\s*\n\s*showGuest"),
    ],
}
