
import json
import logging
import socket
import time

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_groq import ChatGroq

from backend.app.core.config import settings
from backend.app.schemas.automatic_evaluation import (
    AutomaticEvaluationResponse,
)

from investigation.llm.key_manager import get_key_manager
from investigation.prompts.evaluation_v3 import get_evaluation_prompt

logger = logging.getLogger(__name__)

EVALUATION_TIMEOUT_SECONDS = 60
INVALID_KEY_COOLDOWN_SECONDS = 86400


def _get_status_code(exc: Exception) -> int | None:
    """Extract an HTTP status code from provider exceptions."""

    status_code = getattr(exc, "status_code", None)

    if status_code is None:
        status_code = getattr(exc, "code", None)

    if status_code is None:
        response = getattr(exc, "response", None)
        status_code = getattr(response, "status_code", None)

    try:
        return int(status_code)
    except (TypeError, ValueError):
        return None


def _classify_error(exc: Exception) -> tuple[str, bool]:
    """
    Classify provider errors.

    Returns:
        (category, invalidate_key)

    Temporary service/model failures do not invalidate API keys.
    """

    status_code = _get_status_code(exc)

    error_type = type(exc).__name__.lower()
    error_message = str(exc).lower()

    if status_code in (401,):
        return "authentication_error", True

    if any(
        indicator in error_message
        for indicator in (
            "invalid api key",
            "invalid_api_key",
            "incorrect api key",
            "api key not valid",
            "api_key_invalid",
        )
    ):
        return "invalid_api_key", True

    if status_code == 429:
        if any(
            indicator in error_message
            for indicator in (
                "per_day",
                "per day",
                "daily quota",
                "requests/day",
                "requests per day",
                "daily limit",
                "quota exceeded",
                "resource_exhausted",
            )
        ):
            return "quota_exhausted", False

        return "temporary_rate_limit", False

    if status_code in (408, 500, 502, 503, 504):
        return f"http_{status_code}", False

    if isinstance(exc, (TimeoutError, socket.timeout)):
        return "network_timeout", False

    retryable_errors = (
        "timeout",
        "deadlineexceeded",
        "remoteprotocolerror",
        "connecterror",
        "connectionerror",
        "connectionreset",
        "readerror",
        "writeerror",
        "networkerror",
        "serviceunavailable",
    )

    if any(
        error in error_type or error in error_message
        for error in retryable_errors
    ):
        return "network_error", False

    return "model_or_response_error", False


def _get_model_sequence() -> list[tuple[str, str]]:
    """Build the ordered evaluation model fallback sequence."""

    configured_models = [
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
            or "qwen/qwen3.8-27b",
        ),
        (
            "groq",
            settings.GROQ_FALLBACK_MODEL
            or "openai/gpt-oss-120b",
        ),
    ]

    # Avoid accidentally attempting the same model twice.
    unique_models = []
    seen = set()

    for provider, model_name in configured_models:
        model_name = str(model_name).strip()

        if not model_name:
            continue

        model_key = (provider, model_name)

        if model_key not in seen:
            seen.add(model_key)
            unique_models.append(model_key)

    return unique_models


def _build_structured_model(
    provider: str,
    model_name: str,
    api_key: str,
):
    """Create a provider-specific model with the shared evaluation schema."""

    if provider == "gemini":
        model = ChatGoogleGenerativeAI(
            model=model_name,
            google_api_key=api_key,
            temperature=0,
            timeout=EVALUATION_TIMEOUT_SECONDS,
            max_retries=0,
        )

        return model.with_structured_output(
            AutomaticEvaluationResponse
        )

    if provider == "groq":
        model = ChatGroq(
            model=model_name,
            api_key=api_key,
            temperature=0,
            timeout=EVALUATION_TIMEOUT_SECONDS,
            max_retries=0,
        )

        return model.with_structured_output(
            AutomaticEvaluationResponse,
            method="json_schema",
            strict=False,
        )

    raise ValueError(f"Unsupported evaluation provider: {provider}")


def evaluate_with_gemini(
    investigation_result: dict,
    available_evidence: dict,
) -> AutomaticEvaluationResponse:
    """
    Automatically evaluate an investigation using the configured
    Gemini and Groq model fallback sequence.

    The function name is retained for backward compatibility with
    evaluation_service.py.
    """

    total_start = time.perf_counter()
    last_error = None

    model_sequence = _get_model_sequence()

    payload = {
        "investigation_result": investigation_result,
        "available_evidence": available_evidence,
    }

    messages = [
        (
            "system",
            get_evaluation_prompt(),
        ),
        (
            "human",
            json.dumps(payload, indent=2, default=str),
        ),
    ]

    logger.info(
        "Starting automatic investigation evaluation | "
        "Configured models: %s",
        model_sequence,
    )

    for provider, model_name in model_sequence:

        key_manager = get_key_manager(provider)
        attempts = key_manager.key_count

        logger.info(
            "Starting evaluation model | Provider: %s | Model: %s | "
            "Available configured keys: %s",
            provider,
            model_name,
            attempts,
        )

        model_succeeded = False

        for attempt in range(attempts):

            attempt_number = attempt + 1
            attempt_start = time.perf_counter()

            try:
                api_key = key_manager.get_next_key()

            except RuntimeError as exc:
                logger.warning(
                    "No available %s API keys for model %s: %s",
                    provider,
                    model_name,
                    exc,
                )

                last_error = exc
                break

            try:
                structured_model = _build_structured_model(
                    provider=provider,
                    model_name=model_name,
                    api_key=api_key,
                )

                logger.info(
                    "Sending automatic evaluation request | "
                    "Provider: %s | Model: %s | Attempt: %s/%s",
                    provider,
                    model_name,
                    attempt_number,
                    attempts,
                )

                response = structured_model.invoke(messages)

                result = AutomaticEvaluationResponse.model_validate(
                    response
                )

                logger.info(
                    "Automatic evaluation completed successfully | "
                    "Provider: %s | Model: %s | Attempt: %s/%s | "
                    "Duration: %.2fs | Total elapsed: %.2fs",
                    provider,
                    model_name,
                    attempt_number,
                    attempts,
                    time.perf_counter() - attempt_start,
                    time.perf_counter() - total_start,
                )

                model_succeeded = True
                return result

            except Exception as exc:

                last_error = exc

                category, invalidate_key = _classify_error(exc)

                if invalidate_key:
                    key_manager.mark_key_unavailable(
                        api_key,
                        cooldown_seconds=INVALID_KEY_COOLDOWN_SECONDS,
                    )

                logger.warning(
                    "Automatic evaluation attempt failed | "
                    "Provider: %s | Model: %s | Attempt: %s/%s | "
                    "Category: %s | HTTP status: %s | "
                    "Key invalidated: %s | Duration: %.2fs | Error: %s",
                    provider,
                    model_name,
                    attempt_number,
                    attempts,
                    category,
                    _get_status_code(exc),
                    invalidate_key,
                    time.perf_counter() - attempt_start,
                    str(exc),
                )

        if not model_succeeded:
            logger.warning(
                "Evaluation model exhausted; moving to next model | "
                "Provider: %s | Model: %s",
                provider,
                model_name,
            )

    logger.error(
        "All automatic evaluation models failed | "
        "Total elapsed: %.2fs",
        time.perf_counter() - total_start,
    )

    if last_error is not None:
        raise RuntimeError(
            "Automatic evaluation failed: all configured "
            "Gemini and Groq models were exhausted."
        ) from last_error

    raise RuntimeError(
        "Automatic evaluation failed: no evaluation models configured."
    )
