
from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from backend.app.models.human_review import HumanReview
from backend.app.models.investigation import Investigation


def validate_investigation_for_review(
    incident_id: int,
    investigation_id: int,
    db: Session,
) -> Investigation:

    investigation = (
        db.query(Investigation)
        .filter(
            Investigation.id == investigation_id,
            Investigation.incident_id == incident_id,
        )
        .first()
    )

    if investigation is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Investigation not found for the supplied incident.",
        )

    if investigation.investigation_status != "completed":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only completed investigations can be reviewed.",
        )

    if not investigation.result:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Investigation result is unavailable.",
        )

    return investigation


def create_human_review(
    incident_id: int,
    investigation_id: int,
    reviewer_identifier: str,
    decision: str,
    feedback: str | None,
    db: Session,
) -> HumanReview:

    validate_investigation_for_review(
        incident_id=incident_id,
        investigation_id=investigation_id,
        db=db,
    )

    review = HumanReview(
        incident_id=incident_id,
        investigation_id=investigation_id,
        reviewer_identifier=reviewer_identifier,
        decision=decision,
        feedback=feedback,
    )

    try:
        db.add(review)
        db.commit()
        db.refresh(review)

    except Exception:
        db.rollback()
        raise

    return review


def get_human_reviews_by_incident(
    incident_id: int,
    db: Session,
) -> list[HumanReview]:

    reviews = (
        db.query(HumanReview)
        .filter(HumanReview.incident_id == incident_id)
        .order_by(
            HumanReview.reviewed_at.desc(),
            HumanReview.id.desc(),
        )
        .all()
    )

    return reviews
