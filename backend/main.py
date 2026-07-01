"""FastAPI main entry — serves API + static frontend."""

import os
from pathlib import Path
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
import uvicorn

from backend import database as db
from backend.routes import contacts, reminders, import_export, settings
from backend.scheduler import start_scheduler

app = FastAPI(title="Birthday Reminder", version="2.0.0")

# ─── API Routes ────────────────────────────────────────
app.include_router(contacts.router)
app.include_router(reminders.router)
app.include_router(import_export.router)
app.include_router(settings.router)


@app.on_event("startup")
async def startup():
    await db.init_db()
    start_scheduler()
    print("[app] Birthday Reminder started")


@app.on_event("shutdown")
async def shutdown():
    print("[app] Birthday Reminder stopped")


# ─── Static Frontend ───────────────────────────────────
FRONTEND_DIR = Path(__file__).parent.parent / "frontend"
app.mount("/css", StaticFiles(directory=str(FRONTEND_DIR / "css")), name="css")
app.mount("/js", StaticFiles(directory=str(FRONTEND_DIR / "js")), name="js")

@app.get("/")
async def index():
    return FileResponse(str(FRONTEND_DIR / "index.html"))

@app.get("/manifest.json")
async def manifest():
    return FileResponse(str(FRONTEND_DIR / "manifest.json"), media_type="application/json")

@app.get("/sw.js")
async def service_worker():
    return FileResponse(str(FRONTEND_DIR / "sw.js"), media_type="application/javascript")

@app.get("/{page}.html")
async def serve_page(page: str):
    f = FRONTEND_DIR / f"{page}.html"
    if f.exists():
        return FileResponse(str(f))
    return {"error": "Page not found"}, 404


if __name__ == "__main__":
    host = os.getenv("APP_HOST", "0.0.0.0")
    port = int(os.getenv("APP_PORT", "8000"))
    uvicorn.run("backend.main:app", host=host, port=port, reload=False)