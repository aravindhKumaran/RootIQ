
from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class IncidentContext(BaseModel):
    id: int
    title: str
    description: str | None = None
    severity: str
    status: str


class JobContext(BaseModel):
    id: int
    job_name: str
    source_platform: str
    environment: str | None = None
    metadata: dict[str, Any] | None = None


class JobRunContext(BaseModel):
    id: int
    external_run_id: str
    run_status: str
    started_at: datetime | None = None
    ended_at: datetime | None = None
    error_message: str | None = None
    run_url: str | None = None


class EvidenceClassification(BaseModel):
    status: str
    category: str | None = None
    type: str | None = None
    rule: str | None = None
    classifier_version: str


class EvidenceContext(BaseModel):
    evidence_id: int
    log_artifact_id: int
    schema_version: str

    classification: EvidenceClassification

    payload: dict[str, Any]


class InvestigationInput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    incident: IncidentContext
    job: JobContext
    job_run: JobRunContext

    evidence: list[EvidenceContext] = Field(min_length=1)
