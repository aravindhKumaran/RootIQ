
"""
RootIQ Evaluation Result Schemas.

Defines the validated output structure
of an investigation quality evaluation.
"""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class DetectedIssue(BaseModel):
    """
    Represents one quality issue detected during evaluation.
    """

    model_config = ConfigDict(extra="forbid")

    code: str
    name: str
    dimension: str
    severity: Literal["critical", "high", "medium", "low"]
    description: str


class EvaluationResult(BaseModel):
    """
    Complete investigation evaluation result.
    """

    model_config = ConfigDict(extra="forbid")

    evaluation_id: int = Field(gt=0)
    investigation_id: int = Field(gt=0)
    incident_id: int = Field(gt=0)

    evaluation_type: Literal[
        "manual",
        "automated",
        "human",
    ]

    evaluated_at: datetime

    rubric_version: str
    issue_catalog_version: str

    dimension_scores: dict[str, int]

    total_score: int = Field(ge=0, le=18)
    maximum_score: int = Field(ge=1, le=18)
    percentage: float = Field(ge=0, le=100)

    detected_issues: list[DetectedIssue] = Field(
        default_factory=list
    )

    has_critical_issues: bool

    evaluation_status: Literal[
        "completed",
        "requires_review",
    ]
