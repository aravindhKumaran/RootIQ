
from datetime import datetime
from enum import Enum
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class RunStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    SUCCESS = "success"
    FAILED = "failed"
    CANCELLED = "cancelled"
    TIMED_OUT = "timed_out"


class JobRunCreate(BaseModel):
    external_run_id: str = Field(min_length=1, max_length=150)
    run_status: RunStatus = RunStatus.PENDING
    started_at: datetime | None = None
    ended_at: datetime | None = None
    error_message: str | None = None
    run_url: str | None = Field(default=None, max_length=1000)
    raw_event: dict[str, Any]


class JobRunResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    job_id: int
    external_run_id: str
    run_status: RunStatus
    started_at: datetime | None
    ended_at: datetime | None
    error_message: str | None
    run_url: str | None
    raw_event: dict[str, Any]
    created_at: datetime



class JobRunUpdate(BaseModel):
    run_status: RunStatus
    ended_at: datetime | None = None
    error_message: str | None = None
    run_url: str | None = Field(default=None, max_length=1000)