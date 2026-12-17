# ☕ FastAPI with Chai: A Fun Course for Newbies

Welcome to **Chai Café**, a tiny café with a big problem: the owner, Chotu, writes orders on sticky notes and loses them. You will build him a proper API, one module at a time.

Every module has: a **story**, a **flow diagram**, **runnable code**, a **try-it** section and a **mini quiz**.

## 🗺️ The Learning Path

```mermaid
flowchart LR
    A[00 Setup] --> B[01 Hello FastAPI]
    B --> C[02 GET: reading data]
    C --> D[03 POST / PUT / DELETE]
    D --> E[04 Pydantic]
    E --> F[05 Database]
    F --> G[06 Dependencies & Errors]
    G --> H[07 Mini Project]
    H --> I[🎓 Cheatsheet]
```

| # | Module | You will learn | Story |
|---|--------|----------------|-------|
| 00 | `00_setup` | Python env, install, run server | Opening the café shop |
| 01 | `01_hello_fastapi` | First endpoint, auto docs | The first customer says "Chai!" |
| 02 | `02_get_requests` | GET, path and query params | Customers ask "What's on the menu?" |
| 03 | `03_post_put_delete` | POST, PUT, PATCH, DELETE | Taking, changing and cancelling orders |
| 04 | `04_pydantic` | Models, validation, response models | The strict security guard |
| 05 | `05_database` | SQLite + SQLAlchemy | Chotu gets a real notebook |
| 06 | `06_dependencies_errors` | `Depends`, HTTPException, status codes | The grumpy manager |
| 07 | `07_mini_project` | Full Chai Café API | Grand opening |

## 🧠 The Big Picture (what is an API?)

```mermaid
sequenceDiagram
    participant C as Client (browser/app)
    participant F as FastAPI (waiter)
    participant D as Database (kitchen fridge)
    C->>F: GET /drinks  (customer asks for the menu)
    F->>D: SELECT * FROM drinks
    D-->>F: rows
    F-->>C: JSON list of drinks
```

> An API is a **waiter**. You (client) never walk into the kitchen. You tell the waiter what you want, and they bring it back.

## 🚀 How to use this course

1. Do the modules **in order**. Each builds on the last.
2. Read the lesson `README.md`, then open `main.py` in the same folder.
3. Run it, open `http://127.0.0.1:8000/docs`, and click around.
4. Break things on purpose. Errors are the best teacher.

```bash
pip install -r requirements.txt
cd 01_hello_fastapi
uvicorn main:app --reload
```

## 🖥️ Classroom: padhane ka frontend

Ek hi screen se padhao: lesson, code aur live API tester.

```bash
pip install -r requirements.txt
cd classroom
uvicorn app:app --port 9000
```
Browser mein kholo: **http://127.0.0.1:9000**

| Tab | Kya milta hai |
|---|---|
| 📖 Lesson | Module ka README: animations, diagrams, code stages |
| 💻 Code | Us module ki `.py` files, copy button ke saath |
| 🧪 Playground | **▶ Start server** dabao, phir preset buttons se GET/POST/PUT/DELETE bhejo aur response dekho |
| ✍️ Exercise | (Module 01 se 07) E-commerce exercises: student editor mein khud route likhta hai (30 levels), tests turant batate hain pass hua ya nahi. Hints, solution aur `Try` box bhi |

- `←` `→` keys se module badlo. `A+` / `A−` se text bada karo (projector ke liye).
- Playground ka server khaali port par chalta hai (8001 se shuru). Module badalte waqt **▶ Start server** dobara dabao.
- ⚠️ Exercise tab student ka code **tumhare computer par chalata hai** (15 second ke timeout ke saath). Classroom ko sirf apne laptop par chalao, network par expose mat karo (`--host` mat do).
- Code colors aur Mermaid diagrams ke liye internet chahiye. Bina internet ke bhi baaki sab chalta hai.

## 🧩 Micro Projects: frontend + backend dono tumhare haath mein

Classroom ke sidebar mein **🧩 Micro Projects** (12 chhote full-stack projects). Har project mein 3 files edit hoti hain: `main.py` (FastAPI), `index.html` aur `app.js`. **▶ Run & Preview** dabao to tumhara app saamne chalta hai, **✅ Check** se auto-tests chalte hain (backend tests + frontend checks), aur preview mein khud click karke dekhne ki checklist bhi hai.

