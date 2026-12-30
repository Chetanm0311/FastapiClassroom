# 00 · Opening the Café (Setup)

## 🎯 What you will learn
- Check that a suitable version of Python is installed.
- Create and activate a **virtual environment** for the course.
- Install FastAPI and the other packages with `pip`.
- Run a server with Uvicorn and open the interactive `/docs` page.

## 📖 Story
Chotu has rented a small shop and the Chai Café is about to open. Before the first cup of chai is served, three things must be in place: a stove (Python), a private kitchen where nothing mixes with other shops (a virtual environment) and the ingredients (FastAPI and its helpers). Every later module continues from this shop, so it is worth setting it up properly once.

## 🎬 Animation: the setup journey
![Setup journey](animation.svg)

## 👨‍🏫 Setting up in four stages
Run the commands from the repository root, the folder that contains `requirements.txt`.

### Stage 1 · Check Python
```bash
python3 --version
```
**Explain:** FastAPI needs Python 3.10 or newer. The course code uses the `str | None` type syntax, which older versions do not support.

**Try it:** if the version is older than 3.10, install a newer Python from `python.org` and run the command again.

### Stage 2 · Create a virtual environment
```bash
python3 -m venv .venv
```
**Explain:** a virtual environment is Chotu's private kitchen. Packages installed inside it do not affect other projects, and other projects cannot break this one.

**Try it:** look at the new `.venv` folder. It holds its own copy of Python and `pip`.

### Stage 3 · Activate it and install the packages
```bash
source .venv/bin/activate
pip install -r requirements.txt
```
On Windows, activate with `.venv\Scripts\activate`.

**Explain:** activation tells your terminal to use the Python from `.venv`. `requirements.txt` is the shopping list, and `pip install -r` buys everything on it in one step.

**Try it:** the terminal prompt now starts with `(.venv)`. If it does not, the environment is not active.

### Stage 4 · Run your first server
```bash
cd 01_hello_fastapi
uvicorn main:app --reload
```
**Explain:** `uvicorn` is the front door of the shop. `main:app` means "the object named `app` in the file `main.py`". `--reload` restarts the server whenever you save a file.

**Try it:** open `http://127.0.0.1:8000/docs`. When the interactive page appears, the café is open 🎉

## 🧠 Key takeaways
| Concept | How to remember it |
|---|---|
| Python 3.10+ | The stove of the café 🔥 |
| Virtual environment | Chotu's private kitchen 🍳 |
| `pip install -r requirements.txt` | Buying all ingredients from one list 🛒 |
| Uvicorn | The front door of the shop 🚪 |
| `/docs` | The menu board where you can try every dish 🪧 |

## 🔁 Setup flow
```mermaid
flowchart TD
    A[Install Python 3.10+] --> B[Create virtual environment]
    B --> C[Activate it]
    C --> D[pip install -r requirements.txt]
    D --> E[Run uvicorn]
    E --> F[Open /docs 🎉]
```

## 🧩 Words you will hear
| Word | Everyday picture | Technical meaning |
|---|---|---|
| FastAPI | The waiter | A Python web framework for building APIs |
| Uvicorn | The front door of the shop | The server that runs your FastAPI app |
| Endpoint | One item on the menu | A URL plus an HTTP method, for example `GET /drinks` |
| JSON | The order slip | A text format for data: `{"name": "Chai"}` |

## ✅ Check
Either command prints a version number when the installation worked:
```bash
fastapi --version
python -c "import fastapi; print(fastapi.__version__)"
```

## 🧪 Try it yourself
1. Deactivate the environment with `deactivate`, then activate it again.
2. Run `pip list` inside and outside the environment and compare the output.
3. Start the server from a different module folder, for example `02_get_requests`, and open its `/docs`.

## 🎯 Quiz
1. Why use a virtual environment? *(it keeps each project's packages separate)*
2. What does `main:app` mean in the `uvicorn` command? *(the `app` object inside `main.py`)*
3. What does `--reload` do? *(restarts the server when you save a file)*
