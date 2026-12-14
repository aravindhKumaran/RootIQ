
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


class Investigation(Base):
    """ 
    An investigation represents one AI analysis attempt for an incident.
    Consider this scenario:
        1. RootIQ detects an incident.
        2. Gemini investigates it and suggests a root cause.
        3. A developer rejects the suggestion because the evidence is insufficient.
        4. RootIQ collects additional logs.
        5. Gemini investigates again with the additional evidence.
        We need to preserve both investigation attempts rather than overwrite the first result.
    """    
    
    __tablename__ = "investigations"

    __table_args__ = (
        CheckConstraint(
            "investigation_status IN "
            "('pending', 'running', 'completed', 'failed')",
            name="ck_investigations_status",
        ),
        # Supports a composite foreign key from human_reviews later.
        UniqueConstraint(
            "incident_id",
            "id",
            name="uq_investigations_incident_id_id",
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

    model_provider: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
    )

    model_name: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    investigation_status: Mapped[str] = mapped_column(
        String(30),
        default="pending",
        nullable=False,
    )

    prompt_version: Mapped[str | None] = mapped_column(
        String(50),
        nullable=True,
    )

    result: Mapped[dict | None] = mapped_column(
        JSONB,
        nullable=True,
    )

    error_message: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    started_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    completed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
