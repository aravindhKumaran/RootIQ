from sqlalchemy import select

from backend.app.database.connection import SessionLocal
from backend.app.models.log_evidence import LogEvidence
from log_engine.evidence_validator import validate_evidence_structure


db = SessionLocal()

try:
    records = db.scalars(
        select(LogEvidence).order_by(LogEvidence.id)
    ).all()

    for record in records:
        
        if record.id == 3:
            value = record.evidence_payload["spark_context"]["dataframe_context"]

            print("\nDATAFRAME CONTEXT:")
            print("Type:", type(value).__name__)
            print("Value:", repr(value))
        is_valid, errors = validate_evidence_structure(
            record.evidence_payload
        )

        print(
            f"Evidence ID: {record.id} | "
            f"Schema: {record.schema_version} | "
            f"Valid: {is_valid}"
        )

        if errors:
            for error in errors:
                print("  -", error)

finally:
    db.close()