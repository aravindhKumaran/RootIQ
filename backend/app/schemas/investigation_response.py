
from datetime import datetime

from pydantic import BaseModel, ConfigDict


from typing import Any


class InvestigationResponse(BaseModel):

    model_config = ConfigDict(from_attributes=True)

    id: int
    incident_id: int

    model_provider: str
    model_name: str

    investigation_status: str
    prompt_version: str | None

    result: dict[str, Any] | None
    error_message: str | None

    started_at: datetime | None
    completed_at: datetime | None
    created_at: datetime
