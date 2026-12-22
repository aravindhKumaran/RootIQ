
import json
import logging

from langchain_google_genai import ChatGoogleGenerativeAI

from backend.app.core.config import settings
from backend.app.schemas.automatic_evaluation import (
    AutomaticEvaluationResponse,
)

from investigation.llm.key_manager import get_key_manager
from investigation.llm.providers.gemini import GeminiProvider
from investigation.prompts.evaluation_v3 import get_evaluation_prompt

logger = logging.getLogger(__name__)

EVALUATION_TIMEOUT_SECONDS = 60


def evaluate_with_gemini(
    investigation_result: dict,
    available_evidence: dict,
) -> AutomaticEvaluationResponse:
    """
    Evaluate an investigation using Gemini.

    Rotation order:
    1. Gemini primary model with available API keys.
    2. Gemini fallback model with available API keys.
    """

    key_manager = get_key_manager("gemini")

    primary_model = (
        settings.GEMINI_PRIMARY_MODEL
        or settings.GEMINI_MODEL
        or "gemini-3.8-flash"
    )

    fallback_model = settings.GEMINI_FALLBACK_MODEL

    model_sequence = list(dict.fromkeys(
        model
        for model in (primary_model, fallback_model)
        if model
    ))

    payload = {
        "investigation_result": investigation_result,
        "available_evidence": available_evidence,
    }

    messages = [
        ("system", get_evaluation_prompt()),
        ("human", json.dumps(payload, indent=2)),
    ]

    last_error = None
    total_attempts = key_manager.key_count

    for model_index, model_name in enumerate(model_sequence):

        logger.info(
            "Starting Gemini evaluation | Model: %s | "
            "Model sequence: %s/%s | Available keys: %s",
            model_name,
            model_index + 1,
            len(model_sequence),
            total_attempts,
        )

        for attempt in range(total_attempts):

            try:
                api_key = key_manager.get_next_key()

            except RuntimeError:
                logger.warning(
                    "No available Gemini API keys for model: %s",
                    model_name,
                )

                if last_error is not None:
                    break

                raise

            try:
                model = ChatGoogleGenerativeAI(
                    model=model_name,
                    google_api_key=api_key,
                    thinking_level="medium",
                    timeout=EVALUATION_TIMEOUT_SECONDS,
                    max_retries=1,
                )

                structured_model = model.with_structured_output(
                    AutomaticEvaluationResponse
                )

                response = structured_model.invoke(messages)

                result = AutomaticEvaluationResponse.model_validate(
                    response
                )

                logger.info(
                    "Gemini automatic evaluation successful | "
                    "Model: %s | Key attempt: %s/%s",
                    model_name,
                    attempt + 1,
                    total_attempts,
                )

                return result

            except Exception as exc:

                is_retryable, cooldown, error_category = (
                    GeminiProvider._classify_error(exc)
                )

                if not is_retryable:
                    logger.exception(
                        "Non-retryable Gemini evaluation failure | "
                        "Model: %s",
                        model_name,
                    )
                    raise

                last_error = exc

                # Daily quota is model-specific. Do not disable the
                # API key globally, because the same key may still
                # work with the fallback model.
                if error_category == "daily_quota_exhausted":
                    logger.warning(
                        "Daily quota exhausted for model %s. "
                        "Skipping remaining keys and moving to fallback.",
                        model_name,
                    )
                    break

                key_manager.mark_key_unavailable(
                    api_key,
                    cooldown_seconds=cooldown,
                )

                logger.warning(
                    "Gemini evaluation attempt failed | "
                    "Model: %s | Attempt: %s/%s | "
                    "Category: %s | Cooldown: %ss",
                    model_name,
                    attempt + 1,
                    total_attempts,
                    error_category,
                    cooldown,
                )

        logger.warning(
            "Gemini model exhausted; moving to next model | "
            "Model: %s",
            model_name,
        )

    if last_error is not None:
        raise last_error

    raise RuntimeError(
        "Gemini automatic evaluation could not be completed."
    )
