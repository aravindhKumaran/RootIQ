from pathlib import Path

from sqlalchemy import select

from backend.app.database.connection import SessionLocal
from backend.app.models.log_artifact import LogArtifact
from backend.app.services.log_storage import register_log_artifact


project_root = Path(__file__).resolve().parent

db = SessionLocal()

try:
    artifacts = db.scalars(
        select(LogArtifact).where(
            LogArtifact.checksum_sha256.is_(None)
        )
    ).all()

    for artifact in artifacts:
        source_file = project_root / artifact.storage_path

        updated_artifact = register_log_artifact(
            db=db,
            incident_id=artifact.incident_id,
            artifact_type=artifact.artifact_type,
            source_file=source_file,
        )

        print(
            f"Updated Artifact: {updated_artifact.id} | "
            f"Incident: {updated_artifact.incident_id} | "
            f"Type: {updated_artifact.artifact_type} | "
            f"Size: {updated_artifact.size_bytes}"
        )

finally:
    db.close()