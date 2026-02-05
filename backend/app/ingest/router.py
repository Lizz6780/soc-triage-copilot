from fastapi import APIRouter
from app.models.alert import Alert
from app.storage.memory import ALERT_STORE
import uuid

router = APIRouter(prefix="/ingest", tags=["Ingest"])

@router.post("/alert")
def ingest_alert(alert: Alert):
    alert.id = str(uuid.uuid4())
    ALERT_STORE.append(alert)
    return {
        "status": "ingested",
        "alert_id": alert.id
    }

@router.get("/alerts")
def list_alerts():
    return ALERT_STORE