from fastapi import APIRouter
from app.storage.memory import ALERT_STORE
from app.triage.engine import triage_alert
from app.correlate.engine import correlate_alert
from app.explain.engine import generate_explanation

router = APIRouter(prefix="/explain", tags=["Explain"])

@router.get("/alert/{alert_id}")
def explain(alert_id: str):
    alert = next((a for a in ALERT_STORE if a.id == alert_id), None)
    if not alert:
        return {"error": "Alert not found"}

    recent_similar = sum(
        1 for a in ALERT_STORE if a.signature == alert.signature
    )

    triage = triage_alert(alert, recent_similar)
    correlation = correlate_alert(alert, ALERT_STORE)

    explanation = generate_explanation(alert, triage, correlation)

    return {
        "alert_id": alert.id,
        "priority": triage["priority"],
        "confidence": triage["confidence"],
        "explanation": explanation
    }
