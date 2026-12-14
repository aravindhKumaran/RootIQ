
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from backend.app.database.dependency import get_db
from backend.app.models.job import Job
from backend.app.models.job_run import JobRun
from backend.app.schemas.job_runs import (
    JobRunCreate,
    JobRunResponse,
    JobRunUpdate,
    RunStatus
)


router = APIRouter(
    prefix="/jobs",
    tags=["Job Runs"]
)


@router.post("/{job_id}/runs", response_model=JobRunResponse)
def create_job_run(
    job_id: int,
    job_run: JobRunCreate,
    db: Session = Depends(get_db)
):
    # 1. Check whether the parent job exists
    job = db.get(Job, job_id)

    if job is None:
        raise HTTPException(
            status_code=404,
            detail="Job not found"
        )

    # 2. Create JobRun ORM object
    db_job_run = JobRun(
        job_id=job_id,
        external_run_id=job_run.external_run_id,
        run_status=job_run.run_status.value,
        started_at=job_run.started_at,
        ended_at=job_run.ended_at,
        error_message=job_run.error_message,
        run_url=job_run.run_url,
        raw_event=job_run.raw_event
    )

    # 3. Save to PostgreSQL
    db.add(db_job_run)

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="This external run ID already exists for this job"
        )

    db.refresh(db_job_run)

    return db_job_run



@router.patch("/{job_id}/runs/{run_id}", response_model=JobRunResponse)
def update_job_run(
    job_id: int,
    run_id: int,
    run_data: JobRunUpdate,
    db: Session = Depends(get_db)
):
    job_run = (
        db.query(JobRun)
        .filter(
            JobRun.id == run_id,
            JobRun.job_id == job_id
        )
        .first()
    )

    if job_run is None:
        raise HTTPException(
            status_code=404,
            detail="Job run not found"
        )

    job_run.run_status = run_data.run_status.value
    job_run.ended_at = run_data.ended_at
    job_run.error_message = run_data.error_message
    job_run.run_url = run_data.run_url

    db.commit()
    db.refresh(job_run)

    return job_run


@router.get("/{job_id}/runs", response_model=list[JobRunResponse])
def get_job_runs(
    job_id: int,
    run_status: RunStatus | None = None,
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db)
):
    job = db.get(Job, job_id)

    if job is None:
        raise HTTPException(
            status_code=404,
            detail="Job not found"
        )

    query = db.query(JobRun).filter(JobRun.job_id == job_id)

    if run_status is not None:
        query = query.filter(
            JobRun.run_status == run_status.value
        )

    return (
        query
        .order_by(JobRun.created_at.desc())
        .offset(offset)
        .limit(limit)
        .all()
    )



@router.get(
    "/{job_id}/runs/{run_id}",
    response_model=JobRunResponse
)
def get_job_run(
    job_id: int,
    run_id: int,
    db: Session = Depends(get_db)
):
    job_run = (
        db.query(JobRun)
        .filter(
            JobRun.id == run_id,
            JobRun.job_id == job_id
        )
        .first()
    )

    if job_run is None:
        raise HTTPException(
            status_code=404,
            detail="Job run not found"
        )

    return job_run