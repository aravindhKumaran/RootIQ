
from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.models.incident import Incident
from backend.app.models.job import Job
from backend.app.models.job_run import JobRun
from backend.app.models.log_artifact import LogArtifact
from backend.app.models.log_evidence import LogEvidence

from backend.app.schemas.investigation_input import (
    IncidentContext,
    JobContext,
    JobRunContext,
    EvidenceClassification,
    EvidenceContext,
    InvestigationInput,
)

from investigation.services.evidence_preparation import (
    prepare_evidence_for_llm,
)


def get_investigation_input(db: Session, incident_id: int,) -> InvestigationInput:
    """
    Retrieve actual incident information and structured evidence
    from PostgreSQL and prepare it for LLM investigation.
    """

    # 1. Retrieve incident, job run and job.
    result = db.execute(
        select(Incident, JobRun, Job)
        .join(
            JobRun,
            Incident.job_run_id == JobRun.id,
        )
        .join(
            Job,
            JobRun.job_id == Job.id,
        )
        .where(Incident.id == incident_id)
    ).one_or_none()

    if result is None:
        raise LookupError(
            f"Incident with ID {incident_id} was not found."
        )

    incident, job_run, job = result

    # 2. Retrieve all evidence records belonging to this incident.
    evidence_records = db.execute(
        select(LogEvidence)
        .join(
            LogArtifact,
            LogEvidence.log_artifact_id == LogArtifact.id,
        )
        .where(LogArtifact.incident_id == incident_id)
        .order_by(LogEvidence.id)
    ).scalars().all()

    if not evidence_records:
        raise LookupError(
            f"No structured evidence found for incident {incident_id}."
        )

    # 3. Map database records into Pydantic contexts.
    incident_context = IncidentContext(
        id=incident.id,
        title=incident.title,
        description=incident.description,
        severity=incident.severity,
        status=incident.status,
    )

    job_context = JobContext(
        id=job.id,
        job_name=job.job_name,
        source_platform=job.source_platform,
        environment=job.environment,
        metadata=job.job_metadata,
    )

    job_run_context = JobRunContext(
        id=job_run.id,
        external_run_id=job_run.external_run_id,
        run_status=job_run.run_status,
        started_at=job_run.started_at,
        ended_at=job_run.ended_at,
        error_message=job_run.error_message,
        run_url=job_run.run_url,
    )

    # 4. Prepare every evidence record for the LLM.
    evidence_contexts = []

    for record in evidence_records:
        classification = EvidenceClassification(
            status=record.classification_status,
            category=record.failure_category,
            type=record.failure_type,
            rule=record.classification_rule,
            classifier_version=record.classifier_version,
        )

        evidence_contexts.append(
            EvidenceContext(
                evidence_id=record.id,
                log_artifact_id=record.log_artifact_id,
                schema_version=record.schema_version,
                classification=classification,
                payload=prepare_evidence_for_llm(
                    record.evidence_payload
                ),
            )
        )

    # 5. Return the complete investigation input.
    return InvestigationInput(
        incident=incident_context,
        job=job_context,
        job_run=job_run_context,
        evidence=evidence_contexts,
    )
