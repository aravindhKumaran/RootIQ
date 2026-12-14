from fastapi.testclient import TestClient
from backend.app.main import app 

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
    payload = {
        "title": "Databricks job failure",
        "description": "Job failed during execution",
        "severity": "high"
    }

    response = client.post("/api/v1/incidents/", json=payload)

    assert response.status_code == 200

    data = response.json()

    assert data["title"] == "Databricks job failure"
    assert data["severity"] == "high"
    assert data["status"] == "open"
    assert data["id"] == 1