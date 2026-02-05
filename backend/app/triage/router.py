from fastapi import APIRouter
from app.storage.memory import ALERT_STORE
from app.triage.engine import triage_alert

router = APIRouter(prefix="/triage", tags=["Triage"])

@router.get("/alert/{alert_id}")
def triage(alert_id: str):
    alert = next((a for a in ALERT_STORE if a.id == alert_id), None)
    if not alert:
        return {"error": "Alert not found"}

    recent_similar = sum(
        1 for a in ALERT_STORE
        if a.signature == alert.signature
    )

    result = triage_alert(alert, recent_similar)

    return {
        "alert_id": alert.id,
        "priority": result["priority"],
        "confidence": result["confidence"],
        "score": result["score"],
        "reasons": result["reasons"]
    }
