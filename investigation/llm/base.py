
from abc import ABC, abstractmethod
from typing import Any

from backend.app.schemas.investigation_input import InvestigationInput
from backend.app.schemas.investigation_result import InvestigationResult


class BaseLLMProvider(ABC):

    @abstractmethod
    def investigate(
        self,
        investigation_input: InvestigationInput,
        prompt_version: str,
        additional_context: dict[str, Any] | None = None,
    ) -> InvestigationResult:
        """
        Execute an investigation using the configured LLM provider,
        the specified prompt version, and optional additional context.

        Every provider must return a validated InvestigationResult.
        """
        pass
