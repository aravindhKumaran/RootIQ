
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class IncidentSummary(BaseModel):
    title: str = Field(min_length=3, max_length=200)

    narrative: str = Field(
        min_length=20,
        description="Detailed explanation of what happened."
    )

    failure_stage: str

    impact_assessment: str


class ObservedFact(BaseModel):
    fact: str = Field(min_length=5)

    evidence_reference: str = Field(
        description="Evidence ID and field or location supporting this fact."
    )

    significance: str


class RootCauseHypothesis(BaseModel):
    title: str

    explanation: str = Field(min_length=20)

    supporting_evidence: list[str] = Field(default_factory=list)

    confidence: Literal["low", "medium", "high"]

    verification_steps: list[str] = Field(min_length=1)


class ResolutionAction(BaseModel):
    step: int = Field(ge=1)

    title: str

    instructions: list[str] = Field(min_length=1)

    expected_outcome: str

    risk: Literal["low", "medium", "high"]

    validation_steps: list[str] = Field(min_length=1)


class RecommendedResolution(BaseModel):
    narrative: str = Field(min_length=20)

    actions: list[ResolutionAction] = Field(min_length=1)


class ProposedCodeChange(BaseModel):
    file_path: str

    explanation: str

    proposed_change: str


class CodeAnalysis(BaseModel):
    status: Literal[
        "not_available",
        "analysis_only",
        "changes_proposed",
        "ready_for_review"
    ]

    affected_files: list[str] = Field(default_factory=list)

    proposed_changes: list[ProposedCodeChange] = Field(
        default_factory=list
    )



class InvestigationLimitations(BaseModel):
    available_information: list[str] = Field(default_factory=list)

    missing_information: list[str] = Field(default_factory=list)

    uncertainties: list[str] = Field(default_factory=list)


class InvestigationResult(BaseModel):
    model_config = ConfigDict(extra="forbid")

    incident_summary: IncidentSummary

    observed_facts: list[ObservedFact] = Field(min_length=1)

    root_cause_analysis: str = Field(min_length=20)

    possible_causes: list[RootCauseHypothesis] = Field(min_length=1)

    recommended_resolution: RecommendedResolution

    code_analysis: CodeAnalysis

    limitations: InvestigationLimitations