| # | Project | Level | Kya seekhoge |
|---|---|---|---|
| 01 | ❤️ Like Button | Easy | `GET`/`POST`/`DELETE` + `fetch` |
| 02 | ✅ Todo List | Easy | Poora CRUD UI ke saath |
| 03 | ⭐ Product Reviews | Easy | Pydantic validation, error UI mein dikhana |
| 04 | 🔍 Catalogue Search | Medium | Query params, filter, sort, `URLSearchParams` |
| 05 | 🛒 Shopping Cart | Medium | Cart logic, total, qty badhana/ghatana |
| 06 | 🔐 Signup & Login | Hard | Password hash, token, `Authorization` header, `localStorage` |
| 07 | 📒 Notes (Database) | Medium | SQLite + SQLAlchemy, edit/delete |
| 08 | 🗳️ Live Poll | Medium | Percentage bars |
| 09 | 📦 Order Tracker | Medium | Status workflow, 409 rules |
| 10 | 🧾 Checkout Bill | Hard | Coupon, delivery fee, nested request |
| 11 | 📋 Admin Table | Hard | Pagination + sorting |
| 12 | 📊 Sales Dashboard | Hard | Aggregation, KPI cards, bars |

Starter code mein `🎯 TODO` likhe hain: wahi tumhe poore karne hain. Atak jao to 💡 Hint, aakhir mein 👀 Solution.

- Preview ka server khaali port par chalta hai (8101 se shuru). Har **Run** par server dobara start hota hai, to memory ka data saaf ho jata hai.
- Ye projects bhi student ka code tumhare laptop par chalate hain. Classroom ko sirf apne laptop par chalao.

## 📚 RAG aur 🔌 MCP tracks

Classroom ke upar 3 tabs hain: **⚡ FastAPI | 📚 RAG | 🔌 MCP**. Teeno mein same style: lesson + animations, ▶ Demo, ✍️ Exercise (function likho, tests chalte hain) aur Micro Projects.

| Track | Folder | Modules | Labs |
|---|---|---|---|
| ⚡ FastAPI | `00_setup` … `07_mini_project` | 8 | 12 |
| 📚 RAG | `tracks/rag/rag_00 … rag_07` | 8 (chunking, embeddings, vector search, quality, generation, API, Ollama) | 6 |
| 🔌 MCP | `tracks/mcp/mcp_00 … mcp_08` | 9 (protocol, tools, resources, prompts, hosts, security, agent) | 7 (Inspector se tools call karo) |

**Bina internet / bina Ollama ke bhi sab chalta hai.** RAG mein ek chhota offline toolkit (`tracks/rag/minirag.py`, hash embeddings + fake LLM) hai, aur exercises/tests hamesha isi offline mode mein chalte hain.

**Real mode (optional): local Ollama**

```bash
ollama pull llama3.2          # chat + tool calling
ollama pull nomic-embed-text  # real embeddings
```
Classroom ke header mein Ollama pill dikhata hai ki ready hai ya nahi. Ready ho to RAG chatbot lab mein engine select kar sakte ho, aur MCP labs mein agent box se `llama3.2` tools khud call karta hai. Chhota model kabhi galat jawab ya galat arguments deta hai. Wo bhi lesson ka hissa hai.

Notes:
- MCP ke liye official SDK `mcp` v2 use hota hai (`from mcp.server import MCPServer`). Purana `FastMCP` naam badal gaya hai.
- Track folder `tracks/mcp/` hai, root par `mcp/` nahi, warna wo PyPI package `mcp` ko shadow kar deta.
- Tests: `python classroom/tests/verify_exercises.py` aur `python classroom/tests/verify_labs.py` (repo root se).

## 🧑‍🏫 Teaching tips

- Spend ~30–45 min per module: 10 min story, 15 min live coding, 10 min "try it" exercises.
- Always open `/docs` (Swagger UI). Students see results instantly, which keeps them motivated.
- Ask the quiz questions out loud before revealing answers.

Happy brewing! ☕
