from abc import ABC, abstractmethod 

from backend.app.schemas.investigation_input import InvestigationInput
from backend.app.schemas.investigation_result import InvestigationResult

class BaseLLMProvider(ABC):
    
    @abstractmethod
    def investigate(self, investigation_input: InvestigationInput) -> InvestigationResult:
        """
        Execute an investigation using the configured LLM provider.

        Every provider must return a validated InvestigationResult.
        """
        pass
