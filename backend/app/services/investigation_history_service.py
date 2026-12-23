
from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.models.incident import Incident
from backend.app.models.investigation import Investigation


def get_investigations_by_incident(
    incident_id: int,
    db: Session,
) -> list[Investigation]:

    incident = db.get(Incident, incident_id)

    if incident is None:
        raise ValueError(
            f"Incident {incident_id} not found."
        )

    statement = (
        select(Investigation)
        .where(Investigation.incident_id == incident_id)
        .order_by(
            Investigation.created_at.desc(),
            Investigation.id.desc(),
        )
    )

    return list(db.scalars(statement).all())


def get_investigation_by_id(
    investigation_id: int,
    db: Session,
) -> Investigation | None:

    return db.get(Investigation, investigation_id)
