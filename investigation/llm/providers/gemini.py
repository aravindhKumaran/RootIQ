
import json
import logging
import socket
import time

from backend.app.core.config import settings
from backend.app.schemas.investigation_result import InvestigationResult
from backend.app.schemas.investigation_input import InvestigationInput

from langchain_google_genai import ChatGoogleGenerativeAI

from investigation.llm.base import BaseLLMProvider
from investigation.llm.key_manager import get_key_manager
from investigation.prompts.registry import get_investigation_prompt

logger = logging.getLogger(__name__)

GEMINI_TIMEOUT_SECONDS = 120


class GeminiProvider(BaseLLMProvider):

    def __init__(self):
        self.key_manager = get_key_manager("gemini")
        self.model_name = settings.GEMINI_MODEL or "gemini-3.8-flash"

        logger.info(
            "Gemini provider initialized | Model: %s | Configured keys: %s",
            self.model_name,
            self.key_manager.key_count,
        )

    @staticmethod
    def _is_retryable_error(exc: Exception) -> bool:

        status_code = getattr(exc, "status_code", None)

        if status_code is None:
            status_code = getattr(exc, "code", None)

        if status_code is None:
            response = getattr(exc, "response", None)
            status_code = getattr(response, "status_code", None)

        try:
            status_code = int(status_code)
        except (TypeError, ValueError):
            status_code = None

        if status_code in (408, 429, 500, 502, 503, 504):
            return True

        if isinstance(exc, (TimeoutError, socket.timeout)):
            return True

        error_type = type(exc).__name__.lower()
        error_message = str(exc).lower()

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

        return any(
            error in error_type or error in error_message
            for error in retryable_errors
        )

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

                if not self._is_retryable_error(exc):
                    logger.exception(
                        "Non-retryable Gemini failure | Attempt: %s/%s | "
                        "Elapsed: %.2fs",
                        attempt_number,
                        total_attempts,
                        attempt_duration,
                    )
                    raise

                last_error = exc

                self.key_manager.mark_key_unavailable(api_key)

                logger.warning(
                    "Gemini attempt failed | Attempt: %s/%s | "
                    "Error: %s | Duration: %.2fs | "
                    "API key placed in cooldown",
                    attempt_number,
                    total_attempts,
                    type(exc).__name__,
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
