from fastapi.testclient import TestClient
from backend.app.main import app 

from backend.app.database.dependency import get_db
from backend.app.models.job_run import JobRun

from uuid import uuid4

client = TestClient(app)


def test_root_endpoint():
    response = client.get("/")
    
    assert response.status_code == 200 
    
    data = response.json()
    
    assert data["application"] == "RootIQ"
    assert data["message"] == "RootIQ backend is running"
    

def test_health_endpoint():
    response = client.get("/api/v1/health/")

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "healthy"
    assert data["application"] == "RootIQ"
    
    
def test_create_incident_invalid_severity():
    payload = {
        "title": "Databricks job failure",
        "description": "Job failed during execution",
        "severity": "urgent"
    }

    response = client.post("/api/v1/incidents/", json=payload)

    assert response.status_code == 422
    
    
def test_create_incident_success():
    db = next(get_db())

    try:
        job_run = JobRun(
            job_id=1,
            external_run_id=f"test_run_{uuid4().hex}",
            run_status="failed",
            raw_event={}
        )

        db.add(job_run)
        db.commit()
        db.refresh(job_run)

        payload = {
            "job_run_id": job_run.id,
            "title": "Databricks job failure",
            "description": "Job failed during execution",
            "severity": "high"
        }

        response = client.post("/api/v1/incidents/", json=payload)

        assert response.status_code == 200

        data = response.json()

        assert data["job_run_id"] == job_run.id
        assert data["title"] == "Databricks job failure"
        assert data["severity"] == "high"
        assert data["status"] == "open"

    finally:
        db.close()