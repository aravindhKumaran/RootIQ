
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
    Stores structured evidence extracted from a raw log artifact,
    along with its rule-based failure classification.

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

    # Rule-based classification fields

    classification_status: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        default="unknown",
    )

    failure_category: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
    )

    failure_type: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
    )

    classification_rule: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
    )

    classifier_version: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        default="1.0",
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
