
from datetime import datetime, timezone

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from backend.app.models.incident import Incident
from backend.app.models.investigation import Investigation
from backend.app.models.human_review import HumanReview
from backend.app.models.resolution import Resolution


def validate_investigation_for_resolution(
    incident_id: int,
    investigation_id: int,
    db: Session,
) -> Investigation:

    incident = (
        db.query(Incident)
        .filter(Incident.id == incident_id)
        .first()
    )

    if incident is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Incident not found.",
        )

    if incident.status != "under_review":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only incidents under review can proceed to resolution.",
        )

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
            detail="Only completed investigations can be resolved.",
        )

    accepted_review = (
        db.query(HumanReview)
        .filter(
            HumanReview.incident_id == incident_id,
            HumanReview.investigation_id == investigation_id,
            HumanReview.decision == "accepted",
        )
        .first()
    )

    if accepted_review is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="An accepted human review is required before recording a resolution.",
        )

    return investigation


def create_resolution(
    incident_id: int,
    investigation_id: int,
    root_cause: str,
    fix_applied: str,
    db: Session,
) -> Resolution:

    validate_investigation_for_resolution(
        incident_id=incident_id,
        investigation_id=investigation_id,
        db=db,
    )

    existing_resolution = (
        db.query(Resolution)
        .filter(Resolution.incident_id == incident_id)
        .first()
    )

    if existing_resolution is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A resolution already exists for this incident.",
        )

    resolution = Resolution(
        incident_id=incident_id,
        root_cause=root_cause,
        fix_applied=fix_applied,
        verified=False,
    )

    try:
        db.add(resolution)
        db.commit()
        db.refresh(resolution)

    except Exception:
        db.rollback()
        raise

    return resolution


def verify_resolution(
    incident_id: int,
    db: Session,
) -> Resolution:

    resolution = (
        db.query(Resolution)
        .filter(Resolution.incident_id == incident_id)
        .first()
    )

    if resolution is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Resolution not found for this incident.",
        )

    if resolution.verified:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Resolution is already verified.",
        )

    incident = (
        db.query(Incident)
        .filter(Incident.id == incident_id)
        .first()
    )

    if incident is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Incident not found.",
        )

    resolution.verified = True
    resolution.resolved_at = datetime.now(timezone.utc)
    incident.status = "resolved"

    try:
        db.commit()
        db.refresh(resolution)

    except Exception:
        db.rollback()
        raise

    return resolution



def get_resolution_by_incident(
    incident_id: int,
    db: Session,
) -> Resolution:

    resolution = (
        db.query(Resolution)
        .filter(Resolution.incident_id == incident_id)
        .first()
    )

    if resolution is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Resolution not found for this incident.",
        )

    return resolution
