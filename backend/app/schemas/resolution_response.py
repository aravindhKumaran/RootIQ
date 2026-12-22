
from datetime import datetime

from pydantic import BaseModel, ConfigDict


class ResolutionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    incident_id: int
    root_cause: str
    fix_applied: str
    verified: bool
    resolved_at: datetime | None
    created_at: datetime
