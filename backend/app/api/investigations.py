
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from backend.app.database.dependency import get_db
from backend.app.schemas.investigation_response import InvestigationResponse
from backend.app.services.investigation_history_service import (
    get_investigations_by_incident,
    get_investigation_by_id,
)

router = APIRouter(
    prefix="/investigations",
    tags=["Investigations"],
)


@router.get(
    "/incident/{incident_id}",
    response_model=list[InvestigationResponse],
)
def list_incident_investigations(
    incident_id: int,
    db: Session = Depends(get_db),
):
    try:
        return get_investigations_by_incident(
            incident_id=incident_id,
            db=db,
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        )


@router.get(
    "/{investigation_id}",
    response_model=InvestigationResponse,
)
def retrieve_investigation(
    investigation_id: int,
    db: Session = Depends(get_db),
):
    investigation = get_investigation_by_id(
        investigation_id=investigation_id,
        db=db,
    )

    if investigation is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Investigation {investigation_id} not found.",
        )

    return investigation
