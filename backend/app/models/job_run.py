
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
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from backend.app.database.connection import Base


class JobRun(Base):
    """
    A single job can have thousands of runs, including successful and failed executions. 
    RootIQ needs to track both so it can understand the pipeline's history.
    one execution of that pipeline (e.g. today's 9 AM execution).
    """
    
    
    __tablename__ = "job_runs"

    __table_args__ = (
        UniqueConstraint(
            "job_id",
            "external_run_id",
            name="uq_job_runs_job_external_run_id",
        ),
        CheckConstraint(
            "run_status IN "
            "('pending', 'running', 'success', 'failed', "
            "'cancelled', 'timed_out')",
            name="ck_job_runs_status",
        ),
        CheckConstraint(
            "ended_at IS NULL OR started_at IS NULL "
            "OR ended_at >= started_at",
            name="ck_job_runs_valid_timestamps",
        ),
        {"schema": "rootiq"},
    )

    id: Mapped[int] = mapped_column(
        BigInteger,
        primary_key=True,
        autoincrement=True,
    )

    job_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("rootiq.jobs.id", ondelete="RESTRICT"),
        nullable=False,
    )

    external_run_id: Mapped[str] = mapped_column(
        String(150),
        nullable=False,
    )

    run_status: Mapped[str] = mapped_column(
        String(30),
        default="pending",
        nullable=False,
    )

    started_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    ended_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    error_message: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    run_url: Mapped[str | None] = mapped_column(
        String(1000),
        nullable=True,
    )

    raw_event: Mapped[dict] = mapped_column(
        JSONB,
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
