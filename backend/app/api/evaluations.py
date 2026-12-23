
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from backend.app.database.dependency import get_db

from backend.app.models.investigation import Investigation
from backend.app.models.investigation_evaluation import (
    InvestigationEvaluation,
)

from backend.app.schemas.evaluation import EvaluationRequest
from backend.app.schemas.evaluation_result import EvaluationResult

from investigation.evaluation.evaluation_service import (
    evaluate_investigation,
    evaluate_investigation_automatically,
)


router = APIRouter(
    prefix="/evaluations",
    tags=["Evaluations"],
)


def _serialize_evaluation(
    evaluation: InvestigationEvaluation,
    incident_id: int,
) -> EvaluationResult:
    """
    Convert a persisted evaluation into the API response schema.
    """

    return EvaluationResult.model_validate({
        "evaluation_id": evaluation.id,
        "investigation_id": evaluation.investigation_id,
        "incident_id": incident_id,
        "evaluation_type": evaluation.evaluation_type,
        "evaluated_at": evaluation.evaluated_at,
        "rubric_version": evaluation.rubric_version,
        "issue_catalog_version": evaluation.issue_catalog_version,
        "dimension_scores": evaluation.dimension_scores,
        "total_score": evaluation.total_score,
        "maximum_score": evaluation.maximum_score,
        "percentage": evaluation.percentage,
        "detected_issues": evaluation.detected_issues,
        "has_critical_issues": evaluation.has_critical_issues,
        "evaluation_status": evaluation.evaluation_status,
    })


@router.post("/", response_model=EvaluationResult)
def create_evaluation(
    evaluation_request: EvaluationRequest,
    db: Session = Depends(get_db),
):
    try:
        return evaluate_investigation(
            evaluation_request=evaluation_request,
            db=db,
        )

    except ValueError as exc:
        raise HTTPException(
            status_code=404,
            detail=str(exc),
        ) from exc


@router.post(
    "/automatic/{investigation_id}",
    response_model=EvaluationResult,
)
def create_automatic_evaluation(
    investigation_id: int,
    db: Session = Depends(get_db),
):
    try:
        return evaluate_investigation_automatically(
            investigation_id=investigation_id,
            db=db,
        )

    except ValueError as exc:
        raise HTTPException(
            status_code=404,
            detail=str(exc),
        ) from exc


@router.get(
    "/",
    response_model=list[EvaluationResult],
)
def get_all_evaluations(
    limit: int = Query(default=100, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
):
    """
    Retrieve all persisted evaluations, newest first.
    """

    records = (
        db.query(
            InvestigationEvaluation,
            Investigation.incident_id,
        )
        .join(
            Investigation,
            Investigation.id == InvestigationEvaluation.investigation_id,
        )
        .order_by(
            InvestigationEvaluation.evaluated_at.desc(),
            InvestigationEvaluation.id.desc(),
        )
        .offset(offset)
        .limit(limit)
        .all()
    )

    return [
        _serialize_evaluation(evaluation, incident_id)
        for evaluation, incident_id in records
    ]


@router.get(
    "/investigation/{investigation_id}",
    response_model=list[EvaluationResult],
)
def get_investigation_evaluations(
    investigation_id: int,
    db: Session = Depends(get_db),
):
    investigation = db.get(
        Investigation,
        investigation_id,
    )

    if investigation is None:
        raise HTTPException(
            status_code=404,
            detail="Investigation not found",
        )

    evaluations = (
        db.query(InvestigationEvaluation)
        .filter(
            InvestigationEvaluation.investigation_id == investigation_id
        )
        .order_by(
            InvestigationEvaluation.evaluated_at.desc(),
            InvestigationEvaluation.id.desc(),
        )
        .all()
    )

    return [
        _serialize_evaluation(
            evaluation,
            investigation.incident_id,
        )
        for evaluation in evaluations
    ]


@router.get(
    "/{evaluation_id}",
    response_model=EvaluationResult,
)
def get_evaluation(
    evaluation_id: int,
    db: Session = Depends(get_db),
):
    record = (
        db.query(
            InvestigationEvaluation,
            Investigation.incident_id,
        )
        .join(
            Investigation,
            Investigation.id == InvestigationEvaluation.investigation_id,
        )
        .filter(
            InvestigationEvaluation.id == evaluation_id
        )
        .first()
    )

    if record is None:
        raise HTTPException(
            status_code=404,
            detail="Evaluation not found",
        )

    evaluation, incident_id = record

    return _serialize_evaluation(
        evaluation,
        incident_id,
    )
