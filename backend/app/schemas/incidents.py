from datetime import datetime
from enum import Enum

from pydantic import BaseModel, ConfigDict, Field


class IncidentSeverity(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"
    
    
class IncidentStatus(str, Enum):
    OPEN = "open"
    INVESTIGATING = "investigating"
    UNDER_REVIEW = "under_review"
    RESOLVED = "resolved"
    CLOSED = "closed"


class IncidentCreate(BaseModel):
    job_run_id: int
    title: str = Field(min_length=3, max_length=200)
    description: str | None = Field(default=None, max_length=2000)
    severity: IncidentSeverity


class IncidentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    job_run_id: int
    title: str
    description: str | None
    severity: IncidentSeverity
    status: str
    created_at: datetime
    updated_at: datetime
    
    
class IncidentUpdate(BaseModel):
    status: IncidentStatus