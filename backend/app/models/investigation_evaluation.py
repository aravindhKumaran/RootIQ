
from datetime import datetime

from sqlalchemy import (
    BigInteger,
    Boolean,
    CheckConstraint,
    DateTime,
    Float,
    ForeignKey,
    SmallInteger,
    String,
    func,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from backend.app.database.connection import Base


class InvestigationEvaluation(Base):
    """
    Stores one quality evaluation of an AI investigation.

    An investigation can have multiple evaluation records
    when the rubric or evaluator changes.
    """

    __tablename__ = "investigation_evaluations"

    __table_args__ = (
        CheckConstraint(
            "total_score >= 0 AND total_score <= 18",
            name="ck_investigation_evaluations_total_score",
        ),
        CheckConstraint(
            "maximum_score = 18",
            name="ck_investigation_evaluations_maximum_score",
        ),
        CheckConstraint(
            "percentage >= 0 AND percentage <= 100",
            name="ck_investigation_evaluations_percentage",
        ),
        CheckConstraint(
            "evaluation_status IN ('completed', 'requires_review')",
            name="ck_investigation_evaluations_status",
        ),
        CheckConstraint(
            "evaluation_type IN ('manual', 'automated', 'human')",
            name="ck_investigation_evaluations_type",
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
        index=True,
    )

    evaluation_type: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
        default="manual",
    )

    rubric_version: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
    )

    issue_catalog_version: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
    )

    dimension_scores: Mapped[dict] = mapped_column(
        JSONB,
        nullable=False,
    )

    total_score: Mapped[int] = mapped_column(
        SmallInteger,
        nullable=False,
    )

    maximum_score: Mapped[int] = mapped_column(
        SmallInteger,
        nullable=False,
    )

    percentage: Mapped[float] = mapped_column(
        Float,
        nullable=False,
    )

    detected_issues: Mapped[list] = mapped_column(
        JSONB,
        nullable=False,
        default=list,
    )

    has_critical_issues: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=False,
    )

    evaluation_status: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
    )

    evaluated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
