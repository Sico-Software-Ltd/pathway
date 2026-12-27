from fastapi import FastAPI
from fastapi.responses import HTMLResponse

from course_coach.db import connect

app = FastAPI(title="Course Coach")


@app.get("/", response_class=HTMLResponse)
def home() -> str:
    return "<h1>Course Coach</h1><p>Hello. Missions live in data/missions.json.</p>"


@app.get("/health")
def health() -> dict:
    with connect() as conn:
        n = conn.execute("SELECT COUNT(*) FROM llm_usage").fetchone()[0]
    return {"ok": True, "llm_calls_logged": n}
