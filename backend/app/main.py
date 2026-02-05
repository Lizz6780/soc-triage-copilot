from fastapi import FastAPI, Depends
from fastapi.staticfiles import StaticFiles
from pathlib import Path

from app.ingest.router import router as ingest_router
from app.triage.router import router as triage_router
from app.correlate.router import router as correlate_router
from app.storage.memory import ALERT_STORE
from app.explain.router import router as explain_router
from app.incidents.router import router as incidents_router
from app.auth.router import router as auth_router
from app.auth.security import get_current_user
from app.storage.db import init_db
from app.auth.users import seed_users

app = FastAPI(title="SOC Triage Copilot")

@app.on_event("startup")
def startup():
    init_db()
    seed_users()

app.include_router(auth_router)
app.include_router(ingest_router, dependencies=[Depends(get_current_user)])
app.include_router(triage_router, dependencies=[Depends(get_current_user)])
app.include_router(correlate_router, dependencies=[Depends(get_current_user)])
app.include_router(explain_router, dependencies=[Depends(get_current_user)])
app.include_router(incidents_router, dependencies=[Depends(get_current_user)])

@correlate_router.get("/alerts")
def list_alerts():
    return ALERT_STORE

BASE_DIR = Path(__file__).resolve().parents[2]
FRONTEND_DIR = BASE_DIR / "frontend"
app.mount("/", StaticFiles(directory=str(FRONTEND_DIR), html=True), name="frontend")

