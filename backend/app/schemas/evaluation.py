
"""
RootIQ Evaluation Schemas.

Defines the input structure for investigation evaluation.
"""

from pydantic import BaseModel, ConfigDict, Field


class EvaluationDimensionScores(BaseModel):
    """
    Scores assigned to the six evaluation dimensions.
    Each dimension must have an integer score between 0 and 3.
    """

    model_config = ConfigDict(extra="forbid")

    evidence_traceability: int = Field(ge=0, le=3, strict=True)
    technical_accuracy: int = Field(ge=0, le=3, strict=True)
    evidence_consistency: int = Field(ge=0, le=3, strict=True)
    impact_accuracy: int = Field(ge=0, le=3, strict=True)
    resolution_quality: int = Field(ge=0, le=3, strict=True)
    uncertainty_handling: int = Field(ge=0, le=3, strict=True)


class EvaluationRequest(BaseModel):
    """
    Input required to evaluate an existing investigation.
    """

    model_config = ConfigDict(extra="forbid")

    investigation_id: int = Field(gt=0)

    dimension_scores: EvaluationDimensionScores

    issue_codes: list[str] = Field(default_factory=list)
