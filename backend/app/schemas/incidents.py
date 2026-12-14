from enum import Enum 
from pydantic import BaseModel, Field

class IncidentSeverity(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class IncidentCreate(BaseModel):
    title: str = Field(min_length=3, max_length=200)
    description: str | None = Field(default=None, max_length=2000)
    severity: IncidentSeverity
    

class IncidentResponse(BaseModel):
    id: int
    title: str
    description: str | None
    severity: IncidentSeverity
    status: str