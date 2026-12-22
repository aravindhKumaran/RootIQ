
import logging
import time

from datetime import datetime, timezone

from sqlalchemy.orm import Session


from backend.app.core.config import settings
from backend.app.models.investigation import Investigation
from backend.app.models.incident import Incident

from investigation.llm.factory import get_llm_provider
from investigation.llm.key_manager import AllAPIKeysUnavailableError

from investigation.llm.providers.gemini import GeminiProvider
from investigation.llm.providers.groq import GroqProvider

from investigation.services.investigation_input_service import (
    get_investigation_input,
)

from investigation.prompts.registry import ACTIVE_PROMPT_VERSION

logger = logging.getLogger(__name__)


def _get_model_sequence() -> list[tuple[str, str]]:
    """
    Return the ordered model fallback sequence.
    """

    return [
        (
            "gemini",
            settings.GEMINI_PRIMARY_MODEL
            or settings.GEMINI_MODEL
            or "gemini-3.8-flash",
        ),
        (
            "gemini",
            settings.GEMINI_FALLBACK_MODEL
            or "gemini-3.5-flash-lite",
        ),
        (
            "groq",
            settings.GROQ_PRIMARY_MODEL
            or settings.GROQ_MODEL
            or "openai/gpt-oss-120b",
        ),
        (
            "groq",
            settings.GROQ_FALLBACK_MODEL
            or "openai/gpt-oss-120b",
        ),
    ]


def _is_retryable_failure(
    provider_name: str,
    exc: Exception,
) -> tuple[bool, str]:

    if isinstance(exc, AllAPIKeysUnavailableError):
        return True, "all_api_keys_unavailable"

    if provider_name == "gemini":
        is_retryable, _, category = GeminiProvider._classify_error(exc)
        return is_retryable, category

    if provider_name == "groq":
        is_retryable, _, category = GroqProvider._classify_error(exc)
        return is_retryable, category

    return False, "unknown_provider"


def _run_provider_attempt(
    db: Session,
    incident_id: int,
    provider_name: str,
    model_name: str,
    investigation_input,
    prompt_version: str,
    additional_context: dict | None = None,
) -> Investigation:

    attempt_start = time.perf_counter()

    logger.info(
        "Starting model attempt | Incident: %s | Provider: %s | "
        "Model: %s | Prompt: %s",
        incident_id,
        provider_name,
        model_name,
        prompt_version,
    )

    provider = get_llm_provider(
        provider_name=provider_name,
        model_name=model_name,
    )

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
        "Provider: %s | Model: %s",
        investigation_id,
        incident_id,
        provider_name,
        provider.model_name,
    )

    try:
        llm_start = time.perf_counter()

        result = provider.investigate(
            investigation_input,
            prompt_version,
            additional_context=additional_context,
        )

        logger.info(
            "LLM response received | Investigation: %s | "
            "Provider: %s | Model: %s | Duration: %.2fs",
            investigation_id,
            provider_name,
            provider.model_name,
            time.perf_counter() - llm_start,
        )

        investigation.result = result.model_dump(mode="json")
        investigation.investigation_status = "completed"
        investigation.completed_at = datetime.now(timezone.utc)

        db.commit()
        db.refresh(investigation)

        logger.info(
            "Investigation completed successfully | ID: %s | "
            "Incident: %s | Provider: %s | Model: %s | Total time: %.2fs",
            investigation_id,
            incident_id,
            provider_name,
            provider.model_name,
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
            "Investigation attempt failed | ID: %s | Incident: %s | "
            "Provider: %s | Model: %s | Error: %s | Duration: %.2fs",
            investigation_id,
            incident_id,
            provider_name,
            model_name,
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
    
    incident = db.get(Incident, incident_id)

    if incident is None:
        raise ValueError(
            f"Incident {incident_id} not found."
        )

    if incident.status == "open":
        incident.status = "investigating"

        try:
            db.commit()
        except Exception:
            db.rollback()
            raise

    logger.info(
        "========== Investigation started | Incident: %s ==========",
        incident_id,
    )

    try:
        input_start = time.perf_counter()

        investigation_input = get_investigation_input(
            db,
            incident_id,
        )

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

    prompt_version = ACTIVE_PROMPT_VERSION
    model_sequence = _get_model_sequence()

    logger.info(
        "Investigation configuration | Incident: %s | "
        "Prompt: %s | Models configured: %s",
        incident_id,
        prompt_version,
        len(model_sequence),
    )

    last_error = None

    for attempt_number, (provider_name, model_name) in enumerate(
        model_sequence,
        start=1,
    ):

        logger.info(
            "Starting fallback attempt %s/%s | Incident: %s | "
            "Provider: %s | Model: %s",
            attempt_number,
            len(model_sequence),
            incident_id,
            provider_name,
            model_name,
        )

        try:
            investigation = _run_provider_attempt(
                db=db,
                incident_id=incident_id,
                provider_name=provider_name,
                model_name=model_name,
                investigation_input=investigation_input,
                prompt_version=prompt_version,
                additional_context=additional_context,
            )

            logger.info(
                "========== Investigation pipeline completed | "
                "Incident: %s | Investigation: %s | "
                "Provider: %s | Model: %s | Total time: %.2fs ==========",
                incident_id,
                investigation.id,
                provider_name,
                model_name,
                time.perf_counter() - total_start,
            )

            return investigation

        except Exception as exc:

            last_error = exc

            is_retryable, error_category = _is_retryable_failure(
                provider_name,
                exc,
            )

            if not is_retryable:

                logger.error(
                    "Non-retryable failure. Stopping model fallback | "
                    "Incident: %s | Provider: %s | Model: %s | "
                    "Category: %s | Error: %s",
                    incident_id,
                    provider_name,
                    model_name,
                    error_category,
                    type(exc).__name__,
                )

                raise

            logger.warning(
                "Retryable model failure. Moving to next model | "
                "Incident: %s | Attempt: %s/%s | Provider: %s | "
                "Model: %s | Category: %s | Error: %s",
                incident_id,
                attempt_number,
                len(model_sequence),
                provider_name,
                model_name,
                error_category,
                type(exc).__name__,
            )

    logger.error(
        "All configured models exhausted | Incident: %s | "
        "Total time: %.2fs",
        incident_id,
        time.perf_counter() - total_start,
    )

    if last_error is not None:
        raise last_error

    raise RuntimeError(
        f"No model attempts were completed for incident {incident_id}."
    )
