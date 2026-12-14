from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from backend.app.database.dependency import get_db
from backend.app.models.job import Job
from backend.app.schemas.jobs import (
    JobCreate,
    JobResponse,
    JobUpdate
)

router = APIRouter(
    prefix="/jobs",
    tags=["Jobs"]
)


@router.post("/", response_model=JobResponse)
def create_job(
    job: JobCreate,
    db: Session = Depends(get_db)
):
    db_job = Job(
        source_platform=job.source_platform,
        external_job_id=job.external_job_id,
        job_name=job.job_name,
        environment=job.environment
    )
    
    db.add(db_job)
    
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="A job with this platform and external job ID already exists"
        )
        
    db.refresh(db_job)

    return db_job


@router.get("/", response_model=list[JobResponse])
def get_jobs(db: Session = Depends(get_db)):
    jobs = (
        db.query(Job)
        .order_by(Job.created_at.desc())
        .all()
    )

    return jobs


@router.get("/", response_model=list[JobResponse])
def get_jobs(
    is_active: bool | None = None,
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db)
):
    query = db.query(Job)

    if is_active is not None:
        query = query.filter(Job.is_active == is_active)

    return (
        query
        .order_by(Job.created_at.desc())
        .offset(offset)
        .limit(limit)
        .all()
    )


@router.patch("/{job_id}", response_model=JobResponse)
def update_job(
    job_id: int,
    job_data: JobUpdate,
    db: Session = Depends(get_db)
):
    job = db.get(Job, job_id)

    if job is None:
        raise HTTPException(
            status_code=404,
            detail="Job not found"
        )

    job.is_active = job_data.is_active

    db.commit()
    db.refresh(job)

    return job