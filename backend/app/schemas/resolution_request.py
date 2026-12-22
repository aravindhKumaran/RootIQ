
from pydantic import BaseModel, ConfigDict, Field


class ResolutionRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    incident_id: int = Field(gt=0)
    investigation_id: int = Field(gt=0)
    root_cause: str = Field(min_length=5)
    fix_applied: str = Field(min_length=5)
