
import logging
import time

from datetime import datetime, timezone

from sqlalchemy.orm import Session

from backend.app.core.config import settings
from backend.app.models.investigation import Investigation

from investigation.llm.factory import get_llm_provider

from investigation.services.investigation_input_service import (
    get_investigation_input,
)

from investigation.prompts.registry import ACTIVE_PROMPT_VERSION

logger = logging.getLogger(__name__)


def _run_provider_attempt(
    db: Session,
    incident_id: int,
    provider_name: str,
    investigation_input,
    prompt_version: str,
    additional_context: dict | None = None,
) -> Investigation:

    attempt_start = time.perf_counter()

    logger.info(
        "Starting provider attempt | Incident: %s | Provider: %s | "
        "Prompt: %s | Additional context supplied: %s",
        incident_id,
        provider_name,
        prompt_version,
        bool(additional_context),
    )

    try:
        provider_start = time.perf_counter()

        provider = get_llm_provider(provider_name)

        logger.info(
            "Provider initialized | Provider: %s | Model: %s | Time: %.2fs",
            provider_name,
            provider.model_name,
            time.perf_counter() - provider_start,
        )

    except Exception:
        logger.exception(
            "Provider initialization failed | Incident: %s | Provider: %s",
            incident_id,
            provider_name,
        )
        raise

    investigation = Investigation(
        incident_id=incident_id,
        model_provider=provider_name,
        model_name=provider.model_name,
        investigation_status="running",
        started_at=datetime.now(timezone.utc),
        prompt_version=prompt_version,
    )

    db.add(investigation)
    db.commit()
    db.refresh(investigation)

    investigation_id = investigation.id

    logger.info(
        "Investigation record created | ID: %s | Incident: %s | "
        "Provider: %s",
        investigation_id,
        incident_id,
        provider_name,
    )

    try:
        llm_start = time.perf_counter()

        logger.info(
            "LLM investigation started | Investigation: %s | Provider: %s",
            investigation_id,
            provider_name,
        )

        result = provider.investigate(
            investigation_input,
            prompt_version,
            additional_context=additional_context,
        )

        logger.info(
            "LLM investigation response received | Investigation: %s | "
            "Provider: %s | Time: %.2fs",
            investigation_id,
            provider_name,
            time.perf_counter() - llm_start,
        )

        persistence_start = time.perf_counter()

        investigation.result = result.model_dump(mode="json")
        investigation.investigation_status = "completed"
        investigation.completed_at = datetime.now(timezone.utc)

        db.commit()
        db.refresh(investigation)

        logger.info(
            "Investigation result persisted | ID: %s | Time: %.2fs",
            investigation_id,
            time.perf_counter() - persistence_start,
        )

        logger.info(
            "Investigation completed successfully | ID: %s | "
            "Incident: %s | Provider: %s | Total time: %.2fs",
            investigation_id,
            incident_id,
            provider_name,
            time.perf_counter() - attempt_start,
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
            "Investigation failed | ID: %s | Incident: %s | "
            "Provider: %s | Error: %s | Total time: %.2fs",
            investigation_id,
            incident_id,
            provider_name,
            type(exc).__name__,
            time.perf_counter() - attempt_start,
        )

        raise


def run_investigation(
    db: Session,
    incident_id: int,
    additional_context: dict | None = None,
) -> Investigation:

    total_start = time.perf_counter()

    logger.info(
        "========== Investigation started | Incident: %s ==========",
        incident_id,
    )

    try:
        input_start = time.perf_counter()

        logger.info(
            "Retrieving investigation input | Incident: %s",
            incident_id,
        )

        investigation_input = get_investigation_input(db, incident_id)

        logger.info(
            "Investigation input retrieved | Incident: %s | Time: %.2fs",
            incident_id,
            time.perf_counter() - input_start,
        )

    except Exception:
        logger.exception(
            "Investigation input retrieval failed | Incident: %s",
            incident_id,
        )
        raise

    primary_provider = settings.AI_PROVIDER.strip().lower()

    prompt_version = ACTIVE_PROMPT_VERSION

    logger.info(
        "Investigation configuration | Incident: %s | "
        "Primary provider: %s | Prompt: %s",
        incident_id,
        primary_provider,
        prompt_version,
    )

    try:
        investigation = _run_provider_attempt(
            db=db,
            incident_id=incident_id,
            provider_name=primary_provider,
            investigation_input=investigation_input,
            prompt_version=prompt_version,
            additional_context=additional_context,
        )

        logger.info(
            "========== Investigation pipeline completed | "
            "Incident: %s | Investigation: %s | Total time: %.2fs ==========",
            incident_id,
            investigation.id,
            time.perf_counter() - total_start,
        )

        return investigation

    except Exception:

        if primary_provider != "gemini":
            logger.error(
                "Investigation pipeline failed | Incident: %s | "
                "Total time: %.2fs",
                incident_id,
                time.perf_counter() - total_start,
            )
            raise

        logger.warning(
            "Gemini failed for incident %s. Starting Groq fallback | "
            "Prompt: %s",
            incident_id,
            prompt_version,
        )

        try:
            investigation = _run_provider_attempt(
                db=db,
                incident_id=incident_id,
                provider_name="groq",
                investigation_input=investigation_input,
                prompt_version=prompt_version,
                additional_context=additional_context,
            )

            logger.info(
                "========== Investigation pipeline completed through "
                "Groq fallback | Incident: %s | Investigation: %s | "
                "Total time: %.2fs ==========",
                incident_id,
                investigation.id,
                time.perf_counter() - total_start,
            )

            return investigation

        except Exception:
            logger.exception(
                "Investigation pipeline failed after Groq fallback | "
                "Incident: %s | Total time: %.2fs",
                incident_id,
                time.perf_counter() - total_start,
            )
            raise
