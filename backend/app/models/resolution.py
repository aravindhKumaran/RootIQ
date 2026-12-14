
from datetime import datetime

from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column

from backend.app.database.connection import Base


class Resolution(Base):
    """ 
    A resolution stores the actual root cause and fix applied to an incident.

    There is an important distinction:
    - Investigation: What the AI thinks caused the failure.
    - HumanReview: Whether the developer agrees with the diagnosis.
    - Resolution: What actually fixed the problem and whether the outcome was verified.
    
    For example:
    
    Stage	            Result
    AI investigation	Executor memory exhaustion
    Human review	    Accepted
    Fix applied	        Increased executor memory from 4 GB to 8 GB
    Verification	    Pipeline rerun successfully
    Resolution	        Verified
    """
    
    
    __tablename__ = "resolutions"

    __table_args__ = (
        UniqueConstraint(
            "incident_id",
            name="uq_resolutions_incident_id",
        ),
        CheckConstraint(
            "NOT verified OR resolved_at IS NOT NULL",
            name="ck_resolutions_verified_has_resolved_at",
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

    root_cause: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    fix_applied: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    verified: Mapped[bool] = mapped_column(
        default=False,
        nullable=False,
    )

    resolved_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
