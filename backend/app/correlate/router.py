from fastapi import APIRouter
from app.storage.memory import ALERT_STORE
from app.correlate.engine import correlate_alert

router = APIRouter(prefix="/correlate", tags=["Correlation"])

@router.get("/alert/{alert_id}")
def correlate(alert_id: str):
    alert = next((a for a in ALERT_STORE if a.id == alert_id), None)
    if not alert:
        return {"error": "Alert not found"}

    result = correlate_alert(alert, ALERT_STORE)
    return {
        "alert_id": alert.id,
        **result
    }
