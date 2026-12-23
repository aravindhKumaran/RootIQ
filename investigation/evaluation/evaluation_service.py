
"""
RootIQ Investigation Evaluation Service.

Coordinates scoring, issue detection results,
response validation, and database persistence.
"""

from sqlalchemy.orm import Session

from backend.app.models.incident import Incident
from backend.app.models.investigation import Investigation
from backend.app.models.investigation_evaluation import (
    InvestigationEvaluation,
)
from backend.app.schemas.evaluation import EvaluationRequest
from backend.app.schemas.evaluation_result import EvaluationResult

from investigation.evaluation.evaluation_result import (
    build_evaluation_result,
)

from investigation.services.investigation_input_service import (
    get_investigation_input,
)

from investigation.evaluation.evidence_reference_validator import (
    validate_finding_evidence_references,
)

from investigation.evaluation.llm_evaluator import (
    evaluate_with_gemini,
)


def _build_evaluation_response(
    result_data: dict,
    evaluation_record: InvestigationEvaluation,
    investigation: Investigation,
) -> EvaluationResult:
    """
    Build a validated evaluation response using persisted metadata.
    """

    result_data["evaluation_id"] = evaluation_record.id
    result_data["investigation_id"] = investigation.id
    result_data["incident_id"] = investigation.incident_id
    result_data["evaluation_type"] = evaluation_record.evaluation_type
    result_data["evaluated_at"] = evaluation_record.evaluated_at

    return EvaluationResult.model_validate(result_data)


def evaluate_investigation(
    evaluation_request: EvaluationRequest,
    db: Session,
) -> EvaluationResult:
    """
    Evaluate a completed investigation using manually
    assigned dimension scores and issue codes.

    The evaluation result is persisted in the database.
    """

    investigation = db.get(
        Investigation,
        evaluation_request.investigation_id,
    )

    if investigation is None:
        raise ValueError(
            f"Investigation {evaluation_request.investigation_id} not found."
        )

    if investigation.investigation_status != "completed":
        raise ValueError(
            "Only completed investigations can be evaluated."
        )

    if investigation.result is None:
        raise ValueError(
            "Investigation has no result to evaluate."
        )

    investigation_input = get_investigation_input(
        db=db,
        incident_id=investigation.incident_id,
    )

    available_evidence = {
        item.evidence_id: item.payload
        for item in investigation_input.evidence
    }

    findings = investigation.result.get("findings", [])

    evidence_validation = validate_finding_evidence_references(
        findings=findings,
        available_evidence=available_evidence,
    )

    issue_codes = list(evaluation_request.issue_codes)

    if (
        evidence_validation["has_invalid_references"]
        and "INVALID_EVIDENCE_REFERENCE" not in issue_codes
    ):
        issue_codes.append("INVALID_EVIDENCE_REFERENCE")

    dimension_scores = (
        evaluation_request.dimension_scores.model_dump()
    )

    result_data = build_evaluation_result(
        dimension_scores=dimension_scores,
        issue_codes=issue_codes,
    )

    evaluation_record = InvestigationEvaluation(
        investigation_id=investigation.id,
        evaluation_type="manual",
        rubric_version=result_data["rubric_version"],
        issue_catalog_version=result_data["issue_catalog_version"],
        dimension_scores=result_data["dimension_scores"],
        total_score=result_data["total_score"],
        maximum_score=result_data["maximum_score"],
        percentage=result_data["percentage"],
        detected_issues=result_data["detected_issues"],
        has_critical_issues=result_data["has_critical_issues"],
        evaluation_status=result_data["evaluation_status"],
    )

    try:
        db.add(evaluation_record)
        db.commit()
        db.refresh(evaluation_record)

    except Exception:
        db.rollback()
        raise

    return _build_evaluation_response(
        result_data=result_data,
        evaluation_record=evaluation_record,
        investigation=investigation,
    )


def evaluate_investigation_automatically(
    investigation_id: int,
    db: Session,
) -> EvaluationResult:
    """
    Automatically evaluate a completed investigation using Gemini
    and persist the resulting evaluation.
    """

    investigation = db.get(
        Investigation,
        investigation_id,
    )

    if investigation is None:
        raise ValueError(
            f"Investigation {investigation_id} not found."
        )

    if investigation.investigation_status != "completed":
        raise ValueError(
            "Only completed investigations can be evaluated."
        )

    if investigation.result is None:
        raise ValueError(
            "Investigation has no result to evaluate."
        )

    investigation_input = get_investigation_input(
        db=db,
        incident_id=investigation.incident_id,
    )

    available_evidence = {
        item.evidence_id: item.payload
        for item in investigation_input.evidence
    }

    automatic_response = evaluate_with_gemini(
        investigation_result=investigation.result,
        available_evidence=available_evidence,
    )

    findings = investigation.result.get("findings", [])

    evidence_validation = validate_finding_evidence_references(
        findings=findings,
        available_evidence=available_evidence,
    )

    issue_codes = list(automatic_response.issue_codes)

    if (
        evidence_validation["has_invalid_references"]
        and "INVALID_EVIDENCE_REFERENCE" not in issue_codes
    ):
        issue_codes.append("INVALID_EVIDENCE_REFERENCE")

    result_data = build_evaluation_result(
        dimension_scores=automatic_response.dimension_scores,
        issue_codes=issue_codes,
    )

    evaluation_record = InvestigationEvaluation(
        investigation_id=investigation.id,
        evaluation_type="automated",
        rubric_version=result_data["rubric_version"],
        issue_catalog_version=result_data["issue_catalog_version"],
        dimension_scores=result_data["dimension_scores"],
        total_score=result_data["total_score"],
        maximum_score=result_data["maximum_score"],
        percentage=result_data["percentage"],
        detected_issues=result_data["detected_issues"],
        has_critical_issues=result_data["has_critical_issues"],
        evaluation_status=result_data["evaluation_status"],
    )

    try:
        db.add(evaluation_record)
        db.commit()
        db.refresh(evaluation_record)

    except Exception:
        db.rollback()
        raise

    incident = db.get(
        Incident,
        investigation.incident_id,
    )

    if incident is not None:
        incident.status = "under_review"

        try:
            db.commit()
        except Exception:
            db.rollback()
            raise

    return _build_evaluation_response(
        result_data=result_data,
        evaluation_record=evaluation_record,
        investigation=investigation,
    )
