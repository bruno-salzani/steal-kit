from pydantic import BaseModel, Field
from typing import Dict, Any, Optional
from datetime import datetime

class Alert(BaseModel):
    agent_id: str = Field(..., example="unique-agent-identifier-123")
    timestamp_utc: str = Field(default_factory=lambda: datetime.utcnow().isoformat())
    hostname: str
    username: str
    event_type: str  # Ex: "Network.Connection.Suspicious", "FileSystem.Access.Sensitive"
    severity: str    # "LOW", "MEDIUM", "HIGH", "CRITICAL"
    details: Dict[str, Any]
    module_name: str
    is_behavioral_anomaly: bool = False

class Registration(BaseModel):
    agent_id: str
    hostname: str
    os_version: str
    ip_address: str
