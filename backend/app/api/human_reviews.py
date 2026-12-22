
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.app.database.dependency import get_db

from backend.app.schemas.human_review_request import (
    HumanReviewRequest,
)
from backend.app.schemas.human_review_response import (
    HumanReviewResponse,
)

from backend.app.services.human_review_service import (
    create_human_review,
    get_human_reviews_by_incident,
)


router = APIRouter(
    prefix="/human-reviews",
    tags=["Human Reviews"],
)


@router.post(
    "/",
    response_model=HumanReviewResponse,
)
def submit_human_review(
    review_request: HumanReviewRequest,
    db: Session = Depends(get_db),
):
    try:
        return create_human_review(
            incident_id=review_request.incident_id,
            investigation_id=review_request.investigation_id,
            reviewer_identifier=review_request.reviewer_identifier,
            decision=review_request.decision,
            feedback=review_request.feedback,
            db=db,
        )

    except HTTPException:
        raise



@router.get(
    "/incident/{incident_id}",
    response_model=list[HumanReviewResponse],
)
def get_reviews_by_incident(
    incident_id: int,
    db: Session = Depends(get_db),
):
    if incident_id <= 0:
        raise HTTPException(
            status_code=400,
            detail="Incident ID must be greater than zero.",
        )

    return get_human_reviews_by_incident(
        incident_id=incident_id,
        db=db,
    )
