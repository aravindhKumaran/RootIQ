
from datetime import datetime
from sqlalchemy import String

from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    DateTime,
    ForeignKey,
    String,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column

from backend.app.database.connection import Base


class LogArtifact(Base):
    __tablename__ = "log_artifacts"

    __table_args__ = (
        CheckConstraint(
            "size_bytes >= 0",
            name="ck_log_artifacts_size_nonnegative",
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

    artifact_type: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
    )
    
    source_platform: Mapped[str] = mapped_column(
    String(50),
    nullable=False,
    )

    storage_backend: Mapped[str] = mapped_column(
        String(30),
        default="local",
        nullable=False,
    )

    storage_path: Mapped[str] = mapped_column(
        String(1000),
        nullable=False,
    )

    content_type: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
    )

    size_bytes: Mapped[int] = mapped_column(
        BigInteger,
        nullable=False,
    )

    checksum_sha256: Mapped[str | None] = mapped_column(
        String(64),
        nullable=True,
    )

    collected_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
