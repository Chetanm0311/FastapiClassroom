"""Project 3 · Product reviews (Pydantic validation shown in the UI)."""
from .common import API_HELPER, MOUNT, S, T, check, page

MAIN = '''from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

app = FastAPI()


class ReviewIn(BaseModel):
    #<<TODO Rules lagao: name 2 se 30 akshar, rating 1 se 5 (int), comment 5 se 200 akshar
    name: str = Field(min_length=2, max_length=30)
    rating: int = Field(ge=1, le=5)
    comment: str = Field(min_length=5, max_length=200)
    #--stub
    name: str
    rating: int
    comment: str
    #>>


REVIEWS: list[dict] = []


@app.post("/api/reviews", status_code=201)
def add_review(data: ReviewIn):
    review = {"id": len(REVIEWS) + 1, **data.model_dump()}
    REVIEWS.append(review)
    return review


#<<TODO GET /api/reviews: sabse nayi review sabse pehle (list ko reverse karo)
@app.get("/api/reviews")
def list_reviews():
    return list(reversed(REVIEWS))
#--stub
@app.get("/api/reviews")
def list_reviews():
    return REVIEWS
#>>


#<<TODO GET /api/reviews/summary: {"count": kitni reviews, "average": ratings ka average (1 decimal), koi nahi to 0}
@app.get("/api/reviews/summary")
def summary():
    if not REVIEWS:
        return {"count": 0, "average": 0}
    average = sum(r["rating"] for r in REVIEWS) / len(REVIEWS)
    return {"count": len(REVIEWS), "average": round(average, 1)}
#--stub
@app.get("/api/reviews/summary")
def summary():
    return {"count": 0, "average": 0}
#>>


''' + MOUNT + "\n"

HTML = page("Reviews", '''  <main class="card">
    <h1>⭐ Wireless Mouse: Reviews</h1>
    <h3 id="summary" class="muted">Abhi koi review nahi</h3>
    <form id="review-form">
      <input id="name" placeholder="Aapka naam" autocomplete="off">
      <!--<<TODO Rating ke liye <select id="rating"> banao: options 5, 4, 3, 2, 1 (value number ho)-->
      <select id="rating">
        <option value="5">⭐⭐⭐⭐⭐ (5)</option>
        <option value="4">⭐⭐⭐⭐ (4)</option>
        <option value="3">⭐⭐⭐ (3)</option>
        <option value="2">⭐⭐ (2)</option>
        <option value="1">⭐ (1)</option>
      </select>
      <!-- --stub -->
      <!-- >> -->
      <textarea id="comment" rows="3" placeholder="Review likho (kam se kam 5 akshar)"></textarea>
      <button type="submit">Submit review</button>
    </form>
    <p id="error" class="error"></p>
    <ul id="reviews" class="clean" style="display:block"></ul>
  </main>''')

JS = API_HELPER + '''
const form = document.getElementById("review-form");
const errorEl = document.getElementById("error");
const listEl = document.getElementById("reviews");
const summaryEl = document.getElementById("summary");

function renderReviews(reviews) {
  listEl.innerHTML = "";
  for (const r of reviews) {
    const li = document.createElement("li");
    li.style.display = "block";
    li.innerHTML = `<b></b> <span class="badge">${"⭐".repeat(r.rating)}</span><br><span class="muted"></span>`;
    li.querySelector("b").textContent = r.name;
    li.querySelector(".muted").textContent = r.comment;
    listEl.appendChild(li);
  }
}

async function loadSummary() {
  //<<TODO GET /api/reviews/summary se data lao aur summaryEl mein "⭐ 4.3 (3 reviews)" jaisa text dikhao
  const s = await api("/api/reviews/summary");
  summaryEl.textContent = s.count ? `⭐ ${s.average} (${s.count} reviews)` : "Abhi koi review nahi";
  //--stub
  //>>
}

async function load() {
  renderReviews(await api("/api/reviews"));
  await loadSummary();
}

form.addEventListener("submit", async (e) => {
  e.preventDefault();
  errorEl.textContent = "";
  try {
    //<<TODO POST /api/reviews bhejo: {name, rating (Number() karke!), comment}. Phir form saaf karo aur load() chalao
    await api("/api/reviews", "POST", {
      name: document.getElementById("name").value,
      rating: Number(document.getElementById("rating").value),
      comment: document.getElementById("comment").value,
    });
    form.reset();
    await load();
    //--stub
    //>>
  } catch (err) {
    errorEl.textContent = err.message;
  }
});

load();
'''

