
from datetime import datetime

from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    DateTime,
    ForeignKey,
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column

from backend.app.database.connection import Base


class Incident(Base):
    """ 
    An incident represents a production problem that RootIQ detects from a failed job execution.

    For example:
    - Job: Daily Customer Pipeline
    - Run ID: 123456
    - Run status: Failed
    - Incident: Daily Customer Pipeline failed due to a Spark execution error.
    
    Important relationship: One failed job run can generate at most one incident.
    """
    
    
    __tablename__ = "incidents"

    __table_args__ = (
        UniqueConstraint(
            "job_run_id",
            name="uq_incidents_job_run_id",
        ),
        CheckConstraint(
            "severity IN ('low', 'medium', 'high', 'critical')",
            name="ck_incidents_severity",
        ),
        CheckConstraint(
            "status IN ('open', 'investigating', "
            "'under_review', 'resolved', 'closed')",
            name="ck_incidents_status",
        ),
        CheckConstraint(
            "char_length(title) >= 3 AND char_length(title) <= 200",
            name="ck_incidents_title_length",
        ),
        {"schema": "rootiq"},
    )

    id: Mapped[int] = mapped_column(
        BigInteger,
        primary_key=True,
        autoincrement=True,
    )

    job_run_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("rootiq.job_runs.id", ondelete="RESTRICT"),
        nullable=False,
    )

    title: Mapped[str] = mapped_column(
        String(200),
        nullable=False,
    )

    description: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    severity: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
    )

    status: Mapped[str] = mapped_column(
        String(30),
        default="open",
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )
