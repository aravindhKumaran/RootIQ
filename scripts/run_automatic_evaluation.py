
from backend.app.database.connection import SessionLocal
from backend.app.models.investigation import Investigation

from investigation.evaluation.evaluation_service import (
    evaluate_investigation_automatically,
)


def main():
    db = SessionLocal()

    try:
        investigation_id = 73
        expected_incident_id = 2

        # Confirm that the investigation belongs to incident 2.
        investigation = db.get(
            Investigation,
            investigation_id,
        )

        if investigation is None:
            raise ValueError(
                f"Investigation {investigation_id} not found."
            )

        print(f"Investigation ID: {investigation.id}")
        print(f"Incident ID: {investigation.incident_id}")
        print(f"Status: {investigation.investigation_status}")

        if investigation.incident_id != expected_incident_id:
            raise ValueError(
                "Investigation does not belong to incident 2."
            )

        # Execute genuine automated evaluation.
        result = evaluate_investigation_automatically(
            investigation_id=investigation_id,
            db=db,
        )

        print("\n========== AUTOMATED EVALUATION ==========")
        print(result.model_dump_json(indent=4))

        print("\n========== EVALUATION SUMMARY ==========")
        print(f"Evaluation ID: {result.evaluation_id}")
        print(f"Investigation ID: {result.investigation_id}")
        print(f"Total Score: {result.total_score}/{result.maximum_score}")
        print(f"Percentage: {result.percentage}%")
        print(f"Status: {result.evaluation_status}")
        print(f"Critical Issues: {result.has_critical_issues}")

        print("\nDetected Issues:")
        for issue in result.detected_issues:
            print(f"- {issue.code}: {issue.description}")

        print("\nPASS: Automated evaluation completed.")

    finally:
        db.close()


if __name__ == "__main__":
    main()
