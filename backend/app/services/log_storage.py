
import hashlib
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.models.log_artifact import LogArtifact
from backend.app.models.log_evidence import LogEvidence

from log_engine.evidence_builder import build_investigation_evidence
from log_engine.evidence_validator import validate_evidence_structure

from log_engine.classifier.classifier import classify_evidence


def get_project_root() -> Path:
    """Return the RootIQ project root directory."""

    return Path(__file__).resolve().parents[3]


def validate_log_file(source_file: Path) -> Path:
    """
    Validate that the source file exists and is located
    inside the RootIQ project directory.
    """

    source_file = source_file.resolve()

    if not source_file.is_file():
        raise FileNotFoundError(
            f"Log file not found: {source_file}"
        )

    project_root = get_project_root()

    try:
        source_file.relative_to(project_root)
    except ValueError:
        raise ValueError(
            "Log file must be located inside the RootIQ project directory."
        )

    return source_file


def calculate_file_checksum(file_path: Path) -> str:
    """
    Calculate the SHA-256 checksum of a file.
    Reads the file in chunks to avoid loading large logs into memory.
    """

    sha256 = hashlib.sha256()

    with file_path.open("rb") as file:
        for chunk in iter(lambda: file.read(8192), b""):
            sha256.update(chunk)

    return sha256.hexdigest()


def read_raw_log(file_path: Path) -> str:
    """Read a raw log file and return its contents as UTF-8 text."""

    return file_path.read_text(
        encoding="utf-8",
        errors="replace",
    )


def register_log_artifact(
    db: Session,
    incident_id: int,
    artifact_type: str,
    source_file: Path,
) -> LogArtifact:
    """
    Register a local raw log file in the database.

    If the artifact already exists for this incident and path,
    update its metadata instead of creating a duplicate.
    """

    source_file = validate_log_file(source_file)

    project_root = get_project_root()
    relative_path = source_file.relative_to(project_root)

    file_size = source_file.stat().st_size
    checksum = calculate_file_checksum(source_file)

    statement = select(LogArtifact).where(
        LogArtifact.incident_id == incident_id,
        LogArtifact.storage_path == relative_path.as_posix(),
    )

    artifact = db.scalar(statement)

    try:
        if artifact is None:
            artifact = LogArtifact(
                incident_id=incident_id,
                artifact_type=artifact_type,
                source_platform="databricks",
                storage_backend="local",
                storage_path=relative_path.as_posix(),
                content_type="text/plain",
                size_bytes=file_size,
                checksum_sha256=checksum,
            )

            db.add(artifact)

        else:
            artifact.artifact_type = artifact_type
            artifact.size_bytes = file_size
            artifact.checksum_sha256 = checksum

        db.commit()
        db.refresh(artifact)

    except Exception:
        db.rollback()
        raise

    return artifact



def store_log_evidence(
    db: Session,
    log_artifact: LogArtifact,
    evidence_payload: dict | None = None,
) -> LogEvidence:
    """
    Store or update Evidence V1 and its rule-based classification.

    If an evidence payload is supplied, reuse it.
    Otherwise, extract evidence directly from the raw log file.
    """

    if evidence_payload is None:
        project_root = get_project_root()
        file_path = project_root / log_artifact.storage_path

        raw_log = read_raw_log(file_path)

        evidence_payload = build_investigation_evidence(
            raw_log=raw_log,
            source_file=file_path.name,
        )

    # Classify the validated evidence before persistence.
    classification = classify_evidence(evidence_payload)

    statement = select(LogEvidence).where(
        LogEvidence.log_artifact_id == log_artifact.id,
        LogEvidence.schema_version == "1.0",
    )

    log_evidence = db.scalar(statement)

    try:
        if log_evidence is None:
            log_evidence = LogEvidence(
                log_artifact_id=log_artifact.id,
                schema_version="1.0",
                evidence_payload=evidence_payload,
                classification_status=classification.classification_status,
                failure_category=classification.failure_category,
                failure_type=classification.failure_type,
                classification_rule=classification.classification_rule,
                classifier_version=classification.classifier_version,
            )

            db.add(log_evidence)

        else:
            log_evidence.evidence_payload = evidence_payload
            log_evidence.classification_status = classification.classification_status
            log_evidence.failure_category = classification.failure_category
            log_evidence.failure_type = classification.failure_type
            log_evidence.classification_rule = classification.classification_rule
            log_evidence.classifier_version = classification.classifier_version

        db.commit()
        db.refresh(log_evidence)

    except Exception:
        db.rollback()
        raise

    return log_evidence




def ingest_log_file(
    db: Session,
    incident_id: int,
    source_file: Path,
    artifact_type: str = "driver_stderr",
) -> tuple[LogArtifact, LogEvidence]:
    """
    Ingest a local log file:

    1. Validate the source file.
    2. Register artifact metadata and checksum.
    3. Extract structured evidence.
    4. Validate the evidence structure.
    5. Persist evidence and classification.
    """

    source_file = validate_log_file(source_file)

    artifact = register_log_artifact(
        db=db,
        incident_id=incident_id,
        artifact_type=artifact_type,
        source_file=source_file,
    )

    raw_log = read_raw_log(source_file)

    evidence_payload = build_investigation_evidence(
        raw_log=raw_log,
        source_file=source_file.name,
    )

    is_valid, errors = validate_evidence_structure(
        evidence_payload
    )

    if not is_valid:
        raise ValueError(
            f"Evidence validation failed: {errors}"
        )

    evidence = store_log_evidence(
        db=db,
        log_artifact=artifact,
        evidence_payload=evidence_payload,
    )

    return artifact, evidence
