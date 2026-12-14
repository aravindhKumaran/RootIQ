
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class JobCreate(BaseModel):
    source_platform: str = Field(min_length=2, max_length=50)
    external_job_id: str = Field(min_length=1, max_length=150)
    job_name: str = Field(min_length=2, max_length=200)
    environment: str | None = Field(default=None, max_length=50)


class JobResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    source_platform: str
    external_job_id: str
    job_name: str
    environment: str | None
    is_active: bool
    created_at: datetime
    updated_at: datetime


class JobUpdate(BaseModel):
    is_active: bool