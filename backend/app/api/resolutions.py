
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from fastapi import APIRouter, Depends, HTTPException

from backend.app.database.dependency import get_db

from backend.app.schemas.resolution_request import ResolutionRequest
from backend.app.schemas.resolution_response import ResolutionResponse

from backend.app.services.resolution_service import (
    create_resolution,
    verify_resolution,
    get_resolution_by_incident
)



router = APIRouter(
    prefix="/resolutions",
    tags=["Resolutions"],
)


@router.post(
    "/",
    response_model=ResolutionResponse,
)
def submit_resolution(
    resolution_request: ResolutionRequest,
    db: Session = Depends(get_db),
):
    return create_resolution(
        incident_id=resolution_request.incident_id,
        investigation_id=resolution_request.investigation_id,
        root_cause=resolution_request.root_cause,
        fix_applied=resolution_request.fix_applied,
        db=db,
    )


@router.patch(
    "/{incident_id}/verify",
    response_model=ResolutionResponse,
)
def mark_resolution_verified(
    incident_id: int,
    db: Session = Depends(get_db),
):
    return verify_resolution(
        incident_id=incident_id,
        db=db,
    )



@router.get(
    "/incident/{incident_id}",
    response_model=ResolutionResponse,
)
def get_resolution(
    incident_id: int,
    db: Session = Depends(get_db),
):
    if incident_id <= 0:
        raise HTTPException(
            status_code=400,
            detail="Incident ID must be greater than zero.",
        )

    return get_resolution_by_incident(
        incident_id=incident_id,
        db=db,
    )
