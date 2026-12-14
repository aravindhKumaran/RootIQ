from fastapi import APIRouter

from backend.app.api.health import router as health_router
from backend.app.api.incidents import router as incidents_router
from backend.app.api.jobs import router as jobs_router
from backend.app.api.job_runs import router as job_runs_router

api_router = APIRouter()

api_router.include_router(health_router)
api_router.include_router(incidents_router)
api_router.include_router(jobs_router)
api_router.include_router(job_runs_router)