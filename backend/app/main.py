from __future__ import annotations

import json
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.db import init_db, session_scope
from app.models import Exercise
from app.routers import auth, exercises, templates, sessions, metrics

app = FastAPI(title="Workout Builder API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def on_startup() -> None:
    init_db()
    seed_path = Path(__file__).parent / "seed_exercises.json"
    if seed_path.exists():
        with session_scope() as session:
            has_any = session.query(Exercise).first() is not None
            if not has_any:
                data = json.loads(seed_path.read_text())
                for e in data:
                    session.add(Exercise(**e))


app.include_router(auth.router)
app.include_router(exercises.router)
app.include_router(templates.router)
app.include_router(sessions.router)
app.include_router(metrics.router)


@app.get("/")
def root():
    return {"status": "ok"}