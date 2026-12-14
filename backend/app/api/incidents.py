from fastapi import APIRouter, HTTPException  

from backend.app.schemas.incidents import IncidentCreate, IncidentResponse


router = APIRouter(
    prefix="/incidents",
    tags=["Incidents"]
)


@router.post("/", response_model=IncidentResponse)
def create_incident(incident: IncidentCreate):
    
    return {
        "id": 1,
        "title": incident.title,
        "description": incident.description,
        "severity": incident.severity,
        "status": "open"
    }