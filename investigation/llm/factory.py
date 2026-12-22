
from backend.app.core.config import settings

from investigation.llm.base import BaseLLMProvider
from investigation.llm.providers.gemini import GeminiProvider
from investigation.llm.providers.groq import GroqProvider


PROVIDER_REGISTRY = {
    "gemini": GeminiProvider,
    "groq": GroqProvider,
}


def get_llm_provider(
    provider_name: str | None = None,
    model_name: str | None = None,
) -> BaseLLMProvider:
    """
    Initialize the requested LLM provider and optional model.
    """

    selected_provider = (
        provider_name or settings.AI_PROVIDER
    ).strip().lower()

    provider_class = PROVIDER_REGISTRY.get(selected_provider)

    if provider_class is None:
        raise ValueError(
            f"Unsupported AI provider: {selected_provider}. "
            f"Supported providers: {list(PROVIDER_REGISTRY.keys())}"
        )

    return provider_class(model_name=model_name)