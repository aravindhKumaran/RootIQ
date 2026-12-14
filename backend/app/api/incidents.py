
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from backend.app.database.dependency import get_db
from backend.app.models.incident import Incident as IncidentModel
from backend.app.models.job_run import JobRun
from backend.app.schemas.incidents import (
    IncidentCreate,
    IncidentResponse,
    IncidentSeverity,
    IncidentUpdate
)


router = APIRouter(
    prefix="/incidents",
    tags=["Incidents"]
)


@router.post("/", response_model=IncidentResponse)
def create_incident(
    incident: IncidentCreate,
    db: Session = Depends(get_db)
):
    # 1. Check whether the job run exists
    job_run = db.get(JobRun, incident.job_run_id)

    if job_run is None:
        raise HTTPException(
            status_code=404,
            detail="Job run not found"
        )

    # 2. Create SQLAlchemy ORM object
    db_incident = IncidentModel(
        job_run_id=incident.job_run_id,
        title=incident.title,
        description=incident.description,
        severity=incident.severity.value,
        status="open"
    )

    # 3. Add object to database session
    db.add(db_incident)

    # 4. Execute INSERT and commit transaction
    db.commit()

    # 5. Refresh object with database-generated values
    db.refresh(db_incident)

    # 6. Return saved database object
    return db_incident



@router.get("/", response_model=list[IncidentResponse])
def get_incidents(
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db)
):
    incidents = (
        db.query(IncidentModel)
        .order_by(IncidentModel.created_at.desc())
        .offset(offset)
        .limit(limit)
        .all()
    )

    return incidents



@router.get("/filter", response_model=list[IncidentResponse])
def filter_incidents(
    severity: IncidentSeverity | None = None,
    status: str | None = None,
    db: Session = Depends(get_db)
):
    query = db.query(IncidentModel)

    if severity is not None:
        query = query.filter(
            IncidentModel.severity == severity.value
        )

    if status is not None:
        query = query.filter(
            IncidentModel.status == status
        )

    return query.order_by(
        IncidentModel.created_at.desc()
    ).all()
    
    

@router.get("/{incident_id}", response_model=IncidentResponse)
def get_incident(
    incident_id: int,
    db: Session = Depends(get_db)
):
    incident = db.get(IncidentModel, incident_id)

    if incident is None:
        raise HTTPException(
            status_code=404,
            detail="Incident not found"
        )

    return incident



@router.put("/{incident_id}", response_model=IncidentResponse)
def update_incident(
    incident_id: int,
    incident_data: IncidentUpdate,
    db: Session = Depends(get_db)
):
    incident = db.get(IncidentModel, incident_id)

    if incident is None:
        raise HTTPException(
            status_code=404,
            detail="Incident not found"
        )

    incident.status = incident_data.status.value

    db.commit()
    db.refresh(incident)

    return incident


@router.delete("/{incident_id}")
def delete_incident(
    incident_id: int,
    db: Session = Depends(get_db)
):
    incident = db.get(IncidentModel, incident_id)

    if incident is None:
        raise HTTPException(
            status_code=404,
            detail="Incident not found"
        )

    db.delete(incident)
    db.commit()

    return {
        "message": f"Incident {incident_id} deleted successfully"
    }