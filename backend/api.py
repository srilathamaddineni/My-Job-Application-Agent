"""
FastAPI application entry point.

To add a new feature area, create backend/routers/<feature>.py
and register it here with app.include_router().

Run from project root:
    uvicorn backend.api:app --reload --port 8000
"""

from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles

from backend.routers import jobs

FRONTEND_DIR = Path(__file__).parent.parent / "frontend"

app = FastAPI(
    title="Job Application Agent",
    version="1.0.0",
    description="AI-powered job application automation",
)

# ── API routers ────────────────────────────────────────────────
# Register new feature routers here as the project grows.
app.include_router(jobs.router)


# ── Frontend ───────────────────────────────────────────────────
# Serve static assets (JS, CSS, images) when frontend grows.
# app.mount("/static", StaticFiles(directory=str(FRONTEND_DIR / "static")), name="static")

@app.get("/", response_class=HTMLResponse, include_in_schema=False)
def serve_index():
    return (FRONTEND_DIR / "index.html").read_text(encoding="utf-8")
