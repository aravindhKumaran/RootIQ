
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

class HumanReviewResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    incident_id: int
    investigation_id: int
    reviewer_identifier: str
    decision: Literal[
        "accepted",
        "rejected",
        "needs_changes",
    ]
    feedback: str | None
    reviewed_at: datetime
