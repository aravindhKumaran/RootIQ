
import json
import logging
import socket
import time
import re

from backend.app.core.config import settings
from backend.app.schemas.investigation_result import InvestigationResult
from backend.app.schemas.investigation_input import InvestigationInput

from langchain_google_genai import ChatGoogleGenerativeAI

from investigation.llm.base import BaseLLMProvider
from investigation.llm.key_manager import (
    get_key_manager,
    RATE_LIMIT_COOLDOWN_SECONDS,
    QUOTA_EXHAUSTED_COOLDOWN_SECONDS,
    SERVICE_UNAVAILABLE_COOLDOWN_SECONDS,
)
from investigation.prompts.registry import get_investigation_prompt

logger = logging.getLogger(__name__)

GEMINI_TIMEOUT_SECONDS = 60


class GeminiProvider(BaseLLMProvider):

    def __init__(self, model_name: str | None = None):
        self.key_manager = get_key_manager("gemini")
        self.model_name = (
            model_name
            or settings.GEMINI_PRIMARY_MODEL
            or settings.GEMINI_MODEL
            or "gemini-3.8-flash"
        )

        logger.info(
            "Gemini provider initialized | Model: %s | Configured keys: %s",
            self.model_name,
            self.key_manager.key_count,
        )

    @staticmethod
    def _get_status_code(exc: Exception) -> int | None:
        """
        Extract HTTP status from the original exception or
        a LangChain-wrapped Google API exception.
        """

        current_exc = exc
        visited = set()

        while current_exc is not None and id(current_exc) not in visited:
            visited.add(id(current_exc))

            status_code = getattr(current_exc, "status_code", None)

            if status_code is None:
                status_code = getattr(current_exc, "code", None)

            if status_code is None:
                response = getattr(current_exc, "response", None)
                status_code = getattr(response, "status_code", None)

            try:
                if status_code is not None:
                    return int(status_code)
            except (TypeError, ValueError):
                pass

            # Some Google exceptions expose the status only in their message.
            match = re.search(
                r"\b(408|429|500|502|503|504)\b",
                str(current_exc),
            )
            if match:
                return int(match.group(1))

            current_exc = (
                getattr(current_exc, "__cause__", None)
                or getattr(current_exc, "__context__", None)
            )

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
            "free_tier_requests",
        )

        # Check the message independently of HTTP status.
        # LangChain wrappers sometimes hide the original 429 status.
        if any(
            indicator in error_message
            for indicator in daily_quota_indicators
        ):
            return (
                True,
                QUOTA_EXHAUSTED_COOLDOWN_SECONDS,
                "daily_quota_exhausted",
            )

        if status_code == 429:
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
            "Starting Gemini investigation | Model: %s | Prompt: %s | "
            "Maximum attempts: %s | Timeout per attempt: %ss",
            self.model_name,
            prompt_version,
            total_attempts,
            GEMINI_TIMEOUT_SECONDS,
        )

        # Prepare request once, before trying API keys.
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
                get_investigation_prompt(prompt_version),
            ),
            (
                "human",
                json.dumps(
                    human_payload,
                    indent=2,
                ),
            ),
        ]

        logger.info(
            "Gemini request prepared | Additional context supplied: %s | "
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
                    "No available Gemini API keys. "
                    "Total elapsed time: %.2fs",
                    time.perf_counter() - total_start,
                )

                if last_error is not None:
                    raise last_error

                raise

            logger.info(
                "Gemini attempt %s/%s started",
                attempt_number,
                total_attempts,
            )

            try:
                initialization_start = time.perf_counter()

                model = ChatGoogleGenerativeAI(
                    model=self.model_name,
                    google_api_key=api_key,
                    thinking_level="medium",
                    timeout=GEMINI_TIMEOUT_SECONDS,
                    max_retries=1,
                )

                structured_model = model.with_structured_output(
                    InvestigationResult
                )

                logger.info(
                    "Gemini model initialized in %.2fs",
                    time.perf_counter() - initialization_start,
                )

                request_start = time.perf_counter()

                logger.info(
                    "Sending request to Gemini | Attempt: %s/%s | "
                    "Timeout: %ss",
                    attempt_number,
                    total_attempts,
                    GEMINI_TIMEOUT_SECONDS,
                )

                response = structured_model.invoke(messages)

                request_duration = time.perf_counter() - request_start

                logger.info(
                    "Gemini response received in %.2fs | Attempt: %s/%s",
                    request_duration,
                    attempt_number,
                    total_attempts,
                )

                validation_start = time.perf_counter()

                result = InvestigationResult.model_validate(response)

                logger.info(
                    "Gemini response validation completed in %.2fs",
                    time.perf_counter() - validation_start,
                )

                logger.info(
                    "Gemini investigation completed successfully | "
                    "Attempt: %s/%s | Total time: %.2fs",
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
                        "Non-retryable Gemini failure | Attempt: %s/%s | "
                        "Elapsed: %.2fs",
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
                    "Gemini attempt failed | Attempt: %s/%s | "
                    "Category: %s | HTTP status: %s | "
                    "Cooldown: %ss | Duration: %.2fs",
                    attempt_number,
                    total_attempts,
                    error_category,
                    self._get_status_code(exc),
                    cooldown,
                    attempt_duration,
                )

        logger.error(
            "All Gemini attempts exhausted | Total elapsed time: %.2fs",
            time.perf_counter() - total_start,
        )

        if last_error is not None:
            raise last_error

        raise RuntimeError(
            "Gemini investigation could not be completed."
        )
