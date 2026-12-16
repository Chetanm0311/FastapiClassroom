"""Project 7 · Notes app with SQLite (create, edit, delete, persistent)."""
from .common import API_HELPER, MOUNT, S, T, check, page

MAIN = '''from fastapi import Depends, FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import String, Text, create_engine, select
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column, sessionmaker

engine = create_engine("sqlite:///./notes.db", connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine, autoflush=False)


class Base(DeclarativeBase):
    pass


class NoteDB(Base):
    __tablename__ = "notes"

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(80))
    body: Mapped[str] = mapped_column(Text, default="")


Base.metadata.create_all(engine)


class NoteIn(BaseModel):
    title: str = Field(min_length=1, max_length=80)
    body: str = Field(default="", max_length=500)


class NoteOut(NoteIn):
    model_config = ConfigDict(from_attributes=True)
    id: int


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


app = FastAPI()


#<<TODO GET /api/notes: sabse nayi note pehle: select(NoteDB).order_by(NoteDB.id.desc())
@app.get("/api/notes", response_model=list[NoteOut])
def list_notes(db: Session = Depends(get_db)):
    return db.scalars(select(NoteDB).order_by(NoteDB.id.desc())).all()
#--stub
@app.get("/api/notes", response_model=list[NoteOut])
def list_notes(db: Session = Depends(get_db)):
    return db.scalars(select(NoteDB)).all()
#>>


#<<TODO POST /api/notes: NoteDB(**data.model_dump()) banao, db.add → commit → refresh, 201 ke saath wapas do
@app.post("/api/notes", response_model=NoteOut, status_code=201)
def create_note(data: NoteIn, db: Session = Depends(get_db)):
    note = NoteDB(**data.model_dump())
    db.add(note)
    db.commit()
    db.refresh(note)
    return note
#--stub
@app.post("/api/notes", response_model=NoteOut, status_code=201)
def create_note(data: NoteIn, db: Session = Depends(get_db)):
    pass
#>>


#<<TODO PUT /api/notes/{note_id}: db.get se note lo (na mile to 404), title aur body badlo, commit + refresh, note wapas do
@app.put("/api/notes/{note_id}", response_model=NoteOut)
def edit_note(note_id: int, data: NoteIn, db: Session = Depends(get_db)):
    note = db.get(NoteDB, note_id)
    if note is None:
        raise HTTPException(status_code=404, detail="Note nahi mili")
    note.title = data.title
    note.body = data.body
    db.commit()
    db.refresh(note)
    return note
#--stub
@app.put("/api/notes/{note_id}", response_model=NoteOut)
def edit_note(note_id: int, data: NoteIn, db: Session = Depends(get_db)):
    pass
#>>


@app.delete("/api/notes/{note_id}", status_code=204)
def delete_note(note_id: int, db: Session = Depends(get_db)):
    note = db.get(NoteDB, note_id)
    if note is None:
        raise HTTPException(status_code=404, detail="Note nahi mili")
    db.delete(note)
    db.commit()


''' + MOUNT + "\n"

HTML = page("Notes", '''  <main class="card">
    <h1>📒 Seller Notes</h1>
    <form id="note-form">
      <input id="title" placeholder="Title" autocomplete="off">
      <textarea id="body" rows="3" placeholder="Note likho..."></textarea>
      <button type="submit">Save note</button>
    </form>
    <p id="error" class="error"></p>
    <div id="notes"></div>
  </main>''')

