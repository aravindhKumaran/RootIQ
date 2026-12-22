import json
import logging
import socket
import time

from backend.app.core.config import settings
from backend.app.schemas.investigation_result import InvestigationResult
from backend.app.schemas.investigation_input import InvestigationInput

from langchain_groq import ChatGroq

from investigation.llm.base import BaseLLMProvider
from investigation.llm.key_manager import (
    get_key_manager,
    RATE_LIMIT_COOLDOWN_SECONDS,
    QUOTA_EXHAUSTED_COOLDOWN_SECONDS,
    SERVICE_UNAVAILABLE_COOLDOWN_SECONDS,
)
from investigation.prompts.registry import get_investigation_prompt

logger = logging.getLogger(__name__)

GROQ_TIMEOUT_SECONDS = 120


class GroqProvider(BaseLLMProvider):

    def __init__(self, model_name: str | None = None):

        self.key_manager = get_key_manager("groq")
        self.model_name = (
            model_name
            or settings.GROQ_PRIMARY_MODEL
            or settings.GROQ_MODEL
            or "openai/gpt-oss-120b"
        )

        logger.info(
            "Groq provider initialized | Model: %s | Configured keys: %s",
            self.model_name,
            self.key_manager.key_count,
        )

    @staticmethod
    def _get_status_code(exc: Exception) -> int | None:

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

    @classmethod
    def _classify_error(
        cls,
        exc: Exception,
    ) -> tuple[bool, int | None, str]:

        status_code = cls._get_status_code(exc)

        error_type = type(exc).__name__.lower()
        error_message = str(exc).lower()

        daily_quota_indicators = (
            "per_day",
            "per day",
            "daily quota",
            "requests/day",
            "requests per day",
            "daily limit",
            "quota exceeded",
            "resource_exhausted",
        )

        if status_code == 429:

            if any(
                indicator in error_message
                for indicator in daily_quota_indicators
            ):
                return (
                    True,
                    QUOTA_EXHAUSTED_COOLDOWN_SECONDS,
                    "daily_quota_exhausted",
                )

            return (
                True,
                RATE_LIMIT_COOLDOWN_SECONDS,
                "temporary_rate_limit",
            )

        if status_code in (408, 500, 502, 503, 504):
            return (
                True,
                SERVICE_UNAVAILABLE_COOLDOWN_SECONDS,
                f"http_{status_code}",
            )

        if isinstance(exc, (TimeoutError, socket.timeout)):
            return (
                True,
                SERVICE_UNAVAILABLE_COOLDOWN_SECONDS,
                "network_timeout",
            )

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
        )

        if any(
            error in error_type or error in error_message
            for error in retryable_errors
        ):
            return (
                True,
                SERVICE_UNAVAILABLE_COOLDOWN_SECONDS,
                "network_error",
            )

        return False, None, "non_retryable_error"

    def investigate(
        self,
        investigation_input: InvestigationInput,
        prompt_version: str,
        additional_context: dict | None = None,
    ) -> InvestigationResult:

        total_start = time.perf_counter()
        last_error = None
        total_attempts = self.key_manager.key_count

        logger.info(
            "Starting Groq investigation | Model: %s | Prompt: %s | "
            "Maximum attempts: %s | Timeout per attempt: %ss",
            self.model_name,
            prompt_version,
            total_attempts,
            GROQ_TIMEOUT_SECONDS,
        )

        # Prepare the request once before trying API keys.
        preparation_start = time.perf_counter()

        human_payload = {
            "investigation_input": investigation_input.model_dump(
                mode="json"
            ),
            "additional_context": additional_context or {},
        }

        messages = [
            (
                "system",
                get_investigation_prompt(prompt_version)
                + "\n\nOUTPUT FORMAT REQUIREMENT:\n"
                + "Return the complete investigation result as valid JSON. "
                + "The response must be a JSON object matching the supplied "
                + "InvestigationResult schema. Do not wrap the JSON in Markdown "
                + "code fences or add explanatory text outside the JSON object.",
            ),
            (
                "human",
                json.dumps(human_payload, indent=2),
            ),
        ]

        logger.info(
            "Groq request prepared | Additional context supplied: %s | "
            "Preparation time: %.2fs",
            bool(additional_context),
            time.perf_counter() - preparation_start,
        )

        for attempt in range(total_attempts):

            attempt_number = attempt + 1
            attempt_start = time.perf_counter()

            try:
                api_key = self.key_manager.get_next_key()

            except RuntimeError:
                logger.warning(
                    "No available Groq API keys | Total elapsed: %.2fs",
                    time.perf_counter() - total_start,
                )

                if last_error is not None:
                    raise last_error

                raise

            logger.info(
                "Groq attempt %s/%s started | Model: %s",
                attempt_number,
                total_attempts,
                self.model_name,
            )

            try:
                model = ChatGroq(
                    model=self.model_name,
                    api_key=api_key,
                    temperature=0,
                    timeout=GROQ_TIMEOUT_SECONDS,
                    max_retries=0,
                )

                structured_model = model.with_structured_output(
                    InvestigationResult,
                    method="json_schema",
                    strict=False,
                )

                logger.info(
                    "Sending investigation request to Groq | "
                    "Model: %s | Attempt: %s/%s",
                    self.model_name,
                    attempt_number,
                    total_attempts,
                )

                request_start = time.perf_counter()

                response = structured_model.invoke(messages)

                logger.info(
                    "Groq response received | Attempt: %s/%s | "
                    "Duration: %.2fs",
                    attempt_number,
                    total_attempts,
                    time.perf_counter() - request_start,
                )

                validation_start = time.perf_counter()

                logger.info(
                    "Groq structured response type: %s",
                    type(response).__name__,
                )

                result = InvestigationResult.model_validate(response)

                logger.info(
                    "Groq response validation completed in %.2fs",
                    time.perf_counter() - validation_start,
                )

                logger.info(
                    "Groq investigation completed successfully | "
                    "Model: %s | Attempt: %s/%s | Total time: %.2fs",
                    self.model_name,
                    attempt_number,
                    total_attempts,
                    time.perf_counter() - total_start,
                )

                return result

            except Exception as exc:

                attempt_duration = time.perf_counter() - attempt_start

                is_retryable, cooldown, error_category = (
                    self._classify_error(exc)
                )

                if not is_retryable:
                    logger.exception(
                        "Non-retryable Groq failure | Model: %s | "
                        "Attempt: %s/%s | Elapsed: %.2fs",
                        self.model_name,
                        attempt_number,
                        total_attempts,
                        attempt_duration,
                    )
                    raise

                last_error = exc

                self.key_manager.mark_key_unavailable(
                    api_key,
                    cooldown_seconds=cooldown,
                )

                logger.warning(
                    "Groq attempt failed | Model: %s | "
                    "Attempt: %s/%s | Category: %s | HTTP status: %s | "
                    "Cooldown: %ss | Duration: %.2fs",
                    self.model_name,
                    attempt_number,
                    total_attempts,
                    error_category,
                    self._get_status_code(exc),
                    cooldown,
                    attempt_duration,
                )

        logger.error(
            "All Groq API key attempts exhausted | Model: %s | "
            "Total elapsed: %.2fs",
            self.model_name,
            time.perf_counter() - total_start,
        )

        if last_error is not None:
            raise last_error

        raise RuntimeError(
            "Groq investigation could not be completed."
        )