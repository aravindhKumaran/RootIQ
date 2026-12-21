
import json
import logging
import socket
import time

from backend.app.core.config import settings
from backend.app.schemas.investigation_result import InvestigationResult
from backend.app.schemas.investigation_input import InvestigationInput

from langchain_groq import ChatGroq

from investigation.llm.base import BaseLLMProvider
from investigation.llm.key_manager import get_key_manager
from investigation.prompts.registry import get_investigation_prompt

logger = logging.getLogger(__name__)

GROQ_TIMEOUT_SECONDS = 120


class GroqProvider(BaseLLMProvider):

    def __init__(self):

        self.key_manager = get_key_manager("groq")
        self.model_name = settings.GROQ_MODEL or "openai/gpt-oss-120b"

        logger.info(
            "Groq provider initialized | Model: %s | Configured keys: %s",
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

        logger.info(
            "Starting Groq investigation | Model: %s | Prompt: %s | "
            "Timeout: %ss",
            self.model_name,
            prompt_version,
            GROQ_TIMEOUT_SECONDS,
        )

        try:
            preparation_start = time.perf_counter()

            api_key = self.key_manager.get_next_key()

            model = ChatGroq(
                model=self.model_name,
                api_key=api_key,
                temperature=0,
                timeout=GROQ_TIMEOUT_SECONDS,
                max_retries=0,
            )

            # Use Groq's schema-guided structured output.
            # strict=False avoids strict JSON Schema compatibility
            # requirements while still supplying the Pydantic schema.
            structured_model = model.with_structured_output(
                InvestigationResult,
                method="json_schema",
                strict=False,
            )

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
                    json.dumps(human_payload, indent=2),
                ),
            ]

            logger.info(
                "Groq request prepared | Additional context supplied: %s | "
                "Preparation time: %.2fs",
                bool(additional_context),
                time.perf_counter() - preparation_start,
            )

            logger.info(
                "Sending investigation request to Groq | "
                "Model: %s | Output mode: json_schema | Timeout: %ss",
                self.model_name,
                GROQ_TIMEOUT_SECONDS,
            )

            request_start = time.perf_counter()

            response = structured_model.invoke(messages)

            logger.info(
                "Groq response received in %.2fs",
                time.perf_counter() - request_start,
            )

            validation_start = time.perf_counter()

            result = InvestigationResult.model_validate(response)

            logger.info(
                "Groq response validation completed in %.2fs",
                time.perf_counter() - validation_start,
            )

            logger.info(
                "Groq investigation completed successfully | "
                "Total time: %.2fs",
                time.perf_counter() - total_start,
            )

            return result

        except Exception as exc:

            elapsed = time.perf_counter() - total_start

            if self._is_retryable_error(exc):
                logger.warning(
                    "Groq investigation failed with retryable error | "
                    "Error: %s | Elapsed: %.2fs",
                    type(exc).__name__,
                    elapsed,
                )
            else:
                logger.exception(
                    "Groq investigation failed | Error: %s | "
                    "Elapsed: %.2fs",
                    type(exc).__name__,
                    elapsed,
                )

            raise
