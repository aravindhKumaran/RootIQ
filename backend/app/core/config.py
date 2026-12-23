
from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):

    APP_NAME: str = "RootIQ"
    APP_VERSION: str = "0.1.0"
    API_V1_PREFIX: str = "/api/v1"

    DATABASE_URL: str

    AI_PROVIDER: str = "gemini"

    # Gemini configuration
    GEMINI_API_KEYS: str | None = None
    GEMINI_API_KEY: str | None = None  # Legacy single-key support
    GEMINI_MODEL: str | None = None
    GEMINI_PRIMARY_MODEL: str | None = None
    GEMINI_FALLBACK_MODEL: str | None = None

    # Groq configuration
    GROQ_API_KEYS: str | None = None
    GROQ_API_KEY: str | None = None  # Legacy single-key support
    GROQ_MODEL: str | None = None
    GROQ_PRIMARY_MODEL: str | None = None
    GROQ_FALLBACK_MODEL: str | None = None

    @field_validator("AI_PROVIDER")
    @classmethod
    def validate_ai_provider(cls, value: str) -> str:
        provider = value.strip().lower()

        if provider not in {"gemini", "groq"}:
            raise ValueError(
                "AI_PROVIDER must be either 'gemini' or 'groq'."
            )

        return provider

    def get_provider_api_keys(self, provider: str) -> list[str]:
        """Return configured API keys for the requested provider."""

        provider = provider.strip().lower()

        if provider == "gemini":
            configured_keys = self.GEMINI_API_KEYS
            legacy_key = self.GEMINI_API_KEY

        elif provider == "groq":
            configured_keys = self.GROQ_API_KEYS
            legacy_key = self.GROQ_API_KEY

        else:
            raise ValueError(f"Unsupported provider: {provider}")

        if configured_keys:
            return [
                key.strip()
                for key in configured_keys.split(",")
                if key.strip()
            ]

        if legacy_key and legacy_key.strip():
            return [legacy_key.strip()]

        return []

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()
