
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class HumanReviewRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    incident_id: int = Field(gt=0)
    investigation_id: int = Field(gt=0)

    reviewer_identifier: str = Field(min_length=1, max_length=150)

    decision: Literal[
        "accepted",
        "rejected",
        "needs_changes",
    ]

    feedback: str | None = None
