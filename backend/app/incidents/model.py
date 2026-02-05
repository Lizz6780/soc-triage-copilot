from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime

class Incident(BaseModel):
    id: str
    title: str
    severity: str
    status: str = "NEW"
    alert_ids: List[str]
    created_at: datetime
    analyst: Optional[str] = None
    notes: List[str] = Field(default_factory=list)
    resolution: Optional[str] = None

class IncidentCreate(BaseModel):
    title: str
    severity: str
    alert_ids: List[str]

class StatusUpdate(BaseModel):
    status: str

class NoteUpdate(BaseModel):
    note: str

class CloseIncident(BaseModel):
    resolution: str

