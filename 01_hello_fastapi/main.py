from fastapi import FastAPI

app = FastAPI(title="Chai Café", description="Module 01: our very first API")


@app.get("/")
def read_root():
    return {"message": "Welcome to Chai Café ☕"}


@app.get("/about")
def about():
    return {"name": "Chai Café", "open": "7am - 10pm", "owner": "Chotu"}
