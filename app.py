import os
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from db import connect

app = FastAPI(title="Sandboxed Signal Agent")
@app.get("/")
def home():
    return FileResponse("static/index.html")

@app.get("/api/runs")
def runs():
    with connect() as c:
        return [dict(r) for r in c.execute("SELECT * FROM runs ORDER BY id DESC")]

@app.post("/api/run")
def run():
    if os.getenv("ALLOW_RUN") != "1":
        raise HTTPException(403, "This demo is view-only")
    from agent import research   # imported here so the live site does not need C++
    research()
    return {"ok": True}