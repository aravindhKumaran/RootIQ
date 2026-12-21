
import logging
from datetime import datetime, timezone

from sqlalchemy.orm import Session

from backend.app.core.config import settings
from backend.app.models.investigation import Investigation

from investigation.llm.factory import get_llm_provider
from investigation.llm.providers.gemini import GeminiProvider

from investigation.services.investigation_input_service import (
    get_investigation_input,
)

logger = logging.getLogger(__name__)


def _run_provider_attempt(
    db: Session,
    incident_id: int,
    provider_name: str,
    investigation_input,
) -> Investigation:
    """Execute and persist one provider attempt."""

    provider = get_llm_provider(provider_name)

    investigation = Investigation(
        incident_id=incident_id,
        model_provider=provider_name,
        model_name=provider.model_name,
        investigation_status="running",
        started_at=datetime.now(timezone.utc),
    )

    db.add(investigation)
    db.commit()
    db.refresh(investigation)

    investigation_id = investigation.id

    try:
        result = provider.investigate(investigation_input)

        investigation.result = result.model_dump(mode="json")
        investigation.investigation_status = "completed"
        investigation.completed_at = datetime.now(timezone.utc)

        db.commit()
        db.refresh(investigation)

        logger.info(
            "Investigation %s completed using %s for incident %s",
            investigation_id,
            provider_name,
            incident_id,
        )

        return investigation

    except Exception as exc:

        db.rollback()

        investigation = db.get(Investigation, investigation_id)

        if investigation is not None:
            investigation.investigation_status = "failed"
            investigation.error_message = (
                f"{type(exc).__name__}: {str(exc)[:1000]}"
            )
            investigation.completed_at = datetime.now(timezone.utc)

            db.commit()

        logger.exception(
            "Investigation %s failed using %s for incident %s",
            investigation_id,
            provider_name,
            incident_id,
        )

        raise


def _is_fallback_eligible(exc: Exception) -> bool:
    """Determine whether Gemini failure should trigger Groq fallback."""

    if GeminiProvider._is_retryable_error(exc):
        return True

    # All Gemini keys may already be cooling down from earlier requests.
    return (
        isinstance(exc, RuntimeError)
        and "currently cooling down" in str(exc).lower()
    )


def run_investigation(
    db: Session,
    incident_id: int,
) -> Investigation:
    """Run an investigation with Gemini-to-Groq fallback."""

    investigation_input = get_investigation_input(db, incident_id)

    primary_provider = settings.AI_PROVIDER.strip().lower()

    try:
        return _run_provider_attempt(
            db=db,
            incident_id=incident_id,
            provider_name=primary_provider,
            investigation_input=investigation_input,
        )

    except Exception as exc:

        if (
            primary_provider != "gemini"
            or not _is_fallback_eligible(exc)
        ):
            raise

        logger.warning(
            "Gemini investigation failed for incident %s. "
            "Attempting Groq fallback.",
            incident_id,
        )

        return _run_provider_attempt(
            db=db,
            incident_id=incident_id,
            provider_name="groq",
            investigation_input=investigation_input,
        )
