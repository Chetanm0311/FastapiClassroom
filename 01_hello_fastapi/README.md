# 01 · The First Customer Says "Chai!"

## 📖 Story
The first customer walks in and shouts "CHAI!". Our app must answer. That one shout and one reply is your first **endpoint**.

## 🎬 Animation
### 😄 Funny scene
![Pehla customer](story-scene.svg)

### 🔁 Request ka safar
![Request flow](animation.svg)

### 🧑‍🍳 Code line by line
![Code walkthrough](code-walkthrough.svg)

## 👨‍🏫 Code 3 stage mein banao
Seekhne wale ke saath **type karo**, copy-paste nahi.

### Stage 1 · Sabse chhota API
```python
from fastapi import FastAPI

app = FastAPI()

@app.get("/")
def read_root():
    return {"message": "Welcome to Chai Café ☕"}
```
🗣️ Bolo: *"`app` hamari dukaan hai. `@app.get("/")` bahar ka board hai: koi `/` par aaye to neeche wala cook kaam kare. `return` ki dict thali hai, JSON ban jayegi."*

### Stage 2 · Server chalao
```bash
cd 01_hello_fastapi
uvicorn main:app --reload
```
🧪 Browser mein kholo: `http://127.0.0.1:8000/` aur `http://127.0.0.1:8000/docs`
🗣️ Bolo: *"`main:app` = file `main.py` ka `app`. `--reload` = save karte hi dukaan khud restart."*

### Stage 3 · Doosra board lagao
```python
@app.get("/about")
def about():
    return {"name": "Chai Café", "open": "7am - 10pm", "owner": "Chotu"}
```
🧪 Save karo aur `http://127.0.0.1:8000/about` kholo. Server dobara chalane ki zaroorat nahi padi 😎

### 😅 Aam galtiyan
| Error | Matlab | Fix |
|---|---|---|
| `Error loading ASGI app` | Galat folder se chalaya | `cd 01_hello_fastapi` karo |
| `Not Found` | URL galat | `/` ya `/about` try karo |
| Badlaav nahi dikha | File save nahi hui | `Cmd+S` dabao |

## 🔁 Flow
```mermaid
sequenceDiagram
    Customer->>FastAPI: GET /
    FastAPI->>FastAPI: runs function read_root()
    FastAPI-->>Customer: {"message": "Welcome to Chai Café ☕"}
```

## 💻 Code (`main.py`)
```python
from fastapi import FastAPI

app = FastAPI(title="Chai Café")

@app.get("/")
def read_root():
    return {"message": "Welcome to Chai Café ☕"}
```
Anatomy:
- `app = FastAPI()` creates the café.
- `@app.get("/")` is a **decorator**: "when someone sends GET to `/`, call the function below".
- Returned dict becomes **JSON** automatically.

## ▶️ Run
```bash
cd 01_hello_fastapi
uvicorn main:app --reload
```
`main:app` = file `main.py`, variable `app`. `--reload` restarts on save.

Then open:
- http://127.0.0.1:8000/ → your JSON
- http://127.0.0.1:8000/docs → **free interactive docs** (Swagger UI)
- http://127.0.0.1:8000/redoc → another docs style

## ✍️ Practice: khud likho (e-commerce)
Classroom (`http://127.0.0.1:9000`) mein is module ka **✍️ Exercise** tab kholo. Theme: DesiKart (online store) ke pehle routes. Editor mein code likho, **▶ Run tests** dabao, ✅/❌ dekho.

| Level | Kaam | Concept |
|---|---|---|
| 1 | `GET /` par welcome message | pehla route |
| 2 | `/about` page | dict return karna |
| 3 | `/deals` list aur `/health` | list return karna, kai routes |

Atak jao to 💡 Hint, aakhir mein 👀 Solution. Neeche **🔍 Try** box mein apne code ko kisi bhi request se chala sakte ho.

## 🧪 Try it
1. Change the message and save. Refresh the browser.
2. Add `@app.get("/about")` that returns the café's opening hours.
3. Add a `def` vs `async def` version. Both work. Use `def` for now.

## 🎯 Quiz
1. What does `--reload` do? 
2. What URL gives you the free docs?
