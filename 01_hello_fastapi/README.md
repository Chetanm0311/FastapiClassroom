# 01 · The First Customer Says "Chai!" (Hello FastAPI)

## 🎯 What you will learn
- Create a FastAPI application and your first **endpoint**.
- Start the development server with `uvicorn`.
- Add a second route and see the server reload automatically.
- Open the free interactive documentation at `/docs`.

## 📖 Story
Chotu has just opened the Chai Café. The first customer walks in and calls out, "Chai!". The café must answer. That single call and a single reply is your first **endpoint**.

In the modules that follow, Chotu's café grows from this one greeting into a full ordering system.

## 🎬 Animation 1: The story scene
![The first customer](story-scene.svg)

## 🎬 Animation 2: The journey of a request
![Request flow](animation.svg)

## 🎬 Animation 3: The code, line by line
![Code walkthrough](code-walkthrough.svg)

## 👨‍🏫 Building the app in three stages
Type each stage together with the learners. Do not copy and paste.

### Stage 1 · The smallest API
```python
from fastapi import FastAPI

app = FastAPI()


@app.get("/")
def read_root():
    return {"message": "Welcome to Chai Café ☕"}
```
**Explain:** `app` is the café. `@app.get("/")` is the signboard outside: when a client sends a `GET` request to `/`, FastAPI runs the function below it. The returned `dict` is the plate being served, and FastAPI converts it to JSON.

### Stage 2 · Start the server
```bash
cd 01_hello_fastapi
uvicorn main:app --reload
```
**Explain:** `main:app` means "the `app` object in the file `main.py`". `--reload` restarts the server automatically whenever you save.

**Try it:** open `http://127.0.0.1:8000/` and `http://127.0.0.1:8000/docs` in the browser.

### Stage 3 · Add a second route
```python
@app.get("/about")
def about():
    return {"name": "Chai Café", "open": "7am - 10pm", "owner": "Chotu"}
```
**Explain:** every route is one decorator plus one function. FastAPI keeps them all in the same `app`.

**Try it:** save the file and open `http://127.0.0.1:8000/about`. You did not have to restart the server. 😎

> The complete, runnable version is in `main.py`. It also gives the app a `title` and `description`, which appear in `/docs`.

### 😅 Common mistakes
| Error | Meaning | Fix |
|---|---|---|
| `Error loading ASGI app` | The server was started from the wrong folder | Run `cd 01_hello_fastapi` first |
| `Not Found` | The URL is wrong | Try `/` or `/about` |
| No change visible | The file was not saved | Press `Cmd+S` (or `Ctrl+S`) |

## 🧠 Key takeaways
| Concept | How to remember it |
|---|---|
| `app = FastAPI()` | The café itself ☕ |
| `@app.get("/")` | The signboard outside the shop 🪧 |
| Function below the decorator | The cook who handles the order 👨‍🍳 |
| Returned `dict` | The plate served; FastAPI turns it into JSON 🍽️ |
| `--reload` | The café reopens by itself after every change |
| `/docs` | Free interactive documentation (Swagger UI) |

## 🔁 Request flow
```mermaid
sequenceDiagram
    participant Customer
    participant FastAPI
    Customer->>FastAPI: GET /
    FastAPI->>FastAPI: runs read_root()
    FastAPI-->>Customer: {"message": "Welcome to Chai Café ☕"}
```

## ▶️ Run it
```bash
cd 01_hello_fastapi
uvicorn main:app --reload
```
Then open:
- `http://127.0.0.1:8000/` for your JSON response.
- `http://127.0.0.1:8000/docs` for the interactive documentation (Swagger UI).
- `http://127.0.0.1:8000/redoc` for the same documentation in another style.

## ✍️ Practice: write it yourself (e-commerce)
Open the **✍️ Exercise** tab of this module in the Classroom (`http://127.0.0.1:9000`). The theme is DesiKart, an online store, and you write its first routes. Write the code in the editor, press **▶ Run tests**, and read the ✅/❌ results.

| Level | Task | Concept |
|---|---|---|
| 1 | A welcome message on `GET /` | Your first route |
| 2 | An `/about` page | Returning a dict |
| 3 | A `/deals` list and `/health` | Returning a list, several routes |

Use 💡 Hint when stuck and 👀 Solution as the last step. In the **🔍 Try** box below the editor you can send any request to your own code.

## 🧪 Try it yourself
1. Change the message and save. Refresh the browser.
2. Change the `/about` route so it also returns the café's closing day.
3. Write one route with `def` and another with `async def`. Both work. Use `def` for now.

## 🎯 Quiz
1. What does `--reload` do? *(it restarts the server automatically when you save)*
2. Which URL gives you the free documentation? *(`/docs`)*
3. What does FastAPI do with the `dict` your function returns? *(it converts it to JSON)*
