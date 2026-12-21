
from backend.app.core.config import settings

from langchain_google_genai import ChatGoogleGenerativeAI

from backend.app.schemas.investigation_result import InvestigationResult
from backend.app.schemas.investigation_input import InvestigationInput

from investigation.llm.base import BaseLLMProvider
from investigation.llm.key_manager import get_key_manager

from investigation.prompts.investigation import (
    INVESTIGATION_SYSTEM_PROMPT,
)

import logging

logger = logging.getLogger(__name__)


class GeminiProvider(BaseLLMProvider):

    def __init__(self):

        self.key_manager = get_key_manager("gemini")
        self.model_name = settings.GEMINI_MODEL or "gemini-3.8-flash"

        self.model = None
        self.structured_model = None
        self.api_key = None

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

        if status_code in (429, 503):
            return True

        error_message = str(exc).lower()

        return (
            "429" in error_message
            or "503" in error_message
        )

    def investigate(
        self,
        investigation_input: InvestigationInput,
    ) -> InvestigationResult:

        last_error = None

        for attempt in range(self.key_manager.key_count):

            try:
                api_key = self.key_manager.get_next_key()
                key_number = attempt + 1

                logger.info(
                    "Gemini attempt %s/%s using API key index %s",
                    key_number,
                    self.key_manager.key_count,
                    key_number,
                )

            except RuntimeError:
                if last_error is not None:
                    raise last_error
                raise

            self.api_key = api_key

            self.model = ChatGoogleGenerativeAI(
                model=self.model_name,
                google_api_key=api_key,
                thinking_level="medium",
                max_retries=0,
            )

            self.structured_model = self.model.with_structured_output(
                InvestigationResult
            )

            try:
                response = self.structured_model.invoke(
                    [
                        ("system", INVESTIGATION_SYSTEM_PROMPT),
                        (
                            "human",
                            investigation_input.model_dump_json(indent=2),
                        ),
                    ]
                )
                
                logger.info(
                    "Gemini investigation succeeded using API key index %s",
                    key_number,
                )

                return InvestigationResult.model_validate(response)

            except Exception as exc:

                if not self._is_retryable_error(exc):
                    raise

                last_error = exc

                self.key_manager.mark_key_unavailable(api_key)
                logger.warning(
                    "Gemini API key index %s failed with a retryable error. "
                    "Marked unavailable for cooldown.",
                    key_number,
                )

        if last_error is not None:
            raise last_error

        raise RuntimeError("Gemini investigation could not be completed.")
