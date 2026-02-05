from pydantic import BaseModel
from datetime import datetime
from typing import Optional, Dict

class Alert(BaseModel):
    id: Optional[str] = None
    source: str
    timestamp: datetime
    host: str
    severity: str
    signature: str
    mitre_technique: Optional[str] = None
    raw: Dict
