
from backend.app.core.config import settings

from langchain_groq import ChatGroq

from backend.app.schemas.investigation_result import InvestigationResult
from backend.app.schemas.investigation_input import InvestigationInput

from investigation.llm.base import BaseLLMProvider
from investigation.llm.key_manager import get_key_manager

from investigation.prompts.investigation import (
    INVESTIGATION_SYSTEM_PROMPT,
)


class GroqProvider(BaseLLMProvider):

    def __init__(self):

        self.key_manager = get_key_manager("groq")

        self.api_key = self.key_manager.get_next_key()

        model_name = settings.GROQ_MODEL or "openai/gpt-oss-120b"

        self.model = ChatGroq(
            model=model_name,
            api_key=self.api_key,
            temperature=0,
            max_retries=2,
        )

        self.structured_model = self.model.with_structured_output(
            InvestigationResult
        )

        self.model_name = model_name

    def investigate(
        self,
        investigation_input: InvestigationInput,
    ) -> InvestigationResult:

        response = self.structured_model.invoke(
            [
                ("system", INVESTIGATION_SYSTEM_PROMPT),
                (
                    "human",
                    investigation_input.model_dump_json(indent=2),
                ),
            ]
        )

        return InvestigationResult.model_validate(response)
