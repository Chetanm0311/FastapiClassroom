# 🎓 FastAPI Cheatsheet

| I want to... | Code |
|---|---|
| Create app | `app = FastAPI()` |
| Run | `uvicorn main:app --reload` |
| Read data | `@app.get("/items")` |
| Path param | `@app.get("/items/{id}")` + `def f(id: int)` |
| Query param | `def f(limit: int = 10)` |
| Create | `@app.post("/items", status_code=201)` |
| Replace | `@app.put("/items/{id}")` |
| Partial update | `@app.patch("/items/{id}")` + `model_dump(exclude_unset=True)` |
| Delete | `@app.delete("/items/{id}", status_code=204)` |
| JSON body | `def f(item: ItemIn)` (Pydantic model) |
| Validate | `Field(gt=0, min_length=2)` |
| Hide fields | `response_model=ItemOut` |
| Error | `raise HTTPException(status_code=404, detail="...")` |
| Reuse logic | `Depends(func)` |
| Header | `x_key: str = Header()` |
| DB session | `db: Session = Depends(get_db)` |
| Docs | `/docs` and `/redoc` |

## 🪜 Where next?
Authentication (JWT) · Async DB · Alembic migrations · Background tasks · Testing with `TestClient` · Deployment (Docker)
