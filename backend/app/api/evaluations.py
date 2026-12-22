from fastapi import APIRouter, Depends, HTTPException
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
)

from investigation.evaluation.evaluation_service import (
    evaluate_investigation,
    evaluate_investigation_automatically,
)

router = APIRouter(
    prefix="/evaluations",
    tags=["Evaluations"],
)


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
    "/investigation/{investigation_id}",
    response_model=list[EvaluationResult],
)
def get_investigation_evaluations(
    investigation_id: int,
    db: Session = Depends(get_db),
):
    # 1. Check whether the investigation exists.
    from backend.app.models.investigation import Investigation

    investigation = db.get(Investigation, investigation_id)

    if investigation is None:
        raise HTTPException(
            status_code=404,
            detail="Investigation not found",
        )

    # 2. Retrieve all evaluations for this investigation.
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

    # 3. Return evaluation history.
    return [
        EvaluationResult.model_validate({
            "evaluation_id": evaluation.id,
            "investigation_id": evaluation.investigation_id,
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
    evaluation = db.get(
        InvestigationEvaluation,
        evaluation_id,
    )

    if evaluation is None:
        raise HTTPException(
            status_code=404,
            detail="Evaluation not found",
        )

    return EvaluationResult.model_validate({
        "evaluation_id": evaluation.id,
        "investigation_id": evaluation.investigation_id,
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
