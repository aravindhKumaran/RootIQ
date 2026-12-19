
from datetime import datetime

from sqlalchemy import (
    BigInteger,
    DateTime,
    ForeignKey,
    String,
    func,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from backend.app.database.connection import Base


class LogEvidence(Base):
    """
    Stores the structured evidence extracted from a raw log artifact.

    Each record represents one versioned evidence extraction result.
    """

    __tablename__ = "log_evidence"

    __table_args__ = {"schema": "rootiq"}

    id: Mapped[int] = mapped_column(
        BigInteger,
        primary_key=True,
        autoincrement=True,
    )

    log_artifact_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("rootiq.log_artifacts.id", ondelete="RESTRICT"),
        nullable=False,
    )

    schema_version: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
    )

    evidence_payload: Mapped[dict] = mapped_column(
        JSONB,
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
