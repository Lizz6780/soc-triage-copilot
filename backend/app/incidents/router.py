from fastapi import APIRouter, Depends
from datetime import datetime
import uuid

from app.incidents.model import Incident, IncidentCreate, StatusUpdate, NoteUpdate, CloseIncident
from app.incidents.service import INCIDENT_STORE
from app.storage.memory import ALERT_STORE
from app.auth.security import require_role

router = APIRouter(prefix="/incidents", tags=["Incidents"])


@router.post("/create", dependencies=[Depends(require_role(["Tier-2", "Lead"]))])
def create_incident(payload: IncidentCreate):
    for aid in payload.alert_ids:
        if not any(a.id == aid for a in ALERT_STORE):
            return {"error": f"Alert {aid} not found"}

    incident = Incident(
        id=str(uuid.uuid4()),
        title=payload.title,
        severity=payload.severity,
        alert_ids=payload.alert_ids,
        created_at=datetime.utcnow()
    )

    INCIDENT_STORE.append(incident)
    return incident


@router.get("/")
def list_incidents():
    return INCIDENT_STORE


@router.patch("/{incident_id}/status", dependencies=[Depends(require_role(["Tier-2", "Lead"]))])
def update_status(incident_id: str, payload: StatusUpdate):
    incident = next((i for i in INCIDENT_STORE if i.id == incident_id), None)
    if not incident:
        return {"error": "Incident not found"}

    incident.status = payload.status
    return incident


@router.post("/{incident_id}/note")
def add_note(incident_id: str, payload: NoteUpdate):
    incident = next((i for i in INCIDENT_STORE if i.id == incident_id), None)
    if not incident:
        return {"error": "Incident not found"}

    incident.notes.append(payload.note)
    return incident


@router.post("/{incident_id}/close", dependencies=[Depends(require_role(["Lead"]))])
def close_incident(incident_id: str, payload: CloseIncident):
    incident = next((i for i in INCIDENT_STORE if i.id == incident_id), None)
    if not incident:
        return {"error": "Incident not found"}

    incident.status = "CLOSED"
    incident.resolution = payload.resolution
    return incident

