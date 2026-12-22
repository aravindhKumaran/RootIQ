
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


def evaluate_investigation(
    evaluation_request: EvaluationRequest,
    db: Session,
) -> EvaluationResult:
    """
    Evaluate a completed investigation using manually
    assigned dimension scores and issue codes.

    The evaluation result is persisted in the database.
    Automatic investigation assessment will be implemented later.
    """

    # 1. Retrieve the investigation being evaluated.
    investigation = db.get(
        Investigation,
        evaluation_request.investigation_id,
    )

    if investigation is None:
        raise ValueError(
            f"Investigation {evaluation_request.investigation_id} not found."
        )

    # 2. Only completed investigations can be evaluated.
    if investigation.investigation_status != "completed":
        raise ValueError(
            "Only completed investigations can be evaluated."
        )

    if investigation.result is None:
        raise ValueError(
            "Investigation has no result to evaluate."
        )

    # 3. Retrieve the evidence originally associated
    # with the incident.
    investigation_input = get_investigation_input(
        db=db,
        incident_id=investigation.incident_id,
    )

    available_evidence = {
        item.evidence_id: item.payload
        for item in investigation_input.evidence
    }

    # 4. Validate evidence references in LLM findings.
    findings = investigation.result.get("findings", [])

    evidence_validation = validate_finding_evidence_references(
        findings=findings,
        available_evidence=available_evidence,
    )

    # Automatically flag invalid evidence references.
    issue_codes = list(evaluation_request.issue_codes)

    if (
        evidence_validation["has_invalid_references"]
        and "INVALID_EVIDENCE_REFERENCE" not in issue_codes
    ):
        issue_codes.append("INVALID_EVIDENCE_REFERENCE")
        
        
    # 3. Extract dimension scores.
    dimension_scores = (
        evaluation_request.dimension_scores.model_dump()
    )

    # 4. Calculate the evaluation.
    result_data = build_evaluation_result(
        dimension_scores=dimension_scores,
        issue_codes=issue_codes,
    )

    # 5. Create the database evaluation record.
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

    # 6. Persist the evaluation and retrieve its generated ID.
    try:
        db.add(evaluation_record)
        db.commit()
        db.refresh(evaluation_record)

    except Exception:
        db.rollback()
        raise

    # 7. Build the final API response using database identifiers.
    result_data["evaluation_id"] = evaluation_record.id
    result_data["investigation_id"] = investigation.id

    result = EvaluationResult.model_validate(result_data)

    return result


def evaluate_investigation_automatically(
    investigation_id: int,
    db: Session,
) -> EvaluationResult:
    """
    Automatically evaluate a completed investigation using Gemini
    and persist the resulting evaluation.
    """

    # 1. Retrieve the investigation.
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

    # 2. Retrieve the original investigation evidence.
    investigation_input = get_investigation_input(
        db=db,
        incident_id=investigation.incident_id,
    )

    available_evidence = {
        item.evidence_id: item.payload
        for item in investigation_input.evidence
    }

    # 3. Ask Gemini to evaluate the investigation.
    automatic_response = evaluate_with_gemini(
        investigation_result=investigation.result,
        available_evidence=available_evidence,
    )

    # 4. Validate evidence references independently.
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

    # 5. Calculate scores and construct detected issues.
    result_data = build_evaluation_result(
        dimension_scores=automatic_response.dimension_scores,
        issue_codes=issue_codes,
    )

    # 6. Persist the automated evaluation.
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

    # 7. Move the incident to under_review after evaluation persistence.
    incident = db.get(Incident, investigation.incident_id)

    if incident is not None:
        incident.status = "under_review"

        try:
            db.commit()
        except Exception:
            db.rollback()
            raise
        
    # 7. Construct the API response.
    result_data["evaluation_id"] = evaluation_record.id
    result_data["investigation_id"] = investigation.id

    return EvaluationResult.model_validate(result_data)
