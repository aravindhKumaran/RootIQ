from datetime import datetime
from sqlalchemy import BigInteger, Boolean, DateTime, String, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.dialects.postgresql import JSONB
from backend.app.database.connection import Base


class Job(Base):
    
    """
    A job is a pipeline or scheduled workflow registered in RootIQ.
    A single job can execute many times, so we'll eventually connect Job to multiple JobRun records.
    the pipeline definition (e.g. Daily Customer Pipeline).
    """
    
    __tablename__ = "jobs"

    __table_args__ = (
        UniqueConstraint(
            "source_platform",
            "external_job_id",
            name="uq_jobs_platform_external_id",
        ),
        {"schema": "rootiq"},
    )
    
    id: Mapped[int] = mapped_column(
        BigInteger,
        primary_key=True,
        autoincrement=True,
    )

    source_platform: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
    )
    
    external_job_id: Mapped[str] = mapped_column(
        String(150),
        nullable=False,
    )

    job_name: Mapped[str] = mapped_column(
        String(200),
        nullable=False,
    )

    environment: Mapped[str | None] = mapped_column(
        String(50),
        nullable=True,
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False,
    )

    job_metadata: Mapped[dict | None] = mapped_column(
        "metadata",
        JSONB,
        nullable=True,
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