JS = API_HELPER + '''
const form = document.getElementById("note-form");
const titleEl = document.getElementById("title");
const bodyEl = document.getElementById("body");
const notesEl = document.getElementById("notes");
const errorEl = document.getElementById("error");

function render(notes) {
  notesEl.innerHTML = "";
  for (const n of notes) {
    const div = document.createElement("div");
    div.className = "item";
    div.style.marginBottom = "10px";
    div.innerHTML = `<b></b><p class="muted" style="white-space:pre-wrap"></p>
      <button class="small ghost" data-edit="${n.id}">✏️ Edit</button>
      <button class="small danger" data-delete="${n.id}">🗑️</button>`;
    div.querySelector("b").textContent = n.title;
    div.querySelector("p").textContent = n.body;
    div.dataset.title = n.title;
    div.dataset.body = n.body;
    notesEl.appendChild(div);
  }
}

async function load() {
  render(await api("/api/notes"));
}

form.addEventListener("submit", async (e) => {
  e.preventDefault();
  errorEl.textContent = "";
  try {
    //<<TODO POST /api/notes par {title, body} bhejo, form.reset() karo aur load() chalao
    await api("/api/notes", "POST", { title: titleEl.value, body: bodyEl.value });
    form.reset();
    await load();
    //--stub
    //>>
  } catch (err) {
    errorEl.textContent = err.message;
  }
});

notesEl.addEventListener("click", async (e) => {
  const editId = e.target.dataset.edit;
  const deleteId = e.target.dataset.delete;
  errorEl.textContent = "";
  try {
    if (editId) {
      const card = e.target.closest(".item");
      const title = prompt("Naya title:", card.dataset.title);
      if (title === null) return;
      const body = prompt("Nayi note:", card.dataset.body);
      if (body === null) return;
      //<<TODO PUT /api/notes/<editId> par {title, body} bhejo, phir load()
      await api(`/api/notes/${editId}`, "PUT", { title, body });
      await load();
      //--stub
      //>>
    }
    if (deleteId) {
      //<<TODO DELETE /api/notes/<deleteId> bhejo, phir load()
      await api(`/api/notes/${deleteId}`, "DELETE");
      await load();
      //--stub
      //>>
    }
  } catch (err) {
    errorEl.textContent = err.message;
  }
});

load();
'''

LAB = {
    "id": "notes", "number": "07", "emoji": "📒", "short": "Notes (Database)", "title": "Notes App with Database", "level": "Medium",
    "story": "🗄️ Seller ko notes chahiye jo **server restart ke baad bhi na jayein**. Is baar data Python list mein nahi, SQLite database mein hoga. Edit bhi karna hai!",
    "tasks": [
        "Backend: `GET` (nayi note pehle), `POST` (db mein save), `PUT` (edit) SQLAlchemy se",
        "Frontend: form se note save karo, ✏️ se edit karo (`PUT`), 🗑️ se delete karo",
    ],
    "manual": ["Note save karte hi list ke upar dikhe", "Edit karne par title/text badal jaye", "Delete karne par note hat jaye"],
    "hints": [
        "`order_by(NoteDB.id.desc())`: `desc()` ulta order deta hai, yani nayi note pehle.",
        "Save ka pattern hamesha: `db.add(obj)`, `db.commit()`, `db.refresh(obj)`, `return obj`.",
        "Edit: `db.get(NoteDB, note_id)` se row lo, attributes badlo, `db.commit()`.",
        "Frontend edit mein `prompt()` browser ka chhota input box hai, uska jawab `title` aur `body` mein aata hai.",
    ],
    "files": {"main.py": MAIN, "index.html": HTML, "app.js": JS},
    "backend_tests": [
        T("Khaali list", S("GET", "/api/notes", json_equals=[])),
        T("POST → 201 + id 1", S("POST", "/api/notes", {"title": "Packing", "body": "Kal 10 box"}, status=201, json_equals={"id": 1, "title": "Packing", "body": "Kal 10 box"})),
        T("Khaali title → 422", S("POST", "/api/notes", {"title": ""}, status=422)),
        T("Nayi note pehle", S("POST", "/api/notes", {"title": "A"}, status=201), S("POST", "/api/notes", {"title": "B"}, status=201), S("GET", "/api/notes", ids_ordered=[2, 1])),
        T("PUT edit", S("POST", "/api/notes", {"title": "A", "body": "x"}, status=201), S("PUT", "/api/notes/1", {"title": "A2", "body": "y"}, json_equals={"id": 1, "title": "A2", "body": "y"}),
          S("GET", "/api/notes", json_equals=[{"id": 1, "title": "A2", "body": "y"}])),
        T("PUT /99 → 404", S("PUT", "/api/notes/99", {"title": "A"}, status=404)),
        T("DELETE → 204", S("POST", "/api/notes", {"title": "A"}, status=201), S("DELETE", "/api/notes/1", status=204, empty_body=True), S("GET", "/api/notes", json_equals=[])),
    ],
    "frontend_checks": [
        check("Save → POST /api/notes", "app.js", r"api\(\s*[\"']/api/notes[\"']\s*,\s*[\"']POST[\"']"),
        check("Edit → PUT /api/notes/<id>", "app.js", r"/api/notes/\$\{[^}]+\}[`\"']\s*,\s*[\"']PUT[\"']"),
        check("Delete → DELETE /api/notes/<id>", "app.js", r"/api/notes/\$\{[^}]+\}[`\"']\s*,\s*[\"']DELETE[\"']"),
    ],
}
