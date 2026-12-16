"""Project 2 · Todo list (full CRUD with a UI)."""
from .common import API_HELPER, MOUNT, S, T, check, page

MAIN = '''from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

app = FastAPI()


class TodoIn(BaseModel):
    title: str = Field(min_length=1, max_length=80)


TODOS: dict[int, dict] = {}
next_id = 1


@app.get("/api/todos")
def list_todos():
    return list(TODOS.values())


#<<TODO POST /api/todos: todo banao {"id", "title", "done": False}, TODOS mein rakho, 201 ke saath wapas do
@app.post("/api/todos", status_code=201)
def add_todo(data: TodoIn):
    global next_id
    todo = {"id": next_id, "title": data.title, "done": False}
    TODOS[next_id] = todo
    next_id += 1
    return todo
#--stub
@app.post("/api/todos", status_code=201)
def add_todo(data: TodoIn):
    pass
#>>


#<<TODO PATCH /api/todos/{todo_id}/toggle: done ko ulta karo (na mile to 404)
@app.patch("/api/todos/{todo_id}/toggle")
def toggle_todo(todo_id: int):
    todo = TODOS.get(todo_id)
    if todo is None:
        raise HTTPException(status_code=404, detail="Todo nahi mila")
    todo["done"] = not todo["done"]
    return todo
#--stub
@app.patch("/api/todos/{todo_id}/toggle")
def toggle_todo(todo_id: int):
    pass
#>>


#<<TODO DELETE /api/todos/{todo_id}: hatao, 204 do (na mile to 404)
@app.delete("/api/todos/{todo_id}", status_code=204)
def delete_todo(todo_id: int):
    if TODOS.pop(todo_id, None) is None:
        raise HTTPException(status_code=404, detail="Todo nahi mila")
#--stub
@app.delete("/api/todos/{todo_id}", status_code=204)
def delete_todo(todo_id: int):
    pass
#>>


''' + MOUNT + "\n"

HTML = page("Todo List", '''  <main class="card">
    <h1>✅ Mere kaam</h1>
    <form id="todo-form" class="row">
      <input id="todo-input" placeholder="Naya kaam likho..." autocomplete="off">
      <button type="submit" style="flex:0">Add</button>
    </form>
    <p id="error" class="error"></p>
    <ul id="todo-list" class="clean"></ul>
  </main>''')

JS = API_HELPER + '''
const list = document.getElementById("todo-list");
const form = document.getElementById("todo-form");
const input = document.getElementById("todo-input");
const errorEl = document.getElementById("error");

function render(todos) {
  list.innerHTML = "";
  for (const t of todos) {
    const li = document.createElement("li");
    li.innerHTML = `<label><input type="checkbox" data-toggle="${t.id}" ${t.done ? "checked" : ""}><span class="${t.done ? "done" : ""}"></span></label>
      <button class="small danger" data-delete="${t.id}">🗑️</button>`;
    li.querySelector("span").textContent = t.title;
    list.appendChild(li);
  }
}

async function load() {
  //<<TODO GET /api/todos se list lao aur render() karo
  render(await api("/api/todos"));
  //--stub
  //>>
}

form.addEventListener("submit", async (e) => {
  e.preventDefault();
  errorEl.textContent = "";
  try {
    //<<TODO POST /api/todos par {title: input.value} bhejo, input khaali karo, phir load() chalao
    await api("/api/todos", "POST", { title: input.value });
    input.value = "";
    await load();
    //--stub
    //>>
  } catch (err) {
    errorEl.textContent = err.message;
  }
});

list.addEventListener("click", async (e) => {
  const toggleId = e.target.dataset.toggle;
  const deleteId = e.target.dataset.delete;
  if (!toggleId && !deleteId) return;
  //<<TODO toggleId ho to PATCH /api/todos/<id>/toggle, deleteId ho to DELETE /api/todos/<id>; phir load()
  if (toggleId) await api(`/api/todos/${toggleId}/toggle`, "PATCH");
  if (deleteId) await api(`/api/todos/${deleteId}`, "DELETE");
  await load();
  //--stub
  //>>
});

load();
'''

LAB = {
    "id": "todo", "number": "02", "emoji": "✅", "short": "Todo List", "title": "Todo List (CRUD)", "level": "Easy",
    "story": "📝 Seller ko apne daily kaam (packing, invoice, call) likhne ke liye ek chhota todo app chahiye: add, tick, delete. Ye CRUD ka poora flow hai, database ki jagah memory mein.",
    "tasks": [
        "Backend: `POST` (201), `PATCH .../toggle` aur `DELETE` (204) routes, na milne par 404",
        "Frontend: list load karo (`GET`), form submit par `POST`, checkbox par `PATCH`, 🗑️ par `DELETE`",
        "Khaali title par error message form ke neeche dikhna chahiye (backend ka 422)",
    ],
    "manual": ["Naya kaam add karte hi list mein dikhe", "Checkbox dabane par kaam par line kat jaye", "🗑️ dabane par kaam hat jaye", "Khaali title bhejne par laal error dikhe"],
    "hints": [
        "Backend POST: `global next_id` likho, dict banao, `TODOS[next_id] = todo`, `next_id += 1`, `return todo`.",
        "Toggle: `todo[\"done\"] = not todo[\"done\"]`. Pehle `TODOS.get(todo_id)` se dhundo.",
        "Delete: `TODOS.pop(todo_id, None)` hata bhi deta hai aur na mile to `None` deta hai.",
        "Frontend: har action ke baad `await load()` chalao taaki list taaza ho.",
    ],
    "files": {"main.py": MAIN, "index.html": HTML, "app.js": JS},
    "backend_tests": [
        T("POST → 201 + id 1", S("POST", "/api/todos", {"title": "Invoice banao"}, status=201, json_equals={"id": 1, "title": "Invoice banao", "done": False})),
        T("Khaali title → 422", S("POST", "/api/todos", {"title": ""}, status=422)),
        T("GET list mein dono", S("POST", "/api/todos", {"title": "A"}, status=201), S("POST", "/api/todos", {"title": "B"}, status=201), S("GET", "/api/todos", ids=[1, 2])),
        T("Toggle → done true, phir false", S("POST", "/api/todos", {"title": "A"}, status=201),
          S("PATCH", "/api/todos/1/toggle", json_subset={"done": True}), S("PATCH", "/api/todos/1/toggle", json_subset={"done": False})),
        T("Toggle /99 → 404", S("PATCH", "/api/todos/99/toggle", status=404)),
        T("DELETE → 204 aur list se gayab", S("POST", "/api/todos", {"title": "A"}, status=201), S("DELETE", "/api/todos/1", status=204, empty_body=True), S("GET", "/api/todos", json_equals=[])),
        T("DELETE /99 → 404", S("DELETE", "/api/todos/99", status=404)),
    ],
    "frontend_checks": [
        check("List load: GET /api/todos", "app.js", r"api\(\s*[\"']/api/todos[\"']\s*\)"),
        check("Form submit → POST", "app.js", r"api\(\s*[\"']/api/todos[\"']\s*,\s*[\"']POST[\"']"),
        check("Checkbox → PATCH .../toggle", "app.js", r"/api/todos/\$\{[^}]+\}/toggle[`\"']\s*,\s*[\"']PATCH[\"']"),
        check("Delete → DELETE", "app.js", r"/api/todos/\$\{[^}]+\}[`\"']\s*,\s*[\"']DELETE[\"']"),
    ],
}
