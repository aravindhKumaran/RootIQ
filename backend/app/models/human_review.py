
from datetime import datetime

from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    DateTime,
    ForeignKey,
    ForeignKeyConstraint,
    String,
    Text,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column

from backend.app.database.connection import Base


class HumanReview(Base):
    """ 
    This model records the developer's decision after reviewing RootIQ's AI investigation.

    For example:
        1. RootIQ investigates an incident.
        2. Gemini suggests that executor memory exhaustion caused the failure.
        3. A developer reviews the diagnosis.
        4. The developer accepts, rejects, or requests changes.
    We need to preserve this feedback for auditability and future improvements.
    """
    
    
    __tablename__ = "human_reviews"

    __table_args__ = (
        CheckConstraint(
            "decision IN ('accepted', 'rejected', 'needs_changes')",
            name="ck_human_reviews_decision",
        ),
        ForeignKeyConstraint(
            ["incident_id", "investigation_id"],
            [
                "rootiq.investigations.incident_id",
                "rootiq.investigations.id",
            ],
            name="fk_human_reviews_incident_investigation",
            ondelete="RESTRICT",
        ),
        {"schema": "rootiq"},
    )

    id: Mapped[int] = mapped_column(
        BigInteger,
        primary_key=True,
        autoincrement=True,
    )

    incident_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("rootiq.incidents.id", ondelete="RESTRICT"),
        nullable=False,
    )

    investigation_id: Mapped[int] = mapped_column(
        BigInteger,
        nullable=False,
    )

    reviewer_identifier: Mapped[str] = mapped_column(
        String(150),
        nullable=False,
    )

    decision: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
    )

    feedback: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    reviewed_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
