# 00 · Opening the Café (Setup)

## 📖 Story
Chotu has rented a shop. Before any chai is served, we need a stove (Python), a kettle (a virtual environment) and ingredients (FastAPI).

## 🎬 Animation
![Setup journey](animation.svg)

## 🔁 Flow
```mermaid
flowchart TD
    A[Install Python 3.10+] --> B[Create virtual env]
    B --> C[Activate it]
    C --> D[pip install -r requirements.txt]
    D --> E[Run uvicorn]
    E --> F[Open /docs 🎉]
```

## 🛠️ Steps (macOS / Linux)
```bash
python3 --version                 # need 3.10 or newer
python3 -m venv .venv             # make your own private kitchen
source .venv/bin/activate         # step inside it
pip install -r requirements.txt   # buy ingredients
```
Windows: `.venv\Scripts\activate`

## 🧩 Words you will hear
| Word | Funny meaning | Real meaning |
|------|---------------|--------------|
| FastAPI | The waiter | Python web framework for building APIs |
| Uvicorn | The shop's front door | Server that runs your FastAPI app |
| Endpoint | A menu item | URL + HTTP method, e.g. `GET /drinks` |
| JSON | The order slip format | Text format for data: `{"name": "Chai"}` |

## ✅ Check
`fastapi --version` or `python -c "import fastapi; print(fastapi.__version__)"` prints a version number.

## 🎯 Quiz
1. Why use a virtual environment? *(Answer: keeps each project's packages separate.)*
