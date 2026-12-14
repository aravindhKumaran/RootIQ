
from datetime import datetime

from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    DateTime,
    ForeignKey,
    String,
    Text,
    func,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from backend.app.database.connection import Base


class EvidenceItem(Base):
    """ 
    An investigation stores the AI's analysis. 
    An evidence item stores the supporting information used during that analysis.

    For example, Gemini might conclude that a Spark executor ran out of memory. 
    We need to know exactly which log lines support that conclusion.
    """
    
    
    __tablename__ = "evidence_items"

    __table_args__ = (
        CheckConstraint(
            "line_start IS NULL OR line_start >= 1",
            name="ck_evidence_line_start_positive",
        ),
        CheckConstraint(
            "line_end IS NULL OR line_end >= 1",
            name="ck_evidence_line_end_positive",
        ),
        CheckConstraint(
            "line_start IS NULL OR line_end IS NULL "
            "OR line_end >= line_start",
            name="ck_evidence_valid_line_range",
        ),
        {"schema": "rootiq"},
    )

    id: Mapped[int] = mapped_column(
        BigInteger,
        primary_key=True,
        autoincrement=True,
    )

    investigation_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey(
            "rootiq.investigations.id",
            ondelete="RESTRICT",
        ),
        nullable=False,
    )

    log_artifact_id: Mapped[int | None] = mapped_column(
        BigInteger,
        ForeignKey(
            "rootiq.log_artifacts.id",
            ondelete="RESTRICT",
        ),
        nullable=True,
    )

    evidence_type: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
    )

    content: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    line_start: Mapped[int | None] = mapped_column(
        BigInteger,
        nullable=True,
    )

    line_end: Mapped[int | None] = mapped_column(
        BigInteger,
        nullable=True,
    )

    source_reference: Mapped[dict | None] = mapped_column(
        JSONB,
        nullable=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