LAB = {
    "id": "reviews", "number": "03", "emoji": "⭐", "short": "Product Reviews", "title": "Product Reviews + Validation", "level": "Easy",
    "story": "🛍️ Customer product par review likhna chahta hai. Galat input (chhota naam, rating 9, khaali comment) backend ko rokna hai, aur **error frontend mein dikhna** chahiye. Ye Pydantic ka asli use hai.",
    "tasks": [
        "Backend: `ReviewIn` mein rules (naam 2–30, rating 1–5, comment 5–200)",
        "Backend: reviews sabse nayi pehle; `/api/reviews/summary` mein count aur average",
        "Frontend: rating ka `<select>` banao, form submit par `POST` bhejo, galat input par error dikhao",
        "Frontend: summary line (`⭐ 4.3 (3 reviews)`) dikhao",
    ],
    "manual": ["Sahi review bhejne par list ke upar dikhe", "Chhota naam (1 akshar) bhejne par laal error aaye", "Summary mein average aur count update ho"],
    "hints": [
        "`Field(min_length=2, max_length=30)` text ke liye, `Field(ge=1, le=5)` number ke liye.",
        "Reverse: `list(reversed(REVIEWS))` ya `REVIEWS[::-1]`.",
        "Average: `sum(...) / len(REVIEWS)` aur `round(x, 1)`.",
        "`<select>` ki value hamesha text hoti hai, isliye JS mein `Number(...)` lagao, warna backend 422 dega ya galat type milega.",
    ],
    "files": {"main.py": MAIN, "index.html": HTML, "app.js": JS},
    "backend_tests": [
        T("Sahi review → 201", S("POST", "/api/reviews", {"name": "Ravi", "rating": 5, "comment": "Bahut badhiya mouse"}, status=201, json_subset={"id": 1, "name": "Ravi", "rating": 5})),
        T("Naam 1 akshar → 422", S("POST", "/api/reviews", {"name": "R", "rating": 5, "comment": "Bahut badhiya"}, status=422)),
        T("Rating 9 → 422", S("POST", "/api/reviews", {"name": "Ravi", "rating": 9, "comment": "Bahut badhiya"}, status=422)),
        T("Rating 0 → 422", S("POST", "/api/reviews", {"name": "Ravi", "rating": 0, "comment": "Bahut badhiya"}, status=422)),
        T("Comment bahut chhota → 422", S("POST", "/api/reviews", {"name": "Ravi", "rating": 4, "comment": "ok"}, status=422)),
        T("Sabse nayi review pehle", S("POST", "/api/reviews", {"name": "Ravi", "rating": 5, "comment": "Pehli review"}, status=201),
          S("POST", "/api/reviews", {"name": "Meena", "rating": 3, "comment": "Doosri review"}, status=201), S("GET", "/api/reviews", ids_ordered=[2, 1])),
        T("Summary khaali", S("GET", "/api/reviews/summary", json_equals={"count": 0, "average": 0})),
        T("Summary average (5,4,4 → 4.3)", S("POST", "/api/reviews", {"name": "Ravi", "rating": 5, "comment": "Pehli review"}, status=201),
          S("POST", "/api/reviews", {"name": "Meena", "rating": 4, "comment": "Doosri review"}, status=201),
          S("POST", "/api/reviews", {"name": "Sita", "rating": 4, "comment": "Teesri review"}, status=201),
          S("GET", "/api/reviews/summary", json_equals={"count": 3, "average": 4.3})),
    ],
    "frontend_checks": [
        check("Rating ke liye <select id=\"rating\"> hai", "index.html", r"<select[^>]*id=[\"']rating[\"']"),
        check("Rating select mein options hain", "index.html", r"<select[^>]*id=[\"']rating[\"'][^>]*>.*?<option"),
        check("Form submit → POST /api/reviews", "app.js", r"api\(\s*[\"']/api/reviews[\"']\s*,\s*[\"']POST[\"']"),
        check("Rating Number() mein badli", "app.js", r"Number\("),
        check("Summary: GET /api/reviews/summary", "app.js", r"api\(\s*[\"']/api/reviews/summary[\"']"),
    ],
}
